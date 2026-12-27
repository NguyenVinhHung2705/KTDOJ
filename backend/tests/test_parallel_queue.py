"""Exercise real PostgreSQL row locks and the shared queue across DB sessions."""
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from unittest.mock import patch
from uuid import uuid4

from django.contrib.auth.models import User
from django.db import connections, transaction
from django.test import TransactionTestCase
from django.utils import timezone

from apps.problems.models import Problem, Topic
from apps.submissions.grading import snapshot
from apps.submissions.management.commands.bridge import claim, finish, grading_slot, STATION
from apps.submissions.models import JudgeWorker, Run, Station, Submission
from apps.submissions.queueing import enqueue
from common.api import RequestError


class ParallelQueueTests(TransactionTestCase):
    def setUp(self):
        self.users = [User.objects.create_user(f"student{i}") for i in range(3)]
        self.task = Problem.objects.create(
            code="sum", title="Sum", topic=Topic.objects.create(name="Math"), difficulty="Dễ",
            source="Local", status="public", statement="Add", input_format="a b", output_format="a+b",
            tests=[dict(input="2 3", output="5", weight=5, sample=True),
                   dict(input="3 4", output="7", weight=5)],
        )
        self.station = Station.objects.create(name=STATION, last_seen=timezone.now())

    def sub(self, who, language="PY3"):
        return Submission.objects.create(user=self.users[who], token=uuid4(), source="print(5)",
                                         language=language, created=timezone.now(), problem=self.task,
                                         manifest=snapshot(self.task, False, ""))

    def parallel(self, function):
        gate = Barrier(2, timeout=8)

        def concurrent(index):
            try:
                gate.wait()
                return function(index)
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            return list(pool.map(concurrent, range(2)))

    def test_two_claims_skip_locked_and_do_not_duplicate(self):
        first, second = [enqueue(self.sub(i)) for i in range(2)]
        barrier = Barrier(2, timeout=8)

        def hold(index):
            with transaction.atomic():
                run = claim(machine=f"judge-{index}", heartbeat=False)
                barrier.wait()
                return run.pk

        self.assertCountEqual(self.parallel(hold), [first.pk, second.pk])
        self.assertEqual(Run.objects.filter(state="P").values("machine").distinct().count(), 2)
        self.assertIsNone(claim())

    def test_prioritize_new_user_and_age_old_requests(self):
        enqueue(self.sub(0))
        again = enqueue(self.sub(0))
        other = enqueue(self.sub(1))
        claim()
        self.assertEqual(claim(machine="second").pk, other.pk)
        Run.objects.filter(pk=again.pk).update(created=timezone.now()-timedelta(seconds=40))
        enqueue(self.sub(2))
        self.assertEqual(claim(machine="third").pk, again.pk)

    def test_pool_language_routing_and_expiration(self):
        java = enqueue(self.sub(0, "JAVA"))
        python = enqueue(self.sub(1))
        self.assertEqual(claim(["PY3"]).pk, python.pk)
        self.assertEqual(claim(["JAVA"], machine="second").pk, java.pk)
        info = self.client.get("/api/judge/").json()
        self.assertEqual(info["workers"], 2)
        self.assertEqual(info["busy"], 2)
        self.assertEqual(set(info["languages"]), {"PY3", "JAVA"})
        JudgeWorker.objects.filter(name="second").update(last_seen=timezone.now()-timedelta(minutes=4))
        info = self.client.get("/api/judge/").json()
        self.assertEqual(info["workers"], 1)
        self.assertEqual(set(info["languages"]), {"PY3"})
        self.station.enabled = False
        self.station.save()
        enqueue(self.sub(2))
        self.assertIsNone(claim())
        self.assertEqual(self.client.get("/api/judge/").json()["workers"], 0)

    def test_expired_worker_retries_once_and_cannot_publish_late(self):
        sub = self.sub(0)
        enqueue(sub)
        old = claim()
        Run.objects.filter(pk=old.pk).update(expires=timezone.now()-timedelta(seconds=1))
        retry = claim(machine="second")
        self.assertEqual(retry.retries, 1)
        finish(old.pk, old.worker, {"state": "D", "verdict": "AC"})
        sub.refresh_from_db()
        self.assertIsNone(sub.current_id)
        finish(retry.pk, retry.worker, {"state": "IE", "verdict": "IE"})
        self.assertEqual(sub.runs.count(), 2)
        self.assertIsNone(claim())

    def test_global_last_slot_is_atomic(self):
        subs = [self.sub(i) for i in range(2)]

        def add(index):
            try:
                enqueue(subs[index])
                return 200
            except RequestError as exc:
                return exc.status

        with patch("apps.submissions.queueing.CAPACITY", 1):
            self.assertCountEqual(self.parallel(add), [200, 503])
        self.assertEqual(Run.objects.count(), 1)

    def test_limits_preserve_idempotency_and_roll_back_new_submissions(self):
        self.client.force_login(self.users[0])
        self.station.per_minute = 1
        self.station.save()

        def send(token):
            return self.client.post("/api/submit/", {
                "problem": "sum", "language": "PY3", "source": "print(5)", "token": str(token),
            }, content_type="application/json")

        key = uuid4()
        first = send(key)
        self.assertEqual(first.status_code, 200)
        self.assertEqual(send(key).json(), first.json())
        self.assertEqual(send(uuid4()).status_code, 429)
        self.client.force_login(self.users[1])
        with patch("apps.submissions.queueing.CAPACITY", 1):
            self.assertEqual(send(uuid4()).status_code, 503)
        self.assertEqual(Submission.objects.count(), 1)
        self.assertEqual(Run.objects.count(), 1)

    @patch.dict("os.environ", KTDOJ_SERIAL_GRADING="1")
    def test_student_slots_shared_review_exclusive(self):
        def slot(student):
            try:
                with grading_slot(student=student) as acquired:
                    return acquired
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=1) as other:
            with grading_slot(student=True) as granted:
                self.assertTrue(granted)
                self.assertTrue(other.submit(slot, True).result(timeout=5))
                self.assertFalse(other.submit(slot, False).result(timeout=5))
            with grading_slot() as granted:
                self.assertTrue(granted)
                self.assertFalse(other.submit(slot, True).result(timeout=5))
