"""Admin templates, permission-aware shortcuts and isolated browser fixtures."""
import base64
import json
import os
import zlib
from unittest.mock import patch

from django.contrib.auth.models import Permission, User
from django.test import TestCase
from django.utils import timezone

from apps.problems.models import Problem, Topic
from apps.submissions.models import Station


class AdminInterfaceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.manager = User.objects.create_superuser("manager", password="test")
        cls.teacher = User.objects.create_user("teacher", is_staff=True)
        cls.teacher.user_permissions.add(*Permission.objects.filter(
            content_type__app_label="problems", codename__in=["add_problem", "view_problem", "change_problem"]))
        cls.teacher.user_permissions.add(Permission.objects.get(content_type__app_label="auth", codename="view_user"))
        cls.station = Station.objects.create(name="ktdoj-local", last_seen=timezone.now())
        topic = Topic.objects.create(name="Số học")
        for n in range(5):
            Problem.objects.create(
                code=f"sum{n}", title=f"Tổng hai số nguyên {n}", difficulty="Dễ", topic=topic,
                source="KTDOJ", statement="Tính tổng", input_format="a b", output_format="a + b",
                tests=[dict(input="2 3", output="5", sample=True, weight=1)],
                author=cls.manager if n else cls.teacher,
            )

    def test_permissions_and_links(self):
        self.client.force_login(User.objects.create_user("student"))
        self.assertEqual(self.client.get("/api/manage/").status_code, 403)
        self.client.force_login(self.teacher)
        data = self.client.get("/api/manage/").json()
        self.assertEqual([i["key"] for group in data["sections"] for i in group["items"]], ["problems.problem"])
        self.assertFalse(data["log"])
        self.assertNotContains(self.client.get("/admin/"), "/admin/auth/user/")
        page = self.client.get("/admin/problems/problem/")
        self.assertContains(page, "sum0")
        self.assertNotContains(page, "sum1")
        self.assertEqual(self.client.get("/admin/auth/user/").status_code, 403)
        self.assertContains(self.client.get("/admin/problems/problem/add/"), "Bộ test (JSON)")

    @patch("apps.administration.urls.read_package")
    def test_polygon_checks_metadata_before_staging(self, read_package):
        self.client.force_login(self.manager)
        url = "/api/manage/polygon/"
        for confirm in ("no", "yes"):
            fields = {"topic": Topic.objects.get(name="Số học").pk, "source": "KTDOJ", "confirm": confirm}
            self.assertEqual(self.client.post(url, dict(fields, code="sum0")).status_code, 409)
            self.assertEqual(self.client.post(url, dict(fields, code="Mã bài")).status_code, 400)
            self.assertEqual(self.client.post(url, dict(fields, code="valid", topic="²")).status_code, 400)
        read_package.assert_not_called()
        read_package.return_value = ("Sample", [])
        self.assertEqual(self.client.post(url, {}).status_code, 200)
        read_package.assert_called_once_with(None, preview=True)

    def test_admin_pages(self):
        self.client.force_login(self.manager)
        data = self.client.get("/api/manage/").json()
        pages = {"/admin/", "/admin/problems/", f"/admin/submissions/station/{self.station.pk}/change/",
                 f"/admin/auth/user/{self.teacher.pk}/change/", "/admin/problems/problem/?q=sum2"}
        for group in data["sections"]:
            for item in group["items"]:
                pages.update(url for url in (item["url"], item["add"]) if url)
        self.assertIn("/admin/contests/contest/add/", pages)
        self.assertIn("/admin/problems/problem/add/", pages)
        self.assertIn("/admin/auth/user/", pages)
        fixtures = {}
        for url in sorted(pages):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertContains(response, "kt_admin/admin.css")
                self.assertContains(response, "/api/session/presence/")
                fixtures[url] = response.content.decode()
        self.assertIn("Giới hạn và bộ test", fixtures["/admin/problems/problem/add/"])
        self.assertIn("Lịch thi và đăng ký", fixtures["/admin/contests/contest/add/"])
        self.assertIn("sum2", fixtures["/admin/problems/problem/?q=sum2"])
        self.assertNotIn("sum1", fixtures["/admin/problems/problem/?q=sum2"])
        if os.environ.get("KTDOJ_UI_FIXTURES") == "1":
            fixtures["/admin/jsi18n/"] = self.client.get("/admin/jsi18n/").content.decode()
            fixtures["/api/manage/"] = data
            payload = json.dumps(fixtures, ensure_ascii=False).encode()
            print("KTDOJ_FIXTURES=" + base64.b64encode(zlib.compress(payload)).decode())
