"""Learning integration with the real submission queue and publication boundary.

Only the external judge's outcome is supplied by the test. No source is executed.
"""
from datetime import timedelta
from time import time
from unittest.mock import patch
from uuid import uuid4

from django.contrib.auth.models import Permission, User
from django.test import Client, TestCase
from django.utils import timezone

from apps.contests.models import Contest, Entry
from apps.learning.models import Assessment, Curriculum, Plan
from apps.problems.models import Problem, Topic
from apps.submissions.management.commands.bridge import STATION, claim, finish
from apps.submissions.models import Station, Submission


class LearningTests(TestCase):
    url = "/api/learning/"

    @classmethod
    def setUpTestData(cls):
        cls.student = User.objects.create_user("student")
        cls.other = User.objects.create_user("other")
        cls.operator = User.objects.create_user("operator")
        cls.operator.user_permissions.add(
            Permission.objects.get(content_type__app_label="submissions", codename="rejudge")
        )
        cls.root = Topic.objects.create(name="Nhập môn")
        cls.child = Topic.objects.create(name="Vòng lặp", prerequisite=cls.root)
        cls.independent = Topic.objects.create(name="Mảng")

        def problem(topic, code):
            return Problem.objects.create(
                topic=topic, code=code, title=code, difficulty="Dễ", status="public",
                statement="Tính tổng", input_format="Hai số", output_format="Một số", source="KTDOJ",
                tests=[{"input": "1 2", "output": "3", "weight": 10, "sample": True}],
            )

        cls.a = problem(cls.root, "sum")
        cls.b = problem(cls.root, "diff")
        cls.c = problem(cls.child, "loop")
        cls.d = problem(cls.independent, "array")
        cls.edition = Curriculum.objects.create(
            version="pilot-test", published=True, units=[
                dict(topic=cls.root.pk, lesson="Cơ bản", target=2, minimum=2, test=cls.a.pk),
                dict(topic=cls.child.pk, lesson="Lặp", target=1, minimum=1, requires=cls.root.pk),
                dict(topic=cls.independent.pk, lesson="Mảng", target=1, minimum=1, test=cls.d.pk),
            ],
        )

    def setUp(self):
        Station.objects.create(name=STATION, last_seen=timezone.now())
        self.client.force_login(self.student)
        self.staff = Client()
        self.staff.force_login(self.operator)

    def post(self, action, status=200, **fields):
        response = self.client.post(self.url, {"action": action, **fields}, content_type="application/json")
        self.assertEqual(response.status_code, status, response.content)
        return response.json()

    def read(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200, response.content)
        return response.json()

    def unit(self, topic):
        return next(item for item in self.read()["units"] if item["id"] == topic.pk)

    def submit(self, problem, verdict=None, **fields):
        payload = {
            "problem": problem.code, "language": "PY3", "token": str(uuid4()),
            "source": "# private learning submission", **fields,
        }
        response = self.client.post("/api/submit/", payload, content_type="application/json")
        self.assertEqual(response.status_code, 200, response.content)
        sid = response.json()["id"]
        if verdict:
            self.publish(sid, verdict)
        return sid

    def publish(self, sid, verdict):
        run = claim()
        self.assertIsNotNone(run)
        self.assertEqual(run.submission_id, sid)
        state = verdict if verdict in {"CE", "IE", "AB"} else "D"
        points = {"AC": 100, "PAC": 50}.get(verdict, 0) if state == "D" else None
        finish(run.pk, run.worker, {"state": state, "verdict": verdict, "points": points})
        return run.pk

    def rejudge(self, sid):
        response = self.staff.post(f"/api/submissions/{sid}/rejudge/", {}, content_type="application/json")
        self.assertEqual(response.status_code, 200, response.content)

    def test_attempts_are_distinct_and_only_published_grades_count(self):
        self.assertEqual(self.read()["suggestions"], [])
        self.submit(self.a, "WA")
        self.submit(self.a, "AC")
        self.submit(self.a, "AC")
        self.submit(self.a, "WA")
        sid = self.submit(self.b)
        root = self.unit(self.root)
        self.assertEqual((root["attempted"], root["solved"]), (1, 1))
        self.assertIsNone(root["strength"])
        self.assertIsNone(root["mastery"])
        self.assertEqual(root["problems"][0]["verdict"], "AC")
        self.assertTrue(root["problems"][1]["pending"])
        self.assertNotIn(self.b.code, [p["code"] for p in self.read()["suggestions"]])
        self.publish(sid, "PAC")
        root = self.unit(self.root)
        self.assertEqual((root["attempted"], root["solved"]), (2, 1))
        self.assertEqual((root["strength"], root["mastery"]), ("mixed", 50))
        self.assertFalse(root["complete"])
        self.assertEqual(self.read()["suggestions"][0]["code"], self.b.code)
        self.assertEqual(self.unit(self.child)["blocked"], [self.root.pk])

    def test_no_cross_user_preview_or_contest_evidence(self):
        self.assertEqual(Client().get(self.url).status_code, 403)
        self.client.force_login(self.other)
        self.submit(self.a, "AC")
        self.client.force_login(self.student)
        self.post("start")
        before = self.post("preview")
        self.submit(self.a, "RUN", preview=True, stdin="1 2")
        now = timezone.now()
        contest = Contest.objects.create(
            title="Contest", rules="Pilot", format="ICPC", published=True,
            start=now - timedelta(hours=1), freeze=now - timedelta(minutes=5), end=now + timedelta(hours=1),
        )
        contest.problems.add(self.a)
        entry = Entry.objects.create(contest=contest, user=self.student, name="Student", accepted=True)
        entry.participants.add(self.student)
        self.submit(self.a, "AC", entry=entry.pk)
        self.assertEqual(self.post("preview")["generation"], before["generation"])
        self.assertEqual(self.unit(self.root)["attempted"], 0)
        data = self.read()
        self.assertEqual(data["suggestions"], [])
        self.assertIsNone(data["assessment"]["items"][0]["verdict"])
        self.assertNotIn("private learning submission", str(data))

    def test_rejudge_publishes_atomically_and_declining_keeps_only_the_plan(self):
        sid = self.submit(self.a, "AC")
        self.submit(self.b, "AC")
        self.submit(self.c, "AC")
        goal = self.child.pk
        preview = self.post("preview", goal=goal)
        self.assertEqual([s["topic"] for s in preview["steps"]], [self.root.pk, goal])
        plan = self.post("apply", goal=goal, token=preview["token"])["history"][0]
        self.assertTrue(self.unit(self.child)["complete"])
        stale = self.post("preview")
        self.rejudge(sid)
        self.assertEqual(self.post("preview")["generation"], stale["generation"])
        self.assertTrue(self.unit(self.root)["complete"])
        self.publish(sid, "WA")
        self.post("apply", 409, token=stale["token"])
        root = self.unit(self.root)
        self.assertEqual((root["solved"], root["mastery"]), (1, 50))
        child = self.unit(self.child)
        self.assertEqual(child["blocked"], [self.root.pk])
        self.assertFalse(child["complete"])
        self.assertEqual(child["solved"], 1)
        self.assertIsNone(child["lesson"])
        self.assertEqual(child["problems"], [])
        # Viewing and dismissing a proposal cannot reverse the new verdict.
        revised = self.post("preview", goal=goal)
        self.assertTrue(revised["changed"])
        self.assertEqual(revised["steps"][0]["problem"]["code"], self.a.code)
        self.assertIsNone(revised["steps"][1]["problem"])
        self.assertEqual(self.read()["history"], [plan])
        self.assertEqual(plan["evidence"][str(self.root.pk)]["solved"], 2)
        applied = self.post("apply", goal=goal, token=revised["token"])
        self.assertEqual(applied["history"][1], plan)
        self.assertEqual(applied["history"][0]["evidence"][str(self.root.pk)]["solved"], 1)
        self.assertEqual(Submission.objects.count(), 3)

    def test_failed_rejudge_and_another_surviving_ac(self):
        first = self.submit(self.a, "AC")
        second = self.submit(self.a, "AC")
        old = self.post("preview")
        self.rejudge(first)
        self.publish(first, "IE")
        self.publish(first, "IE")  # Bridge retries once and keeps the published grade.
        self.assertEqual(self.post("preview")["generation"], old["generation"])
        self.rejudge(first)
        self.publish(first, "WA")
        self.assertEqual(self.unit(self.root)["solved"], 1)
        self.post("apply", 409, token=old["token"])
        self.rejudge(second)
        self.publish(second, "WA")
        self.assertEqual(self.unit(self.root)["solved"], 0)

    def test_preview_expiry_goal_owner_and_replay(self):
        goal = self.root.pk
        with patch("django.core.signing.time") as clock:
            clock.time.return_value = int(time())
            expired = self.post("preview", goal=goal)
            clock.time.return_value += 1801
            self.post("apply", 409, token=expired["token"], goal=goal)
        self.assertFalse(Plan.objects.exists())
        preview = self.post("preview", goal=goal)
        token = preview["token"]
        self.post("apply", 409, token=token, goal=self.child.pk)
        self.client.force_login(self.other)
        self.post("apply", 409, token=token, goal=goal)
        self.client.force_login(self.student)
        self.assertFalse(Plan.objects.exists())
        self.post("apply", goal=goal, token=token)
        self.post("apply", 409, goal=goal, token=token)
        self.assertEqual(Plan.objects.count(), 1)

    def test_malformed_preview_is_a_client_error(self):
        for token in (None, "invalid", ["unexpected"], {"bad": 1}, 12):
            with self.subTest(token=token):
                self.post("apply", 409, token=token)
        self.assertFalse(Plan.objects.exists())

    def test_preview_invalidated_by_publication_of_pending_result(self):
        sid = self.submit(self.a)
        preview = self.post("preview")
        self.assertTrue(preview["default"])
        self.publish(sid, "WA")
        self.post("apply", 409, token=preview["token"])
        self.assertFalse(Plan.objects.exists())
        self.assertFalse(self.post("preview")["default"])

    def test_withdrawn_curriculum_rejects_writes_and_stale_confirmation(self):
        self.post("start")
        preview = self.post("preview")
        self.edition.published = False
        self.edition.save(update_fields=["published"])
        self.assertTrue(self.read()["issue"])
        self.post("apply", 409, token=preview["token"])
        for action in ("preview", "start", "finish"):
            self.post(action, 409)
        self.assertFalse(Plan.objects.exists())
        self.assertIsNone(Assessment.objects.get().finished)

    def test_assessment_window_retries_completion_and_rejudge(self):
        self.submit(self.a, "AC")  # Before the assessment window.
        self.post("finish", 409)
        start = self.post("start")["assessment"]
        self.assertEqual(self.post("start")["assessment"]["started"], start["started"])
        self.assertEqual(Assessment.objects.count(), 1)
        self.assertIsNone(start["items"][0]["verdict"])
        self.submit(self.a, "CE")
        self.submit(self.d, "AC")
        self.assertFalse(self.read()["assessment"]["ready"])
        self.post("finish", 409)
        sid = self.submit(self.a, "WA")
        pending = self.submit(self.a)
        self.assertFalse(self.read()["assessment"]["ready"])
        self.post("finish", 409)
        self.publish(pending, "WA")
        ready = self.read()["assessment"]
        self.assertTrue(ready["ready"])
        self.assertEqual([p["verdict"] for p in ready["items"]], ["WA", "AC"])
        pending_plan = self.post("preview")
        done = self.post("finish")["assessment"]
        self.assertTrue(done["finished"])
        self.assertFalse(done["changed"])
        self.post("finish", 409)
        self.post("apply", 409, token=pending_plan["token"])
        session = Assessment.objects.get()
        original = session.result
        self.assertEqual(len(original["evidence"]), 2)
        self.assertEqual(original["evidence"][0]["submission"], pending)
        preview = self.post("preview")
        applied = self.post("apply", token=preview["token"])
        self.assertEqual(applied["history"][0]["assessment"], session.pk)
        self.submit(self.a, "AC")  # Subsequent practice must not rewrite the session.
        self.assertEqual(self.read()["assessment"], done)
        self.rejudge(sid)
        self.publish(sid, "AC")
        current = self.read()["assessment"]
        self.assertTrue(current["changed"])
        self.assertEqual(current["items"][0]["verdict"], "AC")
        self.assertEqual(current["finished"], done["finished"])
        session.refresh_from_db()
        self.assertEqual(session.result, original)

    def test_assessment_and_plan_are_bound_to_the_published_edition(self):
        self.post("start")
        self.submit(self.a, "AC")
        self.submit(self.d, "WA")
        self.post("finish")
        initial = Assessment.objects.get()
        preview = self.post("preview", goal=self.root.pk)
        plan = self.post("apply", goal=self.root.pk, token=preview["token"])["history"][0]
        outdated = self.post("preview")
        self.edition.published = False
        self.edition.save(update_fields=["published"])
        edition = Curriculum.objects.create(version="pilot-next", units=self.edition.units, published=True)
        self.post("apply", 409, token=outdated["token"])
        data = self.read()
        self.assertEqual(data["version"], edition.version)
        self.assertEqual(data["history"], [plan])
        self.assertIsNone(data["assessment"]["started"])
        new = self.post("start")["assessment"]
        self.assertEqual([p["verdict"] for p in new["items"]], [None, None])
        self.post("finish", 409)
        self.assertEqual(self.unit(self.root)["solved"], 1)
        self.assertEqual(Assessment.objects.count(), 2)
        self.assertEqual(Assessment.objects.get(pk=initial.pk).result, initial.result)
        self.assertEqual(plan["assessment"], initial.pk)

    def test_excluded_results_neither_finish_assessment_nor_imply_weakness(self):
        self.post("start")
        self.submit(self.d, "AC")
        self.submit(self.a, "CE")
        self.submit(self.a, "AB")
        sid = self.submit(self.a, "IE")
        self.assertTrue(self.read()["assessment"]["items"][0]["pending"])
        self.publish(sid, "IE")
        self.submit(self.b, "SC")
        root = self.unit(self.root)
        self.assertEqual((root["attempted"], root["solved"]), (0, 0))
        self.assertIsNone(root["strength"])
        self.assertIsNone(root["mastery"])
        item = self.read()["assessment"]["items"][0]
        self.assertTrue(item["excluded"])
        self.assertFalse(item["pending"])
        self.assertIsNone(item["verdict"])
        self.post("finish", 409)

    def test_archived_test_disappears_and_cannot_complete_assessment(self):
        self.post("start")
        self.submit(self.a, "AC")
        self.submit(self.d, "AC")
        self.assertTrue(self.read()["assessment"]["ready"])
        self.a.status = "archived"
        self.a.save()
        data = self.read()
        self.assertFalse(data["assessment"]["available"])
        self.assertEqual(data["assessment"]["items"], [])
        self.assertFalse(self.unit(self.root)["complete"])
        self.assertIsNone(self.unit(self.root)["mastery"])
        self.assertNotIn(self.a.code, [p["code"] for p in data["suggestions"]])
        self.post("finish", 409)
        self.post("start", 409)
