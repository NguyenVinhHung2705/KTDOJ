"""Exercise the browser contracts which cross multiple Django apps."""
import re
from io import BytesIO
from uuid import uuid4
from zipfile import ZipFile

from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.utils import timezone

from apps.problems.models import Bookmark, Collection, Problem, ProblemRevision, Topic
from apps.submissions.models import Station, Submission


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class BrowserApiTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user("student", "student@example.org", "Example-527x!")
        self.peer = User.objects.create_user("peer")
        self.client.force_login(self.user)
        self.station = Station.objects.create(name="ktdoj-local", last_seen=timezone.now())
        self.topic = Topic.objects.create(name="Nhập môn")
        self.task = Problem.objects.create(
            code="sum", title="Tính tổng", topic=self.topic, difficulty="Dễ", status="public",
            statement="Tính tổng", input_format="A B", output_format="A+B", source="KTDOJ",
            tests=[dict(input="2 3", output="5", weight=5, sample=True),
                   dict(input="3 4", output="7", weight=5)], solution="Editorial",
        )
        self.payload = dict(problem="sum", token=str(uuid4()), source="print(5)", language="PY3")

    def post(self, route, **payload):
        return self.client.post(f"/api/{route}/", payload, content_type="application/json")

    def test_csrf_rotation_logout_and_privacy(self):
        c = Client(enforce_csrf_checks=True)
        c.get("/api/session/")
        before = c.cookies["csrftoken"].value
        login = dict(username="student", password="Example-527x!")
        self.assertEqual(c.post("/api/login/", login).status_code, 403)
        self.assertEqual(c.post("/api/login/", login, HTTP_X_CSRFTOKEN=before).status_code, 200)
        self.assertNotIn("email", c.get("/api/profile/student/").json())
        self.assertEqual(c.post("/api/logout/", HTTP_X_CSRFTOKEN=before).status_code, 403)
        self.assertEqual(c.post("/api/logout/", HTTP_X_CSRFTOKEN=c.cookies["csrftoken"].value).status_code, 200)
        self.assertIsNone(c.get("/api/session/").json()["user"])
        self.assertEqual(c.get("/api/learning/").status_code, 403)

    def test_recovery_is_single_use_and_revokes_previous_sessions(self):
        other = Client()
        response = other.post("/api/password/forgot/", {"email": self.user.email})
        self.assertEqual(response.status_code, 200)
        uid, token = re.search(r"/reset/([^/]+)/([^\s]+)", mail.outbox[0].body).groups()
        change = dict(uid=uid, token=token, password="Updated!52xyz", confirm="Updated!52xyz")
        self.assertEqual(other.post("/api/password/reset/", change).status_code, 200)
        self.assertEqual(other.post("/api/password/reset/", change).status_code, 400)
        self.assertIsNone(self.client.get("/api/session/").json()["user"])

    def test_registration_rejects_privilege_fields_and_duplicate_email(self):
        self.client.logout()
        data = dict(username="someone", email="new@example.org", password="NewSecret!254", confirm="NewSecret!254")
        self.assertEqual(self.post("register", **data, is_staff=True).status_code, 400)
        self.assertTrue(self.post("register", **data).json()["pending"])
        self.assertFalse(User.objects.get(username="someone").is_staff)
        self.assertIsNone(self.client.get("/api/session/").json()["user"])
        data.update(username="someone2", email="NEW@example.org")
        self.assertEqual(self.post("register", **data).status_code, 409)

    def test_stale_editor_cannot_send_after_account_switch(self):
        self.client.force_login(self.peer)
        for preview in (True, False):
            response = self.post("submit", **self.payload, expected_user=self.user.id, preview=preview)
            self.assertEqual(response.status_code, 409)
        self.assertFalse(Submission.objects.exists())
        self.assertEqual(self.post("submit", **self.payload, expected_user=self.peer.id).status_code, 200)
        self.assertEqual(Submission.objects.get().user, self.peer)

    def test_submission_retries_snapshot_and_access(self):
        first = self.post("submit", **self.payload).json()["id"]
        self.assertEqual(self.post("submit", **self.payload).json()["id"], first)
        self.payload["source"] = "print(7)"
        self.assertEqual(self.post("submit", **self.payload).status_code, 409)
        self.task.tests[1]["output"] = "changed"
        self.task.save()
        self.assertEqual(Submission.objects.get().manifest["tests"][1]["output"], "7")
        self.assertEqual(ProblemRevision.objects.get(version=1).content["tests"][1]["output"], "7")
        path = f"/api/submissions/{first}/"
        viewer = Client()
        viewer.force_login(self.peer)
        self.assertIsNone(viewer.get(path).json()["source"])
        self.post(f"submissions/{first}", shared=True)
        self.assertEqual(viewer.get(path).json()["source"], "print(5)")
        self.post(f"submissions/{first}", shared=False)
        self.assertIsNone(viewer.get(path).json()["source"])
        self.assertEqual(self.post(f"submissions/{first}/rejudge").status_code, 403)
        self.assertEqual(len(viewer.get("/api/problems/sum/").json()["samples"]), 1)

    def test_collections_owner_and_uniqueness(self):
        for _ in range(2):
            self.post("problems/sum/bookmark", label="Học", saved=True)
        self.assertEqual(Bookmark.objects.count(), 1)
        self.assertEqual(self.post("collections", label="Học", name="Thi", action="rename").status_code, 200)
        self.assertEqual(Bookmark.objects.get().label, "Thi")
        self.client.force_login(self.peer)
        self.assertEqual(self.post("collections", label="Thi", action="delete").status_code, 404)
        self.assertTrue(Collection.objects.exists())
        self.client.force_login(self.user)
        self.post("collections", label="Thi", action="delete")
        self.assertFalse(Bookmark.objects.exists())
        self.assertTrue(Problem.objects.exists())

    def test_disabled_runtime_and_file_extension(self):
        self.assertEqual(self.post("submit", **self.payload, filename="a.cpp").status_code, 400)
        self.station.python3 = False
        self.station.save()
        self.assertNotIn("PY3", self.client.get("/api/judge/").json()["languages"])
        self.assertEqual(self.post("submit", **self.payload).status_code, 409)
        self.assertFalse(Submission.objects.exists())

    def test_best_returns_one_row_per_person_and_problem(self):
        for seconds in (2, 1):
            self.payload["token"] = str(uuid4())
            pk = self.post("submit", **self.payload).json()["id"]
            sub = Submission.objects.get(pk=pk)
            run = sub.runs.get()
            run.state, run.verdict, run.points, run.seconds = "D", "AC", 100, seconds
            run.save()
            sub.current = run
            sub.save()
        rows = self.client.get("/api/submissions/?problem=sum&best=1").json()["items"]
        self.assertEqual([row["id"] for row in rows], [pk])

    def test_polygon_preview_and_grouped_draft(self):
        self.user.is_staff = self.user.is_superuser = True
        self.user.save()
        content = BytesIO()
        with ZipFile(content, "w") as bundle:
            bundle.writestr("problem.xml", '<problem short-name="test"><judging><testset><tests>'
                            '<test points="25" group="A"/><test points="25" group="A"/>'
                            '</tests></testset></judging></problem>')
            for name in ("01", "02"):
                bundle.writestr("tests/" + name, "1 2")
                bundle.writestr("tests/" + name + ".a", "3")
        for mode in ["no", "yes"]:
            response = self.client.post("/api/manage/polygon/", {
                "file": SimpleUploadedFile("test.zip", content.getvalue()), "confirm": mode,
                "code": "imported", "source": "KTDOJ", "topic": self.topic.id,
            })
            self.assertEqual(response.status_code, 200)
            if mode == "no":
                self.assertEqual(Problem.objects.count(), 1)
        imported = Problem.objects.get(code="imported")
        self.assertEqual(imported.status, "draft")
        self.assertEqual(imported.tests[0]["batch"], "A")
        self.assertEqual(imported.tests[1]["weight"], 25)
        self.assertEqual(self.client.get("/api/problems/imported/").status_code, 404)
