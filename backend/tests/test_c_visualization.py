"""Regression contract for the two mini interpreters. Never compile or run native code here."""
import hashlib
import json

from django.conf import settings
from django.contrib.auth.models import User
from django.middleware.csrf import get_token
from django.test import Client, RequestFactory, SimpleTestCase, TestCase, override_settings

from apps.visualization.interpreter import trace
from apps.visualization.language import LIMITS, SCHEMA
from .macro_examples import TEMPLATE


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


CONTEST_SOLUTION = TEMPLATE + r"""
int main(){
    fastIO;
    if(LOCAL_FILES) {
        freopen("input.txt", "r", stdin);
        freopen("output.txt", "w", stdout);
    }
    ll a, b; cin >> a >> b;
    ll tmp = gcd(a, b);
    cout << tmp << " " << 1LL * (a / tmp) + (b / tmp);


    return 0;
}"""


GRID_BFS = TEMPLATE + r"""int t[100][100] = {0};
int bfs(vector<vector<char>> &a) {
    int r = sz(a), c = sz(a[0]);

    if(a[0][0] == '*') return -1;

    vector<vi> dist(r, vi(c, -1));
    queue<pii> q;

    int dx[] = {1, 0, -1, 0};
    int dy[] = {0, 1, 0, -1};

    q.push({0, 0});
    dist[0][0] = 0;

    while(!q.empty()) {
        auto [i, j] = q.front();
        q.pop();

        if(a[i][j] == 'C') {
            return dist[i][j];
        }

        FOR(k, 0, 3) {
            int x = i + dx[k];
            int y = j + dy[k];

            if(x < 0 || y < 0 || x >= r || y >= c)
                continue;

            if(a[x][y] == '*' || dist[x][y] != -1)
                continue;

            dist[x][y] = dist[i][j] + 1;
            q.push({x, y});
        }
    }

    return -1;
}
int main(){
    fastIO;
    if(LOCAL_FILES) {
        freopen("input.txt", "r", stdin);
        freopen("output.txt", "w", stdout);
    }
    int r, c; cin >> r >> c;
    vector<vector<char>> a(r, vector<char>(c));
    for(int i = 0;i<r;i++) {
        for(int j = 0;j<c;j++) {
            cin >> a[i][j];
        }
    }
    cout << bfs(a) << nl;


    return 0;
}"""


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

    def test_competition_template_gcd_and_original_breakpoints(self):
        code = CONTEST_SOLUTION
        for stdin, result in (("12 18", "6 5"), ("-14 21", "7 1"), ("0 8", "8 1"),
                              ("10000000000 35000000000", "5000000000 9")):
            data = self.record(CPP, code, stdin)
            self.assertEqual(data["states"][-1]["output"], result)
            events = data["events"]
            self.assertEqual([e["line"] for e in events], [51, 52, 56, 56, 57, 58, 61])
            self.assertEqual(data["states"][5]["frames"][-1]["vars"]["tmp"], int(result.split()[0]))
            self.assertEqual(data["manifest"]["code"], hashlib.sha256(code.encode()).hexdigest())
        for stdin, line in (("0 0", 58), ("1", 56)):
            data = self.record(CPP, code, stdin, status="error")
            self.assertEqual((data["error"]["kind"], data["error"]["line"]), ("runtime", line))
            self.assertEqual(data["states"][-1]["output"], "")

    def test_file_redirect_is_never_executed(self):
        for condition in ("1", "a"):
            code = CONTEST_SOLUTION.replace("if(LOCAL_FILES)", f"if({condition})")
            data = self.record(CPP, code, status="error")
            self.assertEqual(data["error"]["line"], 53)
            self.assertIn("freopen", data["error"]["message"])
            self.assertEqual(data["events"], [])

    def test_referenced_helpers_are_not_skipped(self):
        code = CONTEST_SOLUTION.replace("ll tmp =", "print(a); ll tmp =")
        data = self.record(CPP, code, "6 4", status="error")
        self.assertEqual(data["error"]["kind"], "unsupported")
        self.assertEqual(data["error"]["line"], line_of(code, "print(a);"))
        code = TEMPLATE + "int main(){int x=0; maximize(x,1);}"
        data = self.record(CPP, code.replace("res = val;", "unknown(val);"), status="error")
        self.assertEqual(data["error"]["kind"], "unsupported")
        self.assertFalse(data["events"])
        code = "int gcd(int a, int b){return a+b;} int main(){cout << gcd(6,4);}"
        data = self.record(CPP, code)
        self.assertEqual(data["states"][-1]["output"], "10")
        self.assertIn("call", [event["kind"] for event in data["events"]])

    def test_contest_template_reference_helpers(self):
        code = TEMPLATE + r"""int main() {
    fastIO;
    vi a = {2, 4};
    int i = 0;
    maximize(a[i++], 9);
    minimize(a[1], 2);
    for(auto& x : a) x += 1;
    forin(x,a) cout << x << " ";
    ll b = 5000000000LL;
    minimize(b, 4000000000LL);
    debug(b);
    vc text = {'O', 'K'};
    print(text);
}"""
        data = self.record(CPP, code)
        self.assertEqual(data["states"][-1]["output"], "10 3 b = 4000000000\nO K ")
        self.assertEqual(data["states"][-1]["frames"][-1]["vars"]["i"], 1)
        self.assertEqual(sum(e["kind"] == "call" for e in data["events"]), 4)

    def test_character_promotion_and_pair_members(self):
        code = TEMPLATE + r"""int main() {
    char ch = 'A';
    ch++;
    pii p;
    cin >> p.fi >> p.se;
    p.se += 2;
    vector<pll> v;
    v.eb(5000000000LL, p.fi);
    v[0].fi++;
    ull m = 1ULL << 34;
    cout << ch << " " << p.se << " " << v[0].fi << " " << m;
}"""
        data = self.record(CPP, code, "3 4")
        self.assertEqual(data["states"][-1]["output"], "B 6 5000000001 17179869184")

    def test_macro_ranges_and_local_scope(self):
        code = TEMPLATE + r"""int main() {
    vi a;
    int x;
    while(cin >> x) a.pb(x);
    sort(all(a));
    int i = 42;
    FOR(i,0,sz(a)-1) cout << a[i] << " ";
    debug(i);
    cout << lower_bound(all(a), 4) - a.begin() << " ";
    cout << accumulate(all(a), 0) << nl;
    deque<int> d;
    d.pf(a.back());
    cout << d.front();
}"""
        data = self.record(CPP, code, "9 -1 4\n4")
        self.assertEqual(data["states"][-1]["output"], "-1 4 4 9 i = 42\n1 16\n9")

    def test_bad_ranges_references_and_limits_are_replayable(self):
        for expr in ("sort(a.begin(), b.end())", "a.erase(a.end())", "cout << *a.end()",
                     "a.resize(1000000000)", "sort(a.end(), a.begin())", "cout << __builtin_clz(0)",
                     "for (const auto& x : a) x = 2", "a.insert(a.begin(), -1, 3)",
                     "const vi c = {1}; sort(all(c))", "cout << a[0].first"):
            with self.subTest(expr=expr):
                code = TEMPLATE + "int main(){vi a = {1,2}, b = {3};\n" + expr + ";\n}"
                limit = "1000000000" in expr
                data = self.record(CPP, code, status="partial" if limit else "error")
                self.assertEqual(data["error"]["line"], line_of(code, expr))
                self.assertEqual(data["states"][-1]["heap"]["1"], [1, 2])

    def test_captured_variable_is_lexical_and_recursion_is_bounded(self):
        code = TEMPLATE + """int main(){
    int n=7;
    auto add=[&](int x){return n+x;};
    function<int(int)> recur=[&](int n){return n==0 ? add(n) : recur(n-1)+1;};
    cout << recur(3);
}"""
        self.assertEqual(self.record(CPP, code)["states"][-1]["output"], "10")
        self.record(CPP, code.replace("recur(3)", "recur(50)"), status="partial")
        self.record(CPP, code.replace("add=[&]", "add=[]"), status="error")

    def test_catalog_macro_regressions(self):
        from .check_macro_solutions import contest_source, inputs, simulate
        for i in (5, 35, 41, 42, 52, 75, 77, 83, 84, 92, 119, 125):
            values = inputs(i)[0]
            with self.subTest(lesson=i):
                data = self.record(CPP, contest_source(i), " ".join(map(str, values)))
                self.assertEqual(data["states"][-1]["output"].split(), simulate(i, values)["result"].split())
                if i in (42, 83, 84):
                    self.assertTrue(data["manifest"]["compact_steps"])
                    self.assertTrue(any(e.get("grouped") for e in data["events"]))
                    self.assertLessEqual(len(data["events"]), LIMITS["steps"])
                    self.assertEqual(sum(e["kind"] == "call" for e in data["events"]) + 1,
                                     sum(e["kind"] == "return" for e in data["events"]))

    def test_stringizing_pasting_continuations_and_comments(self):
        code = r"""#define X 7
#define CAT(a,b) a ## b
#define SHOW(x) cout << #x << " = " \
                       << (x) << '\n'
#define TEXT(x) #x
int main() {
    int CAT(item,1) = 2;
    SHOW(X + /* strip */ item1);
    SHOW(
        X+item1);
    cout << TEXT("a\\b") << "#not a directive";
}"""
        for newline in ("\n", "\r\n"):
            data = self.record(CPP, code.replace("\n", newline))
            self.assertEqual(data["states"][-1]["output"],
                             'X + item1 = 9\nX+item1 = 9\n"a\\\\b"#not a directive')
            self.assertEqual([e["line"] for e in data["events"] if e["kind"] == "print"], [8, 9, 11])

    def test_nested_stringizing_preserves_spacing_at_the_use_site(self):
        code = r"""#define STR(x) #x
#define INNER(x) STR(x)
#define OUTER(x) INNER(1 + x)
#define FOUR 4
int main(){
    cout << OUTER(3) << " " << INNER(2 + FOUR) << " " << INNER(1+FOUR);
}"""
        self.assertEqual(self.record(CPP, code)["states"][-1]["output"], "1 + 3 2 + 4 1+4")

    def test_grid_bfs_template(self):
        for stdin, answer in (("1 1\nC", 0), ("1 2\n*C", -1), ("2 2\n.*\n*C", -1),
                              ("3 4\n..*.\n*...\n.**C", 5), ("2 3\n. * C\n. . .", 4),
                              ("2 3\n...\n...", -1)):
            with self.subTest(stdin=stdin):
                data = self.record(CPP, GRID_BFS, stdin)
                self.assertEqual(data["states"][-1]["output"], str(answer) + "\n")
                self.assertFalse(data["manifest"]["compact_grid"])
                self.assertNotIn(49, data["lines"])
        data = self.record(CPP, GRID_BFS, "2 2\n..\n.C")
        pops = [e for e in data["events"] if e.get("coordinate", {}).get("action") == "pop"]
        self.assertEqual([(e["coordinate"]["row"], e["coordinate"]["column"]) for e in pops],
                         [(0, 0), (1, 0), (0, 1), (1, 1)])
        self.assertEqual(pops[0]["line"], line_of(GRID_BFS, "q.pop()"))
        before = data["states"][pops[0]["before"]]
        self.assertEqual(before["heap"][str(pops[0]["coordinate"]["queue"])], ["(0, 0)"])
        self.assertEqual(before["frames"][-1]["vars"]["a"], before["frames"][-2]["vars"]["a"])
        self.assertIn("dist[1][1] = 2", [e["label"] for e in data["events"]])

    def test_grid_bfs_compacts_and_keeps_bounds(self):
        data = self.record(CPP, GRID_BFS, "10 10\n" + "..........\n"*9 + ".........C")
        self.assertEqual(data["states"][-1]["output"], "18\n")
        self.assertTrue(data["manifest"]["compact_grid"])
        self.assertLessEqual(len(data["events"]), LIMITS["steps"])
        self.assertEqual(sum(e.get("loops", 0) for e in data["events"]), 110 + 100 + 99*4)
        self.assertEqual(sum("coordinate" in e for e in data["events"]), 200)
        for stdin, fragment in (("0 1", "c = sz"), ("1 0", "if(a[0][0]"), ("2 3\n..\n...", "cin >> a[i]")):
            failure = self.record(CPP, GRID_BFS, stdin, status="error")
            self.assertEqual(failure["error"]["line"], line_of(GRID_BFS, fragment))
        used = GRID_BFS.replace("fastIO;", "fastIO; t[0][0] = 1;")
        self.assertEqual(self.record(CPP, used, status="error")["error"]["kind"], "limit")

    def test_nested_template_closers_grid_copy_and_char_stream(self):
        code = """#include <bits/stdc++.h>
void f(std::vector<std::vector<char>> b){ b[0][0]='X'; }
int main(){
    std::vector<std::vector<char> > a(1, std::vector<char>(2));
    std::cin >> a[0][0] >> a[0][1];
    std::queue<std::pair<int,int>> q;
    q.push({4, 2});
    auto [x,y]=q.front();
    f(a);
    std::cout << a[0][0] << a[0][1] << a[0].size() << (x >> y);
}"""
        self.assertEqual(self.record(CPP, code, "AB")["states"][-1]["output"], "AB21")
        self.record(CPP, code.replace("q.push({4, 2});", ""), "AB", status="error")
        self.record(CPP, code.replace("{4, 2}", "{4}"), "AB", status="error")
        self.record(CPP, code.replace("char>> b", "char>>& b").replace("void f(std", "void f(const std"),
                    "AB", status="error")

    def test_common_macro_uses_including_bit_operations(self):
        code = CONTEST_SOLUTION.split("int main()")[0] + r"""int main(){
    vl a;
    FOR(i,1,3) a.eb(5000000000LL + i);
    ll sum = 0;
    FORD(j,sz(a)-1,0) sum += a[j];
    debug(sum);
    debug(INF);
    int x = set_on(1, 3);
    debug(bitcnt(x));
    cout << bit(x, 3) << " " << set_off(x, 0) << nl;
}"""
        data = self.record(CPP, code)
        self.assertEqual(data["states"][-1]["output"],
                         "sum = 15000000006\nINF = 1061109567\nbitcnt(x) = 2\n1 8\n")
        bad = self.record(CPP, code.replace("set_on(1, 3)", "set_on(1, 999999)"), status="error")
        self.assertEqual(bad["error"]["kind"], "runtime")

    def test_story_operations_belong_to_the_evaluating_frame(self):
        data = self.record(CPP, CONTEST_SOLUTION, "12 18")
        result = data["events"][-3]["operations"]
        self.assertEqual(result, [{"op": "gcd", "a": 12, "b": 18, "value": 6}])
        self.assertEqual([op["value"] for op in data["events"][-2]["operations"]], [2, 2, 3, 5])
        self.assertFalse(data["events"][1]["condition"])
        code = "int f(int x){return x*2;} int main(){int x=(1+2)+f(3); if(0 && f(4)) x++;}"
        data = self.record(CPP, code)
        self.assertEqual([e["kind"] for e in data["events"]], ["call", "return", "declare", "branch"])
        self.assertEqual([op["value"] for e in data["events"] for op in e.get("operations", [])], [6, 3, 9])

    def test_queue_stack_and_matrix_trace(self):
        code = """#include <stack>
#include <queue>
int main(){
    std::queue<int> q;
    std::stack<long long> s;
    int dp[2][2] = {{2,3},{4}};
    dp[1][1] = dp[0][1] + dp[1][0];
    q.push(4); q.push(7); s.push(4); s.push(7);
    q.pop(); s.pop();
    cout << q.front() << s.top() << dp[1][1];
}"""
        data = self.record(CPP, code)
        self.assertEqual(data["states"][-1]["output"], "747")
        self.assertEqual([next(iter(e["structures"].values())) for e in data["events"][:3]],
                         ["queue", "stack", "matrix"])
        event = data["events"][3]
        self.assertEqual(len(event["reads"]), 2)
        self.assertEqual([x["op"] for e in data["events"] for x in e.get("operations", [])],
                         ["+", "append", "append", "append", "append", "pop", "pop"])
        for stmt in ("q.pop(); q.pop();", "s.front();", "dp[1][2]=1;", "dp[-1][1]=1;"):
            self.record(CPP, code.replace("cout <<", stmt + " cout <<"), status="error")
        big = self.record(CPP, "int main(){int a[999999][999999];}", status="error")
        self.assertEqual(big["error"]["kind"], "limit")

    def test_python_branch_and_swap_details(self):
        code = "a = [4,2]\nif a[0] > a[1]:\n    a[0], a[1] = a[1], a[0]"
        events = trace(code)["events"]
        self.assertEqual(events[1]["comparisons"], 1)
        self.assertTrue(events[1]["condition"])
        self.assertEqual(events[2]["swaps"], 1)
        self.assertEqual(events[2]["accesses"]["1"], {"0": "write", "1": "write"})
        self.assertEqual(set(events[2]["reads"]["1"]), {"0", "1"})

    def test_numeric_functions_and_stream_configuration(self):
        code = """#include <numeric>
#include <iostream>
int main() {
    std::ios::sync_with_stdio(false), std::cin.tie(nullptr), std::cout.tie(NULL);
    std::cout << std::gcd(48,18) << " " << std::lcm(0,5) << " " << __gcd(12,18);
}"""
        self.assertEqual(self.record(CPP, code)["states"][-1]["output"], "6 0 6")
        signed = code.replace("48,18", "-12,-18").replace("__gcd(12,18)", "__gcd(12,-18)")
        self.assertEqual(self.record(CPP, signed)["states"][-1]["output"], "6 0 -6")
        self.record(CPP, code.replace("48,18", "48"), status="error")
        self.record(CPP, code.replace("std::cin.tie(nullptr)", "foo()"), status="error")

    def test_invalid_macros_stop_before_recording(self):
        for source, line, kind in (
            ("#define A B\n#define B A\nint main(){int x = A;}", 3, "unsupported"),
            ("#define A(x) x\nint main(){int x = A(1,2);}", 2, "syntax"),
            ("#define CAT(a,b) a##\nint main(){}", 1, "syntax"),
            ("#define BAD(x) #y\nint main(){}", 1, "syntax"),
            ("#define CAT(a,b) a##b\nint main(){int x=CAT(+,*);}", 2, "unsupported"),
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
            (CPP, 'fopen("demo.txt", "r");'),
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

    def test_grid_coordinates_and_tiles_survive_json_response(self):
        client = Client()
        client.force_login(User.objects.create_user("trace-grid"))
        payload = {"runtime": CPP, "code": GRID_BFS, "input": "4 5\n..*..\n*...*\n..*..\n.***C"}
        response = client.post(self.url, payload, content_type="application/json")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["states"][-1]["output"], "7\n")
        self.assertTrue(data["manifest"]["compact_grid"])
        first = next(e for e in data["events"] if e.get("coordinate"))
        state = data["states"][first["after"]]
        self.assertEqual(state["heap"][str(first["coordinate"]["queue"])], ["(0, 0)"])
        grid = state["frames"][-1]["vars"]["a"]["ref"]
        row = state["heap"][str(grid)][0]["ref"]
        self.assertEqual(state["heap"][str(row)], list("..*.."))

    def test_session_owner_csrf_and_original_manifest_for_both_runtimes(self):
        owner = User.objects.create_user("trace-c-owner")
        other = User.objects.create_user("trace-c-other")
        client = Client(enforce_csrf_checks=True)
        stdin = " 12 -5\n"
        for runtime, code, expected in ((C, C_IO, "7 17\n"), (CPP, CPP_IO, "7 17\n"),
                                        (CPP, CONTEST_SOLUTION, "1 7")):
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
                self.assertEqual(data["states"][-1]["output"], expected)
                self.assertEqual(data["manifest"]["runtime"], runtime)
                self.assertEqual(data["manifest"]["code"], hashlib.sha256(code.encode()).hexdigest())
                self.assertEqual(data["manifest"]["input"], hashlib.sha256(stdin.encode()).hexdigest())
                self.assertNotIn("code", data)
                self.assertNotIn("input", data)
