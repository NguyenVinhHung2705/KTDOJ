"""The browser may renew a valid session, but it cannot set its deadline."""
from datetime import timedelta
from importlib import import_module
from unittest.mock import patch

from django.apps import apps
from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.sessions.models import Session
from django.db import connection
from django.test import Client, TestCase, override_settings
from django.utils import timezone


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class PresenceTests(TestCase):
    url = "/api/session/presence/"

    def setUp(self):
        self.user = User.objects.create_user("session-test", password="Sample-pw-546!")
        self.client.force_login(self.user)
        self.name = settings.SESSION_COOKIE_NAME
        self.key = self.client.cookies[self.name].value
        self.t0 = Session.objects.get(pk=self.key).expire_date - timedelta(seconds=300)

    def at(self, seconds):
        return patch("django.utils.timezone.now", return_value=self.t0 + timedelta(seconds=seconds))

    def pulse(self, client=None):
        return (client or self.client).post(self.url, {"user": self.user.pk}, content_type="application/json")

    def copy_cookie(self):
        other = Client()
        other.cookies[self.name] = self.key
        return other

    def test_deadline_and_expired_cookie_replay(self):
        self.assertEqual(settings.SESSION_COOKIE_AGE, 300)
        with self.at(299):
            self.assertEqual(self.client.get("/api/session/").json()["user"]["id"], self.user.pk)
        with self.at(300):
            self.assertIsNone(self.client.get("/api/session/").json()["user"])
            self.assertEqual(self.pulse(self.copy_cookie()).status_code, 403)
            self.assertEqual(self.copy_cookie().get("/api/learning/").status_code, 403)
            self.assertIsNone(self.copy_cookie().get("/api/session/").json()["user"])

    def test_presence_and_leave_renew_for_all_tabs_but_not_other_devices(self):
        other_tab = self.copy_cookie()
        device = Client()
        device.force_login(self.user)
        with self.at(120):
            result = self.pulse(other_tab)
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.cookies[self.name]["max-age"], 300)
            self.assertTrue(result.cookies[self.name]["httponly"])
            self.assertIn("no-store", result["Cache-Control"])
        with self.at(419):
            self.assertIsNone(device.get("/api/session/").json()["user"])
            self.assertEqual(self.pulse().status_code, 200)
        with self.at(718):
            self.assertIsNotNone(other_tab.get("/api/session/").json()["user"])
        with self.at(719):
            self.assertIsNone(other_tab.get("/api/session/").json()["user"])

    def test_an_hour_of_open_page_then_abrupt_disconnect(self):
        for elapsed in range(30, 3601, 30):
            with self.at(elapsed):
                self.assertEqual(self.pulse().status_code, 200)
        with self.at(3899):
            self.assertIsNotNone(self.client.get("/api/session/").json()["user"])
        with self.at(3900):
            self.assertIsNone(self.client.get("/api/session/").json()["user"])

    def test_polling_wrong_owner_and_csrf_cannot_extend(self):
        csrf = Client(enforce_csrf_checks=True)
        csrf.cookies[self.name] = self.key
        deadline = Session.objects.get(pk=self.key).expire_date
        with self.at(270):
            for path in ("/api/session/", "/api/submissions/?mine=1", "/api/rankings/"):
                self.assertEqual(self.client.get(path).status_code, 200)
            self.assertEqual(self.client.get(self.url).status_code, 405)
            self.assertEqual(self.pulse(csrf).status_code, 403)
            malformed = self.client.post(self.url, {"user": True}, content_type="application/json")
            self.assertEqual(malformed.status_code, 409)
            wrong = self.client.post(self.url, {"user": self.user.pk + 1}, content_type="application/json")
            self.assertEqual(wrong.status_code, 409)
            self.assertEqual(Session.objects.get(pk=self.key).expire_date, deadline)

    def test_logout_cannot_be_reversed_by_a_late_pulse(self):
        other_tab = self.copy_cookie()
        self.client.post("/api/logout/", {}, content_type="application/json")
        self.assertEqual(self.pulse(other_tab).status_code, 403)
        self.assertFalse(Session.objects.filter(pk=self.key).exists())

    def test_admin_has_presence_and_times_out(self):
        self.user.is_staff = self.user.is_superuser = True
        self.user.save()
        self.assertEqual(self.client.get("/api/manage/").status_code, 200)
        with self.at(301):
            self.assertEqual(self.copy_cookie().get("/api/manage/").status_code, 403)

    def test_migration_caps_old_sessions_without_reviving_or_extending_shorter_ones(self):
        other = Client()
        other.force_login(self.user)
        second = other.cookies[self.name].value
        Session.objects.filter(pk=self.key).update(expire_date=self.t0 + timedelta(days=7))
        Session.objects.filter(pk=second).update(expire_date=self.t0 + timedelta(seconds=100))
        migrate = import_module("apps.accounts.migrations.0002_cap_existing_sessions")
        with self.at(0):
            migrate.cap_existing_sessions(apps, connection.schema_editor())
        self.assertEqual(Session.objects.get(pk=self.key).expire_date, self.t0 + timedelta(seconds=300))
        self.assertEqual(Session.objects.get(pk=second).expire_date, self.t0 + timedelta(seconds=100))
