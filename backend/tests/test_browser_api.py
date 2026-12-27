"""Exercise the browser contracts which cross multiple Django apps."""
import re
from datetime import timedelta
from io import BytesIO
from uuid import uuid4
from zipfile import ZipFile

from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.utils import timezone

from apps.contests.models import Contest, Entry
from apps.problems.models import Bookmark, Collection, Problem, ProblemPresence, ProblemRevision, Topic
from apps.submissions.models import Run, Station, Submission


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

    def test_catalog_scoring_is_public_but_test_groups_are_not(self):
        for mode in ("partial", "full", "subtasks"):
            self.task.partial = mode != "full"
            self.task.subtasks = mode == "subtasks"
            if self.task.subtasks:
                self.task.tests[-1].update(batch="hidden-group", weight=self.task.points)
            self.task.save()
            row = Client().get("/api/problems/").json()["items"][0]
            self.assertEqual((row["scoring"], row["topic"]), (mode, self.topic.name))
            self.assertNotIn("tests", row)
            self.assertNotIn("hidden-group", str(row))

    def test_live_problem_count_deduplicates_tabs_and_expires(self):
        route = "problems/sum/presence"
        path = "/api/"+route+"/"
        guest = Client()
        self.assertEqual(guest.get(path).json(), {"count": 0})
        self.assertEqual(guest.post(path, {"user": self.peer.pk}, content_type="application/json").status_code, 403)
        self.assertEqual(self.post(route, user=self.peer.pk).status_code, 409)
        for _ in range(3):
            self.assertEqual(self.post(route, user=self.user.pk).json(), {"count": 1})
        self.client.force_login(self.peer)
        self.assertEqual(self.post(route, user=self.peer.pk).json(), {"count": 2})
        self.assertEqual(guest.get(path).json(), {"count": 2})
        ProblemPresence.objects.filter(user=self.user).update(expires=timezone.now())
        self.assertEqual(guest.get(path).json(), {"count": 1})
        self.assertEqual(self.post(route, user=self.peer.pk).json(), {"count": 1})
        self.assertEqual(ProblemPresence.objects.count(), 1)
        Problem.objects.filter(pk=self.task.pk).update(status="draft")
        self.assertEqual(guest.get(path).status_code, 404)
        self.assertEqual(self.post(route, user=self.peer.pk).status_code, 404)

    def test_live_count_is_scoped_to_authorized_contest_and_virtual_sessions(self):
        now = timezone.now()
        contest = Contest.objects.create(title="Room", rules="Test", format="IOI", published=True,
                                         start=now-timedelta(minutes=1), end=now+timedelta(minutes=1))
        contest.problems.add(self.task)
        path = "/api/problems/sum/presence/"

        def enter(user, virtual=False):
            e = Entry.objects.create(contest=contest, accepted=True, user=user, name=user.username,
                                     started=now if virtual else None, virtual=virtual)
            e.participants.add(user)
            self.client.force_login(user)
            return path+"?entry="+str(e.pk)

        def beat(url, user):
            return self.client.post(url, {"user": user.pk}, content_type="application/json")

        first = enter(self.user)
        self.assertEqual(beat(first, self.user).json(), {"count": 1})
        self.assertEqual(beat(path, self.user).status_code, 409)
        self.assertEqual(Client().get(path).json(), {"count": 0})
        self.assertEqual(Client().get(first).status_code, 403)
        other = enter(self.peer)
        self.assertEqual(beat(first, self.peer).status_code, 404)
        self.assertEqual(beat(other, self.peer).json(), {"count": 2})
        self.assertEqual(beat(enter(self.peer, virtual=True), self.peer).json(), {"count": 1})
        Contest.objects.filter(pk=contest.pk).update(end=now)
        self.assertEqual(beat(other, self.peer).status_code, 409)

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

    def test_new_languages_require_healthy_worker_and_matching_file(self):
        from apps.submissions.management.commands.bridge import claim
        extensions = {"C11": ".c", "JAVA": ".java", "RUST": ".rs", "PAS": ".pas"}
        self.assertEqual(set(self.client.get("/api/judge/").json()["languages"]), {"CPP17", "PY3"})
        claim(["CPP17", "PY3", *extensions, "UNSUPPORTED"])
        self.assertEqual(set(self.client.get("/api/problems/sum/").json()["languages"]),
                         {"CPP17", "PY3", *extensions})
        for language, extension in extensions.items():
            payload = dict(self.payload, language=language, filename="a.cpp", token=str(uuid4()))
            self.assertEqual(self.post("submit", **payload).status_code, 400)
            for preview in (True, False):
                payload.update(filename="Main" + extension, token=str(uuid4()), preview=preview)
                result = self.post("submit", **payload)
                self.assertEqual(result.status_code, 200, result.content)
                sub = Submission.objects.get(pk=result.json()["id"])
                self.assertEqual((sub.language, sub.preview), (language, preview))
                self.assertEqual((sub.manifest["seconds"], sub.manifest["memory"]),
                                 (self.task.seconds, self.task.memory))
            feed = self.client.get("/api/submissions/", {"mine": "1", "language": language}).json()
            self.assertEqual([s["language"] for s in feed["items"]], [language])
        Station.objects.update(java=False, runtimes=["JAVA", "C11"])
        self.assertEqual(list(self.client.get("/api/judge/").json()["languages"]), ["C11"])
        for language in ("JAVA", "RUST"):
            self.assertEqual(self.post("submit", **dict(self.payload, language=language)).status_code, 409)

    def test_cpp_switch_covers_all_standards(self):
        from apps.submissions.management.commands.bridge import claim
        variants = ["CPP03", "CPP11", "CPP14", "CPP17", "CPP20", "CPP23"]
        claim(variants)
        self.assertEqual(set(self.client.get("/api/judge/").json()["languages"]), set(variants))
        for code in variants:
            result = self.post("submit", **dict(self.payload, language=code, filename="a.cpp", token=str(uuid4())))
            self.assertEqual(result.status_code, 200, result.content)
            self.assertEqual(Submission.objects.get(pk=result.json()["id"]).language, code)
        Station.objects.update(cpp17=False)
        for code in variants:
            self.assertEqual(self.post("submit", **dict(self.payload, language=code)).status_code, 409)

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

    def test_submission_feed_pages_filters_and_private_data(self):
        records = Submission.objects.bulk_create([
            Submission(user=self.user, problem=self.task, created=timezone.now()-timedelta(minutes=104-i), token=uuid4(),
                       source="secret source", language="CPP17", manifest={"maximum": 100, "tests": []})
            for i in range(103)
        ])
        graded = Run.objects.bulk_create([
            Run(submission=s, state="D", verdict="AC", points=100, seconds=0.1) for s in records[:100]
        ])
        for sub, run in zip(records, graded):
            sub.current = run
        Submission.objects.bulk_update(records[:100], ["current"])
        Run.objects.bulk_create([Run(submission=s) for s in records[100:]])
        self.assertEqual(self.post("submit", **self.payload, preview=True).status_code, 200)
        self.client.force_login(self.peer)
        pk = self.post("submit", **self.payload).json()["id"]
        run = Run.objects.get(submission_id=pk)
        run.state, run.verdict, run.points, run.seconds, run.memory = "D", "PAC", 50, 0.1, 4096
        run.save()
        Submission.objects.filter(pk=pk).update(current=run)
        self.client.logout()
        path = "/api/submissions/"
        feed = self.client.get(path).json()
        self.assertEqual(feed["stats"], {"total": 104, "accepted": 100, "partial": 1, "pending": 3})
        self.assertEqual(feed["pages"], 3)
        self.assertEqual(self.client.get(path, {"q": "tổng"}).json()["stats"]["total"], 104)
        self.assertEqual(len(feed["items"]), feed["page_size"])
        self.assertEqual(feed["items"][0]["memory"], 4096)
        self.assertNotIn("source", feed["items"][0])
        self.assertNotIn("secret source", str(feed))
        self.assertNotIn("manifest", str(feed))
        self.assertEqual([s["id"] for s in self.client.get(path, {"page": 3}).json()["items"]],
                         [s.pk for s in records[:4][::-1]])
        self.assertEqual(self.client.get(path, {"page": "bad"}).status_code, 400)
        selected = self.client.get(path, {"verdict": "PAC", "username": "PEER", "language": "PY3"}).json()
        self.assertEqual([s["id"] for s in selected["items"]], [pk])
        self.assertEqual(self.client.get(path, {"language": "CPP17", "verdict": "QU"}).json()["stats"]["total"], 3)
        self.assertEqual(self.client.get(path, {"language": "PY3", "verdict": "QU"}).json()["items"], [])
        self.assertEqual(self.client.get(path, {"mine": 1}).status_code, 403)
        Run.objects.create(submission_id=pk, state="G", completed_cases=1, total_cases=2)
        rejudge = self.client.get(path, {"verdict": "G"}).json()["items"]
        self.assertEqual(len(rejudge), 1)
        self.assertTrue(rejudge[0]["rejudging"])
        self.assertEqual((rejudge[0]["points"], rejudge[0]["progress"]["completed"]), (50, 1))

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
