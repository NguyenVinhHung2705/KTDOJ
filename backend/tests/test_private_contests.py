import csv
from datetime import timedelta
from io import StringIO
from unittest.mock import patch
from uuid import uuid4

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from apps.contests.models import Contest, Entry
from apps.contests.services import authorize_entry
from apps.problems.models import Problem, Topic
from apps.submissions.models import Run, Station, Submission
from common.api import RequestError


class PrivateContestTests(TestCase):
    base = "/api/contests/"

    @classmethod
    def setUpTestData(cls):
        cls.host, cls.player, cls.other = [User.objects.create(username=n) for n in ("host", "player", "other")]
        topic = Topic.objects.create(name="Private")
        cls.problems = [
            Problem.objects.create(code=name, title=name, topic=topic, statement="Test", difficulty="Dễ",
                                   status="public", input_format="in", output_format="out", source="KTDOJ",
                                   tests=[dict(input="1", output="2", weight=1, sample=True)])
            for name in ("first", "second")
        ]

    def setUp(self):
        self.client.force_login(self.host)
        self.payload = dict(title="Friendly", format="ICPC", duration=90, freeze_minutes=10, publish=True,
                            start=(timezone.now() + timedelta(hours=1)).isoformat(),
                            problem_ids=[p.pk for p in reversed(self.problems)])

    def send(self, path, status=200, method="post", **data):
        res = getattr(self.client, method)(self.base + path, data, content_type="application/json")
        self.assertEqual(res.status_code, status, res.content)
        return res.json()

    def create(self, **data):
        result = self.send("private/", **(self.payload | data))
        self.path = str(result["id"]) + "/"
        self.detail = self.base + self.path
        self.room = Contest.objects.get(pk=result["id"])
        self.token = self.room.invite_code
        return result

    def test_history_separates_invitation_rooms_from_official_contests(self):
        self.create(participate=True)
        private = self.client.get(self.base + "history/", {"kind": "private"}).json()["items"]
        self.assertEqual([item["contest"] for item in private], [self.room.pk])
        self.assertTrue(private[0]["private"])
        official = self.client.get(self.base + "history/", {"kind": "official"}).json()["items"]
        self.assertEqual(official, [])

    def test_drafts_validation_and_editing(self):
        self.client.logout()
        self.send("private/", 403, **self.payload)
        self.client.force_login(self.host)
        for bad in (dict(duration=4), dict(duration=1441), dict(freeze_minutes=90), dict(problem_ids=[]),
                    dict(problem_ids=[1, 1]), dict(problem_ids=list(range(1, 28))), dict(format="fake"),
                    dict(start="2020-01-01T00:00:00Z"), dict(start="invalid"), dict(start=42)):
            self.send("private/", 400, **(self.payload | bad))
        self.create(publish=False, problem_ids=[], participate=True)
        self.assertIsNone(self.token)
        self.assertEqual(self.client.get(self.detail).status_code, 404)
        self.assertEqual(self.client.get(self.base + "mine/").json()["items"][0]["status"], "draft")
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(self.detail + "private/").status_code, 404)
        self.assertEqual(self.client.get(self.base + "mine/").json()["items"], [])
        self.client.force_login(self.host)
        self.send(self.path + "private/", method="patch", **self.payload)
        self.room.refresh_from_db()
        self.assertTrue(self.room.invite_code)
        self.assertFalse(self.room.allow_virtual or self.room.team_mode or self.room.rated)
        self.assertEqual(self.room.end - self.room.freeze, timedelta(minutes=10))
        self.send(self.path + "private/", method="patch", participate=False)
        self.assertFalse(self.room.entries.exists())
        self.problems[0].status = "draft"
        self.problems[0].save()
        self.send(self.path + "private/", 400, method="patch", **self.payload)

    def test_token_rotation_and_private_access(self):
        self.create()
        info = self.client.get(self.detail).json()
        self.assertTrue(info["controls"]["url"].endswith("/#/invite/" + self.token))
        self.assertFalse(info["official"])
        self.assertEqual(self.client.get(self.base).json()["items"], [])
        self.client.logout()
        self.assertEqual(self.client.get(self.detail).status_code, 404)
        self.send("invite/join/", 403, token=self.token)
        self.client.force_login(self.player)
        self.assertEqual(self.client.get(self.detail).status_code, 404)
        self.send(self.path + "register/", 404, confirm=True)
        self.send(self.path + "virtual/", 404, confirm=True)
        self.send("invite/preview/", 404, token="bad")
        preview = self.send("invite/preview/", token=self.token)
        self.assertEqual(preview["count"], 2)
        self.assertNotIn("problem_ids", preview)
        entry = self.send("invite/join/", token=self.token)
        self.assertEqual(self.send("invite/join/", token=self.token), entry)
        page = self.client.get(self.detail).json()
        self.assertIsNone(page["controls"])
        self.assertEqual(page["tasks"], [])
        self.assertNotIn(self.token, str(page))
        self.assertEqual(self.client.get("/api/problems/first/").json()["sessions"], [])
        self.assertEqual(self.client.get("/api/problems/first/?entry=" + str(entry["entry"])).status_code, 404)
        for action in ("invite/rotate/", "remove/", "announce/", "cancel/"):
            self.send(self.path + action, 404)
        self.send(self.path + "private/", 404, method="patch", title="spoof")
        self.client.force_login(self.host)
        new = self.send(self.path + "invite/rotate/")["url"].split("/")[-1]
        self.assertNotEqual(self.token, new)
        self.send(self.path + "announce/", text="Thông báo mới")
        self.client.force_login(self.player)
        self.assertEqual(self.client.get(self.detail).json()["announcements"][0]["text"], "Thông báo mới")
        self.client.force_login(self.other)
        self.send("invite/join/", 404, token=self.token)
        self.send("invite/join/", token=new)
        self.client.force_login(self.host)
        self.send(self.path + "remove/", entry=entry["entry"])
        self.client.force_login(self.player)
        self.send("invite/join/", 403, token=new)
        self.assertEqual(self.client.get(self.detail).status_code, 404)
        for path in ("mine/", "history/"):
            self.assertEqual(self.client.get(self.base + path).json()["items"], [])

    def test_timing_order_freeze_and_exports(self):
        self.create(participate=True)
        self.client.force_login(self.player)
        joined = self.send("invite/join/", token=self.token)
        self.client.force_login(self.host)
        self.send(self.path + "private/", method="patch", start=None)
        self.room.refresh_from_db()
        self.assertEqual(self.room.entries.filter(started=self.room.start).count(), 2)
        page = self.client.get(self.detail).json()
        self.assertEqual([task["code"] for task in page["tasks"]], ["second", "first"])
        self.assertEqual(page["exports"], ["csv"])
        self.assertEqual(self.client.get(self.detail + "export/csv/?version=" + page["board"]["version"]).status_code, 200)
        self.assertEqual(self.client.get(self.detail + "export/zip/").status_code, 403)
        self.client.force_login(self.player)
        reopened = self.client.get("/api/problems/first/").json()
        self.assertEqual([s["entry"] for s in reopened["sessions"]], [joined["entry"]])
        self.assertIsNone(reopened["exam"])
        self.client.force_login(self.host)
        self.send(self.path + "remove/", 409, entry=page["official"]["id"])
        self.send(self.path + "private/", 409, method="patch", duration=60)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(self.detail + "export/csv/").status_code, 404)
        late = self.send("invite/join/", token=self.token)
        self.assertEqual(self.client.get(self.detail + "export/csv/").status_code, 403)
        self.assertTrue(self.client.get("/api/problems/first/").json()["locked"])
        entry = Entry.objects.get(pk=late["entry"])
        self.assertEqual(entry.deadline, self.room.end)
        authorize_entry(self.other, entry.pk, self.problems[0], self.room.start)
        with self.assertRaises(RequestError):
            authorize_entry(self.other, entry.pk, self.problems[0], self.room.end)
        with patch("apps.contests.views.timezone") as clock:
            clock.now.return_value = self.room.freeze
            self.assertTrue(self.client.get(self.detail).json()["frozen"])
            clock.now.return_value = self.room.end
            result = self.client.get(self.detail).json()
            self.assertTrue(result["finalized"])
            self.assertFalse(result["frozen"] or result["virtual"])
        with patch("apps.contests.private.timezone") as clock:
            clock.now.return_value = self.room.end
            self.send("invite/join/", 404, token=self.token)

    def test_overlapping_contests_require_an_explicit_choice(self):
        self.create(title="Long", start=None, participate=True)
        first = self.room.entries.get()
        self.create(title="Short", duration=30, start=None, participate=True)
        second = self.room.entries.get()
        path = "/api/problems/first/"
        page = self.client.get(path).json()
        self.assertIsNone(page["exam"])
        self.assertTrue(page["locked"])
        self.assertCountEqual([s["entry"] for s in page["sessions"]], [first.pk, second.pk])
        selected = self.client.get(path, {"entry": first.pk}).json()["exam"]
        self.assertEqual((selected["id"], selected["entry"]), (first.contest_id, first.pk))
        self.send(self.path + "cancel/")
        self.assertEqual([s["entry"] for s in self.client.get(path).json()["sessions"]], [first.pk])
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(path).json()["sessions"], [])
        self.assertEqual(self.client.get(path, {"entry": first.pk}).status_code, 404)

    def test_contest_languages(self):
        languages = ["C11", "JAVA", "RUST", "PAS"]
        Station.objects.create(name="test", last_seen=timezone.now(), runtimes=languages)
        self.create(start=None, participate=True, problem_ids=[self.problems[0].pk])
        entry = self.room.entries.get()
        for language in languages:
            payload = dict(problem="first", language=language, source="test", token=str(uuid4()), entry=entry.pk)
            response = self.client.post("/api/submit/", payload, content_type="application/json")
            self.assertEqual(response.status_code, 200, response.content)
            self.assertTrue(Submission.objects.filter(pk=response.json()["id"], language=language, entry=entry).exists())

    def test_resume_after_ac_then_practice_with_separate_history(self):
        Station.objects.create(name="test", last_seen=timezone.now())
        self.create(start=None, participate=True, problem_ids=[self.problems[0].pk])
        entry = self.room.entries.get()
        path = "/api/problems/first/"

        def submit(scope, status=200):
            payload = dict(problem="first", language="PY3", source="print(2)", token=str(uuid4()), entry=scope)
            response = self.client.post("/api/submit/", payload, content_type="application/json")
            self.assertEqual(response.status_code, status, response.content)
            return response.json().get("id")

        def history(scope):
            result = self.client.get("/api/submissions/", {"mine": "1", "problem": "first", "entry": scope})
            return [s["id"] for s in result.json()["items"]]

        original = submit(entry.pk)
        run = Run.objects.get(submission_id=original)
        run.state, run.verdict, run.points, run.finished = "D", "AC", self.problems[0].points, timezone.now()
        run.save()
        Submission.objects.filter(pk=original).update(current=run)
        self.assertEqual(self.client.get(self.detail).json()["board"]["rows"][0]["points"], 1)
        choice, = self.client.get(path).json()["sessions"]
        selected = self.client.get(path, {"entry": choice["entry"]}).json()
        self.assertEqual(selected["exam"]["entry"], entry.pk)
        submit(None, 403)
        again = submit(selected["exam"]["entry"])
        self.assertEqual(history(entry.pk), [again, original])
        self.assertEqual(history("contest"), [again, original])
        self.assertEqual(self.client.get("/api/submissions/").json()["stats"]["total"], 0)
        with patch("apps.submissions.views.timezone") as clock:
            clock.now.return_value = self.room.freeze
            self.assertEqual(history("contest"), [])
        self.assertEqual(history("practice"), [])

        with patch("apps.problems.views.timezone") as clock:
            clock.now.return_value = self.room.end
            expired = self.client.get(path, {"entry": entry.pk}).json()
            self.assertFalse(expired["locked"])
            self.assertEqual(expired["sessions"], [])
            self.assertEqual(expired["exam"]["deadline"], expired["now"])
            with patch("apps.submissions.views.timezone", clock):
                submit(entry.pk, 409)
                Station.objects.update(last_seen=self.room.end)
                practice = submit(None)
        self.assertEqual(history("practice"), [practice])
        self.assertEqual(history(entry.pk), [again, original])
        self.assertEqual(self.client.get(self.detail).json()["board"]["rows"][0]["attempts"], 2)

    @patch("apps.rankings.signals.rebuild_ratings")
    def test_standings_and_csv_follow_picker_order(self, rebuild):
        self.create()
        self.send(self.path + "private/", method="patch", start=None)
        self.client.force_login(self.player)
        joined = self.send("invite/join/", token=self.token)
        sub = Submission.objects.create(
            user=self.player, entry_id=joined["entry"], problem=self.problems[0], token=uuid4(),
            created=timezone.now(), language="PY3", source="private-code",
            manifest={"maximum": 100, "partial": True, "version": 1},
        )
        sub.current = Run.objects.create(submission=sub, state="D", verdict="AC", points=100, finished=timezone.now())
        sub.save(update_fields=["current"])
        self.client.force_login(self.host)
        page = self.client.get(self.detail).json()
        self.assertIsNone(page["official"])
        self.assertEqual([task["code"] for task in page["tasks"]], ["second", "first"])
        self.assertEqual([c["solved"] for c in page["board"]["rows"][0]["cells"]], [False, True])
        self.assertNotIn("private-code", str(page))
        self.assertEqual(self.client.get(f"/api/submissions/{sub.pk}/").status_code, 403)
        response = self.client.get(self.detail + "export/csv/?version=" + page["board"]["version"])
        self.assertEqual(response.status_code, 200)
        report = response.content.decode("utf-8-sig")
        self.assertNotIn("private-code", report)
        row = next(csv.DictReader(StringIO(report)))
        self.assertEqual([float(row["Bài 1"]), float(row["Bài 2"])], [0, 1])
        self.send(self.path + "cancel/")
        rebuild.assert_not_called()

    def test_cancel_and_independent_rooms(self):
        self.create(start=None)
        first_path, first_token = self.path, self.token
        self.create(start=None)
        self.client.force_login(self.player)
        entry = self.send("invite/join/", token=first_token)["entry"]
        self.client.force_login(self.host)
        self.send(first_path + "cancel/", reason="Hoãn thi")
        self.assertEqual(self.client.get(self.base + first_path).json()["status"], "cancelled")
        self.assertEqual(self.client.get(self.detail).json()["status"], "live")
        self.client.force_login(self.player)
        self.assertEqual(self.client.get(self.detail).status_code, 404)
        self.send("invite/join/", 404, token=first_token)
        with self.assertRaises(RequestError):
            authorize_entry(self.player, entry, self.problems[0], timezone.now())
