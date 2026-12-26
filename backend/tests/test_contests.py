import csv
from datetime import timedelta
from io import BytesIO, StringIO
from uuid import uuid4
from zipfile import ZipFile

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.contests.admin import DecisionForm
from apps.contests.models import Announcement, Contest, Entry
from apps.contests.seed import seed_contests
from apps.contests.services import authorize_entry, finalize_contest, register_entry, scoreboard
from apps.problems.models import Problem, Topic
from apps.submissions.models import Run, Submission
from apps.teams.models import Team
from common.api import RequestError


class ContestTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner, cls.member, cls.other = [User.objects.create(username=n) for n in ("captain", "player", "guest")]
        cls.staff = User.objects.create(username="operator", is_superuser=True, is_staff=True)
        topic = Topic.objects.create(name="Pilot")
        cls.tasks = [
            Problem.objects.create(
                code=code, title=code, topic=topic, status="public", statement="statement", difficulty="Dễ",
                input_format="in", output_format="out", source="KTDOJ",
                tests=[dict(input="1", output="2", weight=10, sample=True)],
            ) for code in ("alpha", "beta")
        ]

    def setUp(self):
        self.now = timezone.now()
        self.c = Contest.objects.create(
            title="Pilot", rules="Pilot", format="ICPC", published=True,
            start=self.now - timedelta(hours=2), end=self.now + timedelta(hours=1),
        )
        self.c.problems.set(self.tasks)
        self.path = f"/api/contests/{self.c.pk}/"

    def post(self, user, url, status=200, **data):
        self.client.force_login(user)
        res = self.client.post(url, data, content_type="application/json")
        self.assertEqual(res.status_code, status, res.content)
        return res.json()

    def send(self, entry, minute, verdict="AC", task=0, points=None, cases=None, **options):
        submission = Submission.objects.create(
            user=entry.user, entry=entry, problem=self.tasks[task], token=uuid4(),
            created=entry.begins + timedelta(minutes=minute), source="private-code", language="PY3",
            manifest={"maximum": 100, "partial": True, "version": 1}, **options,
        )
        state = verdict if verdict in ("CE", "AB", "IE", "QU") else "D"
        submission.current = Run.objects.create(
            submission=submission, state=state, verdict=verdict,
            points=points if points is not None else (100 if verdict == "AC" else 0), cases=cases or [],
        )
        submission.save(update_fields=["current"])
        return submission

    def test_seed_can_repeat_and_draft_is_hidden(self):
        self.c.published = False
        self.c.save()
        seed_contests()
        seed_contests()
        items = self.client.get("/api/contests/").json()["items"]
        self.assertCountEqual([i["status"] for i in items], ["live", "ended", "upcoming"])
        self.assertEqual(self.client.get(self.path).status_code, 404)

    def test_approval_boundaries_and_announcements(self):
        self.c.start = self.now + timedelta(minutes=25)
        self.c.auto_accept = False
        self.c.save()
        Announcement.objects.create(contest=self.c, text="private", participants_only=True)
        Announcement.objects.create(contest=self.c, text="correction", problem=self.tasks[0])
        self.post(self.owner, self.path + "register/", 400)
        for _ in range(2):
            self.post(self.owner, self.path + "register/", confirm=True)
        entry = self.c.entries.get()
        self.assertFalse(entry.accepted)
        self.assertEqual(self.client.get(self.path).json()["announcements"], [])
        with self.assertRaises(RequestError):
            authorize_entry(self.owner, entry.pk, self.tasks[0], self.c.start)
        form = DecisionForm({"decision": "accept", "decision_reason": "OK", "previous": "False-False"}, instance=entry)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        detail = self.client.get(self.path).json()
        self.assertNotIn("code", detail["tasks"][0])
        self.assertEqual(len(detail["announcements"]), 1)
        self.assertEqual(authorize_entry(self.owner, entry.pk, self.tasks[0], self.c.start), entry)
        for date in (self.now, self.c.end):
            with self.assertRaises(RequestError):
                authorize_entry(self.owner, entry.pk, self.tasks[0], date)
        with self.assertRaises(RequestError):
            authorize_entry(self.other, entry.pk, self.tasks[0], self.c.start)

    def test_invite_permissions_snapshot_and_history(self):
        self.c.start = self.now + timedelta(minutes=20)
        self.c.team_mode = True
        self.c.save()
        tid = self.post(self.owner, "/api/teams/", name="KTD")["id"]
        url = f"/api/teams/{tid}/"
        self.post(self.owner, url, action="invite", username=self.member.username)
        self.post(self.other, url, 403, action="accept")
        self.post(self.member, url, action="accept")
        self.post(self.member, url, action="accept")
        self.post(self.member, self.path + "register/", 403, team=tid, confirm=True)
        self.post(self.owner, self.path + "register/", team=tid, confirm=True)
        self.post(self.owner, url, action="invite", username=self.other.username)
        self.post(self.other, url, action="accept")
        entry = self.c.entries.get()
        self.assertEqual(entry.participants.count(), 3)
        self.c.start = self.now - timedelta(minutes=20)
        self.c.save()
        self.post(self.member, url, 409, action="leave", confirm=True)
        self.assertEqual(authorize_entry(self.member, entry.pk, self.tasks[0], self.now), entry)
        self.c.end = self.now
        self.c.save()
        self.post(self.member, url, action="leave", confirm=True)
        self.assertEqual(Team.objects.get(pk=tid).members.count(), 2)
        history = self.client.get("/api/contests/history/").json()["items"]
        self.assertIn("player", history[0]["roster"])
        self.assertEqual(history[0]["name"], "KTD")

    def test_icpc_penalty_boundary_rejudge_and_ties(self):
        primary = register_entry(self.owner, self.c.pk)
        second = register_entry(self.member, self.c.pk)
        for entry in (primary, second):
            self.send(entry, 1, "CE")
            self.send(entry, 2, "IE")
            self.send(entry, 3, "WA")
            self.send(entry, 4, "WA")
            self.send(entry, 5, preview=True)
            self.send(entry, 30.5)
            self.send(entry, 50, task=1)
            self.send(entry, 180, task=1)
        rows = scoreboard(self.c)
        self.assertEqual([r["rank"] for r in rows], [1, 1])
        self.assertEqual((rows[0]["points"], rows[0]["time"], rows[0]["attempts"]), (2, 120, 6))
        s = Submission.objects.get(entry=second, problem=self.tasks[1], created__lt=self.c.end)
        s.current = Run.objects.create(submission=s, state="D", verdict="WA", points=0)
        s.save(update_fields=["current"])
        self.assertEqual(scoreboard(self.c)[1]["points"], 1)

    def test_ioi_raw_ten_groups_and_independent_test(self):
        self.c.format = "IOI"
        self.c.save()
        entry = register_entry(self.owner, self.c.pk)
        for minute, scores in enumerate(((4, 0, 0, 1), (4, 4, 5, 0))):
            cases = [
                dict(position=i, maximum=m, batch=b, points=scores[i], verdict="WA" if not scores[i] else "AC")
                for i, (m, b) in enumerate([(4, "X"), (4, "X"), (5, ""), (1, "")])
            ]
            sub = self.send(entry, minute, "WA", cases=cases)
            self.assertEqual(scoreboard(self.c)[0]["points"], (10, 100)[minute])
            self.client.force_login(self.owner)
            detail = self.client.get(self.path).json()
            self.assertEqual(detail["submissions"]["items"][0]["current__points"], (10, 90)[minute])
            self.assertEqual(self.client.get(f"/api/submissions/{sub.pk}/").json()["exam"]["points"],
                             (10, 90)[minute])

    def test_vnoj_partial_lso_and_penalty(self):
        self.c.format = "VNOJ"
        self.c.problem_points = 50
        self.c.save()
        entry = register_entry(self.owner, self.c.pk)
        self.send(entry, 2, "WA", points=30)
        self.send(entry, 3, "WA", points=50)
        self.send(entry, 10.5, task=1)
        row = scoreboard(self.c)[0]
        self.assertEqual((row["points"], row["time"]), (75, 1110))
        self.c.lso = True
        self.assertEqual(scoreboard(self.c)[0]["time"], 930)

    def test_freeze_hides_changes_and_restricts_exports(self):
        self.c.freeze = self.now - timedelta(hours=1)
        self.c.save()
        entry = register_entry(self.owner, self.c.pk)
        entry.name = " =SUM(A1)"
        entry.save()
        self.send(entry, 30)
        version = self.client.get(self.path).json()["board"]["version"]
        self.send(entry, 60, task=1)
        self.client.force_login(self.owner)
        detail = self.client.get(self.path).json()
        self.assertEqual(detail["board"]["rows"][0]["points"], 1)
        self.assertEqual(detail["board"]["version"], version)
        self.assertIsNone(detail["submissions"])
        self.assertEqual(self.client.get(self.path + "export/csv/").status_code, 403)
        self.client.force_login(self.staff)
        response = self.client.get(self.path + "export/csv/")
        data = list(csv.reader(StringIO(response.content.decode("utf-8-sig"))))
        self.assertEqual(data[1][1:3], ["' =SUM(A1)", "1"])
        self.assertEqual(self.client.get(self.path + "export/zip/").status_code, 403)
        self.c.end = self.now
        self.c.save()
        self.assertEqual(scoreboard(self.c)[0]["points"], 2)
        archive = self.client.get(self.path + "export/zip/")
        self.assertEqual(len(ZipFile(BytesIO(archive.content)).namelist()), 3)

    def test_virtual_clock_and_separation(self):
        self.c.end = self.now
        self.c.save()
        url = self.path + "virtual/"
        original = self.post(self.owner, url, confirm=True)
        self.assertEqual(self.post(self.owner, url, confirm=True), original)
        entry = Entry.objects.get(pk=original["id"])
        authorize_entry(self.owner, entry.pk, self.tasks[0], entry.begins)
        with self.assertRaises(RequestError):
            authorize_entry(self.owner, entry.pk, self.tasks[0], entry.deadline)
        self.send(entry, 0)
        self.assertEqual(scoreboard(self.c), [])
        result = self.client.get(self.path + "?virtual=1").json()
        self.assertEqual(result["virtual_board"]["rows"][0]["points"], 1)
        self.client.logout()
        self.assertIsNone(self.client.get(self.path).json()["virtual_board"])

    def test_finalization_waits_for_unresolved_runs(self):
        entry = register_entry(self.owner, self.c.pk)
        sub = self.send(entry, 1, "AB")
        self.c.end = self.now
        self.c.save()
        with self.assertRaises(ValidationError):
            finalize_contest(self.c.pk, self.staff)
        sub.current = Run.objects.create(submission=sub, state="D", verdict="WA", cases=[{"verdict": "SC"}])
        sub.save(update_fields=["current"])
        with self.assertRaises(ValidationError):
            finalize_contest(self.c.pk, self.staff)
        sub.current = Run.objects.create(submission=sub, state="D", verdict="AC", points=100)
        sub.save(update_fields=["current"])
        self.assertTrue(finalize_contest(self.c.pk, self.staff))
        self.assertFalse(finalize_contest(self.c.pk, self.staff))

    def test_roster_and_limit_are_checked_on_the_server(self):
        self.c.submission_limit = 1
        self.c.save()
        entry = register_entry(self.owner, self.c.pk)
        self.send(entry, 1, preview=True)
        authorize_entry(self.owner, entry.pk, self.tasks[0], self.now)
        self.send(entry, 2)
        with self.assertRaises(RequestError):
            authorize_entry(self.owner, entry.pk, self.tasks[0], self.now)
        outsider = self.send(entry, 3, task=1)
        outsider.user = self.other
        outsider.save(update_fields=["user"])
        self.c.end = self.now
        self.c.save()
        self.assertEqual(scoreboard(self.c)[0]["points"], 1)
        self.client.force_login(self.staff)
        archive = self.client.get(self.path + "export/zip/")
        self.assertEqual(len(ZipFile(BytesIO(archive.content)).namelist()), 2)

    def test_late_result_is_pending_until_unfreeze(self):
        self.c.freeze = self.now - timedelta(minutes=20)
        self.c.save()
        entry = register_entry(self.owner, self.c.pk)
        submission = self.send(entry, 30)
        submission.current.finished = self.now
        submission.current.save(update_fields=["finished"])
        frozen = scoreboard(self.c)[0]
        self.assertTrue(frozen["pending"])
        self.assertEqual(frozen["points"], 0)
        self.c.end = self.now
        self.c.save()
        self.assertEqual(scoreboard(self.c)[0]["points"], 1)

    def test_team_members_submissions_count_for_one_team(self):
        self.c.team_mode = True
        self.c.save()
        team = Team.objects.create(name="A Team", owner=self.owner)
        team.members.add(self.owner, self.member)
        entry = self.c.entries.create(team=team, user=self.owner, name=team.name, accepted=True)
        entry.participants.set([self.owner, self.member])
        self.send(entry, 10)
        sub = self.send(entry, 11, task=1)
        sub.user = self.member
        sub.save(update_fields=["user"])
        self.assertEqual(scoreboard(self.c)[0]["points"], 2)
        self.assertEqual(len(scoreboard(self.c)), 1)
        self.client.force_login(self.owner)
        response = self.client.get(self.path).json()
        self.assertEqual(len(response["submissions"]["items"]), 1)
        self.assertNotIn("private-code", str(response))
