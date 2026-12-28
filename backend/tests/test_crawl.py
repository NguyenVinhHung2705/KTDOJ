"""Import pipeline integration with a synthetic VNOJ list and a local AI response."""
import json
from contextlib import nullcontext
from datetime import timedelta
from email.utils import format_datetime
from os import environ
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx
from django.contrib.auth.models import Permission, User
from django.test import TestCase
from django.utils import timezone

from apps.administration import crawl, proposals, sources
from apps.administration.models import ImportAIUsage
from apps.administration.management.commands import import_worker as worker
from apps.administration.models import CrawlJob, ImportAIConfig, ImportItem
from apps.problems.models import Problem, Topic
from apps.submissions.grading import score, snapshot
from judge_bridge.attempt import Attempt, TestResult

BASE = "/api/manage/imports/"
JOBS = BASE + "crawls/"
SOURCE = "https://oj.vnoi.info/problem/"
PROPOSAL = dict(
    solution="Bình phương số đầu vào.", reference="n=int(input())\nprint(n*n)", topic="Số học",
    scoring="subtasks", points=100, generated_tests=[
        dict(input="3", output="9", batch="A", weight=30),
        dict(input="4", output="16", batch="A", weight=30),
        dict(input="5", output="25", batch="B", weight=70),
        dict(input="6", output="36", batch="B", weight=70),
    ])


class CrawlTests(TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.enterContext(patch.dict(environ, KTDOJ_TEST_ROOT=folder, IMPORT_AI_CONFIGURED="1",
                                     IMPORT_AI_MODEL="test", IMPORT_AI_ALLOWED_MODELS=""))
        self.admin = User.objects.create_user("root", is_staff=True, is_superuser=True)
        self.client.force_login(self.admin)
        Topic.objects.create(name="Số học")

    def post(self, path, **data):
        return self.client.post(path, data, content_type="application/json")

    def start(self, ai=False):
        result = self.post(JOBS, start=3, pages=2, limit=2, ai=ai)
        self.assertEqual(result.status_code, 200, result.content)
        return result.json()["id"]

    def scan(self, *codes):
        with patch.object(sources, "vnoj_page", return_value=dict(links=[SOURCE+c for c in codes], more=True)) as page:
            crawl.scan(crawl.claim_page())
            return page

    def fetch(self):
        item = worker.claim()
        src = dict(title=item.external_id, statement="Square "+item.external_id, input_format="n",
                   output_format="n²", seconds=1, memory=128,
                   tests=[dict(input="3\n", output="9", sample=True, origin="sample", weight=1)])
        with patch.object(sources, "fetch", return_value=src):
            worker.process(item)
        item.refresh_from_db()
        return item

    def test_page_limit_duplicates_cancellation_and_lease(self):
        self.post(BASE, urls=[SOURCE+"old"])
        job = self.start()
        self.scan("old", "a").assert_called_once_with(3, True)
        self.scan("a", "b", "c").assert_called_once_with(4, True)
        self.assertIsNone(crawl.claim_page())
        summary = self.client.get(JOBS).json()["jobs"][0]
        self.assertEqual((summary["total"], summary["skipped"], summary["active"]), (2, 2, 2))
        rows = self.client.get(BASE, {"batch": job}).json()
        self.assertEqual({r["external_id"] for r in rows["items"]}, {"a", "b"})
        self.assertEqual(self.post(JOBS+job+"/", action="cancel").json()["count"], 2)
        self.assertEqual(ImportItem.objects.get(external_id="old").state, "queued")
        job = self.start()
        claim = crawl.claim_page()
        self.post(JOBS+job+"/", action="cancel")
        with patch.object(sources, "vnoj_page", return_value={"links":[SOURCE+"late"],"more":False}):
            crawl.scan(claim)
        self.assertFalse(ImportItem.objects.filter(external_id="late").exists())

    def test_all_problems_only_reads_problem_rows(self):
        html = b"""<a href='/problem/other'>Other</a>
        <table id='problem-table'><tbody><tr><td class='problem-name'><a href='/problem/task'>T</a></td>
        </tr></tbody></table><div class='pagination'><a href='/problems/?page=2'>2</a></div>"""
        with patch.object(sources, "read", return_value=html):
            self.assertEqual(sources.vnoj_page(1, False), {"links":[SOURCE+"task"],"more":True})

    def test_admin_only_limits_and_network_failure(self):
        for bad in (0, 251, True):
            self.assertEqual(self.post(JOBS, start=1, pages=1, limit=bad).status_code,400)
        self.start()
        with patch.object(sources, "vnoj_page", side_effect=ValueError("HTTP 429")):
            crawl.scan(crawl.claim_page())
        self.assertEqual(CrawlJob.objects.get().state, "failed")
        editor = User.objects.create_user("editor", is_staff=True)
        editor.user_permissions.add(Permission.objects.get(codename="add_problem"))
        self.client.force_login(editor)
        self.assertEqual(self.post(JOBS, start=1, pages=1, limit=1).status_code, 403)
        self.assertEqual(self.client.get(JOBS).status_code, 403)

    def test_ai_batch_then_scoring_and_publish(self):
        job = self.start()
        self.scan("matha", "mathb")
        item = self.fetch()
        other = self.fetch()
        path = BASE + str(item.pk) + "/"
        other_path = BASE + str(other.pk) + "/"
        self.post(other_path, updated=other.updated.isoformat(), action="save", payload={"title":"Edited"})
        self.assertEqual(self.post(JOBS+job+"/", action="ai").json()["count"], 1)
        with patch.object(proposals, "request_proposal", return_value=PROPOSAL):
            worker.process(worker.claim())
        data = self.client.get(path).json()
        self.assertEqual(data["state"], "review", data["error"])
        self.assertEqual(data["counts"], {"sample":1,"generated":3})
        self.assertEqual(data["groups"], [dict(name="A",tests="2",points=30),dict(name="B",tests="3, 4",points=70)])
        self.assertFalse(data["verification"])
        state = dict(updated=data["updated"], action="verify", payload=data["payload"])
        for invalid in ("2-4", "1", "3", "4-2", "4", ""):
            groups = [dict(name="A",points=30,tests=invalid),dict(name="B",points=70,tests="3-4")]
            self.assertEqual(self.post(path, groups=groups, **state).status_code,400)
        groups = [dict(name="Easy",points=40,tests="2"),dict(name="Hard",points=60,tests="3-4")]
        self.assertEqual(self.post(path, groups=groups, **state).status_code,200)
        with patch.object(worker, "check", return_value={"verdict":"AC"}):
            worker.process(worker.claim())
        item.refresh_from_db()
        res = self.post(path, action="publish", updated=item.updated.isoformat(), confirmed=True)
        self.assertEqual(res.status_code, 200, res.content)
        task = Problem.objects.get()
        self.assertEqual(task.solution, PROPOSAL["solution"])
        self.assertEqual(task.subtask_points(), {"Easy":40,"Hard":60})
        self.assertEqual(len(snapshot(task,False,"",review=True)["tests"]),4)
        manifest = snapshot(task,False,"")
        self.assertEqual(len(manifest["tests"]),3)
        for passes, expected, verdict in [([1,1,0],40,"PAC"),([0,1,1],60,"PAC"),([1,1,1],100,"AC"),([0,0,1],0,"WA")]:
            attempt = Attempt(1,(40,60,60))
            attempt.state = "D"
            attempt.results = [TestResult("AC" if ok else "WA", ok*w, .01, 1)
                               for ok,w in zip(passes,attempt.maxima)]
            result = score(attempt, manifest, False)
            self.assertEqual((result["points"],result["verdict"]), (expected,verdict))
        self.client.logout()
        public = self.client.get("/api/problems/vnoj-matha/").json()
        self.assertEqual(public["subtasks"], {"Easy":40,"Hard":60})
        self.assertNotIn("reference",public)
        self.assertEqual(len(public["samples"]),1)

    def test_ai_failure_retains_source_and_manual_json_is_validated(self):
        self.start(ai=True)
        self.scan("square")
        item = self.fetch()
        self.assertEqual(item.state,"ai_pending")
        with patch.object(proposals, "request_proposal", side_effect=ValueError("Bad JSON")):
            worker.process(worker.claim())
        item.refresh_from_db()
        self.assertEqual((item.error,item.state), ("Bad JSON","review"))
        path = BASE + str(item.pk) + "/"
        args = dict(action="ai_json", updated=item.updated.isoformat())
        with patch.dict(environ, IMPORT_AI_CONFIGURED="", IMPORT_AI_KEY=""):
            self.assertEqual(self.post(path, action="ai", updated=args["updated"]).status_code,400)
            prompt = self.post(path, action="prompt", updated=args["updated"]).json()["prompt"]
            self.assertIn(item.original["statement"],prompt)
            self.assertNotIn('"output": "9"',prompt)
            self.assertEqual(self.post(path, proposal=PROPOSAL | {"points":101}, **args).status_code,400)
            self.assertEqual(self.post(path, proposal=PROPOSAL, **args).status_code,200)
        item.refresh_from_db()
        self.assertEqual(item.tests[0]["output"], "9")
        self.assertFalse(item.error)
        self.assertEqual(item.payload["reference"],PROPOSAL["reference"])

    def test_chat_transport_excludes_reference_and_cases(self):
        self.post(BASE, urls=[SOURCE+"square"])
        item = self.fetch()
        item.payload["reference"] = "PRIVATE"
        item.tests.append(dict(input="SECRET INPUT",output="SECRET OUTPUT"))
        with patch.dict(environ, IMPORT_AI_URL="https://ai.example/chat", IMPORT_AI_KEY="private-key", IMPORT_AI_MODEL="test"), \
             patch.object(proposals.httpx, "stream") as request:
            response = request.return_value.__enter__.return_value
            response.status_code = 200
            response.iter_bytes.return_value = [json.dumps({"choices":[{"message":{"content":json.dumps(PROPOSAL)}}]}).encode()]
            self.assertEqual(proposals.request_proposal(item),PROPOSAL)
            sent = json.dumps(request.call_args.kwargs["json"])
            for marker in ("PRIVATE", "SECRET", "private-key"):
                self.assertNotIn(marker,sent)
            self.assertFalse(request.call_args.kwargs["follow_redirects"])
            request.assert_called_once()

    def chat_job(self):
        self.start(ai=True)
        self.scan("square")
        item = self.fetch()
        self.enterContext(patch.dict(environ, IMPORT_AI_URL="https://ai.example/chat",
                                     IMPORT_AI_KEY="private-key", IMPORT_AI_MODEL="test"))
        return item, self.enterContext(patch.object(proposals.httpx, "stream"))

    @staticmethod
    def reply(obj):
        return nullcontext(httpx.Response(200, json={"choices": [{"message": {"content": json.dumps(obj)}}]}))

    def test_one_daily_request_combines_solution_tests_and_subtasks(self):
        ImportAIConfig.objects.create(pk=1, daily_limit=1)
        item, stream = self.chat_job()
        stream.side_effect = [self.reply(PROPOSAL)]
        worker.process(worker.claim())
        item.refresh_from_db()
        self.assertEqual((item.state, item.error), ("review", ""))
        self.assertEqual(item.payload["solution"], PROPOSAL["solution"])
        self.assertEqual(item.payload["reference"], PROPOSAL["reference"])
        self.assertEqual(item.payload["scoring"], "subtasks")
        # Input 3 already exists as a sample and must not be counted again.
        self.assertEqual([t["origin"] for t in item.tests], ["sample", "generated", "generated", "generated"])
        self.assertEqual({t["batch"] for t in item.tests if not t["sample"]}, {"A", "B"})
        stream.assert_called_once()
        prompt = stream.call_args.kwargs["json"]["messages"][0]["content"]
        for field in ("solution", "reference", "generated_tests"):
            self.assertIn(field, prompt)
        self.assertEqual(ImportAIConfig.objects.get().used, 1)
        self.assertFalse(self.client.get(BASE).json()["ai_ready"])
        path = BASE + str(item.pk) + "/"
        res = self.post(path, action="ai", updated=item.updated.isoformat())
        self.assertEqual(res.status_code, 400)
        self.assertIn("1/1", res.json()["detail"])
        self.assertEqual(self.post(path, action="prompt", updated=item.updated.isoformat()).status_code, 200)

    def test_retry_with_one_remaining_request_uses_combined_prompt(self):
        ImportAIConfig.objects.create(pk=1, daily_limit=2)
        item, stream = self.chat_job()
        stream.side_effect = [httpx.ReadTimeout("timeout"), self.reply(PROPOSAL)]
        with patch.object(proposals.time, "sleep"):
            worker.process(worker.claim())
        item.refresh_from_db()
        self.assertFalse(item.error)
        self.assertEqual(len(item.tests), 4)
        first, retry = stream.call_args_list
        self.assertNotIn("generated_tests", str(first.kwargs["json"]))
        self.assertIn("generated_tests", str(retry.kwargs["json"]))
        self.assertEqual(ImportAIConfig.objects.get().used, 2)

    def test_incomplete_single_reply_does_not_spend_more_or_replace_draft(self):
        ImportAIConfig.objects.create(pk=1, daily_limit=1)
        item, stream = self.chat_job()
        draft = item.payload.copy()
        stream.side_effect = [self.reply({k:v for k,v in PROPOSAL.items() if k != "generated_tests"})]
        worker.process(worker.claim())
        item.refresh_from_db()
        self.assertEqual(item.state, "review")
        self.assertEqual(item.payload, draft)
        self.assertIn("test riêng", item.error)
        stream.assert_called_once()

    def test_retry_only_test_stage_and_keep_first_solution(self):
        item, stream = self.chat_job()
        solution = {k: PROPOSAL[k] for k in ("solution", "reference", "topic")}
        stream.side_effect = [self.reply(solution), httpx.ReadTimeout("private-key"),
                              self.reply(PROPOSAL | {"solution": "ignore", "reference": "ignore"})]
        with patch.object(proposals.time, "sleep") as pause:
            worker.process(worker.claim())
        pause.assert_called_once()
        item.refresh_from_db()
        self.assertFalse(item.error)
        self.assertEqual(item.payload["solution"], solution["solution"])
        self.assertEqual(item.payload["reference"], solution["reference"])
        self.assertEqual(item.payload["scoring"], "subtasks")
        first, second, retry = stream.call_args_list
        self.assertEqual(first.kwargs["timeout"].read, 600)
        self.assertNotIn("generated_tests", str(first.kwargs["json"]))
        self.assertIn("generated_tests", str(second.kwargs["json"]))
        self.assertNotIn("print(n*n)", str(second.kwargs["json"]))
        self.assertEqual(second.kwargs["json"], retry.kwargs["json"])

    def release_retry(self, item):
        ImportItem.objects.filter(pk=item.pk).update(ai_retry_at=timezone.now()-timedelta(seconds=1))
        ImportAIUsage.objects.update(retry_at=None)

    def test_503_defers_only_tests_and_keeps_solution_private(self):
        item, stream = self.chat_job()
        stream.side_effect = [self.reply(PROPOSAL), nullcontext(httpx.Response(
            503, headers={"Retry-After":"120"}, text="private-key")), self.reply(PROPOSAL | {"solution":"bad"})]
        now = timezone.now()
        worker.process(worker.claim())
        item.refresh_from_db()
        self.assertEqual((item.state, item.error, item.attempt), ("ai_pending", "", 0))
        self.assertGreaterEqual(item.ai_retry_at, now+timedelta(seconds=120))
        self.assertEqual(item.ai_progress["calls"], 2)
        self.assertFalse(item.payload["reference"])
        self.assertIsNone(worker.claim())
        data = self.client.get(BASE)
        self.assertTrue(data.json()["items"][0]["ai_resume"])
        self.assertNotIn(b"private-key", data.content)
        self.assertNotIn(b"print(n*n)", data.content)
        self.assertNotIn("ai_progress", self.client.get(BASE+str(item.pk)+"/").json())
        self.release_retry(item)
        worker.process(worker.claim())
        item.refresh_from_db()
        self.assertEqual((item.state, item.error, item.ai_progress), ("review", "", {}))
        self.assertEqual(item.payload["solution"], PROPOSAL["solution"])
        self.assertEqual(len(item.tests), 4)
        self.assertEqual(ImportAIConfig.objects.get().used, 3)
        self.assertEqual(stream.call_args_list[1].kwargs["json"], stream.call_args_list[2].kwargs["json"])

    def test_repeated_503_is_bounded_and_can_resume_manually(self):
        item, stream = self.chat_job()
        stream.side_effect = [self.reply(PROPOSAL), *[nullcontext(httpx.Response(503)) for _ in range(3)],
                              self.reply(PROPOSAL)]
        for _ in range(3):
            worker.process(worker.claim())
            item.refresh_from_db()
            self.release_retry(item)
        self.assertEqual(item.state, "review")
        self.assertIn("503", item.error)
        self.assertEqual(stream.call_count, 4)
        self.assertIsNone(worker.claim())
        self.assertEqual(self.post(BASE+str(item.pk)+"/", action="ai", updated=item.updated.isoformat()).status_code, 200)
        worker.process(worker.claim())
        item.refresh_from_db()
        self.assertEqual((len(item.tests), item.error, stream.call_count), (4, "", 5))
        self.assertNotIn("reference", str(stream.call_args.kwargs["json"]))

    def test_service_busy_retry_after_date_and_cancel(self):
        item, stream = self.chat_job()
        when = (timezone.now()+timedelta(minutes=5)).replace(microsecond=0)
        stream.return_value = nullcontext(httpx.Response(503, headers={"Retry-After":format_datetime(when)}))
        worker.process(worker.claim())
        item.refresh_from_db()
        self.assertEqual(item.ai_retry_at, when)
        self.assertEqual(self.post(BASE+str(item.pk)+"/", action="cancel", updated=item.updated.isoformat()).status_code, 200)
        item.refresh_from_db()
        self.assertIsNone(item.ai_retry_at)
        self.assertIsNone(worker.claim())
        self.assertEqual(ImportAIConfig.objects.get().used, 1)

    def test_503_on_last_daily_attempt_does_not_requeue(self):
        ImportAIConfig.objects.create(pk=1, daily_limit=1)
        item, stream = self.chat_job()
        stream.return_value = nullcontext(httpx.Response(503))
        worker.process(worker.claim())
        item.refresh_from_db()
        self.assertEqual(item.state, "review")
        self.assertIn("503", item.error)
        self.assertIsNone(worker.claim())
        self.assertEqual(ImportAIConfig.objects.get().used, 1)

    def test_timeout_stops_after_one_retry_and_keeps_draft(self):
        item, stream = self.chat_job()
        stream.side_effect = [self.reply(PROPOSAL), httpx.ReadTimeout("private-key"), httpx.ReadTimeout("private-key")]
        draft = item.payload.copy()
        with patch.object(proposals.time, "sleep"):
            worker.process(worker.claim())
        item.refresh_from_db()
        self.assertEqual(item.state, "review")
        self.assertEqual(item.payload, draft)
        self.assertIn("sinh test", item.error)
        self.assertIn("600", item.error)
        self.assertNotIn("private-key", item.error)
        self.assertEqual(stream.call_count, 3)

    def test_no_retry_for_key_quota_or_invalid_json(self):
        item, stream = self.chat_job()
        for status in (400, 401, 403, 404, 429):
            with self.subTest(status=status):
                stream.return_value = nullcontext(httpx.Response(status, text="private-key"))
                with self.assertRaisesRegex(ValueError, f"HTTP {status}") as err:
                    proposals.request_proposal(item)
                self.assertNotIn("private-key", str(err.exception))
        stream.return_value = nullcontext(httpx.Response(200, text="bad"))
        with self.assertRaisesRegex(ValueError, "JSON"):
            proposals.request_proposal(item)
        self.assertEqual(stream.call_count, 6)
