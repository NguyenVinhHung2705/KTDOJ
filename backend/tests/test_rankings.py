"""Integration regressions for official ratings and public practice statistics."""
from datetime import UTC, datetime, timedelta
from unittest.mock import patch
from uuid import uuid4

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.contests.models import Contest, Entry
from apps.contests.services import finalize_contest, register_entry, scoreboard
from apps.discussions.models import Comment
from apps.problems.models import Problem, Topic
from apps.rankings.models import RatingBatch, RatingPolicy
from apps.rankings.rating import MODEL, rating_name, recalculate_ratings
from apps.rankings.services import rebuild_ratings
from apps.rankings.urls import personal
from apps.submissions.management.commands.bridge import STATION, finish
from apps.submissions.models import Run, Station, Submission
from apps.teams.models import Team


class RankingTests(TestCase):
    now = datetime(2026, 2, 8, 16, 30, tzinfo=UTC)  # 23:30 UTC+7

    @classmethod
    def setUpTestData(cls):
        cls.a, cls.b, cls.c = [User.objects.create(username=name) for name in ("an", "binh", "chi")]
        cls.operator = User.objects.create(username="operator", is_staff=True, is_superuser=True)
        topic = Topic.objects.create(name="Số học")
        cls.p, cls.q = [
            Problem.objects.create(
                code=code, title=code, status="public", topic=topic, difficulty="Dễ",
                statement="Task", input_format="in", output_format="out", source="KTDOJ",
                tests=[{"input": "1", "output": "2", "weight": 10, "sample": True}],
            )
            for code in ("one", "two")
        ]
        Station.objects.create(name=STATION, last_seen=cls.now)

    def setUp(self):
        self.enterContext(patch.object(timezone, "now", return_value=self.now))

    def contest(self, days=1, **fields):
        end = self.now - timedelta(days=days)
        contest = Contest.objects.create(
            title=f"Round {days}", rules="Pilot", format="ICPC", start=end - timedelta(hours=1),
            end=end, published=True, rated=fields.pop("rated", True), **fields,
        )
        contest.problems.add(self.p)
        return contest

    def entry(self, contest, user):
        team = None
        if contest.team_mode:
            team = Team.objects.create(name="Pilot team", owner=user)
            team.members.add(user, self.c)
        entry = Entry.objects.create(
            contest=contest, user=user, team=team, name=team.name if team else user.username,
            started=contest.start, accepted=True,
        )
        entry.participants.set(team.members.all() if team else [user])
        return entry

    def submit(self, verdict="AC", *, entry=None, at=None, problem=None, points=None, preview=False):
        submission = Submission.objects.create(
            user=entry.user if entry else self.a, entry=entry, problem=problem or self.p,
            token=uuid4(), created=at or (entry.begins if entry else self.now),
            language="PY3", source="private source", preview=preview,
            manifest={"maximum": 100, "partial": True},
        )
        if verdict:
            state = verdict if verdict in ("IE", "AB", "CE") else "D"
            if state == "D" and points is None:
                points = 100 if verdict == "AC" else 0
            submission.current = Run.objects.create(
                submission=submission, state=state, verdict=verdict, points=points, finished=self.now,
            )
            submission.save(update_fields=["current"])
        return submission

    def publish(self, submission, verdict, *, run=None, cases=None):
        # Exercise the worker's real atomic publication path without starting a worker.
        worker = uuid4()
        run = run or Run(submission=submission)
        run.state, run.worker = "G", worker
        run.expires = self.now + timedelta(seconds=60)
        run.save()
        finish(run.pk, worker, {
            "state": verdict if verdict in ("IE", "CE") else "D",
            "verdict": verdict, "points": 100 if verdict == "AC" else 0,
            "cases": cases or [],
        })
        submission.refresh_from_db()

    def profile(self, user=None):
        response = self.client.get(f"/api/profile/{(user or self.a).username}/")
        self.assertEqual(response.status_code, 200)
        return response.json()

    def ranking(self):
        rows = self.client.get("/api/rankings/").json()["items"]
        return next(r for r in rows if r["username"] == self.a.username)

    def test_users_is_public_and_keeps_global_rank_when_searching(self):
        from apps.accounts.models import Avatar
        self.a.first_name = "Đặng Hòa"
        self.a.email = "hidden@example.org"
        self.a.save()
        Avatar.objects.create(user=self.a, image=b"avatar")
        User.objects.create_user("inactive", is_active=False)
        self.submit()
        self.submit()
        self.submit("PAC", problem=self.q, points=30)
        self.submit(problem=self.q, preview=True)
        self.submit(problem=self.q, entry=self.entry(self.contest(), self.a))
        with patch("apps.rankings.urls.history", return_value={
            str(self.b.pk): [{"rating": 1500}], str(self.c.pk): [{"rating": 1500}],
        }):
            # Three reads, plus the endpoint's savepoint and release.
            with self.assertNumQueries(5):
                data = self.client.get("/api/users/").json()
            self.assertEqual([(r["username"], r["rank"]) for r in data["items"]],
                             [("binh", 1), ("chi", 1), ("an", 3)])
            self.assertEqual(data["items"][0]["level"], "Specialist")
            row, = self.client.get("/api/users/", {"q": "DANG hoa"}).json()["items"]
            self.assertEqual((row["rank"], row["solved"], row["rating"]), (3, 1, None))
            self.assertEqual(row["pp"], self.profile()["pp"])
            self.assertTrue(row["avatar_url"].startswith("/api/avatars/"))
            self.assertEqual(set(row), {"rank","username","name","pp","solved","rating","level","avatar_url"})
            for metric in ("pp", "solved"):
                result = self.client.get("/api/users/", {"q":"AN", "sort":metric}).json()
                self.assertEqual(result["items"][0]["rank"], 1)
            self.assertEqual(self.client.get("/api/users/", {"q":"hidden@example.org"}).json()["total"], 0)

    def test_users_pagination_is_stable_for_ties(self):
        User.objects.bulk_create([User(username=f"player{i:03}") for i in range(53)])
        first = self.client.get("/api/users/", {"page":"bad", "sort":"bad"}).json()
        last = self.client.get("/api/users/", {"page":999}).json()
        self.assertEqual((first["sort"], first["page"], first["pages"], first["total"]), ("rating", 1, 2, 56))
        self.assertEqual((len(first["items"]), last["page"], len(last["items"])), (50, 2, 6))
        self.assertEqual(last["items"][0]["rank"], 1)
        self.assertEqual(len({r["username"] for r in first["items"] + last["items"]}), 56)

    def test_only_confirmed_individual_results_and_no_virtual_effect(self):
        round_ = self.contest()
        self.submit(entry=self.entry(round_, self.a))
        self.submit("WA", entry=self.entry(round_, self.b))
        self.entry(round_, self.c)
        self.assertIsNone(self.profile()["rating"])
        self.assertTrue(finalize_contest(round_.pk, self.operator))
        self.assertFalse(finalize_contest(round_.pk, self.operator))
        self.assertEqual(self.profile()["rating"], 1564)
        self.assertEqual(self.profile()["rating_rank"], 1)
        self.assertEqual(self.profile(self.b)["rating_rank"], 2)
        self.assertEqual(self.profile()["distribution"], {"1564": 1, "1237": 1})
        self.assertEqual(self.profile(self.b)["rating"], 1237)
        self.assertIsNone(self.profile(self.c)["level"])
        self.assertEqual(self.ranking()["rating"], self.profile()["rating"])
        private = register_entry(self.c, round_.pk, virtual=True)
        self.submit(entry=private)
        for contest in [self.contest(rated=False), self.contest(rated=False, team_mode=True)]:
            self.submit(entry=self.entry(contest, self.a))
            finalize_contest(contest.pk, self.operator)
        rebuild_ratings()
        self.assertEqual(RatingBatch.objects.count(), 1)
        self.assertEqual(self.profile(self.c)["history"], [])
        self.assertEqual(self.profile(self.c)["pp"], 0)
        self.assertEqual(self.profile()["total"], 0)

    def test_threshold_for_newcomers_ties_and_eligibility_changes(self):
        contest = self.contest()
        for user in (self.a, self.b):
            self.submit(entry=self.entry(contest, user))
        self.entry(contest, self.c)
        rule = RatingPolicy.objects.create(contest=contest, rating_floor=1200, rating_ceiling=1200)
        finalize_contest(contest.pk, self.operator)
        self.assertEqual([self.profile(u)["rating"] for u in (self.a, self.b)], [1401, 1401])
        self.assertEqual([row["rank"] for row in scoreboard(contest)], [1, 1, 3])
        self.assertEqual(RatingBatch.objects.latest("pk").inputs[0]["means"], [1500, 1500])
        rule.rate_all = True
        rule.excluded = [self.a.pk]
        rule.disqualified = [self.b.pk]
        rule.save()
        self.assertIsNone(self.profile()["rating"])
        self.assertIsNone(self.profile(self.b)["rating"])
        self.assertEqual(self.profile(self.c)["rating"], 1401)
        rule.rate_disqualified = True
        rule.save()
        self.assertEqual(self.profile(self.b)["rating"], 1564)
        self.assertEqual(self.profile(self.c)["rating"], 1237)
        rule.delete()
        self.assertEqual(self.profile()["rating"], 1401)
        self.assertIsNone(self.profile(self.c)["rating"])

    def test_chronological_replay_same_end_and_rejudge_of_earlier_round(self):
        first, second = self.contest(), self.contest()
        previous = self.submit(entry=self.entry(first, self.a))
        self.submit(entry=self.entry(first, self.b), at=first.start + timedelta(minutes=3))
        self.submit("WA", entry=self.entry(second, self.a))
        self.submit(entry=self.entry(second, self.b))
        for contest in (second, first):
            finalize_contest(contest.pk, self.operator)
        before = RatingBatch.objects.latest("pk")
        history = self.profile()["history"]
        self.assertEqual([e["contest"] for e in history], [first.pk, second.pk])
        self.assertEqual([e["rank"] for e in history], [1, 2])
        self.publish(previous, "WA")
        updated = self.profile()["history"]
        self.assertEqual([e["rank"] for e in updated], [2, 2])
        self.assertNotEqual(updated[-1]["rating"], history[-1]["rating"])
        initial, means, performances = recalculate_ratings([1, 2], [1500, 1500], [0, 0], [[], []])
        expected, _, _ = recalculate_ratings([1, 2], means, [1, 1], [[p] for p in performances])
        self.assertEqual([e["rating"] for e in updated], [initial[1], expected[1]])
        before.refresh_from_db()
        self.assertEqual(before.results[str(self.a.pk)], history)
        self.assertEqual(RatingBatch.objects.latest("pk").model_version, MODEL)
        rebuild_ratings()
        self.assertEqual(RatingBatch.objects.count(), 3)

    def test_unresolved_rejudge_cannot_publish_partial_rating_chain(self):
        contest = self.contest()
        sub = self.submit(entry=self.entry(contest, self.a))
        self.submit("WA", entry=self.entry(contest, self.b))
        finalize_contest(contest.pk, self.operator)
        prior = self.profile()["history"]
        self.client.force_login(self.operator)
        response = self.client.post(f"/api/submissions/{sub.pk}/rejudge/", {}, content_type="application/json")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(any(r["pending"] for r in scoreboard(contest)))
        self.assertEqual(self.profile()["history"], prior)
        pending = sub.runs.get(state="QU")
        old_id = sub.current_id
        self.publish(sub, "WA", run=pending, cases=[{"verdict": "SC"}])
        self.assertEqual(sub.current_id, old_id)
        self.assertFalse(any(r["pending"] for r in scoreboard(contest)))
        # Also exercise historical data already published with an incomplete test.
        Submission.objects.filter(pk=sub.pk).update(current=pending)
        rebuild_ratings()
        self.assertTrue(any(r["pending"] for r in scoreboard(contest)))
        self.assertEqual(self.profile()["history"], prior)
        self.assertEqual(RatingBatch.objects.count(), 1)
        self.publish(sub, "WA")
        self.assertEqual(self.profile()["rating"], 1401)

    def test_pending_contest_does_not_publish_and_unpublishing_replays(self):
        early, late = self.contest(2), self.contest()
        pending = self.submit(None, entry=self.entry(early, self.a))
        self.submit("WA", entry=self.entry(early, self.b))
        with self.assertRaises(ValidationError):
            finalize_contest(early.pk, self.operator)
        self.assertFalse(RatingBatch.objects.exists())
        self.publish(pending, "AC")
        finalize_contest(early.pk, self.operator)
        self.submit(entry=self.entry(late, self.a))
        finalize_contest(late.pk, self.operator)
        early.published = False
        early.save(update_fields=["published"])
        self.assertEqual([e["contest"] for e in self.profile()["history"]], [late.pk])
        self.assertEqual(self.profile()["rating"], 1401)
        self.assertIsNone(self.profile(self.b)["rating"])

    def test_rating_class_boundaries(self):
        self.assertIsNone(rating_name(None))
        self.assertEqual(rating_name(1199), "Newbie")
        self.assertEqual(rating_name(1200), "Pupil")
        self.assertEqual(rating_name(1399), "Pupil")
        self.assertEqual(rating_name(2900), "Legendary Grandmaster")

    def test_compile_error_counts_as_attempt_but_not_pp_or_streak(self):
        for verdict in ("AC", "WA", "CE", "IE", "AB", "SC", None):
            self.submit(verdict, problem=self.p if verdict == "AC" else self.q)
        self.submit(preview=True)
        profile = self.profile()
        self.assertEqual((profile["ac"], profile["total"]), (1, 3))
        self.assertEqual(profile["pp"], 100.05)
        self.assertEqual(profile["days"], {"2026-02-08": 1})
        self.assertNotIn("private source", str(profile))

    def test_profile_beats_compares_distinct_ac_by_difficulty_with_other_members(self):
        self.q.difficulty = "Khó"
        self.q.save()
        self.submit()
        self.submit()
        tie = self.submit()
        Submission.objects.filter(pk=tie.pk).update(user=self.b)
        self.submit(problem=self.q, preview=True)
        self.submit(problem=self.q, entry=self.entry(self.contest(), self.a))
        self.submit("WA", problem=self.q)
        User.objects.create(username="inactive", is_active=False)
        profile = self.profile()
        self.assertEqual(profile["practice"], [
            {"level": "Dễ", "total": 1, "solved": 1, "beats": 50},
            {"level": "Trung bình", "total": 0, "solved": 0, "beats": None},
            {"level": "Khó", "total": 1, "solved": 0, "beats": 0},
        ])
        self.assertEqual(profile["distribution"], {"0": 1, "1": 2})
        self.submit(problem=self.q)
        self.assertEqual(self.profile()["practice"][2]["beats"], 100)
        self.publish(tie, "WA")
        staff_ac = self.submit()
        Submission.objects.filter(pk=staff_ac.pk).update(user=self.operator)
        self.assertEqual(self.profile()["practice"][0]["beats"], 100)
        staff = self.profile(self.operator)
        self.assertIsNone(staff["solved_rank"])
        self.assertEqual(staff["practice"][0]["beats"], 66.67)
        User.objects.filter(pk__in=[self.b.pk, self.c.pk]).update(is_active=False)
        self.assertIsNone(self.profile()["practice"][0]["beats"])

    def test_profile_activity_counts_only_public_practice(self):
        yesterday = self.now - timedelta(days=1)
        self.submit(at=yesterday)
        shared = self.submit(at=yesterday)
        shared.language, shared.shared = "CPP17", True
        shared.save()
        newest = self.submit()
        self.submit("WA")
        ce = self.submit("CE", problem=self.q)
        self.submit(problem=self.q, preview=True)
        self.submit(problem=self.q, entry=self.entry(self.contest(), self.a))
        Comment.objects.create(problem=self.p, author=self.a, text="no comment text")
        Comment.objects.create(problem=self.q, author=self.a, text="hidden", hidden=True)
        data = self.profile()
        self.assertEqual(data["activity"], {"2026-02-07": 2, "2026-02-08": 3})
        self.assertEqual(data["languages"], {"CPP17": 1, "PY3": 1})
        self.assertEqual((data["attempting"], data["solved_rank"]), (1, 1))
        self.assertEqual(data["distribution"], {"0": 2, "1": 1})
        self.assertEqual(self.profile(self.b)["solved_rank"], 2)
        self.assertIsNone(self.profile(self.operator)["solved_rank"])
        for key, expected in (("recent_ac", newest), ("recent_shared", shared), ("recent_attempts", ce)):
            self.assertEqual([s["id"] for s in data[key]], [expected.pk])
        self.assertEqual((data["comment_count"], len(data["comments"])), (1, 1))
        self.assertNotIn("no comment text", str(data))
        self.assertNotIn("private source", str(data))
        self.p.status = "archived"
        self.p.save()
        data = self.profile()
        self.assertEqual(data["languages"], {})
        self.assertEqual(data["activity"], {"2026-02-08": 1})
        self.assertEqual(data["recent_ac"] + data["recent_shared"] + data["comments"], [])

    def test_practice_api_rejudge_uses_current_and_falls_back_to_next_best(self):
        original = self.submit()
        self.submit("PAC", points=40)
        self.submit("WA", problem=self.q, points=80)
        self.assertEqual(self.profile()["pp"], round(100 + 80 * 0.98514 + 0.05, 3))
        url = f"/api/submissions/{original.pk}/rejudge/"
        self.client.force_login(self.a)
        self.assertEqual(self.client.post(url, {}, content_type="application/json").status_code, 403)
        self.client.force_login(self.operator)
        self.assertEqual(self.client.post(url, {}, content_type="application/json").status_code, 200)
        self.assertEqual(self.profile()["solved"], 1)
        queued = original.runs.get(state="QU")
        self.publish(original, "WA", run=queued)
        updated = self.profile()
        self.assertEqual((updated["solved"], updated["partial"], updated["streak"]), (0, 2, 0))
        self.assertEqual(updated["pp"], round(80 + 40 * 0.98514, 3))
        self.assertEqual([p["code"] for p in updated["breakdown"]], ["two", "one"])
        self.assertEqual(self.ranking()["pp"], updated["pp"])
        self.assertEqual(updated["total"], 3)

    def test_failed_rejudge_retains_current_result_and_activity(self):
        submission = self.submit()
        prior = self.profile()
        original_id = submission.current_id
        self.publish(submission, "IE", run=Run(submission=submission, retries=1))
        self.assertEqual(submission.current_id, original_id)
        self.assertEqual(self.profile(), prior)

    def test_local_midnight_repeated_ac_and_rejudge_break_a_streak(self):
        midnight = datetime(2026, 2, 7, 17, tzinfo=UTC)
        self.submit(at=midnight - timedelta(days=2))
        yesterday = self.submit(at=midnight - timedelta(seconds=1))
        self.assertEqual(self.profile()["streak"], 2)  # Today has not ended yet.
        self.submit(at=midnight)
        self.submit(at=midnight + timedelta(minutes=1))
        data = self.profile()
        self.assertEqual(data["days"], {"2026-02-06": 1, "2026-02-07": 1, "2026-02-08": 2})
        self.assertEqual((data["streak"], data["solved"], data["pp"]), (3, 1, 100.05))
        self.publish(yesterday, "WA")
        data = self.profile()
        self.assertEqual((data["streak"], data["ac"], data["solved"]), (1, 3, 1))
        self.assertNotIn("2026-02-07", data["days"])
        self.publish(yesterday, "AC")
        self.assertEqual(self.profile()["streak"], 3)

    def test_visibility_changes_recompute_public_pp_heatmap_and_streak(self):
        self.submit(at=self.now - timedelta(days=1))
        self.submit(problem=self.q)
        self.assertEqual(self.profile()["streak"], 2)
        self.p.status = "archived"
        self.p.save()
        data = self.profile()
        self.assertEqual((data["pp"], data["streak"], data["solved"]), (100.05, 1, 1))
        self.assertEqual(data["days"], {"2026-02-08": 1})
        self.assertEqual(self.ranking()["pp"], data["pp"])
        self.p.status = "public"
        self.p.save()
        self.assertEqual(self.profile()["pp"], round(100 + 100 * 0.98514 + 0.1, 3))
        self.assertEqual(self.profile()["streak"], 2)

    def test_move_rating_policy_away_from_finalized_contest(self):
        original = self.contest()
        self.submit(entry=self.entry(original, self.a))
        rule = RatingPolicy.objects.create(contest=original, excluded=[self.a.pk])
        finalize_contest(original.pk, self.operator)
        self.assertIsNone(self.profile()["rating"])
        rule.contest = self.contest(days=-1)
        rule.save()
        self.assertEqual(self.profile()["rating"], 1401)

    def test_top_300_cap_does_not_cap_distinct_ac_bonus(self):
        topic = self.p.topic
        rows = [
            Submission(
                problem=Problem(pk=i, code=f"p{i}", topic=topic, difficulty="Dễ"), created=self.now,
                current=Run(state="D", points=100, verdict="AC"),
            ) for i in range(1, 302)
        ]
        data = personal(self.a, rows + [rows[0]], {}, full=True)
        self.assertEqual(len(data["breakdown"]), 300)
        self.assertEqual(data["breakdown"][-1]["code"], "p300")
        self.assertEqual(data["solved"], 301)
        self.assertEqual(data["ac_bonus"], 15.05)
        self.assertEqual(data["pp"], round(sum(100 * 0.98514**i for i in range(300)) + 15.05, 3))

    def test_longest_streak_recomputed_even_after_missing_a_day(self):
        for i in (5, 4, 3):
            self.submit(at=self.now - timedelta(days=i))
        data = self.profile()
        self.assertEqual((data["streak"], data["longest_streak"]), (0, 3))
        self.publish(Submission.objects.order_by("created")[1], "CE")
        data = self.profile()
        self.assertEqual((data["streak"], data["longest_streak"]), (0, 1))
        self.assertEqual((data["ac"], data["total"]), (2, 3))
