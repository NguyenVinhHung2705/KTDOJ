"""Regression contract for the two mini interpreters. Never compile or run native code here."""
import hashlib
import json

from django.conf import settings
from django.contrib.auth.models import User
from django.middleware.csrf import get_token
from django.test import Client, RequestFactory, SimpleTestCase, TestCase, override_settings

from apps.visualization.interpreter import trace
from apps.visualization.language import LIMITS, SCHEMA


C = "c-mini-1"
CPP = "cpp17-mini-1"

C_IO = r"""#include <stdio.h>
int main() {
    int x;
    int y;
    scanf("%d", &x);
    scanf("%d", &y);
    printf("%d %d\n", x + y, x - y);
    return 0;
}
"""

CPP_IO = """#include <iostream>
using namespace std;
int main() {
    int x;
    int y;
    cin >> x >> y;
    cout << x + y << " " << x - y << endl;
    return 0;
}
"""

BUBBLE = """#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;
int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int i = 0; i < n; i++) {
        cin >> a[i];
    }
    for (int i = 0; i < n - 1; i++) {
        for (int j = 0; j < n - i - 1; j++) {
            if (a[j] > a[j + 1]) {
                std::swap(a[j], a[j + 1]);
            }
        }
    }
    for (int i = 0; i < n; i++) {
        cout << a[i] << " ";
    }
    return 0;
}
"""


def line_of(code, fragment):
    return next(i for i, line in enumerate(code.splitlines(), 1) if fragment in line)


class CTraceTests(SimpleTestCase):
    def record(self, runtime, code, stdin="", status="complete"):
        data = trace(code, stdin, runtime=runtime)
        self.assertEqual(data["status"], status, data["error"])
        self.assertEqual(data["schema"], SCHEMA)
        self.assertEqual(data["manifest"]["runtime"], runtime)
        self.assertEqual(len(data["states"]), len(data["events"]) + 1)
        self.assertEqual(data["states"][0]["output"], "")
        for i, event in enumerate(data["events"]):
            self.assertEqual((event["before"], event["after"]), (i, i + 1))
            self.assertIn(event["line"], data["lines"])
            self.assertTrue(1 <= event["line"] <= len(code.splitlines()))
        if status == "complete":
            self.assertIsNone(data["error"])
        return data

    def test_cpp_macro_loop_preserves_print_line(self):
        code = r"""#include <algorithm>
#include <iostream>
#include <vector>
#define ll long long
#define nl '\n'
using namespace std;

int main() {
    for(int i = 0;i<10;i++) {
      cout << i << nl;
    }
    return 0;
}"""
        data = self.record(CPP, code)
        prints = [e for e in data["events"] if e["kind"] == "print"]
        self.assertEqual([e["line"] for e in prints], [10] * 10)
        self.assertEqual(data["states"][-1]["output"], "".join(f"{i}\n" for i in range(10)))

    def test_macros_expand_tokens_in_order_not_text_or_comments(self):
        code = r"""#define ll long long
#define N M
#define M 3 // N and M are separate identifiers
#define FORMAT "ll N %lld\n"
int main() {
    ll totalN = 5000000000LL;
    /* N */ printf(FORMAT, totalN + N);
    #undef M
    #define M 1
    printf("%d", N);
}"""
        for runtime in (C, CPP):
            data = self.record(runtime, code)
            self.assertEqual(data["states"][-1]["output"], "ll N 5000000003\n1")

    def test_loop_and_expression_macros_with_arguments(self):
        code = """#define COUNT 3
#define REP(i,n) for(int i=0; i<(n); ++i)
#define ADD(x,y) ((x)+(y))
int main() {
    int s = 0;
    REP(j, COUNT) s += ADD(j, ADD(1, 2));
    printf("%d", s);
}"""
        for runtime in (C, CPP):
            data = self.record(runtime, code)
            self.assertEqual(data["states"][-1]["output"], "12")

    def test_invalid_macros_stop_before_recording(self):
        for source, line, kind in (
            ("#define A B\n#define B A\nint main(){int x = A;}", 3, "unsupported"),
            ("#define A(x) x\nint main(){int x = A(1,2);}", 2, "syntax"),
            ("#define CAT(a,b) a##b\nint main(){}", 1, "unsupported"),
            ('#define RUN() fopen("demo.txt","r")\nint main(){RUN();}', 2, "syntax"),
            ("#define RUN() unknown_function(1)\nint main(){RUN();}", 2, "unsupported"),
            ("#define DUP(x) x+x\nint main(){int a = " + "DUP(" * 12 + "1" + ")" * 12 + ";}", 2, "limit"),
        ):
            with self.subTest(source=source):
                data = self.record(CPP, source, status="error")
                self.assertEqual((data["error"]["line"], data["error"]["kind"]), (line, kind))
                self.assertFalse(data["events"])

    def test_integer_io_whitespace_and_line_mapping(self):
        for runtime, code in ((C, C_IO), (CPP, CPP_IO)):
            for stdin in ("12 -5\n", " \t12\n\n -5 "):
                with self.subTest(runtime=runtime, stdin=stdin):
                    source = "\n// Original line numbering\n" + code
                    data = self.record(runtime, source, stdin)
                    states = data["states"]
                    writes = [e for e in data["events"]
                              if states[e["before"]]["output"] != states[e["after"]]["output"]]
                    self.assertTrue(writes)
                    self.assertEqual({e["line"] for e in writes}, {line_of(source, "x + y")})
                    self.assertEqual(states[-1]["output"], "7 17\n")
                    self.assertEqual(json.loads(json.dumps(data)), data)

    def test_c_array_before_and_after_are_independent(self):
        code = r"""#include <stdio.h>
int main() {
    int a[] = {2, 5};
    a[1] = a[0] + 7;
    printf("%d %d\n", a[0], a[1]);
    return 0;
}"""
        data = self.record(C, code)
        event = next(e for e in data["events"] if e["line"] == 4)
        before, after = (data["states"][event[k]] for k in ("before", "after"))
        ref = before["frames"][-1]["vars"]["a"]
        self.assertEqual(event["accesses"], {str(ref["ref"]): {"0": "read", "1": "write"}})
        self.assertEqual(after["frames"][-1]["vars"]["a"], ref)
        self.assertEqual(before["heap"][str(ref["ref"])], [2, 5])
        self.assertEqual(after["heap"][str(ref["ref"])], [2, 9])
        self.assertEqual(data["states"][-1]["output"], "2 9\n")

    def test_cpp_vector_bubble_sort_and_atomic_swap(self):
        data = self.record(CPP, BUBBLE, "5\n3 -2 3 0 1")
        self.assertEqual(data["states"][-1]["output"], "-2 0 1 3 3 ")
        comparisons = [e for e in data["events"] if e["first"] and e["line"] == line_of(BUBBLE, "if (")]
        self.assertEqual(len(comparisons), 10)
        swaps = [e for e in data["events"] if e["line"] == line_of(BUBBLE, "std::swap")]
        self.assertTrue(swaps)
        before, after = (data["states"][swaps[0][k]] for k in ("before", "after"))
        key = str(before["frames"][-1]["vars"]["a"]["ref"])
        self.assertEqual(comparisons[0]["accesses"], {key: {"0": "read", "1": "read"}})
        self.assertEqual(swaps[0]["accesses"], {key: {"0": "write", "1": "write"}})
        self.assertEqual(before["heap"][key], [3, -2, 3, 0, 1])
        self.assertEqual(after["heap"][key], [-2, 3, 3, 0, 1])
        self.assertEqual(self.record(CPP, BUBBLE, "1\n-7")["states"][-1]["output"], "-7 ")

    def test_range_loop_traces_each_read_and_does_not_modify_vector(self):
        code = """#include<bits/stdc++.h>
int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::vector<int> a = {4, -2, 7};
    for (auto x : a) {
        if (x < 0) continue;
        x++;
        std::cout << x << " ";
    }
    return 0;
}"""
        data = self.record(CPP, code)
        reads = [e["accesses"] for e in data["events"] if e["kind"] == "loop"]
        self.assertEqual(reads, [{"1": {str(i): "read"}} for i in range(3)])
        self.assertEqual(data["states"][-1]["output"], "5 8 ")
        self.assertEqual(data["states"][-1]["heap"]["1"], [4, -2, 7])
        self.assertNotIn("x", data["states"][-1]["frames"][-1]["vars"])

    def test_long_long_array_parameter_and_read_only_parameter(self):
        code = """void update(long long a[]) { a[0] = 5000000000LL; }
int main() {
    long long a[] = {0};
    update(a);
    printf("%lld", a[0]);
}"""
        self.assertEqual(self.record(C, code)["states"][-1]["output"], "5000000000")
        self.record(C, code.replace("update(long", "update(const long"), status="error")

    def test_signed_division_and_remainder_truncate_toward_zero(self):
        for runtime, header, write in (
            (C, "#include <stdio.h>", r'printf("%d %d %d %d\n", a / b, a % b, 17 / -5, 17 % -5);'),
            (CPP, "#include <iostream>\nusing namespace std;",
             'cout << a / b << " " << a % b << " " << 17 / -5 << " " << 17 % -5 << endl;'),
        ):
            with self.subTest(runtime=runtime):
                code = header + "\nint main() {\n    int a = -17;\n    int b = 5;\n    " + write + "\n    return 0;\n}"
                self.assertEqual(self.record(runtime, code)["states"][-1]["output"], "-3 -2 -3 2\n")

    def test_while_if_else_and_repeated_breakpoint(self):
        code = r"""#include <stdio.h>
int main() {
    int i = 0;
    int sum = 0;
    while (i < 6) {
        if (i % 2 == 0) {
            sum += i;
        } else {
            sum -= i;
        }
        i++;
    }
    printf("%d\n", sum);
    return 0;
}"""
        data = self.record(C, code)
        self.assertEqual(data["states"][-1]["output"], "-3\n")
        visits = [e["line"] for e in data["events"] if e["first"]]
        self.assertEqual([visits.count(line) for line in (6, 7, 9)], [6, 3, 3])

    def test_recursive_integer_function_owns_each_call_frame(self):
        code = r"""#include <stdio.h>
int fact(int n) {
    if (n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}
int main() {
    int n = 5;
    int value = fact(n);
    printf("%d %d\n", value, n);
    return 0;
}"""
        data = self.record(C, code)
        self.assertEqual(data["states"][-1]["output"], "120 5\n")
        deepest = max((s["frames"] for s in data["states"]), key=len)
        calls = [f for f in deepest if f["name"] == "fact"]
        self.assertEqual([f["vars"]["n"] for f in calls], [5, 4, 3, 2, 1])
        ids = [f["id"] for f in calls]
        self.assertEqual(len(set(ids)), 5)
        returns = [e for e in data["events"] if e["kind"] == "return" and e["frame"] in ids]
        self.assertEqual([e["frame"] for e in returns], ids[::-1])
        for event in returns:
            before, after = (data["states"][event[k]]["frames"] for k in ("before", "after"))
            self.assertEqual(before[-1]["id"], event["frame"])
            self.assertEqual(len(after), len(before) - 1)

    def test_unbounded_loops_stop_at_a_replayable_boundary(self):
        code = "int main() {\n    int i = 0;\n    while (1) {\n        i++;\n    }\n    return 0;\n}"
        for runtime in (C, CPP):
            with self.subTest(runtime=runtime):
                data = self.record(runtime, code, status="partial")
                self.assertEqual(data["error"]["kind"], "limit")
                self.assertEqual(len(data["events"]), LIMITS["steps"])
                self.assertEqual(data["events"][-1]["after"], len(data["states"]) - 1)

    def test_input_exhaustion_reports_the_read_not_the_next_statement(self):
        for runtime, code, missing in ((C, C_IO, "&y"), (CPP, CPP_IO, "cin >>")):
            with self.subTest(runtime=runtime):
                data = self.record(runtime, code, "42", status="error")
                self.assertEqual(data["error"]["kind"], "runtime")
                self.assertEqual(data["error"]["line"], line_of(code, missing))
                self.assertEqual(data["states"][-1]["output"], "")

    def test_invalid_indexes_never_wrap_or_commit_the_failed_write(self):
        for runtime in (C, CPP):
            for index in (-1, 2):
                with self.subTest(runtime=runtime, index=index):
                    code = ("int main() {\n    int a[2];\n    a[0] = 7;\n    a[1] = 9;\n"
                            f"    a[{index}] = 4;\n    return 0;\n}}")
                    data = self.record(runtime, code, status="error")
                    self.assertEqual(data["error"]["kind"], "runtime")
                    self.assertEqual(data["error"]["line"], 5)
                    self.assertNotIn(5, [e["line"] for e in data["events"]])
                    self.assertIn([7, 9], data["states"][-1]["heap"].values())

    def test_nonliteral_formats_unknown_calls_and_files_are_rejected_before_execution(self):
        for runtime, statement in (
            (C, "printf(fmt, x);"),
            (C, "scanf(fmt, &x);"),
            (C, 'fopen("demo.txt", "r");'),
            (CPP, 'freopen("demo.txt", "r", stdin);'),
            (CPP, "unknown_function(x);"),
        ):
            with self.subTest(runtime=runtime, statement=statement):
                code = ("int main() {\n    int x = 1;\n    if (0) {\n        " + statement +
                        "\n    }\n    return 0;\n}")
                data = self.record(runtime, code, status="error")
                self.assertIn(data["error"]["kind"], ("unsupported", "syntax"))
                self.assertEqual(data["error"]["line"], 4)
                self.assertFalse(data["events"])

    def test_syntax_error_uses_original_line_after_comments_and_blank_lines(self):
        code = "\n// comment\nint main() {\n    int x = 7;\n\n    int y = ;\n    return 0;\n}"
        for runtime in (C, CPP):
            with self.subTest(runtime=runtime):
                data = self.record(runtime, code, status="error")
                self.assertEqual(data["error"]["kind"], "syntax")
                self.assertEqual(data["error"]["line"], 6)
                self.assertFalse(data["events"])


@override_settings(ROOT_URLCONF="apps.visualization.urls")
class CTraceApiTests(TestCase):
    url = "/visualization/trace/"

    def test_session_owner_csrf_and_original_manifest_for_both_runtimes(self):
        owner = User.objects.create_user("trace-c-owner")
        other = User.objects.create_user("trace-c-other")
        client = Client(enforce_csrf_checks=True)
        stdin = " 12 -5\n"
        for runtime, code in ((C, C_IO), (CPP, CPP_IO)):
            with self.subTest(runtime=runtime):
                payload = {"runtime": runtime, "code": code, "input": stdin, "owner": other.pk}
                client.logout()
                self.assertEqual(client.post(self.url, payload, content_type="application/json").status_code, 403)
                client.force_login(owner)
                self.assertEqual(client.post(self.url, payload, content_type="application/json").status_code, 403)
                request = RequestFactory().get("/")
                token = get_token(request)
                client.cookies[settings.CSRF_COOKIE_NAME] = request.META["CSRF_COOKIE"]
                response = client.post(self.url, payload, content_type="application/json", HTTP_X_CSRFTOKEN=token)
                self.assertEqual(response.status_code, 200, response.content[:200])
                self.assertIn("no-store", response["Cache-Control"])
                data = response.json()
                self.assertEqual(data["owner"], owner.pk)
                self.assertEqual(data["status"], "complete", data["error"])
                self.assertEqual(data["states"][-1]["output"], "7 17\n")
                self.assertEqual(data["manifest"]["runtime"], runtime)
                self.assertEqual(data["manifest"]["code"], hashlib.sha256(code.encode()).hexdigest())
                self.assertEqual(data["manifest"]["input"], hashlib.sha256(stdin.encode()).hexdigest())
                self.assertNotIn("code", data)
                self.assertNotIn("input", data)
