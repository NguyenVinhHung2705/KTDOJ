import re
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.db import connections
from django.test import Client, TransactionTestCase, override_settings
from django.utils import timezone

from apps.accounts.models import PendingRegistration


@override_settings(PUBLIC_URL="https://oj.example.org",
                   EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
                   PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class RegistrationTests(TransactionTestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        self.now = timezone.now()
        self.login = dict(username="waiting", password="TestAccount!845")
        self.email = dict(email="student@example.org")
        self.form = dict(**self.login, **self.email, confirm=self.login["password"])

    def post(self, action, data, seconds=0):
        with patch("django.utils.timezone.now", return_value=self.now + timedelta(seconds=seconds)):
            return self.client.post("/api/" + action + "/", data, content_type="application/json")

    def token(self):
        self.assertEqual(mail.outbox[-1].to, [self.email["email"]])
        return re.search(r"https://oj\.example\.org/#/verify/([\w-]+)", mail.outbox[-1].body)[1]

    def register(self):
        response = self.post("register", self.form)
        self.assertTrue(response.json()["pending"])
        token = self.token()
        self.assertNotIn(token, response.content.decode())
        self.assertNotEqual(token, PendingRegistration.objects.get().digest)
        self.assertFalse(User.objects.get().is_active)
        self.assertNotIn("_auth_user_id", self.client.session)
        return {"token": token}

    def test_activation_and_login(self):
        data = self.register()
        self.assertEqual(self.post("login", self.login).status_code, 401)
        self.assertEqual(self.post("password/forgot", self.email).status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        url = "/api/register/verify/"
        self.assertEqual(self.client.get(url, data).status_code, 405)
        self.assertEqual(Client(enforce_csrf_checks=True).post(url, data).status_code, 403)
        self.assertEqual(self.post("register/verify", {"token": "invalid"}).status_code, 400)
        self.assertEqual(self.post("register/verify", data, 299).status_code, 200)
        self.assertFalse(PendingRegistration.objects.exists())
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertEqual(self.post("register/verify", data, 299).status_code, 400)
        self.assertEqual(self.post("login", self.login, 299).status_code, 200)

    def test_expiration(self):
        data = self.register()
        self.assertEqual(self.post("register/verify", data, 300).status_code, 400)
        self.assertFalse(User.objects.get().is_active)
        self.post("register/resend", self.email, 301)
        self.assertEqual(self.post("register/verify", {"token": self.token()}, 302).status_code, 200)

    def test_resend_limits_and_revocation(self):
        original = self.register()
        notice = self.post("register/resend", {"email": "unknown@example.org"}).json()
        for elapsed, expected in [(59, 1), (60, 2), (120, 3), (180, 4), (240, 4), (959, 4), (960, 5)]:
            self.assertEqual(self.post("register/resend", self.email, elapsed).json(), notice)
            self.assertEqual(len(mail.outbox), expected)
            if elapsed == 60:
                self.assertEqual(self.post("register/verify", original, 61).status_code, 400)

    def test_lock_revokes_pending(self):
        data = self.register()
        user = User.objects.get()
        user.is_active = False
        user.save(update_fields=["is_active"])
        self.post("register/resend", self.email, 60)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(self.post("register/verify", data, 61).status_code, 400)

    def test_admin_can_cancel_pending_account(self):
        data = self.register()
        pending = User.objects.get()
        admin = User.objects.create_superuser("admin", "admin@example.org", "Admin123!xyz")
        self.client.force_login(admin)
        url = "/api/manage/resources/auth.user/"
        self.assertContains(self.client.get(url), "Chờ xác thực email")
        response = self.client.post(url, {"action": "cancel_activation", "ids": [pending.pk]}, content_type="application/json")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(PendingRegistration.objects.exists())
        self.client.logout()
        self.assertEqual(self.post("register/verify", data).status_code, 400)
        pending.refresh_from_db()
        self.assertFalse(pending.is_active)

    def test_mail_failure(self):
        with patch("apps.accounts.verification.send_mail", side_effect=OSError), self.assertLogs(
            "apps.accounts.verification", level="WARNING"
        ):
            response = self.post("register", self.form)
        self.assertIn("thất bại", response.json()["detail"])
        self.assertFalse(User.objects.get().is_active)
        self.post("register/resend", self.email, 60)
        self.assertEqual(self.post("register/verify", {"token": self.token()}, 61).status_code, 200)

    def test_concurrent_use(self):
        data = self.register()
        barrier = Barrier(2)

        def activate():
            try:
                barrier.wait(timeout=5)
                return Client().post("/api/register/verify/", data, content_type="application/json").status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(activate) for _ in range(2)]
            self.assertEqual(sorted(f.result(timeout=10) for f in futures), [200, 400])

    def test_rate_limit_survives_invalid_forms_and_cache_clear(self):
        for _ in range(15):
            self.assertEqual(self.post("register", {}).status_code, 400)
        cache.clear()
        self.assertEqual(self.post("register", self.form).status_code, 429)
        self.assertEqual(self.post("register", self.form, 300).status_code, 200)
