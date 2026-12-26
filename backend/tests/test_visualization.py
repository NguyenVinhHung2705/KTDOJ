import hashlib
import json
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings

from apps.visualization.interpreter import trace
from apps.visualization.language import LIMITS, RUNTIME, SCHEMA


class TraceTests(SimpleTestCase):
    def test_list_accesses_resolve_alias_and_negative_index(self):
        events = self.complete("a = [3, 8]\nb = a\nb[-1] = a[0]\nfor x in b:\n    print(x)\nprint(sum(a))")["events"]
        self.assertEqual(events[2]["accesses"], {"1": {"0": "read", "1": "write"}})
        reads = [e["accesses"] for e in events if e["kind"] == "loop"]
        self.assertEqual(reads, [{"1": {"0": "read"}}, {"1": {"1": "read"}}])
        self.assertEqual(events[-1]["accesses"], {"1": {"0": "read", "1": "read"}})

    def complete(self, code, stdin=""):
        result = trace(code, stdin)
        self.assertEqual(result["status"], "complete", result["error"])
        self.assertEqual(len(result["states"]), len(result["events"]) + 1)
        for i, event in enumerate(result["events"]):
            self.assertEqual((event["before"], event["after"]), (i, i + 1))
            self.assertIn(event["line"], result["lines"])
        return result

    def test_reference_cycle_and_immutable_before_after(self):
        data = self.complete("a = [1]\nb = a\nb[0] += 2\na.append(b)\nprint(a, b is a)")
        states = data["states"]
        self.assertEqual(states[0]["frames"][0]["vars"], {})
        self.assertEqual(states[2]["frames"][0]["vars"], {"a": {"ref": 1}, "b": {"ref": 1}})
        self.assertEqual(states[2]["heap"], {"1": [1]})
        self.assertEqual(states[3]["heap"], {"1": [3]})
        self.assertEqual(states[4]["heap"], {"1": [3, {"ref": 1}]})
        self.assertEqual(states[4]["output"], "")
        self.assertEqual(states[5]["output"], "[3, [...]] True\n")
        self.assertEqual(json.loads(json.dumps(data)), data)

    def test_recursive_calls_scope_and_single_breakpoint_per_visit(self):
        code = """n = 100
def fact(n):
    if n <= 1:
        return 1
    return n * fact(n - 1)
print(fact(4), n)"""
        result = self.complete(code)
        frames = max((s["frames"] for s in result["states"]), key=len)
        self.assertEqual([f["id"] for f in frames], [0, 1, 2, 3, 4])
        self.assertEqual([f["vars"]["n"] for f in frames], [100, 4, 3, 2, 1])
        self.assertEqual(result["states"][-1]["output"], "24 100\n")
        visits = [e["line"] for e in result["events"] if e["first"]]
        self.assertEqual(visits.count(5), 3)
        self.assertEqual(visits.count(6), 1)
        self.assertEqual([e["frame"] for e in result["events"] if e["kind"] == "return"], [4, 3, 2, 1])

    def test_function_output_belongs_only_to_the_print_statement(self):
        result = self.complete("def hello():\n    print(42)\nhello()")
        events = result["events"]
        self.assertEqual([e["line"] for e in events if e["kind"] == "print"], [2])
        self.assertEqual([e["kind"] for e in events if e["line"] == 3], ["call", "expression"])
        self.assertEqual(result["states"][-1]["output"], "42\n")
        self.assertEqual(len(result["states"][-1]["frames"]), 1)

    def test_list_input_and_bubble_sort(self):
        code = """a = list(map(int, input().split()))
for stop in range(len(a) - 1, 0, -1):
    for j in range(stop):
        if a[j] > a[j + 1]:
            a[j], a[j+1] = a[j+1], a[j]
print(a)"""
        data = self.complete(code, "3 -2 3 0 1")
        self.assertEqual(data["states"][-1]["output"], "[-2, 0, 1, 3, 3]\n")
        self.assertEqual(sum(e["line"] == 4 and e["first"] for e in data["events"]), 10)

    def test_loop_flow_output_and_input(self):
        data = self.complete("""n = int(input())
a = numbers()
while n > 0:
    n -= 1
    if n == 3:
        continue
    if n == 1:
        break
    print(n)
print(sum(a), max(a), min(a), a.pop(), a)""", "5\n1 7 -2")
        self.assertEqual(data["states"][-1]["read"], 2)
        self.assertEqual(data["states"][-1]["output"], "4\n2\n6 7 -2 -2 [1, 7]\n")

    def test_syntax_and_unsupported_are_distinct_even_in_unreachable_code(self):
        for source in ("x =", "if True", "def f(a,a): pass", "break", "return 1", "a = ["):
            with self.subTest(source=source):
                self.assertEqual(trace(source)["error"]["kind"], "syntax")
        for source in ("import os", "open('a')", "x = (1).__class__", "print.__call__(3)",
                       "x = lambda: 1", "a = 2 ** 30", "a = [x for x in a]", "a = f'{3}'",
                       "def f(x=1): pass", "a = numbers(key=1)", "x = a[1:]"):
            with self.subTest(source=source):
                data = trace("x = 1\nif False:\n    " + source)
                self.assertEqual(data["error"]["kind"], "unsupported")
                self.assertEqual(data["error"]["line"], 3)
                self.assertFalse(data["events"])

    def test_runtime_error_does_not_emit_incomplete_event(self):
        for expr in ("1 // 0", "a[1]", "unknown", "input()", "range(5,0,0)"):
            with self.subTest(expr=expr):
                source = "a = [1]\n" + ("for i in range(5,0,0): pass" if expr.startswith("range") else expr)
                result = trace(source)
                self.assertEqual(result["error"]["kind"], "runtime")
                self.assertEqual(result["error"]["line"], 2)
                self.assertEqual(len(result["events"]), 1)
                self.assertEqual(result["states"][-1]["heap"]["1"], [1])
        self.assertEqual(trace("a=3\ndef f():\n    a+=1\nf()")["error"]["line"], 3)

    def test_limits_and_replay_boundary(self):
        for code in ("while True: pass", "def f():\n    f()\nf()", "x=2\nwhile True:\n    x *= x",
                     "a=[]\nwhile True:\n    a.append(a)", "a=[1]\nfor i in range(18):\n    a=[a,a]\nprint(a)"):
            with self.subTest(code=code):
                result = trace(code)
                self.assertEqual(result["status"], "partial")
                self.assertEqual(result["error"]["kind"], "limit")
                self.assertLessEqual(len(result["events"]), LIMITS["steps"])
                self.assertEqual(len(result["events"]) + 1, len(result["states"]))
                self.assertLessEqual(len(result["states"][-1]["output"]), LIMITS["output"])
        self.assertEqual(len(trace("while True: pass")["events"]), LIMITS["steps"])
        with patch.dict(LIMITS, trace_bytes=900):
            result = trace("while True: pass")
            self.assertEqual(result["status"], "partial")
            self.assertLess(len(result["events"]), 10)
        with patch("apps.visualization.interpreter.time.monotonic", side_effect=[0, 1]):
            result = trace("x=1")
            self.assertEqual(result["error"]["kind"], "limit")
            self.assertEqual(result["events"], [])

    def test_manifest_preserves_source_and_each_session_is_new(self):
        code = "\na = numbers()\nprint(a)\n"
        result = self.complete(code, "1 2\n")
        self.assertEqual(result["schema"], SCHEMA)
        self.assertEqual(result["manifest"]["code"], hashlib.sha256(code.encode()).hexdigest())
        self.assertEqual(result["events"][0]["line"], 2)
        self.assertNotEqual(result["id"], self.complete(code, "1 2\n")["id"])
        self.assertNotEqual(result["manifest"]["input"], self.complete(code, "1 2")["manifest"]["input"])


@override_settings(ROOT_URLCONF="apps.visualization.urls")
class TraceApiTests(TestCase):
    url = "/visualization/trace/"
    payload = {"runtime": RUNTIME, "code": "print(42)"}

    def test_private_transient_post(self):
        self.assertEqual(self.client.post(self.url, self.payload, content_type="application/json").status_code, 403)
        user = User.objects.create_user("trace-user")
        self.client.force_login(user)
        self.assertEqual(self.client.get(self.url).status_code, 405)
        result = self.client.post(self.url, self.payload, content_type="application/json")
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["owner"], user.pk)
        self.assertIn("no-store", result["Cache-Control"])
        self.assertNotIn(self.payload["code"], result.content.decode())
        self.assertEqual(result.json()["states"][-1]["output"], "42\n")

    def test_input_validation_and_csrf(self):
        user = User.objects.create_user("trace-user")
        self.client.force_login(user)
        for changes in ({"runtime": "python"}, {"input": []}, {"code": "\x00"},
                        {"code": "x" * 4097}, {"input": "x" * 1025}):
            result = self.client.post(self.url, self.payload | changes, content_type="application/json")
            self.assertEqual(result.status_code, 400)
        protected = self.client_class(enforce_csrf_checks=True)
        protected.force_login(user)
        self.assertEqual(protected.post(self.url, self.payload, content_type="application/json").status_code, 403)
