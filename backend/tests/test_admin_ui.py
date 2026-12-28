"""Admin API, permission-aware shortcuts and isolated browser fixtures."""
import base64
import json
import os
import zlib
from datetime import datetime
from unittest.mock import patch
from uuid import uuid4

from django.contrib.auth.models import Permission, User
from django.test import TestCase
from django.utils import timezone

from apps.problems.models import Problem, Topic
from apps.submissions.models import Station, Submission


class AdminInterfaceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.manager = User.objects.create_superuser("manager", password="test")
        cls.editor = User.objects.create_user("editor", is_staff=True)
        cls.editor.user_permissions.add(*Permission.objects.filter(
            content_type__app_label="problems", codename__in=["add_problem", "view_problem", "change_problem"]))
        cls.editor.user_permissions.add(Permission.objects.get(content_type__app_label="auth", codename="view_user"))
        cls.station = Station.objects.create(name="ktdoj-local", last_seen=timezone.now())
        topic = Topic.objects.create(name="Số học")
        for n in range(5):
            Problem.objects.create(
                code=f"sum{n}", title=f"Tổng hai số nguyên {n}", difficulty="Dễ", topic=topic,
                source="KTDOJ", statement="Tính tổng", input_format="a b", output_format="a + b",
                tests=[dict(input="2 3", output="5", sample=True, weight=1)],
                author=cls.manager if n else cls.editor,
            )

    def test_permissions_and_links(self):
        self.client.force_login(User.objects.create_user("student"))
        self.assertEqual(self.client.get("/api/manage/").status_code, 403)
        self.client.force_login(self.editor)
        data = self.client.get("/api/manage/").json()
        self.assertEqual([i["key"] for group in data["sections"] for i in group["items"]], ["problems.problem"])
        self.assertFalse(data["log"])
        self.assertRedirects(self.client.get("/admin/"), "/#/manage", fetch_redirect_response=False)
        page = self.client.get("/api/manage/resources/problems.problem/")
        self.assertContains(page, "sum0")
        self.assertNotContains(page, "sum1")
        self.assertEqual(self.client.get("/api/manage/resources/auth.user/").status_code, 403)
        self.assertContains(self.client.get("/api/manage/resources/problems.problem/new/"), "Bộ test (JSON)")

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
        Submission.objects.create(
            user=self.editor, problem=Problem.objects.get(code="sum0"), token=uuid4(),
            created=datetime.fromisoformat("2026-12-27T18:05:09+00:00"), language="CPP17", manifest={},
        )
        data = self.client.get("/api/manage/").json()
        pages = {f"/api/manage/resources/submissions.station/{self.station.pk}/",
                 f"/api/manage/resources/auth.user/{self.editor.pk}/", "/api/manage/resources/problems.problem/?q=sum2"}
        for group in data["sections"]:
            for item in group["items"]:
                for route in (item["url"], item["add"]):
                    if route:
                        pages.add(route.replace("#/manage/", "/api/manage/resources/") + "/")
        fixtures = {}
        for path in sorted(pages):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200, path)
                fixtures[path] = response.json()
                for row in fixtures[path].get("rows", [])[:1]:
                    detail = path.split("?")[0] + str(row["id"]) + "/"
                    self.assertEqual(self.client.get(detail).status_code, 200, detail)
                    fixtures[detail] = self.client.get(detail).json()
        self.assertIn("28/12/26 01:05", str(fixtures["/api/manage/resources/submissions.submission/"]))
        self.assertIn("Giới hạn và bộ test", str(fixtures["/api/manage/resources/problems.problem/new/"]))
        self.assertIn("Lịch thi và đăng ký", str(fixtures["/api/manage/resources/contests.contest/new/"]))
        search = str(fixtures["/api/manage/resources/problems.problem/?q=sum2"])
        self.assertIn("sum2", search)
        self.assertNotIn("sum1", search)
        if os.environ.get("KTDOJ_UI_FIXTURES") == "1":
            fixtures["/api/manage/"] = data
            payload = json.dumps(fixtures, ensure_ascii=False).encode()
            print("KTDOJ_FIXTURES=" + base64.b64encode(zlib.compress(payload)).decode())

    def test_search_excludes_drafts_staff_and_disabled(self):
        from apps.contests.models import Contest
        from datetime import timedelta
        learner = User.objects.create_user("tong")
        User.objects.create_user("tong2", is_active=False)
        for owner in (learner, None):
            Contest.objects.create(title="Tổng", owner=owner, published=True, allow_virtual=False, rated=False, team_mode=False,
                                   start=timezone.now(), end=timezone.now()+timedelta(hours=1))
        Problem.objects.filter(code="sum0").update(status="public")
        data = self.client.get("/api/search/?q=tong").json()
        self.assertEqual([p["code"] for p in data["problems"]], ["sum0"])
        self.assertEqual(data["users"], ["tong"])
        self.assertEqual(len(data["contests"]), 1)
        self.assertFalse(self.client.get("/api/search/?q=manager").json()["users"])

    def test_scope_validation_history_and_stale_writes(self):
        self.client.force_login(self.editor)
        prefix = "/api/manage/resources/"
        url = prefix + "problems.problem/"
        self.assertEqual(self.client.get(url + str(Problem.objects.get(code="sum1").pk) + "/").status_code, 404)
        self.assertEqual(self.client.get(prefix + "auth.user/new/").status_code, 403)
        self.assertEqual(self.client.get(prefix + "administration.importaiconfig/").status_code, 403)
        self.assertEqual(self.client.post(url, {"action": "rejudge", "ids": [1]}, content_type="application/json").status_code, 403)
        path = url + str(Problem.objects.get(code="sum0").pk) + "/"
        schema = self.client.get(path).json()
        values = {f["name"]: f["value"] for g in schema["groups"] for f in g["fields"]}
        values.update(title="Cập nhật", author=self.manager.pk)
        data = {"values": values, "version": schema["version"]}
        response = self.client.post(path, data, content_type="application/json")
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(self.client.post(path, data, content_type="application/json").status_code, 409)
        self.assertEqual(Problem.objects.get(code="sum0").author, self.editor)
        self.assertEqual(self.client.get(path).json()["history"][0]["who"], self.editor.username)

    def test_no_password_disclosure_or_lockout(self):
        self.client.force_login(self.manager)
        url = f"/api/manage/resources/auth.user/{self.manager.pk}/"
        schema = self.client.get(url).json()
        self.assertNotIn(self.manager.password, str(schema))
        values = {f["name"]: f["value"] for g in schema["groups"] for f in g["fields"]}
        values.update(is_active=False, reason="Test")
        response = self.client.post(url, {"version": schema["version"], "values": values}, content_type="application/json")
        self.assertEqual(response.status_code, 400, response.content)
        self.assertIn("quản trị viên", str(response.json()))

    def save_page(self, path, updates):
        schema = self.client.get(path).json()
        fields = {f["name"]: f["value"] for g in schema["groups"] for f in g["fields"] if f["kind"] != "readonly"}
        fields.update(updates)
        data = {"values": fields, "version": schema["version"]}
        result = self.client.post(path, data, content_type="application/json")
        self.assertEqual(result.status_code, 200, result.content)
        return result.json()["id"]

    def test_account_lifecycle_and_grants(self):
        self.client.force_login(self.manager)
        base = "/api/manage/resources/auth.user/"
        password = uuid4().hex
        pk = self.save_page(base+"new/", dict(username="newadmin", password1=password, password2=password,
                                              usable_password="true", is_staff=True))
        user = User.objects.get(pk=pk)
        self.assertTrue(user.is_staff and user.check_password(password))
        self.assertFalse(user.is_superuser)
        path = base+str(pk)+"/"
        perm = Permission.objects.get(codename="view_problem")
        self.save_page(path, dict(user_permissions=[str(perm.pk)], reason="Thử cấp quyền"))
        self.assertTrue(User.objects.get(pk=pk).has_perm("problems.view_problem"))
        data = self.client.get(path).json()
        new = uuid4().hex
        result = self.client.post(path, {"operation": "password", "version": data["version"],
                                  "values": {"password1": new, "password2": new}}, content_type="application/json")
        self.assertEqual(result.status_code, 200, result.content)
        self.assertTrue(User.objects.get(pk=pk).check_password(new))

    def test_contest_creation_actions_and_readonly_submissions(self):
        from apps.contests.models import Contest
        self.client.force_login(self.manager)
        base = "/api/manage/resources/contests.contest/"
        problem = Problem.objects.first()
        Problem.objects.filter(pk=problem.pk).update(status="public")
        pk = self.save_page(base+"new/", dict(title="Thử", rules="Luật thi", format="ICPC",
                            start="2037-03-05T15:00", end="2037-03-05T17:00", problems=[str(problem.pk)]))
        contest = Contest.objects.get(pk=pk)
        self.assertEqual(timezone.localtime(contest.start).hour, 15)
        self.assertEqual(contest.problems.get().pk, problem.pk)
        self.save_page(base+str(pk)+"/", dict(title="Sửa"))
        result = self.client.post(base, {"action": "duplicate", "ids": [pk]}, content_type="application/json")
        self.assertEqual(result.status_code, 200, result.content)
        self.assertEqual(Contest.objects.count(), 2)
        row = Submission.objects.create(user=self.editor, problem=problem, token=uuid4(), created=timezone.now(),
                                         language="CPP17", manifest={"secret": "hidden-answer"})
        url = f"/api/manage/resources/submissions.submission/{row.pk}/"
        self.assertNotContains(self.client.get(url), "hidden-answer")
        self.assertEqual(self.client.post(url, {}, content_type="application/json").status_code, 403)
