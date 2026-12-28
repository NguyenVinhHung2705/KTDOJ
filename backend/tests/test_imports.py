from io import BytesIO
from os import environ
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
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
        self.assertEqual(result["credit"]["name"], "Codeforces")
        self.assertEqual(result["credit"]["external_id"], "4A")
        # A local edit must not replace the imported attribution.
        Problem.objects.filter(pk=problem.pk).update(source="Bản dịch")
        self.assertEqual(self.client.get(public).json()["credit"]["url"], URL)
        pdf = b"".join(self.client.get(public + "pdf/").streaming_content)
        self.assertIn(b"/URI (" + URL.encode() + b")", pdf)

    def test_manual_sources_and_archive_fragments(self):
        task = Problem.objects.create(
            code="manual", topic=Topic.objects.get(), title="Bài tập", difficulty="Dễ",
            statement="Bài tập", input_format="n", output_format="n", source="Sách bài tập",
            status="public", tests=[dict(input="1", output="1", sample=True, weight=1)])
        path = "/api/problems/manual/"
        self.assertIsNone(self.client.get(path).json()["credit"])
        for url, name in [
            ("https://cses.fi/problemset/task/1068/", "CSES"),
            ("https://judge.yosupo.jp/problem/aplusb", "Library Checker"),
            ("https://fileserv.icpc.jp/domestic2024/contest/all_en.html#section_B", "ICPC Nhật Bản"),
            ("https://example.org/problem?id=2&lang=vi", "example.org"),
        ]:
            with self.subTest(url=url):
                Problem.objects.filter(pk=task.pk).update(source=url)
                credit = self.client.get(path).json()["credit"]
                self.assertEqual((credit["name"], credit["url"]), (name, url))
                pdf = b"".join(self.client.get(path + "pdf/").streaming_content)
                self.assertIn(b"/URI (" + url.encode() + b")", pdf)
        for value in ("javascript:alert(1)", "https://user:password@example.org", "https://cses.fi/problemset/"):
            Problem.objects.filter(pk=task.pk).update(source=value)
            self.assertIsNone(self.client.get(path).json()["credit"])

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

    def test_generate_and_publish_vnoj(self):
        url = "https://oj.vnoi.info/problem/example"
        pk = self.post(urls=[url]).json()["results"][0]["id"]
        self.path = f"{API}{pk}/"
        sample = dict(input="3", output="9", sample=True, weight=1, origin="sample")
        src = dict(title="Square", statement="Compute square", input_format="n", output_format="n²",
                   tests=[sample], seconds=1, memory=256)
        with patch.object(sources, "fetch", return_value=src):
            worker.process(worker.claim())
        payload = dict(reference="print(int(input())**2)", generator="print(2)",
                       topic_id=Topic.objects.get(name="Nhập môn").pk)
        args = dict(action="generate", updated=self.read()["updated"], payload=payload)
        self.assertEqual(self.post(self.path, **args).status_code, 403)
        admin = User.objects.create_user("boss", is_staff=True, is_superuser=True)
        self.client.force_login(admin)
        self.assertEqual(self.post(self.path, **args).status_code, 200)
        with patch.object(worker, "run_code", side_effect=[
            {"verdict":"RUN", "output":"3\n---\n2\n---\n2\n"},
            {"verdict":"RUN", "output":"4\n"},
            {"verdict":"WA", "cases":[]},
        ]):
            worker.process(worker.claim())
        data = self.read()
        self.assertEqual(data["counts"], {"sample":1, "generated":1})
        self.assertEqual(self.client.get(self.path+"tests/1/").json()["output"], "4\n")
        self.assertEqual(self.post(self.path, action="publish", updated=data["updated"], confirmed=True).status_code, 400)
        self.post(self.path, action="verify", updated=data["updated"], payload={})
        verified = self.run_judge("AC")
        args = dict(action="publish", updated=verified["updated"])
        self.client.force_login(self.staff)
        self.assertEqual(self.post(self.path, **args, confirmed=True).status_code, 403)
        self.client.force_login(admin)
        self.assertEqual(self.post(self.path, **args).status_code, 400)
        self.assertFalse(Problem.objects.exists())
        self.assertEqual(self.post(self.path, **args, confirmed=True).json()["public_code"], "vnoj-example")
        self.assertEqual(self.post(self.path, **args, confirmed=True).status_code, 409)
        self.client.logout()
        public = self.client.get("/api/problems/vnoj-example/").json()
        self.assertEqual(public["samples"], [{"input":"3", "output":"9"}])
        self.assertEqual(public["credit"]["url"], url)
        self.assertEqual(public["credit"]["name"], "VNOJ")
        self.assertEqual(public["credit"]["external_id"], "example")
        self.assertNotIn("generator", public["credit"])
        with patch("apps.problems.views.active_entries", return_value=[Mock()]), \
                patch("apps.problems.views.exam_info", return_value={}):
            locked = self.client.get("/api/problems/vnoj-example/").json()
        self.assertTrue(locked["locked"])
        self.assertEqual(locked["credit"], {"name":"VNOJ", "external_id":"example", "url":url})

    def test_lists_require_selection(self):
        self.post(urls=["https://cses.fi/problemset/"])
        with patch.object(sources, "fetch", return_value={"links":["https://cses.fi/problemset/task/1068/"]}):
            worker.process(worker.claim())
        self.assertEqual(ImportItem.objects.get().state,"links")
        self.assertIsNone(worker.claim())


class PilotTests(SimpleTestCase):
    def test_cut_numbers_oracle_and_limits(self):
        from itertools import product
        from apps.administration.cut_numbers import oracle

        def brute(a):
            return max([0]+[sum(a[i:i+3])+brute(a[i+3:]) for i in range(len(a)-2)])

        for n in range(1, 10):
            for row in product((1, 10**9), repeat=n):
                self.assertEqual(oracle(row), brute(row))
        profile, cases = build("vnoj", "vnoicup26_r2_a")
        self.assertEqual(profile["points"], 500)
        self.assertGreaterEqual(len(cases), 20)
        for case in cases:
            lines = case["input"].splitlines()
            self.assertTrue(1 <= int(lines[0]) <= 1000)
            self.assertEqual(len(lines), 1+2*int(lines[0]))
            self.assertLessEqual(sum(map(int, lines[1::2])), 5000)
            for n, values in zip(lines[1::2], lines[2::2]):
                row = list(map(int, values.split()))
                self.assertEqual(len(row), int(n))
                self.assertTrue(all(1 <= v <= 10**9 for v in row))

    def test_recipes(self):
        for provider, codes in {
            "cf":"4A 71A 231A 158A 50A 282A 263A 112A 339A 281A",
            "cses":"1068 1083 1069 1094 1617 1618 1621 1643 1634 1635",
            "vnoj":"vsteps qbmax nklineup nktick bonus nkseq qbschool v8org qbstr qbgame vr_counting_paths vr_counting_rec3 vr_counting_table",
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
