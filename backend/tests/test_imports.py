from io import BytesIO
from os import environ
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from django.contrib.auth.models import User, Permission
from django.test import TestCase, SimpleTestCase

from apps.administration import sources, sources_icpc
from apps.administration.management.commands import import_worker as worker
from apps.administration.models import ImportItem
from apps.administration.recipes import build
from apps.problems.models import Problem, Topic
from apps.submissions.models import Submission
from apps.visualization.lessons import CATALOG

API = "/api/manage/imports/"
URL = "https://codeforces.com/problemset/problem/4/A"
HTML = """
<div class=problem-statement><div class=header><div class=title>A. Test</div>
<div class=input-file><div>input</div>stdin</div><div class=output-file>output stdout</div>
<div>time limit per test 1 second</div><div>memory limit per test 256 megabytes</div></div>
<p>Can w be split?</p>
<div class=input-specification>One integer</div><div class=output-specification>YES or NO</div>
<div class=sample-tests><div class=input><pre>8</pre></div><div class=output><pre>YES</pre></div></div></div>
"""


class ImportTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.enterContext(patch.dict(environ, KTDOJ_TEST_ROOT=folder.name))
        self.staff = User.objects.create_user("staff", is_staff=True)
        self.staff.user_permissions.add(Permission.objects.get(codename="add_problem"))
        self.client.force_login(self.staff)
        Topic.objects.create(name="Nhập môn")

    def post(self, path=API, **data):
        return self.client.post(path, data, content_type="application/json")

    def create(self):
        result = self.post(urls=[URL, "https://codeforces.com/contest/4/problem/A", "http://localhost"]).json()
        self.assertEqual([r["state"] for r in result["results"]], ["queued", "duplicate", "invalid"])
        self.assertEqual(ImportItem.objects.count(), 1)
        self.path = API+str(result["results"][0]["id"])+"/"

    def read(self):
        return self.client.get(self.path).json()

    def download(self):
        self.create()
        with patch.object(sources, "fetch", return_value=sources.parse(URL, HTML)):
            worker.process(worker.claim())
        data = self.read()
        self.assertEqual(data["state"], "pending", data.get("error"))
        self.assertEqual(data["tests"][0]["input"].strip(), "8")
        self.assertNotIn("files", data["tests"][1])
        self.assertNotIn("input", data["tests"][1])
        self.assertEqual(self.client.get(self.path+"tests/1/").json()["origin"], "generated")

    def run_judge(self, verdict):
        with patch.object(worker, "check", return_value={"verdict":verdict}):
            worker.process(worker.claim())
        return self.read()

    def test_review_draft_and_no_judge_history(self):
        self.download()
        data = self.run_judge("AC")
        self.assertEqual(data["state"], "review")
        self.assertEqual(data["verification"]["verdict"], "AC")
        self.assertFalse(Problem.objects.exists())
        args = dict(action="approve", updated=data["updated"])
        self.assertEqual(self.post(self.path, **args).status_code, 400)
        saved = self.post(self.path, confirmed=True, **args)
        self.assertEqual(saved.json()["state"], "draft")
        self.assertEqual(self.post(self.path, confirmed=True, **args).status_code, 409)
        problem = Problem.objects.get()
        self.assertEqual(problem.status, "draft")
        self.assertEqual(problem.source, URL)
        self.assertFalse(Submission.objects.exists())
        self.client.logout()
        public = "/api/problems/cf-4a/"
        self.assertEqual(self.client.get(public).status_code, 404)
        self.assertEqual(self.client.get(self.path+"tests/1/").status_code, 403)
        problem.status = "public"
        problem.save()
        result = self.client.get(public).json()
        self.assertEqual(len(result["samples"]), 1)
        self.assertNotIn("reference", result)
        self.assertEqual(result["credit"]["url"], URL)

    def test_stale_changes_and_failed_verification(self):
        self.download()
        data = self.run_judge("AC")
        saved = self.post(self.path, action="save", updated=data["updated"], payload={"title":"Đã sửa"})
        self.assertFalse(saved.json()["verification"])
        self.assertEqual(self.post(self.path, action="approve", updated=data["updated"], confirmed=True).status_code,409)
        queued = self.post(self.path, action="verify", updated=saved.json()["updated"], payload={})
        self.assertEqual(queued.json()["state"], "pending")
        data = self.run_judge("WA")
        self.assertEqual(self.post(self.path, action="approve", updated=data["updated"], confirmed=True).status_code,400)
        self.assertFalse(Problem.objects.exists())

    def test_acl_and_cancel_fences_late_worker(self):
        self.create()
        claimed = worker.claim()
        self.post(self.path, action="cancel", updated=self.read()["updated"])
        with patch.object(sources, "fetch", return_value=sources.parse(URL, HTML)):
            worker.process(claimed)
        self.assertEqual(self.read()["state"], "cancelled")
        other = User.objects.create_user("peer", is_staff=True)
        self.client.force_login(other)
        self.assertEqual(self.client.get(API).status_code,403)
        other.user_permissions.add(Permission.objects.get(codename="add_problem"))
        self.assertEqual(self.client.get(self.path).status_code,404)
        self.assertIsNone(self.post(urls=[URL]).json()["results"][0]["id"])

    def test_offline_retry_and_special_checker(self):
        self.create()
        with patch.object(sources, "fetch", side_effect=ValueError("HTTP 403")):
            worker.process(worker.claim())
        self.assertEqual(self.read()["state"], "failed")
        self.post(self.path, action="html", updated=self.read()["updated"], html=HTML.replace("stdin", "test.in"))
        with patch.object(sources, "fetch") as fetch:
            worker.process(worker.claim())
            fetch.assert_not_called()
        data = self.read()
        self.assertTrue(data["original"]["unsupported"])
        self.assertEqual(self.post(self.path, action="verify", updated=data["updated"], payload={}).status_code,400)

    def test_lists_require_selection(self):
        self.post(urls=["https://cses.fi/problemset/"])
        with patch.object(sources, "fetch", return_value={"links":["https://cses.fi/problemset/task/1068/"]}):
            worker.process(worker.claim())
        self.assertEqual(ImportItem.objects.get().state,"links")
        self.assertIsNone(worker.claim())


class PilotTests(SimpleTestCase):
    def test_recipes(self):
        for provider, codes in {
            "cf":"4A 71A 231A 158A 50A 282A 263A 112A 339A 281A",
            "cses":"1068 1083 1069 1094 1617 1618 1621 1643 1634 1635",
            "vnoj":"vsteps qbmax nklineup nktick bonus nkseq qbschool v8org qbstr qbgame",
        }.items():
            for code in codes.split():
                with self.subTest(code=code):
                    p, tests = build(provider, code)
                    self.assertTrue(p["reference"] and p["alternate"])
                    self.assertIn(p["algorithm"], ["", *CATALOG])
                    self.assertGreaterEqual(len({t["input"] for t in tests}),20)
                    self.assertTrue(all(t["origin"]=="generated" and not t["sample"] for t in tests))

    def test_flexible_input_is_not_a_custom_checker(self):
        normal = sources.parse(URL, HTML.replace("One integer", "Operators in any order"))
        self.assertFalse(normal.get("unsupported"))
        special = sources.parse(URL, HTML.replace("YES or NO", "Print in any order"))
        self.assertTrue(special["unsupported"])

    def test_keep_all_official_tests_or_fail(self):
        data = BytesIO()
        with ZipFile(data,"w") as z:
            for i in range(17):
                z.writestr(f"a/{i}.in","0"*70000)
                z.writestr(f"a/{i}.out","1")
        self.assertEqual(len(sources_icpc._pairs(data.getvalue(),"a")),17)
        with ZipFile(data,"a") as z:
            z.writestr("a/18.in","no answer")
        with self.assertRaises(ValueError):
            sources_icpc._pairs(data.getvalue(),"a")
