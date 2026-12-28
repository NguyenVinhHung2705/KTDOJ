import io
import json
import socket
import unittest
import zipfile
from unittest.mock import patch

import httpx

from apps.administration import sources, sources_http as net, sources_icpc

VNOJ = "https://oj.vnoi.info/problem/nklineup"
CF = "https://codeforces.com/problemset/problem/4/A"
CSES = "https://cses.fi/problemset/task/1068/"
LC = "https://judge.yosupo.jp/problem/aplusb"
ICPC = "https://fileserv.icpc.jp/domestic2024/contest/all_ja.html"


class SourceTests(unittest.TestCase):
    def test_public_editorial_rows(self):
        url = "https://oj.vnoi.info/problems/?has_public_editorial=1&page=2"
        html = """<table id="problem-table"><tbody>
        <tr><td class="problem-name"><a href="/problem/nklineup">Line</a></td>
        <td><a href="/problem/nklineup/editorial"><i class="has-editorial-color fa fa-check-circle"></i></a></td></tr>
        <tr><td class="problem-name"><a href="/problem/a">A</a></td>
        <td><a href="/problem/a/editorial"><i class="fa fa-check-circle"></i></a></td></tr>
        <tr><td class="problem-name"><a href="/problem/b">B</a></td>
        <td><a href="/problem/c/editorial"><i class="has-editorial-color fa-check-circle"></i></a></td></tr>
        </tbody></table><div class="pagination"><a href="/problems/?has_public_editorial=1&amp;page=3">3</a></div>"""
        result = sources.parse(url, html)
        self.assertEqual(result["links"], [VNOJ])
        self.assertEqual(result["editorials"][VNOJ], {"title":"Line", "automatic":True})
        self.assertTrue(result["more"])
        self.assertEqual(result["page"], 2)
        with self.assertRaises(ValueError):
            sources.identify(url + "&other=1")
        with self.assertRaises(ValueError):
            sources.parse(url, html.replace("has-editorial-color", "unavailable"))

    def test_identify(self):
        for url, provider, key, canonical in [
            (VNOJ + "/", "vnoj", "nklineup", VNOJ),
            (CF, "cf", "4A", CF),
            ("https://codeforces.com/contest/4/problem/a", "cf", "4A", CF),
            (CSES[:-1], "cses", "1068", CSES),
            (LC, "yosupo", "aplusb", LC),
            (ICPC + "#section_A", "icpc", "jp2024A", ICPC + "#section_A"),
        ]:
            self.assertEqual(sources.identify(url), dict(provider=provider, external_id=key,
                                                          url=canonical, kind="problem"))

    def test_blocked(self):
        for url in ["https://127.0.0.1/problem/x", "http://cses.fi/problemset/task/1",
                    "https://user@cses.fi/problemset/task/1", "https://cses.fi:443/problemset/",
                    "https://cses.fi.evil/problemset/", "https://cses.fi\\@example.com/problemset/",
                    "https://oj.vnoi.info/problem/../admin", "https://oj.vnoi.info/problem/%2fadmin",
                    "https://oj.vnoi.info/problem/a/raw", "https://cses.fi/problemset/task/\n1",
                    CF + "#", VNOJ + "?a=1", ICPC + "#section_A/../", LC + "/submit", "",
                    "https://storage.googleapis.com/files.icpc.jp/example", None]:
            with self.subTest(url=url), self.assertRaises(ValueError):
                sources.identify(url)

    def test_lists(self):
        for url, href, expected in [
            ("https://oj.vnoi.info/contest/abc", "/problem/nklineup", VNOJ),
            ("https://oj.vnoi.info/problems/?page=2", "/problem/nklineup", VNOJ),
            ("https://codeforces.com/contest/4", "/contest/4/problem/A", CF),
            ("https://codeforces.com/problemset/page/2", "/problemset/problem/4/A", CF),
            ("https://cses.fi/problemset/", "/problemset/task/1068", CSES),
            (ICPC, "all_ja.html#section_A", ICPC + "#section_A"),
        ]:
            html = f'<a href="{href}">1</a><a href="{href}">2</a><a href="{href}/submit">3</a>'
            html += '<a href="https://evil.example/problem/p">4</a>'
            self.assertEqual(sources.parse(url, html), {"links": [expected]})

    def test_vnoj(self):
        html = r"""
        <div class=problem-title><h2>Dãy số</h2></div>
        <div class=problem-info-entry>Giới hạn thời gian: <span>1,5s</span></div>
        <div class=problem-info-entry>Giới hạn bộ nhớ: 65536K</div>
        <div class=problem-info-entry><span class=pi-name>Tác giả:</span><span class=pi-value>An</span></div>
        <div id=problem-types><div class=toggled>DP, Tree</div></div>
        <div class="screen content-description"><iframe></iframe>
        <p>Tính ~a \le b~ và ~~x^2~~.</p><h4>Input</h4><p>Hai số</p>
        <h4>Output</h4><p>Kết quả</p><h4>Sample Input 1</h4>
        <pre><code>3 4<br>1 2</code></pre><h4>Sample Output 1</h4><pre>7</pre>
        <h4>Sample Input 2</h4><pre>1</pre><h4>Sample Output 2</h4><pre>2</pre>
        <h4>Notes</h4><p>Ghi chú</p></div><p>Comment</p>"""
        with patch.object(sources, "read", side_effect=AssertionError):
            r = sources.parse(VNOJ, html)
        self.assertEqual((r["seconds"], r["memory"], r["author"]), (1.5, 64, "An"))
        self.assertEqual(r["tags"], ["DP", "Tree"])
        self.assertIn(r"$a \le b$ và $$x^2$$", r["statement"])
        self.assertNotIn("Comment", r["statement"])
        self.assertIn("Ghi chú", r["statement"])
        self.assertEqual(r["input_format"], "Hai số")
        self.assertEqual(r["output_format"], "Kết quả")
        self.assertEqual(len(r["tests"]), 2)
        self.assertEqual(r["tests"][0], dict(input="3 4\n1 2", output="7", sample=True, weight=1, origin="sample"))

    def test_vnoj_scoring_cells_and_samples(self):
        html = r"""<h2>Liên minh</h2><div class=content-description>
        <p>Đếm liên minh.</p><h4>Input</h4><p>N</p><h4>Output</h4><p>Số cách</p>
        <h4>Scoring</h4><table><thead><tr><th>Subtask</th><th>Điểm</th><th>Giới hạn</th></tr></thead>
        <tbody><tr><td>1</td><td>~20~</td><td>~K = 3~</td></tr>
        <tr><td>2</td><td>~20~</td><td>~K = N~</td></tr>
        <tr><td>3</td><td>~15~</td><td>~K \le 20~</td></tr>
        <tr><td>4</td><td>~15~</td><td>~N \le 10^6~</td></tr>
        <tr><td>5</td><td>~30~</td><td>Không có ràng buộc gì thêm</td></tr></tbody></table>
        <h4>Sample Input 1</h4><pre>3</pre><h4>Sample Output 1</h4><pre>1</pre>
        <h4>Notes</h4><p>Chỉ có một liên minh.</p></div>"""
        result = sources.parse(VNOJ, html)
        table = result["statement"].split("Scoring\n")[1].split("\nNotes")[0].splitlines()
        self.assertEqual(len(table), 7)
        self.assertEqual(table[0], "| Subtask | Điểm | Giới hạn |")
        self.assertEqual(table[5], r"| 4 | $15$ | $N \le 10^6$ |")
        self.assertEqual(table[6], "| 5 | $30$ | Không có ràng buộc gì thêm |")
        self.assertIn("Chỉ có một liên minh.", result["statement"])
        self.assertEqual(result["output_format"], "Số cách")
        self.assertEqual(result["tests"][0]["output"], "1")

    def test_vnoj_compact_paragraphs_and_lists_preserve_sample_spacing(self):
        html = r"""<h2>Tháp Lừa</h2><div class=content-description>
        <p>Từ phòng ~(i,j)~:</p><ul><li>Đi xuống, hoặc</li><li>Đi sang phải.</li></ul>
        <p>Đếm số lộ trình.</p>
        <h4>Input</h4><p>Dòng đầu: ~m,n~</p><p>Dòng sau: khu vực cấm.</p>
        <h4>Output</h4><p>Đáp án.</p>
        <h4>Sample Input 1</h4><pre>3 4

2 2 2 3</pre><h4>Sample Output 1</h4><pre>2</pre>
        <h4>Notes</h4><p>Hai đường đi:</p><ol><li>~a \to b~</li><li>~a \to c~</li></ol></div>"""
        result = sources.parse(VNOJ, html)
        self.assertEqual(result["statement"], "Từ phòng $(i,j)$:\nĐi xuống, hoặc\nĐi sang phải.\n"
                         "Đếm số lộ trình.\nNotes\nHai đường đi:\n$a \\to b$\n$a \\to c$")
        self.assertEqual(result["input_format"], "Dòng đầu: $m,n$\nDòng sau: khu vực cấm.")
        self.assertEqual(result["tests"][0]["input"], "3 4\n\n2 2 2 3")

    def test_cses(self):
        r = sources.parse(CSES, r"""
        <div class=title-block><h1>Sequence</h1></div><div class=content>
        <ul class=task-constraints><li>Time limit: 500 ms</li><li>Memory limit: 512 MB</li></ul>
        <div class=md><script>throw 0</script><p>Given <span class="math math-inline">n</span>.</p>
        <h1>Input</h1><p>One integer</p><h1>Output</h1><p>One result</p><h1>Constraints</h1>
        <span class="math math-display">n \le 10</span><h1>Example</h1>
        <p>Input:</p><pre>  5</pre><p>Output:</p><pre>10</pre></div></div>""")
        self.assertEqual((r["seconds"], r["memory"]), (0.5, 512))
        self.assertIn("Given $n$.", r["statement"])
        self.assertIn(r"$$n \le 10$$", r["statement"])
        self.assertNotIn("throw", r["statement"])
        self.assertEqual(r["tests"][0]["input"], "  5")

    def test_codeforces(self):
        r = sources.parse(CF, """
        <div class=problem-statement><div class=header><div class=title>A. Sum</div>
        <div class=time-limit><div>time limit per test</div>2 seconds</div>
        <div class=memory-limit>memory limit per test 256 megabytes</div></div>
        <div><p>Sum $$$x$$$ and <script type="math/tex">y</script>.</p></div>
        <div class=input-specification><div class=section-title>Input</div>Two numbers</div>
        <div class=output-specification>Print any valid solution.</div>
        <div class=sample-tests><div class=section-title>Example</div><div class=sample-test>
        <div class=input><div class=title>Input<button>Copy</button></div>
        <pre><div>1</div><div>3 4</div></pre></div>
        <div class=output><div class=title>Output</div><pre>7<br></pre></div></div></div>
        </div><span class=tag-box>math</span><span class=tag-box>*800</span>""")
        self.assertEqual(r["title"], "Sum")
        self.assertEqual(r["statement"], "Sum $x$ and $y$.")
        self.assertEqual(r["tags"], ["math"])
        self.assertTrue(r["unsupported"])
        self.assertEqual((r["seconds"], r["memory"]), (2, 256))
        self.assertEqual(r["tests"][0]["input"], "1\n3 4")
        self.assertEqual(r["tests"][0]["output"], "7")

    def test_table_examples_and_unpaired_sample(self):
        html = """<h2>Table</h2><div class=content-description><p>Description</p>
        <p><strong>Đầu vào:</strong> Two numbers</p><p><strong>Đầu ra:</strong> Sum</p>
        <table><tr><th>Input</th><th>Output</th></tr>
        <tr><td><pre>1 2</pre></td><td><pre>3</pre></td></tr></table>
        <h4>Sample Input 2</h4><pre>4 5</pre></div>"""
        r = sources.parse(VNOJ, html)
        self.assertEqual(r["input_format"], "Two numbers")
        self.assertEqual(r["output_format"], "Sum")
        self.assertEqual([t["output"] for t in r["tests"]], ["3"])
        self.assertTrue(any("thiếu cặp" in warning for warning in r["warnings"]))

    def test_constructive_task(self):
        html = "<h1>Two Sets</h1><div class=content><p>Split the set.</p></div>"
        self.assertTrue(sources.parse(CSES.replace("1068", "1092"), html)["unsupported"])

    def test_missing_or_oversized(self):
        for text in ["<title>Login</title>", "a" * (net.MAX_HTML + 1), "\0"]:
            with self.assertRaises(ValueError):
                sources.parse(VNOJ, text)

    def test_library_checker(self):
        info = dict(overall_version="a" * 64, testcases_version="b" * 64, title="Sum", time_limit=2)
        task = ("## @{keyword.statement}\n@{lang.en}\nAdd $x$.\n@{lang.ja}\nOther\n@{lang.end}\n"
                "## @{keyword.constraints}\n$x < @{param.MAX}$\n## @{keyword.input}\n$x$\n"
                "## @{keyword.output}\n$y$\n## @{keyword.sample}\n@{example.example_00}")
        with patch.object(sources, "_text", side_effect=[
            json.dumps(info), "[params]\nMAX=10", task, "1", "2"
        ]) as mock:
            r = sources.fetch(LC)
            self.assertTrue(mock.call_args.args[0].endswith("/out/example_00.out"))
        self.assertIn("$x < 10$", r["statement"])
        self.assertNotIn("Other", r["statement"])
        self.assertEqual(r["input_format"], "$x$")
        self.assertEqual(r["tests"][0]["output"], "2")
        with patch.object(sources, "_text", return_value='{"problems":[{"name":"aplusb"}]}'):
            self.assertEqual(sources.fetch("https://judge.yosupo.jp/problems"), {"links": [LC]})
        with patch.object(sources, "_text", return_value=json.dumps(dict(info, overall_version="../"))):
            with self.assertRaises(ValueError):
                sources.fetch(LC)

    def test_icpc(self):
        html = """<a name=section_A><h2>Problem A</h2><h3>First</h3>
        <div>Description</div><h3>Input</h3><p>X</p><h3>Output</h3><p>Y</p>
        <h3>Sample Input</h3><pre>1</pre><h3>Output for the Sample Input</h3><pre>2</pre>
        <a name=section_B><h2>Problem B</h2><h3>Second</h3><p>Extra</p>"""
        blob = io.BytesIO()
        with zipfile.ZipFile(blob, "w") as archive:
            for key in ("a/01.in", "a/01.out", "a/checker.cpp", "b/01.in", "b/01.out"):
                archive.writestr(key, key)
        with patch.object(sources, "read", return_value=html.encode()), \
                patch.object(sources_icpc, "read", return_value=blob.getvalue()):
            r = sources.fetch(ICPC + "#section_A")
        self.assertEqual(r["statement"], "Description")
        self.assertEqual(r["title"], "First")
        self.assertEqual(len(r["tests"]), 2)
        self.assertEqual(r["tests"][1], dict(input="a/01.in", output="a/01.out", weight=1,
                                              origin="official", sample=False))
        with zipfile.ZipFile(blob, "a") as archive:
            archive.writestr("../bad", "ignored")
        with self.assertRaises(ValueError):
            sources_icpc._pairs(blob.getvalue(), "a")


class NetworkTests(unittest.TestCase):
    def setUp(self):
        for name in ("_next", "_robots"):
            context = patch.dict(getattr(net, name), clear=True)
            context.start()
            self.addCleanup(context.stop)

    @patch.object(net.time, "sleep")
    def test_dns(self, _sleep):
        for address in ("127.0.0.1", "10.1.1.1", "169.254.169.254", "::1", "::ffff:192.168.1.1",
                        "224.0.0.1", "fe80::1", "100.64.0.1"):
            with self.subTest(ip=address), patch.object(socket, "getaddrinfo", return_value=[
                    (0, 0, 0, "", ("1.1.1.1", 443)), (0, 0, 0, "", (address, 443))]):
                with self.assertRaises(ValueError):
                    net.read(CSES)

    def test_robots(self):
        robots = b"User-agent: *\nAllow: /\nUser-agent: Other\nAllow: /\nUser-agent: *\nDisallow: /contest\nDisallow: /problem/*/data$\nAllow: /contest/1$\nCrawl-delay: 2"
        self.assertEqual(net._policy(robots, "/contest/1"), 2)
        for path in ("/contest/12", "/problem/abc/data"):
            with self.assertRaises(ValueError):
                net._policy(robots, path)
        with patch.object(net, "_request", return_value=robots) as request:
            with self.assertRaises(ValueError):
                net.read("https://codeforces.com/contest/4")
            self.assertEqual(request.call_count, 1)

    def test_pinning_rate_cache(self):
        with patch.object(net, "_public_address", return_value="1.1.1.1"), \
                patch.object(net.httpx, "Client") as client, patch.object(net.time, "sleep") as sleep:
            stream = client.return_value.__enter__.return_value.stream
            response = stream.return_value.__enter__.return_value
            response.status_code = 200
            response.headers = {}
            response.iter_raw.side_effect = [[b"User-agent: *\nAllow: /"], [b"OK"], [b"OK"]]
            self.assertEqual(net.read(CSES), b"OK")
            self.assertEqual(net.read(CSES), b"OK")
            self.assertEqual(stream.call_count, 3)
            self.assertEqual(sleep.call_count, 2)
            self.assertEqual(stream.call_args.args[1], "https://1.1.1.1/problemset/task/1068/")
            self.assertEqual(stream.call_args.kwargs["extensions"]["sni_hostname"], "cses.fi")
            self.assertEqual(stream.call_args.kwargs["headers"]["Host"], "cses.fi")
            self.assertFalse(client.call_args.kwargs["trust_env"])
            self.assertFalse(client.call_args.kwargs["follow_redirects"])

    def test_redirect_or_failure(self):
        for status in [301, 302, 403, 429, 500]:
            with patch.object(net, "_public_address", return_value="1.1.1.1"), \
                    patch.object(net.httpx, "Client") as client, patch.object(net.time, "sleep"):
                net._next.clear()
                stream = client.return_value.__enter__.return_value.stream
                response = stream.return_value.__enter__.return_value
                response.status_code = status
                response.headers = {"location": "https://127.0.0.1"}
                with self.assertRaises(ValueError):
                    net.read(CSES)
                self.assertEqual(stream.call_count, 1)

    @patch.object(net.time, "sleep")
    @patch.object(net, "_public_address", return_value="1.1.1.1")
    def test_archive_redirect_checked_again(self, address, sleep):
        path = "/domestic2024/contest/all_ja.html"
        bucket = "https://storage.googleapis.com/files.icpc.jp"
        with patch.object(net.httpx, "Client") as client:
            stream = client.return_value.__enter__.return_value.stream
            stream.return_value.__enter__.side_effect = [
                httpx.Response(404), httpx.Response(302, headers={"location": bucket + path}),
                httpx.Response(200, stream=httpx.ByteStream(b"User-agent: *\nDisallow: /files.icpc.jp/")),
            ]
            with self.assertRaisesRegex(ValueError, "robots.txt"):
                net.read(ICPC)
            self.assertEqual(stream.call_count, 3)
            self.assertEqual(address.call_args.args[0], "storage.googleapis.com")
            self.assertEqual(stream.call_args.args[1], "https://1.1.1.1/robots.txt")

    def test_size(self):
        for headers in ({"content-length": "5000"}, {"content-encoding": "gzip"}, {}):
            response = httpx.Response(200, headers=headers, stream=httpx.ByteStream(b"012345"))
            with self.assertRaises(ValueError):
                net._body(response, 4, float("inf"))
