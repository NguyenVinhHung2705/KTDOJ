"""Automatic publication from authorized synthetic public statements, no external traffic."""
import json
from os import environ
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone
from apps.administration.import_ai import ServiceBusy

from apps.administration import automatic, auto_ai, crawl, sources
from apps.administration.auto_ai import ask as build_request
from apps.administration.management.commands import import_worker as worker
from apps.administration.models import Audit, AutoSource, CrawlJob, ImportAIConfig, ImportItem
from apps.problems.casefiles import read_case
from apps.problems.models import Problem, Topic
from apps.submissions.models import Submission
from judge_bridge.cases import MAX_MEMORY, grading_seconds, valid_limits

BASE = "/api/manage/imports/"
JOBS = BASE + "crawls/"
URL = "https://oj.vnoi.info/problem/auto_square"
PRIMARY = "#include <cstdio>\nint main(){int x; if(scanf(\"%d\",&x)==1) printf(\"%d\\n\",x*x);}"
OTHER = "#include <iostream>\nint main(){long x;std::cin>>x;std::cout<<x*x<<'\\n';}"
WRONG = "#include <iostream>\nint main(){int x;std::cin>>x;std::cout<<x+x<<'\\n';}"
GEN = "seed,label,g=input().split();print(int(seed)%100+3)"
VALID = "n=int(input() or '0');print('OK minimum boundary random special adversarial maximum @1 @2' if 1<=n<=100 else 'INVALID')"
SOURCE = dict(title="Bình phương", statement="Tính bình phương n.", input_format="Một số n", output_format="Kết quả",
              seconds=0.38, memory=MAX_MEMORY)


def fixture():
    return dict(**SOURCE, tests=[dict(input="2", output="4", sample=True, weight=1, origin="sample")])


def reply(item, stage, reason=""):
    groups = item.automation["groups"]
    if stage == "solution":
        return dict(**SOURCE, solution="Nhân n với chính nó. Độ phức tạp hằng số.", reference=PRIMARY,
                    topic="Số học", difficulty="Dễ", groups=groups)
    if stage == "alternate":
        return dict(reference=OTHER, groups=groups)
    return dict(generator=GEN, validator=VALID, wrong=WRONG, overflow=False, groups=groups)


def fake_run(item, source, language, tests, *, capture=False):
    if capture:
        text = read_case(tests[0])["input"]
        if source == GEN:
            result = str(int(text.split()[0]) % 100 + 3)
        elif source == VALID:
            result = "OK minimum boundary random special adversarial maximum @1 @2" if text.strip() else "INVALID"
        else:
            result = str(int(text)**2)
        return {"output": result, "verdict": "WA"}
    cases = [dict(position=i+1, verdict="WA" if source == WRONG and not t["sample"] else "AC")
             for i, t in enumerate(tests)]
    return {"verdict": "WA" if any(c["verdict"] == "WA" for c in cases) else "AC", "cases": cases}


class AutomaticTests(TestCase):
    def setUp(self):
        tmp = self.enterContext(TemporaryDirectory())
        self.enterContext(patch.dict(environ, KTDOJ_TEST_ROOT=tmp, IMPORT_AI_CONFIGURED="1",
                                     IMPORT_AI_MODEL="test", IMPORT_AI_ALLOWED_MODELS=""))
        self.ask = self.enterContext(patch.object(auto_ai, "ask", side_effect=reply))
        self.judge = self.enterContext(patch.object(automatic, "run", side_effect=fake_run))
        self.fetch = self.enterContext(patch.object(sources, "fetch", side_effect=lambda url: fixture()))
        self.admin = User.objects.create_user("manager", is_staff=True, is_superuser=True)
        self.client.force_login(self.admin)
        Topic.objects.create(name="Số học")
        self.grant = AutoSource.objects.create(provider="vnoj", codes="auto_square", enabled=True)

    def start(self, **data):
        return self.client.post(JOBS, dict(automatic=True, **data), content_type="application/json")

    def queued(self):
        res = self.start(urls=[URL])
        self.assertEqual(res.status_code, 200, res.content)
        worker.process(worker.claim())
        return worker.claim()

    def test_too_few_calls_for_independent_checks_does_not_spend_quota(self):
        config = ImportAIConfig.objects.create(pk=1, daily_limit=1)
        self.assertEqual(self.start(urls=[URL]).status_code, 400)
        self.assertFalse(ImportItem.objects.exists())
        config.daily_limit = 2
        config.save()
        item = self.queued()
        worker.process(item)
        item.refresh_from_db()
        self.assertEqual(item.state, "review")
        self.assertIn("ít nhất 3 lượt", item.error)
        self.ask.assert_not_called()
        self.assertEqual(ImportAIConfig.objects.get().used, 0)
        self.assertFalse(Problem.objects.exists())

    def test_busy_service_resumes_within_four_requests(self):
        item = self.queued()
        self.ask.side_effect = ServiceBusy(timezone.now(), sent=True)
        worker.process(item)
        item.refresh_from_db()
        self.assertEqual(item.state, "auto_pending")
        self.assertEqual(item.automation["calls"], 1)
        self.assertNotIn("sending", item.automation)
        self.ask.side_effect = reply
        worker.process(worker.claim())
        item.refresh_from_db()
        self.assertEqual(item.state, "published", item.error)
        self.assertEqual(item.automation["calls"], 4)

    def test_publish_and_duplicate(self):
        item = self.queued()
        worker.process(item)
        item.refresh_from_db()
        self.assertEqual(item.state, "published", item.error)
        self.assertEqual(item.automation["calls"], 3)
        self.assertEqual(len(item.problem.tests), 37)
        self.assertEqual((item.problem.memory, item.problem.seconds), (MAX_MEMORY, 0.38))
        self.assertFalse(Submission.objects.exists())
        self.assertTrue(Audit.objects.filter(action__contains="tự động công khai").exists())
        self.assertEqual(self.start(urls=[URL]).status_code, 400)
        self.assertEqual(self.client.get(JOBS).json()["jobs"][0]["counts"]["published"], 1)
        public = self.client.get("/api/problems/vnoj-auto_square/").json()
        self.assertEqual(public["credit"]["url"], URL)
        self.assertEqual(public["credit"]["name"], "VNOJ")
        self.assertEqual(public["credit"]["external_id"], "auto_square")
        self.assertEqual(len(public["samples"]), 1)
        self.assertIn("chính nó", public["solution"])
        for key in ("reference", "generator", "validator", "tests", "automation"):
            self.assertNotIn(key, public)
        with self.assertRaises(automatic.Cancelled):
            automatic.publish(item)
        self.assertEqual(Problem.objects.count(), 1)

    def test_independent_request_only_uses_public_examples(self):
        item = self.queued()
        item.payload["reference"] = "private-reference"
        item.tests.append(dict(input="private-input", output="private-answer", sample=False, origin="official"))
        with patch.object(auto_ai.proposals, "credentials", return_value=("url", "key", "model")), \
                patch.object(auto_ai.proposals, "chat") as chat:
            build_request(item, "alternate")
        body = chat.call_args.args[2]
        self.assertNotIn("private-", json.dumps(body))
        self.assertEqual(chat.call_args.kwargs["attempts"], 1)
        self.assertEqual(json.loads(body["messages"][1]["content"])["examples"], [{"input":"2", "output":"4"}])
        self.client.logout()
        self.assertIn(self.client.get(BASE+str(item.id)+"/").status_code, (401, 403))
        self.assertIn(self.client.get(BASE+str(item.id)+"/tests/0/").status_code, (401, 403))

    def test_scan_permission_subtasks_and_skip(self):
        data = dict(start=1, pages=1, limit=10)
        self.client.force_login(User.objects.create_user("staff", is_staff=True))
        self.assertEqual(self.start(**data).status_code, 403)
        self.client.force_login(self.admin)
        self.assertEqual(self.start(urls=[URL+"2"]).status_code, 400)
        self.assertEqual(self.start(**data).status_code, 200)
        with patch.object(sources, "vnoj_page", return_value={"links": [URL, URL+"2"], "more": False}):
            crawl.scan(crawl.claim_page())
        self.assertEqual(CrawlJob.objects.get().skipped, 1)
        self.fetch.side_effect = None
        src = fixture()
        src["statement"] += "\n| Subtask | Điểm | Giới hạn |\n| --- | --- | --- |\n| 1 | $20$ | n < 10 |\n| 2 | 80 | n <= 100 |"
        self.fetch.return_value = src
        worker.process(worker.claim())
        worker.process(worker.claim())
        item = ImportItem.objects.get()
        self.assertEqual(item.state, "published", item.error)
        self.assertEqual(item.problem.subtask_points(), {"1": 20, "2": 80})

    def test_one_repair_weak_or_disagreeing_solutions(self):
        item = self.queued()
        def mismatch(item, source, *args, **kwargs):
            if source == OTHER:
                return {"verdict": "WA", "cases": []}
            return fake_run(item, source, *args, **kwargs)
        self.judge.side_effect = mismatch
        worker.process(item)
        item.refresh_from_db()
        self.assertEqual((item.state, self.ask.call_count), ("review", 4), item.error)
        self.assertFalse(Problem.objects.exists())
        self.judge.side_effect = lambda *args, **kwargs: (
            {"verdict": "AC", "cases": []} if args[1] == WRONG else fake_run(*args, **kwargs))
        self.assertEqual(self.start(ids=[item.pk]).status_code, 200)
        worker.process(worker.claim())
        self.assertFalse(Problem.objects.exists())
        self.assertEqual(self.ask.call_count, 8)

    def test_revocation_and_cancellation(self):
        item = self.queued()
        self.grant.enabled = False
        self.grant.save()
        worker.process(item)
        self.assertEqual(self.ask.call_count, 0)
        self.grant.enabled = True
        self.grant.save()
        res = self.start(ids=[item.pk])
        job = res.json()["id"]
        old = worker.claim()
        self.client.post(JOBS+job+"/", {"action": "cancel"}, content_type="application/json")
        worker.process(old)
        self.assertEqual(ImportItem.objects.get().state, "cancelled")
        self.assertFalse(Problem.objects.exists())

    def test_quota_error_and_ambiguous_restart_do_not_retry(self):
        item = self.queued()
        self.ask.side_effect = ValueError("429. Hết quota.")
        worker.process(item)
        item.refresh_from_db()
        self.assertEqual((item.state, item.automation["calls"]), ("review", 1))
        self.assertIn("429", item.error)
        self.assertEqual(self.start(ids=[item.pk]).status_code, 200)
        item = worker.claim()
        automatic.prepare(item)
        item.automation.update(calls=1, sending="solution")
        automatic.save(item, "solution")
        item.refresh_from_db()
        worker.process(item)
        item.refresh_from_db()
        self.assertEqual((item.state, self.ask.call_count), ("review", 1))
        self.assertFalse(Problem.objects.exists())

    def test_revocation_just_before_publication(self):
        item = self.queued()
        publish = automatic.publish
        def revoke(current):
            AutoSource.objects.all().update(enabled=False)
            publish(current)
        with patch.object(automatic, "publish", side_effect=revoke) as called:
            worker.process(item)
        called.assert_called_once()
        item.refresh_from_db()
        self.assertEqual(item.state, "review")
        self.assertFalse(Problem.objects.exists())

    def test_missing_example_or_unsupported_memory_spends_nothing(self):
        item = self.queued()
        item.original["memory"] = 2048
        item.save()
        worker.process(item)
        item.refresh_from_db()
        self.assertEqual(item.state, "review")
        item.original["memory"] = 256
        item.tests = []
        item.save()
        self.assertEqual(self.start(ids=[item.pk]).status_code, 200)
        worker.process(worker.claim())
        item.refresh_from_db()
        self.assertEqual((item.state, self.ask.call_count), ("review", 0))
        self.assertFalse(Problem.objects.exists())

    def test_manual_edits_and_limits(self):
        item = self.queued()
        item.original["edited"] = True
        item.state = "review"
        item.save()
        self.assertEqual(self.start(ids=[item.id]).status_code, 400)
        self.assertFalse(valid_limits(0, 32))
        self.assertFalse(valid_limits(11, 32))
        self.assertFalse(valid_limits(True, 32))
        self.assertFalse(valid_limits(1, 1025))
        self.assertEqual(grading_seconds({"seconds":10, "memory":MAX_MEMORY, "tests":[{}]*100}), 3245)
        self.assertFalse(valid_limits(1, MAX_MEMORY + 1))

    def test_one_fix_and_resume_after_interruption(self):
        item = self.queued()
        automatic.prepare(item)
        automatic.propose(item, "solution")
        def repaired(item, stage, reason):
            if stage == "alternate" and not reason:
                return {"reference": "// Another program\n" + PRIMARY, "groups": {}}
            return reply(item, stage)
        self.ask.side_effect = repaired
        item.refresh_from_db()
        worker.process(item)
        item.refresh_from_db()
        self.assertEqual(item.state, "published", item.error)
        self.assertEqual(self.ask.call_count, 4)

    def test_repair_primary_keeps_independent_code(self):
        item = self.queued()
        def faulty(item, stage, reason):
            response = reply(item, stage)
            if stage == "solution" and not reason:
                response["reference"] = "broken"
            return response
        self.ask.side_effect = faulty
        self.judge.side_effect = lambda *args, **kwargs: (
            {"verdict": "CE", "cases": []} if args[1] == "broken" else fake_run(*args, **kwargs))
        worker.process(item)
        item.refresh_from_db()
        self.assertEqual(item.state, "published", item.error)
        self.assertEqual(item.payload["alternate"], OTHER)
        self.assertEqual(item.automation["calls"], 4)

    def test_reject_weak_coverage_and_bad_sources(self):
        item = self.queued()
        self.judge.side_effect = lambda *args, **kwargs: (
            {"verdict": "WA", "output": "OK random"} if args[1] == VALID and args[3][0]["input"].strip()
            else fake_run(*args, **kwargs))
        worker.process(item)
        item.refresh_from_db()
        self.assertEqual(item.state, "review", item.error)
        self.assertFalse(Problem.objects.exists())
        item.original["unsupported"] = True
        item.save()
        self.assertEqual(self.start(ids=[item.id]).status_code, 400)
