import csv
from datetime import timedelta
from io import BytesIO, StringIO
from unittest.mock import patch
from uuid import uuid4
from zipfile import ZipFile

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.contests.admin import DecisionForm
from apps.contests.models import Announcement, Contest, Entry
from apps.contests.scoring import replay_boards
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

    def test_ioi_all_or_nothing_does_not_combine_two_incomplete_runs(self):
        self.c.format = "IOI"
        self.c.problem_points = 50
        self.c.partial = False
        self.c.save()
        entry = register_entry(self.owner, self.c.pk)
        for i in (0, 1):
            cases = [dict(position=j + 1, maximum=50, batch=str(j),
                          points=50 if i == j else 0, verdict="AC" if i == j else "WA") for j in (0, 1)]
            self.send(entry, i + 1, "WA", cases=cases, points=50)
        self.assertEqual(scoreboard(self.c)[0]["points"], 0)
        self.c.partial = True
        self.assertEqual(scoreboard(self.c)[0]["points"], 50)
        Submission.objects.filter(entry=entry).update(manifest={"maximum": 100, "partial": False})
        self.assertEqual(scoreboard(self.c)[0]["points"], 0)
        self.send(entry, 5, cases=[dict(case, verdict="AC", points=50) for case in cases])
        cell = scoreboard(self.c)[0]["cells"][0]
        self.assertEqual((cell["points"], cell["elapsed"]), (50, 300))

    def test_rounding_must_not_award_a_solve(self):
        self.c.format = "VNOJ"
        self.c.problem_points = 1
        self.c.save()
        entry = register_entry(self.owner, self.c.pk)
        self.send(entry, 2, "WA", points=99.99)
        cell = scoreboard(self.c)[0]["cells"][0]
        self.assertEqual((cell["points"], cell["solved"], cell["first"]), (0.999, False, False))
        self.send(entry, 4)
        cell = scoreboard(self.c)[0]["cells"][0]
        self.assertEqual((cell["points"], cell["elapsed"], cell["penalty"]), (1, 240, 5))

    def test_freeze_keeps_the_last_published_score_during_rejudge(self):
        self.c.freeze = self.now - timedelta(hours=1)
        self.c.save()
        entry = register_entry(self.owner, self.c.pk)
        sub = self.historical(entry, 15, finished=20)
        before = self.client.get(self.path).json()["board"]
        self.assertEqual(before["rows"][0]["points"], 1)
        later = Run.objects.create(submission=sub, state="D", verdict="WA", points=0, finished=self.c.freeze)
        Submission.objects.filter(pk=sub.pk).update(current=later)
        self.assertEqual(self.client.get(self.path).json()["board"], before)
        self.c.end = self.now
        self.assertEqual(scoreboard(self.c)[0]["points"], 0)

    def test_freeze_hides_changes_and_restricts_exports(self):
        self.c.freeze = self.now - timedelta(hours=1)
        self.c.save()
        entry = register_entry(self.owner, self.c.pk)
        entry.name = " =SUM(A1)"
        entry.save()
        self.historical(entry, 30)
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
        problem_path = f"/api/problems/{self.tasks[0].code}/"
        page = self.client.get(problem_path).json()
        self.assertTrue(page["locked"])
        session, = page["sessions"]
        self.assertTrue(session["virtual"])
        self.assertEqual(session["entry"], entry.pk)
        self.assertEqual(self.client.get(problem_path, {"entry": entry.pk}).json()["exam"], session)
        with patch("apps.problems.views.timezone") as clock:
            clock.now.return_value = entry.deadline
            self.assertEqual(self.client.get(problem_path).json()["sessions"], [])
        with self.assertRaises(RequestError):
            authorize_entry(self.owner, entry.pk, self.tasks[0], entry.deadline)
        self.send(entry, 0)
        self.assertEqual(scoreboard(self.c), [])
        result = self.client.get(self.path + "?virtual=1").json()
        self.assertEqual(result["virtual_board"]["rows"][0]["points"], 1)
        self.assertEqual(self.client.get(self.path).json()["virtual_board"]["rows"], result["virtual_board"]["rows"])
        self.client.logout()
        self.assertIsNone(self.client.get(self.path).json()["virtual_board"])

    def historical(self, entry, minute, *, finished=None, **kwargs):
        sub = self.send(entry, minute, **kwargs)
        Run.objects.filter(pk=sub.current_id).update(
            created=sub.created, finished=entry.begins + timedelta(minutes=minute if finished is None else finished),
        )
        return sub

    def start_replay(self, user):
        self.c.end = self.now
        self.c.save()
        return register_entry(user, self.c.pk, virtual=True)

    def replay_at(self, practice, minute):
        return replay_boards(self.c, practice, practice.begins + timedelta(minutes=minute))[1]

    def test_replay_clock_results_penalty_and_first_solve(self):
        one = register_entry(self.owner, self.c.pk)
        two = register_entry(self.member, self.c.pk)
        self.historical(one, 3, verdict="CE")
        self.historical(one, 7, verdict="WA")
        self.historical(one, 14, finished=16)
        self.historical(two, 25)
        self.historical(two, 40, task=1)
        self.historical(two, 1, task=1, preview=True)
        self.historical(two, 120, task=1)
        practice = self.start_replay(self.owner)
        self.send(practice, 9)
        official = scoreboard(self.c)
        initial = self.replay_at(practice, 0)
        self.assertEqual([r["attempts"] for r in initial["rows"]], [0, 0, 0])
        self.assertEqual([r["rank"] for r in initial["rows"]], [1, 1, 1])
        current = self.replay_at(practice, 15)
        self.assertEqual(current["elapsed"], 900)
        self.assertEqual(current["replay_at"], self.c.start + timedelta(minutes=15))
        mine, earlier, other = current["rows"]
        self.assertEqual((mine["entry_id"], mine["time"], mine["rank"]), (practice.pk, 9, 1))
        self.assertTrue(mine["cells"][0]["first"])
        self.assertEqual(earlier["user_id"], mine["user_id"])
        self.assertTrue(earlier["pending"])
        self.assertEqual((earlier["points"], earlier["cells"][0]["wrong"], other["attempts"]), (0, 1, 0))
        middle = self.replay_at(practice, 30)
        self.assertFalse(middle["pending"])
        self.assertEqual([r["time"] for r in middle["rows"]], [9, 25, 34])
        self.assertEqual(middle["rows"][2]["penalty"], 20)
        self.assertFalse(middle["rows"][2]["cells"][0]["first"])
        self.assertEqual(self.replay_at(practice, 60)["rows"][0]["entry_id"], two.pk)
        final = self.replay_at(practice, 150)
        self.assertEqual(final["replay_at"], self.c.end)
        self.assertTrue(final["finished"])
        self.assertEqual(final["rows"][0]["attempts"], 2)
        self.assertEqual(scoreboard(self.c), official)
        self.assertEqual(official[1]["entry_id"], one.pk)
        self.assertTrue(official[1]["cells"][0]["first"])

    def test_replay_rejudge_uses_only_results_available_then(self):
        entry = register_entry(self.owner, self.c.pk)
        sub = self.historical(entry, 5, verdict="WA")
        rejected = Run.objects.create(submission=sub, state="D", verdict="AC", points=100, cases=[{"verdict": "SC"}],
                                      finished=self.c.start + timedelta(minutes=7))
        Run.objects.filter(pk=rejected.pk).update(created=self.c.start + timedelta(minutes=6))
        sub.current = Run.objects.create(submission=sub, state="D", verdict="AC", points=100,
                                         finished=self.c.start + timedelta(minutes=31))
        Run.objects.filter(pk=sub.current_id).update(created=self.c.start + timedelta(minutes=29))
        sub.save(update_fields=["current"])
        practice = self.start_replay(self.member)
        for minute, points, pending in [(15, 0, False), (30, 0, True), (31, 1, False)]:
            with self.subTest(minute=minute):
                row = self.replay_at(practice, minute)["rows"][0]
                self.assertEqual((row["entry_id"], row["points"], row["pending"]), (entry.pk, points, pending))

    def test_replay_freeze_only_affects_opponents(self):
        entry = register_entry(self.owner, self.c.pk)
        self.c.freeze = self.c.start + timedelta(minutes=60)
        self.historical(entry, 55, finished=60)
        self.historical(entry, 60, task=1)
        practice = self.start_replay(self.member)
        self.send(practice, 65)
        frozen = self.replay_at(practice, 60)
        self.assertTrue(frozen["frozen"])
        self.assertEqual(frozen["rows"][0]["attempts"], 1)
        later = self.replay_at(practice, 90)
        self.assertEqual(later["rows"][0]["entry_id"], practice.pk)
        self.assertEqual(later["rows"][1], frozen["rows"][0] | {"rank": 2})
        final = self.replay_at(practice, 120)
        self.assertFalse(final["frozen"])
        self.assertEqual([r["points"] for r in final["rows"]], [2, 1])

    def test_virtual_api_sessions_have_independent_clocks_and_history(self):
        original = register_entry(self.owner, self.c.pk)
        self.historical(original, 25)
        early = self.start_replay(self.member)
        late = self.start_replay(self.other)
        late.started = early.started + timedelta(minutes=20)
        late.save(update_fields=["started"])
        self.send(early, 26)
        final = self.client.get(self.path).json()["board"]
        for player, elapsed, points, rank in [(early, 1800, 1, 2), (late, 600, 0, 1)]:
            self.client.force_login(player.user)
            # Advance just the contest clock, not Django's session expiry clock.
            with patch("apps.contests.views.timezone") as clock:
                clock.now.return_value = early.started + timedelta(minutes=30)
                result = self.client.get(self.path + "?virtual=1&elapsed=99999").json()
                history = self.client.get("/api/contests/history/?kind=virtual").json()
            board = result["virtual_board"]
            self.assertEqual(board["elapsed"], elapsed)
            self.assertEqual({r["entry_id"] for r in board["rows"]}, {player.pk, original.pk})
            self.assertEqual(result["board"]["rows"][0]["points"], points)
            self.assertEqual(history["items"][0]["rank"], rank)
            self.assertEqual(result["exports"], [])
            self.assertNotIn("private-code", str(result))
            self.assertEqual(self.client.get(self.path).json()["board"], final)
        self.client.logout()
        self.assertIsNone(self.client.get(self.path + "?virtual=1").json()["virtual_board"])

    def test_replay_team_and_partial_points(self):
        self.c.team_mode = True
        self.c.format = "VNOJ"
        self.c.problem_points = 50
        team = Team.objects.create(name="Team", owner=self.owner)
        entry = self.c.entries.create(team=team, user=self.owner, name=team.name, accepted=True)
        entry.participants.set([self.owner, self.member])
        sub = self.historical(entry, 5, verdict="WA", points=60)
        sub.user = self.member
        sub.save(update_fields=["user"])
        practice = self.start_replay(self.other)
        self.send(practice, 5, verdict="WA", points=60)
        rows = self.replay_at(practice, 10)["rows"]
        self.assertEqual([(r["team_id"], r["points"], r["rank"]) for r in rows], [(team.pk, 30, 1), (None, 30, 1)])

    def test_replay_ioi_groups_accumulate_as_results_arrive(self):
        self.c.format = "IOI"
        self.c.save()
        entry = register_entry(self.owner, self.c.pk)
        for minute, scores in [(8, (4, 0)), (19, (0, 6))]:
            cases = [dict(batch=b, maximum=w, points=p, verdict="AC" if p else "WA")
                     for b, w, p in zip(("one", "two"), (4, 6), scores)]
            self.historical(entry, minute, verdict="WA", cases=cases)
        practice = self.start_replay(self.other)
        self.assertEqual(self.replay_at(practice, 15)["rows"][0]["points"], 40)
        self.assertEqual(self.replay_at(practice, 30)["rows"][0]["points"], 100)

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
