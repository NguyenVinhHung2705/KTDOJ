"""Graph, tree and dynamic programming examples for the trace viewer."""

from textwrap import dedent


SPECS = {}


def _add(idx, sample, edge, rule, intro, time, space, check, py, cpp):
    def valid(a):
        return (isinstance(a, list) and 1 <= len(a) <= 24
                and all(type(x) is int and -999 <= x <= 999 for x in a)
                and check(a))

    SPECS[idx] = dict(sample=sample, edge=edge, rule=rule, intro=intro,
                      time=time, space=space, valid=valid,
                      py=dedent(py).strip(), cpp=dedent(cpp).strip())


def _graph(directed=False, weights=None, limit=8):
    width = 3 if weights else 2
    fields = "u, v, w" if weights else "u, v"
    kind = "có hướng" if directed else "vô hướng"
    rule = (f"[n, {fields}, …] gồm 1 ≤ n ≤ {limit} đỉnh và các cạnh {kind}, "
            "0 ≤ u, v < n. Tối đa 24 số.")
    if weights:
        rule += f" {weights[0]} ≤ w ≤ {weights[1]}."

    def check(a):
        return (1 <= a[0] <= limit and (len(a) - 1) % width == 0
                and all(0 <= a[i] < a[0] and 0 <= a[i + 1] < a[0]
                        and (not weights or weights[0] <= a[i + 2] <= weights[1])
                        for i in range(1, len(a), width)))

    return rule, check


def _adj(directed=False, weighted=False, indexed=False, offset=1):
    width = 3 if weighted else 2
    fields = "u, v, w" if weighted else "u, v"
    extra = ", w" if weighted else ", i" if indexed else ""
    kind = "pair<int,int>" if extra else "int"
    weight = ", w = a[i+2]" if weighted else ""
    py = f"""
n = a[0]
g = [[] for _ in range(n)]
for i in range({offset}, len(a), {width}):
    {fields} = a[i:i+{width}]  #@read Đọc dữ liệu của cạnh
"""
    cpp = f"""
int n = a[0];
vector<vector<{kind}>> g(n);
for (int i = {offset}; i < (int)a.size(); i += {width}) {{
    int u = a[i], v = a[i+1]{weight}; //@read
"""
    for u, v in (("u", "v"), ("v", "u")):
        item = v + extra
        py_item = f"({item})" if extra else v
        cpp_item = "{" + item + "}" if extra else v
        py += f"    g[{u}].append({py_item})"
        cpp += f"    g[{u}].push_back({cpp_item});"
        if u == "u":
            py += "  #@link Thêm cạnh vào danh sách kề"
            cpp += " //@link"
        py += "\n"
        cpp += "\n"
        if directed:
            break
    return py, cpp + "}\n"


_plain, _plain_ok = _graph()
_digraph, _directed_ok = _graph(True)
_cost, _cost_ok = _graph(True, (0, 999))
_signed, _signed_ok = _graph(True, (-999, 999))
_ug, _uc = _adj()
_dg, _dc = _adj(True)
_wg, _wc = _adj(True, True)
_ig, _ic = _adj(indexed=True)
_road = [5, 0,1,2, 0,2,5, 1,2,1, 1,3,4, 2,4,3, 3,4,2]
_walk = [6, 0,1, 0,2, 1,3, 1,4, 2,4, 4,5]
_split = [5, 0,1, 2,3]

# 75. The largest possible decrease of the vertex index gap bounds one step.
_astar, _astar_ok = _graph(True, (1, 999))
_add(75, _road.copy(), [3, 0,1,4], _astar,
     "A* tìm chi phí nhỏ nhất từ 0 đến n−1, in −1 nếu không tới được. "
     "Lấy số bước tối thiểu theo chênh lệch chỉ số nhân trọng số nhỏ nhất để ước lượng phần còn lại.",
     "O(V + E log(E+2))", "O(V + E)", _astar_ok, _wg + """
import heapq
jump, unit = 1, 999
for i in range(1, len(a), 3):
    jump = max(jump, abs(a[i] - a[i+1]))  #@jump Đo bước nhảy chỉ số lớn nhất
    unit = min(unit, a[i+2])
goal = n - 1
h = [((goal-v+jump-1)//jump)*unit for v in range(n)]
dist = [1000000] * n
dist[0] = 0
heap = [(h[0], 0, 0)]
while heap:
    f, d, u = heapq.heappop(heap)  #@pick Lấy đỉnh có tổng chi phí dự đoán nhỏ nhất
    if d != dist[u]:
        continue
    if u == goal:  #@goal Kiểm tra đã chốt được đích chưa
        break
    for v, w in g[u]:
        if d + w < dist[v]:  #@relax Thử cải thiện đường đến đỉnh kề
            dist[v] = d + w
            heapq.heappush(heap, (dist[v]+h[v], dist[v], v))  #@push Ưu tiên theo chi phí thật cộng ước lượng
print(dist[goal] if dist[goal] < 1000000 else -1)  #@out In chi phí đến đích
""", _wc + r"""
int jump = 1, unit = 999;
for (int i = 1; i < (int)a.size(); i += 3) {
    jump = max(jump, abs(a[i]-a[i+1])); //@jump
    unit = min(unit, a[i+2]);
}
int goal = n-1;
vector<int> h(n), dist(n, 1000000);
for (int v = 0; v < n; ++v) h[v] = ((goal-v+jump-1)/jump)*unit;
dist[0] = 0;
using State = tuple<int,int,int>;
priority_queue<State,vector<State>,greater<State>> heap;
heap.emplace(h[0], 0, 0);
while (!heap.empty()) {
    auto [f,d,u] = heap.top(); heap.pop(); //@pick
    if (d != dist[u]) continue;
    if (u == goal) break; //@goal
    for (auto [v,w] : g[u]) {
        if (d+w < dist[v]) { //@relax
            dist[v] = d+w;
            heap.emplace(dist[v]+h[v], dist[v], v); //@push
        }
    }
}
cout << (dist[goal] < 1000000 ? dist[goal] : -1) << '\n'; //@out
""")

_add(76, [4, 0,1,3, 1,2,2, 0,2,8, 2,3,1, 3,0,4], [2, 0,1,7, 0,1,0],
     _cost, "Floyd–Warshall lần lượt cho phép đi qua từng đỉnh trung gian. "
     "In ma trận khoảng cách theo hàng, dùng −1 cho cặp không có đường đi.",
     "O(V³ + E)", "O(V²)", _cost_ok, """
n = a[0]
dp = [[1000000] * n for _ in range(n)]
for u in range(n):
    dp[u][u] = 0  #@self Chi phí đứng yên bằng 0
for i in range(1, len(a), 3):
    u, v, w = a[i:i+3]
    dp[u][v] = min(dp[u][v], w)  #@edge Giữ cạnh trực tiếp rẻ nhất
for k in range(n):
    for u in range(n):  #@via Cho phép đi qua đỉnh k
        for v in range(n):
            via = dp[u][k] + dp[k][v]  #@path Ghép hai đoạn đường qua k
            if via < dp[u][v]:
                dp[u][v] = via  #@save Ghi nhận đường đi ngắn hơn
for row in dp:
    print(*(d if d < 1000000 else -1 for d in row))  #@out In một hàng khoảng cách
""", r"""
int n = a[0];
vector<vector<int>> dp(n, vector<int>(n, 1000000));
for (int u = 0; u < n; ++u) dp[u][u] = 0; //@self
for (int i = 1; i < (int)a.size(); i += 3) {
    int u = a[i], v = a[i+1], w = a[i+2];
    dp[u][v] = min(dp[u][v], w); //@edge
}
for (int k = 0; k < n; ++k) {
    for (int u = 0; u < n; ++u) { //@via
        for (int v = 0; v < n; ++v) {
            int via = dp[u][k] + dp[k][v]; //@path
            if (via < dp[u][v]) dp[u][v] = via; //@save
        }
    }
}
for (auto &row : dp) {
    for (int d : row) cout << (d < 1000000 ? d : -1) << ' '; //@out
    cout << '\n';
}
""")

_dist_py = """
print(*(d if d < 1000000 else -1 for d in dist))  #@out In khoảng cách theo thứ tự đỉnh
"""
_dist_cpp = r"""
for (int d : dist) cout << (d < 1000000 ? d : -1) << ' '; //@out
cout << '\n';
"""
_binary, _binary_ok = _graph(True, (0, 1))
_add(77, [5, 0,1,1, 0,2,0, 2,1,0, 1,3,1, 3,4,0], [3, 0,1,0, 1,0,0],
     _binary, "0–1 BFS ưu tiên cạnh 0 ở đầu hàng đợi hai đầu. In khoảng cách từ 0, "
     "dùng −1 cho đỉnh không tới được.", "O(V + E)", "O(V + E)", _binary_ok,
     _wg + """
from collections import deque
dist = [1000000] * n
dist[0] = 0
q = deque([(0, 0)])
while q:
    d, u = q.popleft()  #@pop Lấy trạng thái đầu hàng đợi
    if d != dist[u]:
        continue
    for v, w in g[u]:
        if d + w < dist[v]:  #@try_edge Kiểm tra đường qua u
            dist[v] = d + w  #@relax Hạ khoảng cách đến v
            if w == 0:
                q.appendleft((dist[v], v))  #@front Cạnh 0 giữ nguyên mức chi phí
            else:
                q.append((dist[v], v))  #@back Cạnh 1 chuyển sang mức tiếp theo
""" + _dist_py, _wc + r"""
vector<int> dist(n, 1000000);
dist[0] = 0;
deque<pair<int,int>> q{{0,0}};
while (!q.empty()) {
    auto [d,u] = q.front(); q.pop_front(); //@pop
    if (d != dist[u]) continue;
    for (auto [v,w] : g[u]) {
        if (d+w < dist[v]) { //@try_edge
            dist[v] = d+w; //@relax
            if (w == 0) {
                q.emplace_front(dist[v], v); //@front
            } else {
                q.emplace_back(dist[v], v); //@back
            }
        }
    }
}
""" + _dist_cpp)

_order_py = """
print(*order)  #@out In thứ tự các đỉnh
"""
_order_cpp = r"""
for (int u : order) cout << u << ' '; //@out
cout << '\n';
"""
_add(78, _walk.copy(), _split.copy(), _plain,
     "BFS duyệt theo từng lớp từ 0. In thứ tự thăm các đỉnh tới được, xét cạnh theo thứ tự nhập.",
     "O(V + E)", "O(V + E)", _plain_ok, _ug + """
seen = [False] * n
seen[0] = True
order = [0]
head = 0
while head < len(order):
    u = order[head]  #@take Lấy đỉnh đầu hàng đợi
    head += 1
    for v in g[u]:
        if not seen[v]:  #@check Kiểm tra đỉnh kề chưa thăm
            seen[v] = True
            order.append(v)  #@queue Đưa đỉnh mới vào cuối hàng đợi
""" + _order_py, _uc + r"""
vector<bool> seen(n);
seen[0] = true;
vector<int> order{0};
int head = 0;
while (head < (int)order.size()) {
    int u = order[head]; //@take
    ++head;
    for (int v : g[u]) {
        if (!seen[v]) { //@check
            seen[v] = true;
            order.push_back(v); //@queue
        }
    }
}
""" + _order_cpp)

_add(79, _walk.copy(), [4, 0,1, 1,2, 2,0], _plain,
     "DFS đi sâu hết từng nhánh trước khi quay lui. In thứ tự thăm từ 0, xét cạnh theo thứ tự nhập.",
     "O(V + E)", "O(V + E)", _plain_ok, _ug + """
seen = [False] * n
order = []
def dfs(u):
    seen[u] = True  #@mark Đánh dấu đỉnh khi vào nhánh
    order.append(u)  #@visit Ghi thứ tự thăm
    for v in g[u]:
        if not seen[v]:  #@check Bỏ qua đỉnh đã thăm
            dfs(v)  #@dive Đi sâu vào nhánh mới
dfs(0)
""" + _order_py, _uc + r"""
vector<bool> seen(n);
vector<int> order;
function<void(int)> dfs = [&](int u) {
    seen[u] = true; //@mark
    order.push_back(u); //@visit
    for (int v : g[u]) {
        if (!seen[v]) { //@check
            dfs(v); //@dive
        }
    }
};
dfs(0);
""" + _order_cpp)

_add(80, _road.copy(), [4, 0,1,0, 1,2,0], _cost,
     "Dijkstra luôn chọn đỉnh có khoảng cách tạm thời nhỏ nhất. In khoảng cách từ 0, "
     "dùng −1 cho đỉnh không tới được.", "O(V + E log(E+2))", "O(V + E)", _cost_ok,
     _wg + """
import heapq
dist = [1000000] * n
dist[0] = 0
heap = [(0, 0)]
while heap:
    d, u = heapq.heappop(heap)  #@pick Chọn khoảng cách nhỏ nhất
    if d != dist[u]:  #@stale Bỏ bản ghi đã lỗi thời
        continue
    for v, w in g[u]:
        if d + w < dist[v]:  #@test Thử đi qua cạnh từ u đến v
            dist[v] = d + w  #@relax Cập nhật khoảng cách
            heapq.heappush(heap, (dist[v], v))  #@push Lưu ứng viên mới
""" + _dist_py, _wc + r"""
vector<int> dist(n, 1000000);
dist[0] = 0;
using State = pair<int,int>;
priority_queue<State,vector<State>,greater<State>> heap;
heap.emplace(0,0);
while (!heap.empty()) {
    auto [d,u] = heap.top(); heap.pop(); //@pick
    if (d != dist[u]) continue; //@stale
    for (auto [v,w] : g[u]) {
        if (d+w < dist[v]) { //@test
            dist[v] = d+w; //@relax
            heap.emplace(dist[v], v); //@push
        }
    }
}
""" + _dist_cpp)

_add(81, [6, 0,2, 1,2, 1,3, 2,4, 3,4, 4,5], [3, 0,1, 1,2, 2,1],
     _digraph, "Kahn xếp các đỉnh hết phụ thuộc vào hàng đợi. In thứ tự tô pô hoặc −1 nếu có chu trình.",
     "O(V + E)", "O(V + E)", _directed_ok, _dg + """
degree = [0] * n
for u in range(n):
    for v in g[u]:
        degree[v] += 1  #@count Đếm số cạnh đi vào v
order = [u for u in range(n) if degree[u] == 0]
head = 0
while head < len(order):
    u = order[head]  #@take Chọn đỉnh đã hết phụ thuộc
    head += 1
    for v in g[u]:
        degree[v] -= 1  #@remove Loại cạnh ra khỏi u
        if degree[v] == 0:
            order.append(v)  #@ready Đưa đỉnh vừa sẵn sàng vào hàng đợi
if len(order) < n:  #@cycle Các đỉnh còn lại bị chặn bởi chu trình
    order = [-1]
""" + _order_py, _dc + r"""
vector<int> degree(n), order;
for (int u = 0; u < n; ++u)
    for (int v : g[u]) ++degree[v]; //@count
for (int u = 0; u < n; ++u) if (!degree[u]) order.push_back(u);
int head = 0;
while (head < (int)order.size()) {
    int u = order[head]; //@take
    ++head;
    for (int v : g[u]) {
        --degree[v]; //@remove
        if (degree[v] == 0) order.push_back(v); //@ready
    }
}
if ((int)order.size() < n) order = {-1}; //@cycle
""" + _order_cpp)

# 82 and 89 share the last-pass test. Zero initial labels simulate a super-source.
_bellman_py = """
negative = False
for step in range(n):
    changed = False  #@pass_start Bắt đầu lượt quét cạnh
    for i in range(1, len(a), 3):
        u, v, w = a[i:i+3]
        if dist[u] != 1000000 and dist[u] + w < dist[v]:  #@test Thử rút ngắn đường qua u
            dist[v] = dist[u] + w  #@relax Ghi chi phí nhỏ hơn
            changed = True
    if not changed:  #@stop Dừng sớm khi mọi khoảng cách đã ổn định
        break
    if step == n - 1:
        negative = True  #@cycle Lượt thứ n vẫn cải thiện nên có chu trình âm
"""
_bellman_cpp = r"""
bool negative = false;
for (int step = 0; step < n; ++step) {
    bool changed = false; //@pass_start
    for (int i = 1; i < (int)a.size(); i += 3) {
        int u = a[i], v = a[i+1], w = a[i+2];
        if (dist[u] != 1000000 && dist[u]+w < dist[v]) { //@test
            dist[v] = dist[u]+w; //@relax
            changed = true;
        }
    }
    if (!changed) break; //@stop
    if (step == n-1) negative = true; //@cycle
}
"""
_add(82, [5, 0,1,5, 0,2,3, 2,1,-2, 1,3,2, 2,3,8], [3, 0,1,1, 1,2,-4, 2,1,2],
     _signed, "Bellman–Ford quét các cạnh để tìm khoảng cách từ 0 kể cả khi có cạnh âm. "
     "In 1000000 tại đỉnh không tới được. Nếu từ 0 đến được chu trình âm, chỉ in −1000000.",
     "O(V(E+1))", "O(V)", _signed_ok, """
n = a[0]
dist = [1000000] * n
dist[0] = 0
""" + _bellman_py + """
result = [-1000000] if negative else dist
print(*result)  #@out In các khoảng cách hoặc tín hiệu chu trình âm
""", r"""
int n = a[0];
vector<int> dist(n, 1000000);
dist[0] = 0;
""" + _bellman_cpp + r"""
if (negative) dist = {-1000000};
for (int d : dist) cout << d << ' '; //@out
cout << '\n';
""")

_flow_rule, _capacity_ok = _graph(True, (0, 999))
_flow_rule = _flow_rule.replace("1 ≤ n", "2 ≤ n") + " w là sức chứa."
_network = [5, 0,1,6, 0,2,4, 1,2,2, 1,3,4, 2,3,3, 2,4,3, 3,4,7]
_flow_py = """
n = a[0]
s, t = 0, n-1
cap = [[0] * n for _ in range(n)]
for i in range(1, len(a), 3):
    u, v, w = a[i:i+3]
    cap[u][v] += w  #@capacity Cộng sức chứa các cạnh cùng chiều
flow = 0
"""
_flow_cpp = r"""
int n = a[0], s = 0, t = n-1;
vector<vector<int>> cap(n, vector<int>(n));
for (int i = 1; i < (int)a.size(); i += 3) {
    int u = a[i], v = a[i+1], w = a[i+2];
    cap[u][v] += w; //@capacity
}
int flow = 0;
"""
_flow_end = "print(flow)  #@out In giá trị luồng cực đại\n"
_flow_end_c = "cout << flow << '\\n'; //@out\n"

_add(83, _network.copy(), [3, 0,1,7, 2,1,5], _flow_rule,
     "Edmonds–Karp dùng BFS tìm đường tăng ít cạnh nhất trong mạng dư. "
     "In luồng cực đại từ 0 đến n−1. Mỗi lần BFS quét ma trận sức chứa.",
     "O(V² + V³E)", "O(V²)", lambda a: a[0] >= 2 and _capacity_ok(a),
     _flow_py + """
while True:
    parent = [-1] * n  #@search Tìm đường tăng mới bằng BFS
    parent[s] = s
    q = [s]
    for u in q:
        for v in range(n):
            if parent[v] == -1 and cap[u][v] > 0:  #@residual Chỉ đi theo cạnh còn sức chứa
                parent[v] = u  #@parent Lưu đỉnh trước để lần ngược đường
                q.append(v)
        if parent[t] != -1:
            break
    if parent[t] == -1:  #@stop Không còn đường tăng thì luồng đã cực đại
        break
    delta = 1000000
    v = t
    while v != s:
        u = parent[v]
        delta = min(delta, cap[u][v])  #@limit Chọn sức chứa nhỏ nhất trên đường
        v = u
    v = t
    while v != s:
        u = parent[v]
        cap[u][v] -= delta  #@send Giảm sức chứa chiều thuận
        cap[v][u] += delta  #@undo Cho phép hoàn lại luồng theo chiều ngược
        v = u
    flow += delta  #@total Cộng lượng vừa chuyển
""" + _flow_end, _flow_cpp + r"""
while (true) {
    vector<int> parent(n, -1); //@search
    parent[s] = s;
    vector<int> q{s};
    for (int head = 0; head < (int)q.size(); ++head) {
        int u = q[head];
        for (int v = 0; v < n; ++v) {
            if (parent[v] == -1 && cap[u][v] > 0) { //@residual
                parent[v] = u; //@parent
                q.push_back(v);
            }
        }
        if (parent[t] != -1) break;
    }
    if (parent[t] == -1) break; //@stop
    int delta = 1000000;
    for (int v = t; v != s; v = parent[v]) {
        int u = parent[v];
        delta = min(delta, cap[u][v]); //@limit
    }
    for (int v = t; v != s; v = parent[v]) {
        int u = parent[v];
        cap[u][v] -= delta; //@send
        cap[v][u] += delta; //@undo
    }
    flow += delta; //@total
}
""" + _flow_end_c)

_add(84, _network.copy(), [2, 0,1,4, 0,1,3, 1,0,2], _flow_rule,
     "Dinic phân tầng mạng dư bằng BFS rồi đẩy luồng theo các cạnh sang tầng kế tiếp "
     "đến khi bị chặn. In luồng cực đại từ 0 đến n−1.",
     "O(V³ + V²E)", "O(V²)", lambda a: a[0] >= 2 and _capacity_ok(a),
     _flow_py + """
def send(u, limit):
    if u == t:  #@sink Đến đích thì trả lượng có thể chuyển
        return limit
    while ptr[u] < n:
        v = ptr[u]
        if level[v] == level[u]+1 and cap[u][v] > 0:  #@next Chỉ tiến đúng một tầng
            pushed = send(v, min(limit, cap[u][v]))  #@push Thử đẩy qua nhánh này
            if pushed:
                cap[u][v] -= pushed  #@forward Cập nhật sức chứa còn lại
                cap[v][u] += pushed  #@reverse Bổ sung cạnh dư ngược
                return pushed
        ptr[u] += 1  #@skip Bỏ qua nhánh đã bị chặn
    return 0

while True:
    level = [-1] * n  #@reset Xây lại các tầng trong mạng dư
    level[s] = 0
    q = [s]
    for u in q:
        for v in range(n):
            if level[v] == -1 and cap[u][v] > 0:
                level[v] = level[u] + 1  #@layer Gán tầng cho đỉnh mới
                q.append(v)
    if level[t] == -1:
        break
    ptr = [0] * n
    while True:
        delta = send(s, 1000000)  #@start Tìm đường tăng trong đồ thị phân tầng
        if not delta:
            break
        flow += delta  #@total Cộng luồng vừa đẩy
""" + _flow_end, _flow_cpp + r"""
vector<int> level(n), ptr(n);
function<int(int,int)> send = [&](int u, int limit) {
    if (u == t) return limit; //@sink
    while (ptr[u] < n) {
        int v = ptr[u];
        if (level[v] == level[u]+1 && cap[u][v] > 0) { //@next
            int pushed = send(v, min(limit, cap[u][v])); //@push
            if (pushed) {
                cap[u][v] -= pushed; //@forward
                cap[v][u] += pushed; //@reverse
                return pushed;
            }
        }
        ++ptr[u]; //@skip
    }
    return 0;
};
while (true) {
    fill(level.begin(), level.end(), -1); //@reset
    level[s] = 0;
    vector<int> q{s};
    for (int head = 0; head < (int)q.size(); ++head) {
        int u = q[head];
        for (int v = 0; v < n; ++v) {
            if (level[v] == -1 && cap[u][v] > 0) {
                level[v] = level[u]+1; //@layer
                q.push_back(v);
            }
        }
    }
    if (level[t] == -1) break;
    fill(ptr.begin(), ptr.end(), 0);
    while (true) {
        int delta = send(s, 1000000); //@start
        if (!delta) break;
        flow += delta; //@total
    }
}
""" + _flow_end_c)

_add(85, [6, 0,1, 1,2, 2,0, 2,3, 3,4, 4,3, 4,5], [3], _digraph,
     "Kosaraju dùng thứ tự kết thúc DFS để duyệt đồ thị đảo. In nhãn thành phần liên thông mạnh "
     "của từng đỉnh, đánh số từ 0 theo thứ tự phát hiện ở lượt hai.",
     "O(V + E)", "O(V + E)", _directed_ok, _dg + """
rev = [[] for _ in range(n)]
for u in range(n):
    for v in g[u]:
        rev[v].append(u)  #@reverse Đảo chiều từng cạnh
seen = [False] * n
order = []
def visit(u):
    seen[u] = True  #@mark Thăm đỉnh trong lượt đầu
    for v in g[u]:
        if not seen[v]:
            visit(v)  #@deep Duyệt hết nhánh con
    order.append(u)  #@finish Ghi đỉnh khi kết thúc DFS

comp = [-1] * n
def assign(u, label):
    comp[u] = label  #@name Gán nhãn cho đỉnh cùng thành phần
    for v in rev[u]:
        if comp[v] == -1:
            assign(v, label)  #@grow Mở rộng trên đồ thị đảo

for u in range(n):
    if not seen[u]:
        visit(u)
count = 0
for u in reversed(order):
    if comp[u] == -1:  #@root Xét đỉnh kết thúc muộn nhất còn lại
        assign(u, count)
        count += 1
print(*comp)  #@out In nhãn theo chỉ số đỉnh
""", _dc + r"""
vector<vector<int>> rev(n);
for (int u = 0; u < n; ++u)
    for (int v : g[u]) rev[v].push_back(u); //@reverse
vector<bool> seen(n);
vector<int> order, comp(n, -1);
function<void(int)> visit = [&](int u) {
    seen[u] = true; //@mark
    for (int v : g[u]) {
        if (!seen[v]) visit(v); //@deep
    }
    order.push_back(u); //@finish
};
function<void(int,int)> assign = [&](int u, int label) {
    comp[u] = label; //@name
    for (int v : rev[u]) {
        if (comp[v] == -1) assign(v, label); //@grow
    }
};
for (int u = 0; u < n; ++u) if (!seen[u]) visit(u);
int count = 0;
for (int i = n-1; i >= 0; --i) {
    int u = order[i];
    if (comp[u] == -1) { //@root
        assign(u, count);
        ++count;
    }
}
for (int x : comp) cout << x << ' '; //@out
cout << '\n';
""")

# 86–87. Parent edge IDs distinguish parallel edges from the DFS tree edge.
_low_py = _ig + """
tin = [-1] * n
low = [-1] * n
timer = 0
def dfs(u, parent_edge):
    nonlocal timer
    tin[u] = low[u] = timer  #@enter Ghi thời điểm vào đỉnh
    timer += 1
    children = 0
    for v, eid in g[u]:
        if eid == parent_edge:  #@parent Chỉ bỏ đúng cạnh đã dẫn tới u
            continue
        if tin[v] != -1:
            low[u] = min(low[u], tin[v])  #@back Cập nhật qua cạnh ngược
            continue
        children += 1
        dfs(v, eid)  #@child Duyệt cây con chưa thăm
        low[u] = min(low[u], low[v])  #@merge Nhận thông tin từ cây con
"""
_low_cpp = _ic + r"""
vector<int> tin(n,-1), low(n,-1);
int timer = 0;
"""
_low_dfs_cpp = r"""
function<void(int,int)> dfs = [&](int u, int parent_edge) {
    tin[u] = low[u] = timer; //@enter
    ++timer;
    int children = 0;
    for (auto [v,eid] : g[u]) {
        if (eid == parent_edge) continue; //@parent
        if (tin[v] != -1) {
            low[u] = min(low[u], tin[v]); //@back
            continue;
        }
        ++children;
        dfs(v,eid); //@child
        low[u] = min(low[u], low[v]); //@merge
"""
_forests = """
for root in range(n):
    if tin[root] == -1:
        dfs(root, -1)  #@root Bắt đầu cây DFS của thành phần mới
"""
_forests_c = r"""
};
for (int root = 0; root < n; ++root)
    if (tin[root] == -1) dfs(root, -1); //@root
"""
_cut_graph = [6, 0,1, 1,2, 2,0, 1,3, 3,4, 3,5]
_add(86, _cut_graph.copy(), [2, 0,1, 0,1], _plain,
     "Cạnh cầu làm tăng số thành phần liên thông khi bị xóa. Dùng DFS và low để kiểm tra "
     "đường quay về tổ tiên. In số cầu rồi các cặp đỉnh cha và con theo thứ tự tìm thấy.",
     "O(V + E)", "O(V + E)", _plain_ok, _low_py + """
        if low[v] > tin[u]:  #@test Cây con không có đường khác về u hay tổ tiên
            bridges.extend([u, v])  #@record Ghi hai đầu mút của cầu

bridges = []
""" + _forests + """
print(len(bridges)//2, *bridges)  #@out In số cầu và các cặp đầu mút
""", _low_cpp + "vector<int> bridges;\n" + _low_dfs_cpp + r"""
        if (low[v] > tin[u]) { //@test
            bridges.insert(bridges.end(), {u,v}); //@record
        }
    }
""" + _forests_c + r"""
cout << bridges.size()/2; //@out
for (int x : bridges) cout << ' ' << x;
cout << '\n';
""")

_add(87, _cut_graph.copy(), [4, 0,1, 0,2, 0,3], _plain,
     "Đỉnh khớp làm tăng số thành phần liên thông khi bị xóa. DFS so sánh low của con "
     "với thời điểm thăm cha và xét riêng gốc. In số đỉnh khớp rồi các chỉ số tăng dần.",
     "O(V + E)", "O(V + E)", _plain_ok, _low_py + """
        if parent_edge != -1 and low[v] >= tin[u]:  #@test Nhánh con không thể vượt qua u
            cut[u] = True  #@mark Đánh dấu đỉnh khớp khác gốc
    if parent_edge == -1 and children > 1:  #@special Xét số cây con độc lập của gốc
        cut[u] = True

cut = [False] * n
""" + _forests + """
result = [u for u in range(n) if cut[u]]
print(len(result), *result)  #@out In số lượng và danh sách đỉnh khớp
""", _low_cpp + "vector<bool> cut(n);\n" + _low_dfs_cpp + r"""
        if (parent_edge != -1 && low[v] >= tin[u]) { //@test
            cut[u] = true; //@mark
        }
    }
    if (parent_edge == -1 && children > 1) cut[u] = true; //@special
""" + _forests_c + r"""
cout << count(cut.begin(), cut.end(), true); //@out
for (int u = 0; u < n; ++u) if (cut[u]) cout << ' ' << u;
cout << '\n';
""")

_add(88, [5, 0,1, 1,2, 2,0, 0,3, 3,4], [4, 0,1, 0,1, 2,3, 2,3], _plain,
     "Hierholzer dựng đường đi qua mỗi cạnh đúng một lần bằng cách ghép các đoạn khi quay lui. "
     "In dãy đỉnh hoặc −1 nếu không tồn tại. Đồ thị không có cạnh cho đường gồm đỉnh 0.",
     "O(V + E)", "O(V + E)", _plain_ok, _ig + """
odd = [u for u in range(n) if len(g[u]) % 2]
start = odd[0] if odd else next((u for u in range(n) if g[u]), 0)
used = [False] * len(a)
stack = [start]
path = []
while stack:
    u = stack[-1]  #@top Xét đỉnh cuối đường đang đi
    if not g[u]:
        path.append(stack.pop())  #@finish Hết cạnh thì ghi đỉnh lúc quay lui
        continue
    v, eid = g[u].pop()  #@edge Chọn cạnh cuối danh sách kề
    if not used[eid]:
        used[eid] = True  #@mark Đánh dấu cạnh cho cả hai chiều
        stack.append(v)  #@advance Đi tiếp đến đầu mút còn lại
if len(odd) not in (0, 2) or len(path) != len(a)//2 + 1:  #@verify Kiểm tra bậc lẻ và số cạnh đã đi
    path = [-1]
path.reverse()
print(*path)  #@out In đường Euler hoặc báo không tồn tại
""", _ic + r"""
vector<int> odd;
int start = 0;
for (int u = n-1; u >= 0; --u) if (!g[u].empty()) start = u;
for (int u = 0; u < n; ++u) if (g[u].size()%2) odd.push_back(u);
if (!odd.empty()) start = odd[0];
vector<bool> used(a.size());
vector<int> stack{start}, path;
while (!stack.empty()) {
    int u = stack.back(); //@top
    if (g[u].empty()) {
        path.push_back(u); stack.pop_back(); //@finish
        continue;
    }
    auto [v,eid] = g[u].back(); g[u].pop_back(); //@edge
    if (!used[eid]) {
        used[eid] = true; //@mark
        stack.push_back(v); //@advance
    }
}
if ((odd.size()!=0 && odd.size()!=2) || path.size()!=a.size()/2+1) path = {-1}; //@verify
reverse(path.begin(), path.end());
for (int u : path) cout << u << ' '; //@out
cout << '\n';
""")

_add(89, [5, 0,1,1, 2,3,-4, 3,4,1, 4,2,2], [2, 0,1,-2, 1,0,2], _signed,
     "Khởi tạo mọi khoảng cách bằng 0 để Bellman–Ford phát hiện chu trình âm ở bất kỳ thành phần nào. "
     "In 1 nếu có, 0 nếu không.", "O(V(E+1))", "O(V)", _signed_ok, """
n = a[0]
dist = [0] * n
""" + _bellman_py + """
print(int(negative))  #@out In kết quả phát hiện chu trình âm
""", r"""
int n = a[0];
vector<int> dist(n, 0);
""" + _bellman_cpp + r"""
cout << negative << '\n'; //@out
""")

_add(90, [3,3, 0,0, 0,1, 1,0, 2,1, 2,2], [3,2, 0,0, 1,0, 2,0],
     "[L, R, u, v, …] gồm 1 ≤ L, R ≤ 8 và tối đa 11 cạnh nối trái u với phải v. "
     "Hai phía đánh số riêng, 0 ≤ u < L và 0 ≤ v < R.",
     "Kuhn tìm đường tăng để đổi các cặp đã ghép, nhường chỗ cho đỉnh mới. In số cặp ghép lớn nhất.",
     "O(L(E+L) + R)", "O(L + R + E)",
     lambda a: len(a) % 2 == 0 and 1 <= a[0] <= 8 and 1 <= a[1] <= 8
     and all(0 <= u < a[0] for u in a[2::2]) and all(0 <= v < a[1] for v in a[3::2]), """
L, R = a[:2]
g = [[] for _ in range(L)]
for i in range(2, len(a), 2):
    u, v = a[i:i+2]
    g[u].append(v)  #@link Thêm lựa chọn cho đỉnh trái
match = [-1] * R
def augment(u):
    if seen[u]:  #@check Không xét lại đỉnh trái trong cùng lượt
        return False
    seen[u] = True
    for v in g[u]:
        if match[v] == -1 or augment(match[v]):  #@try_pair Tìm chỗ trống hoặc đổi cặp cũ
            match[v] = u  #@pair Ghép đỉnh phải v với u
            return True
    return False

size = 0
for u in range(L):
    seen = [False] * L  #@start Tìm đường tăng từ đỉnh trái mới
    if augment(u):
        size += 1  #@gain Tăng kích thước bộ ghép
print(size)  #@out In số cặp ghép lớn nhất
""", r"""
int L = a[0], R = a[1];
vector<vector<int>> g(L);
for (int i = 2; i < (int)a.size(); i += 2) {
    int u = a[i], v = a[i+1];
    g[u].push_back(v); //@link
}
vector<int> match(R, -1);
vector<bool> seen(L);
function<bool(int)> augment = [&](int u) {
    if (seen[u]) return false; //@check
    seen[u] = true;
    for (int v : g[u]) {
        if (match[v] == -1 || augment(match[v])) { //@try_pair
            match[v] = u; //@pair
            return true;
        }
    }
    return false;
};
int size = 0;
for (int u = 0; u < L; ++u) {
    fill(seen.begin(), seen.end(), false); //@start
    if (augment(u)) {
        ++size; //@gain
    }
}
cout << size << '\n'; //@out
""")

_mst, _mst_ok = _graph(False, (-999, 999))
_mst_sample = [5, 0,1,4, 0,2,1, 1,2,2, 1,3,1, 2,3,5, 2,4,8, 3,4,3]
_mst_edge = [4, 0,1,-2, 2,3,0]
_mst_result = " In tổng trọng số cây khung nhỏ nhất hoặc 1000000 nếu đồ thị không liên thông."
_mg, _mc = _adj(weighted=True)
_add(91, _mst_sample.copy(), _mst_edge.copy(), _mst,
     "Prim mở rộng cây từ đỉnh 0 bằng cạnh nhẹ nhất nối với một đỉnh ngoài cây." + _mst_result,
     "O(V² + E)", "O(V + E)", _mst_ok, _mg + """
key = [1000000] * n
key[0] = 0
used = [False] * n
total = 0
for step in range(n):
    u = -1
    for v in range(n):
        if not used[v] and (u == -1 or key[v] < key[u]):  #@scan Tìm đỉnh ngoài cây có chi phí nhỏ nhất
            u = v
    if key[u] == 1000000:  #@gap Kiểm tra phần còn lại có nối được vào cây
        total = 1000000
        break
    used[u] = True  #@take Đưa đỉnh vào cây
    total += key[u]
    for v, w in g[u]:
        if not used[v] and w < key[v]:
            key[v] = w  #@update Ghi cạnh nối rẻ hơn cho đỉnh ngoài cây
print(total)  #@out In trọng số cây hoặc tín hiệu mất liên thông
""", _mc + r"""
vector<int> key(n, 1000000);
key[0] = 0;
vector<bool> used(n);
int total = 0;
for (int step = 0; step < n; ++step) {
    int u = -1;
    for (int v = 0; v < n; ++v) {
        if (!used[v] && (u == -1 || key[v] < key[u])) u = v; //@scan
    }
    if (key[u] == 1000000) { //@gap
        total = 1000000;
        break;
    }
    used[u] = true; //@take
    total += key[u];
    for (auto [v,w] : g[u]) {
        if (!used[v] && w < key[v]) key[v] = w; //@update
    }
}
cout << total << '\n'; //@out
""")

_add(92, _mst_sample.copy(), _mst_edge.copy(), _mst,
     "Kruskal xét cạnh từ nhẹ đến nặng. Cấu trúc tập hợp rời nhau giúp tránh tạo chu trình." + _mst_result,
     "O(V + E log(E+2))", "O(V + E)", _mst_ok, """
n = a[0]
edges = []
for i in range(1, len(a), 3):
    u, v, w = a[i:i+3]
    edges.append((w, u, v))
edges.sort()  #@sort Sắp cạnh tăng dần theo trọng số
parent = list(range(n))
size = [1] * n
def find(u):
    while u != parent[u]:
        parent[u] = parent[parent[u]]  #@compress Rút ngắn đường đến đại diện
        u = parent[u]
    return u

total = count = 0
for w, u, v in edges:
    x, y = find(u), find(v)  #@find Xác định hai thành phần
    if x == y:  #@cycle Bỏ cạnh tạo chu trình
        continue
    if size[x] < size[y]:
        x, y = y, x
    parent[y] = x  #@union Ghép cây nhỏ vào cây lớn
    size[x] += size[y]
    total += w  #@cost Cộng trọng số cạnh đã chọn
    count += 1
print(total if count == n-1 else 1000000)  #@out Kiểm tra đủ n−1 cạnh rồi in kết quả
""", r"""
int n = a[0];
vector<tuple<int,int,int>> edges;
for (int i = 1; i < (int)a.size(); i += 3)
    edges.emplace_back(a[i+2], a[i], a[i+1]);
sort(edges.begin(), edges.end()); //@sort
vector<int> parent(n), size(n, 1);
iota(parent.begin(), parent.end(), 0);
auto find = [&](int u) {
    while (u != parent[u]) {
        parent[u] = parent[parent[u]]; //@compress
        u = parent[u];
    }
    return u;
};
int total = 0, count = 0;
for (auto [w,u,v] : edges) {
    int x = find(u), y = find(v); //@find
    if (x == y) continue; //@cycle
    if (size[x] < size[y]) swap(x,y);
    parent[y] = x; //@union
    size[x] += size[y];
    total += w; //@cost
    ++count;
}
cout << (count == n-1 ? total : 1000000) << '\n'; //@out
""")

_add(93, [7, 0,1, 1,2, 3,4, 4,5, 5,3], [4], _plain,
     "Bắt đầu một lượt DFS ở mỗi đỉnh chưa thăm để đếm các thành phần liên thông, kể cả đỉnh cô lập. "
     "In số thành phần.", "O(V + E)", "O(V + E)", _plain_ok, _ug + """
comp = [-1] * n
count = 0
for root in range(n):
    if comp[root] != -1:  #@check Bỏ qua đỉnh đã thuộc một thành phần
        continue
    comp[root] = count  #@start Đặt nhãn cho thành phần mới
    stack = [root]
    while stack:
        u = stack.pop()  #@take Lấy đỉnh cần mở rộng
        for v in g[u]:
            if comp[v] == -1:
                comp[v] = count  #@label Lan nhãn sang đỉnh kề chưa thăm
                stack.append(v)
    count += 1  #@done Đã duyệt xong một thành phần
print(count)  #@out In số thành phần liên thông
""", _uc + r"""
vector<int> comp(n, -1);
int count = 0;
for (int root = 0; root < n; ++root) {
    if (comp[root] != -1) continue; //@check
    comp[root] = count; //@start
    vector<int> stack{root};
    while (!stack.empty()) {
        int u = stack.back(); stack.pop_back(); //@take
        for (int v : g[u]) {
            if (comp[v] == -1) {
                comp[v] = count; //@label
                stack.push_back(v);
            }
        }
    }
    ++count; //@done
}
cout << count << '\n'; //@out
""")

_add(94, [5, 0,1, 1,2, 2,3, 3,0, 3,4], [5, 0,1, 2,3, 3,4, 4,2], _plain,
     "BFS tô hai màu xen kẽ trong từng thành phần. In 1 nếu mọi cạnh đều nối hai màu khác nhau, "
     "0 nếu có xung đột.", "O(V + E)", "O(V + E)", _plain_ok, _ug + """
color = [-1] * n
ok = True
for root in range(n):
    if color[root] != -1:
        continue
    color[root] = 0  #@start Tô màu đầu tiên cho thành phần mới
    q = [root]
    for u in q:
        for v in g[u]:
            if color[v] == -1:  #@check Kiểm tra màu đỉnh kề
                color[v] = 1 - color[u]  #@paint Chọn màu đối diện
                q.append(v)
            elif color[v] == color[u]:
                ok = False  #@clash Phát hiện hai đầu cạnh trùng màu
print(int(ok))  #@out In kết quả kiểm tra đồ thị hai phía
""", _uc + r"""
vector<int> color(n, -1);
bool ok = true;
for (int root = 0; root < n; ++root) {
    if (color[root] != -1) continue;
    color[root] = 0; //@start
    vector<int> q{root};
    for (int head = 0; head < (int)q.size(); ++head) {
        int u = q[head];
        for (int v : g[u]) {
            if (color[v] == -1) { //@check
                color[v] = 1-color[u]; //@paint
                q.push_back(v);
            } else if (color[v] == color[u]) {
                ok = false; //@clash
            }
        }
    }
}
cout << ok << '\n'; //@out
""")

_add(95, [5, 0,1, 1,2, 2,3, 3,1], _split.copy(), _plain,
     "DFS tìm cạnh trở về đỉnh đã thăm, bỏ đúng cạnh đi từ cha. In 1 nếu có chu trình, "
     "kể cả khuyên hoặc hai cạnh song song, ngược lại in 0.",
     "O(V + E)", "O(V + E)", _plain_ok, _ig + """
seen = [False] * n
def cycle(u, parent_edge):
    seen[u] = True  #@mark Đánh dấu khi vào đỉnh
    for v, eid in g[u]:
        if eid == parent_edge:  #@skip Bỏ cạnh vừa đi qua
            continue
        if seen[v]:  #@close Cạnh khác nối về đỉnh đã thăm tạo chu trình
            return True
        if cycle(v, eid):  #@search Kiểm tra tiếp nhánh con
            return True
    return False

found = False
for root in range(n):
    if not seen[root] and cycle(root, -1):  #@root Tìm chu trình trong từng thành phần
        found = True
        break
print(int(found))  #@out In kết quả phát hiện chu trình
""", _ic + r"""
vector<bool> seen(n);
function<bool(int,int)> cycle = [&](int u, int parent_edge) {
    seen[u] = true; //@mark
    for (auto [v,eid] : g[u]) {
        if (eid == parent_edge) continue; //@skip
        if (seen[v]) return true; //@close
        if (cycle(v,eid)) return true; //@search
    }
    return false;
};
bool found = false;
for (int root = 0; root < n; ++root) {
    if (!seen[root] && cycle(root, -1)) { //@root
        found = true;
        break;
    }
}
cout << found << '\n'; //@out
""")

# 96–98 differ only in the position of the visit between recursive calls.
_tree_rule = ("Nhập 1–24 giá trị từ −999 đến 999 theo thứ tự tầng của cây nhị phân hoàn chỉnh. "
              "Gốc ở 0, nút i có con ở 2i+1 và 2i+2 nếu chỉ số còn trong mảng.")
_tree_values = [8, 4, 12, 2, 6, 10, 14, 1, 3]
_moves = {
    "L": ("dfs(2*i+1)  #@left Duyệt cây con trái", "dfs(2*i+1); //@left"),
    "R": ("dfs(2*i+2)  #@right Duyệt cây con phải", "dfs(2*i+2); //@right"),
    "N": ("order.append(a[i])  #@visit Ghi giá trị nút hiện tại", "order.push_back(a[i]); //@visit"),
}
for _idx, _sequence, _description in (
    (96, "LNR", "Duyệt trung thứ tự theo thứ tự trái, nút, phải. Với cây tìm kiếm, dãy thu được tăng dần."),
    (97, "NLR", "Duyệt tiền thứ tự theo thứ tự nút, trái, phải để xử lý mỗi nút trước các con."),
    (98, "LRN", "Duyệt hậu thứ tự theo thứ tự trái, phải, nút để xử lý cây con trước nút cha."),
):
    _add(_idx, _tree_values.copy(), [-1, 2], _tree_rule, _description + " In dãy giá trị đã thăm.",
         "O(n)", "O(n)", lambda a: True, """
order = []
def dfs(i):
    if i >= len(a):  #@bound Kiểm tra nút có tồn tại
        return
""" + "".join("    " + _moves[m][0] + "\n" for m in _sequence) + """
dfs(0)
""" + _order_py.replace("thứ tự các đỉnh", "dãy giá trị nút"), r"""
vector<int> order;
function<void(int)> dfs = [&](int i) {
    if (i >= (int)a.size()) return; //@bound
""" + "".join("    " + _moves[m][1] + "\n" for m in _sequence) + r"""
};
dfs(0);
""" + _order_cpp)

_add(99, [8, 3, 10, 1, 6, 14, 4, 7, 13], [-2, -1, 0, 1],
     "Nhập 1–24 khóa nguyên phân biệt từ −999 đến 999 theo thứ tự chèn. Khóa đầu là gốc.",
     "Dựng cây tìm kiếm nhị phân bằng cách chèn khóa nhỏ hơn sang trái, lớn hơn sang phải. "
     "In thứ tự duyệt trung thứ tự để kiểm tra các khóa tăng dần.",
     "O(n²)", "O(n)", lambda a: len(set(a)) == len(a), """
n = len(a)
left = [-1] * n
right = [-1] * n
for i in range(1, n):
    u = 0  #@root Bắt đầu tìm vị trí chèn từ gốc
    while True:
        if a[i] < a[u]:  #@compare So sánh khóa mới với nút hiện tại
            if left[u] == -1:
                left[u] = i  #@insert_left Gắn nút vào nhánh trái trống
                break
            u = left[u]  #@left Đi xuống bên trái
        else:
            if right[u] == -1:
                right[u] = i  #@insert_right Gắn nút vào nhánh phải trống
                break
            u = right[u]  #@right Đi xuống bên phải
order = []
def inorder(u):
    if u == -1:
        return
    inorder(left[u])
    order.append(a[u])  #@visit Ghi khóa sau khi duyệt nhánh trái
    inorder(right[u])
inorder(0)
print(*order)  #@out In các khóa tăng dần
""", r"""
int n = a.size();
vector<int> left(n, -1), right(n, -1);
for (int i = 1; i < n; ++i) {
    int u = 0; //@root
    while (true) {
        if (a[i] < a[u]) { //@compare
            if (left[u] == -1) {
                left[u] = i; //@insert_left
                break;
            }
            u = left[u]; //@left
        } else {
            if (right[u] == -1) {
                right[u] = i; //@insert_right
                break;
            }
            u = right[u]; //@right
        }
    }
}
vector<int> order;
function<void(int)> inorder = [&](int u) {
    if (u == -1) return;
    inorder(left[u]);
    order.push_back(a[u]); //@visit
    inorder(right[u]);
};
inorder(0);
for (int key : order) cout << key << ' '; //@out
cout << '\n';
""")

_add(100, _tree_values.copy(), [42], _tree_rule,
     "Hàng đợi giữ các chỉ số nút theo từng tầng. In giá trị từ trên xuống dưới, mỗi tầng từ trái sang phải.",
     "O(n)", "O(n)", lambda a: True, """
q = [0]
order = []
head = 0
while head < len(q):
    i = q[head]  #@front Lấy nút kế tiếp trong tầng
    head += 1
    order.append(a[i])  #@visit Ghi giá trị nút
    for child in (2*i+1, 2*i+2):
        if child < len(a):  #@bound Kiểm tra chỉ số con
            q.append(child)  #@enqueue Xếp con vào tầng kế tiếp
print(*order)  #@out In dãy giá trị theo tầng
""", r"""
vector<int> q{0}, order;
int head = 0;
while (head < (int)q.size()) {
    int i = q[head]; //@front
    ++head;
    order.push_back(a[i]); //@visit
    for (int child : {2*i+1, 2*i+2}) {
        if (child < (int)a.size()) { //@bound
            q.push_back(child); //@enqueue
        }
    }
}
for (int key : order) cout << key << ' '; //@out
cout << '\n';
""")


def _tree_ok(a, offset):
    n = a[0]
    if not 1 <= n <= (11 if offset == 3 else 12) or len(a) != offset + 2*(n-1):
        return False
    if not all(0 <= x < n for x in a[1:]):
        return False
    # A connected graph with exactly n-1 edges is a tree.
    g = [[] for _ in range(n)]
    for i in range(offset, len(a), 2):
        u, v = a[i:i+2]
        g[u].append(v)
        g[v].append(u)
    seen = {0}
    stack = [0]
    while stack:
        for v in g[stack.pop()]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen) == n


_lca_py, _lca_cpp = _adj(offset=3)
_tree_edges = [0,1, 0,2, 1,3, 1,4, 2,5, 5,6]
_add(101, [7, 3, 4] + _tree_edges, [3, 1, 2, 0,1, 1,2],
     "[n, p, q, u, v, …] với 1 ≤ n ≤ 11. Nhập hai đỉnh truy vấn rồi n−1 cạnh của cây vô hướng "
     "gốc 0. Mọi đỉnh có chỉ số từ 0 đến n−1.",
     "BFS tính cha và độ sâu. Đưa hai đỉnh về cùng độ sâu rồi cùng đi lên đến khi gặp nhau. "
     "In tổ tiên chung thấp nhất của p và q.",
     "O(n)", "O(n)", lambda a: _tree_ok(a, 3),
     _lca_py + """
p, q = a[1:3]
parent = [-1] * n
depth = [0] * n
queue = [0]
for u in queue:
    for v in g[u]:
        if v != parent[u]:
            parent[v] = u  #@parent Xác định cha của đỉnh con
            depth[v] = depth[u] + 1  #@depth Tính độ sâu từ gốc
            queue.append(v)
while depth[p] > depth[q]:
    p = parent[p]  #@raise_p Đưa p lên cho ngang mức q
while depth[q] > depth[p]:
    q = parent[q]  #@raise_q Đưa q lên cho ngang mức p
while p != q:
    p, q = parent[p], parent[q]  #@climb Cùng đi lên một mức
print(p)  #@out In tổ tiên chung thấp nhất
""", _lca_cpp + r"""
int p = a[1], q = a[2];
vector<int> parent(n,-1), depth(n), queue{0};
for (int head = 0; head < (int)queue.size(); ++head) {
    int u = queue[head];
    for (int v : g[u]) {
        if (v != parent[u]) {
            parent[v] = u; //@parent
            depth[v] = depth[u]+1; //@depth
            queue.push_back(v);
        }
    }
}
while (depth[p] > depth[q]) p = parent[p]; //@raise_p
while (depth[q] > depth[p]) q = parent[q]; //@raise_q
while (p != q) {
    p = parent[p]; q = parent[q]; //@climb
}
cout << p << '\n'; //@out
""")

_add(102, [7] + _tree_edges, [1],
     "[n, u, v, …] với 1 ≤ n ≤ 12, tiếp theo là n−1 cạnh tạo thành cây vô hướng, 0 ≤ u, v < n.",
     "BFS lần đầu tìm một đầu mút của đường kính. BFS từ đó tìm đầu còn lại. In số cạnh "
     "trên đường đi dài nhất của cây.", "O(n)", "O(n)", lambda a: _tree_ok(a, 1), _ug + """
def farthest(start):
    dist = [-1] * n
    dist[start] = 0  #@start Bắt đầu BFS từ đỉnh đã chọn
    q = [start]
    for u in q:
        for v in g[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1  #@step Tăng khoảng cách thêm một cạnh
                q.append(v)
    end = q[-1]  #@last Đỉnh cuối hàng đợi nằm ở tầng xa nhất
    return end, dist[end]

x, d = farthest(0)  #@first Tìm đầu mút thứ nhất
y, diameter = farthest(x)  #@second Tìm đỉnh xa x nhất
print(diameter)  #@out In độ dài đường kính
""", _uc + r"""
auto farthest = [&](int start) {
    vector<int> dist(n,-1);
    dist[start] = 0; //@start
    vector<int> q{start};
    for (int head = 0; head < (int)q.size(); ++head) {
        int u = q[head];
        for (int v : g[u]) {
            if (dist[v] == -1) {
                dist[v] = dist[u]+1; //@step
                q.push_back(v);
            }
        }
    }
    int end = q.back(); //@last
    return make_pair(end, dist[end]);
};
auto [x,d] = farthest(0); //@first
auto [y,diameter] = farthest(x); //@second
cout << diameter << '\n'; //@out
""")

# Dynamic programming. All tables are named dp for the viewer.
_strings = ("[k, …] gồm k ký hiệu của chuỗi X rồi toàn bộ ký hiệu của Y. "
            "Mỗi ký hiệu là số 0–25 tương ứng a–z. Hai chuỗi dài tổng cộng tối đa 23, "
            "0 ≤ k ≤ tổng độ dài, cho phép chuỗi rỗng.")


def _strings_ok(a):
    return 0 <= a[0] < len(a) and all(0 <= c <= 25 for c in a[1:])


_strings_py = """
k = a[0]
x, y = a[1:k+1], a[k+1:]
m, n = len(x), len(y)
dp = [[0] * (n+1) for _ in range(m+1)]  #@table Tạo bảng cho các cặp tiền tố
"""
_strings_cpp = r"""
int k = a[0];
vector<int> x(a.begin()+1, a.begin()+1+k), y(a.begin()+1+k, a.end());
int m = x.size(), n = y.size();
vector<vector<int>> dp(m+1, vector<int>(n+1)); //@table
"""
_add(103, [5, 0,1,2,3,4, 0,2,4], [0, 0,1,2], _strings,
     "Tìm độ dài dãy con chung dài nhất của hai chuỗi. Các ký hiệu được giữ nguyên thứ tự "
     "và có thể cách nhau. In độ dài tối ưu.", "O((m+1)(n+1))", "O((m+1)(n+1))",
     _strings_ok, _strings_py + """
for i in range(1, m+1):
    for j in range(1, n+1):
        if x[i-1] == y[j-1]:  #@same So sánh hai ký hiệu cuối tiền tố
            dp[i][j] = dp[i-1][j-1] + 1  #@extend Nối ký hiệu chung vào lời giải nhỏ hơn
        else:
            dp[i][j] = max(dp[i-1][j], dp[i][j-1])  #@skip Thử bỏ ký hiệu cuối của một trong hai chuỗi
print(dp[m][n])  #@out In độ dài dãy con chung dài nhất
""", _strings_cpp + r"""
for (int i = 1; i <= m; ++i) {
    for (int j = 1; j <= n; ++j) {
        if (x[i-1] == y[j-1]) { //@same
            dp[i][j] = dp[i-1][j-1]+1; //@extend
        } else {
            dp[i][j] = max(dp[i-1][j], dp[i][j-1]); //@skip
        }
    }
}
cout << dp[m][n] << '\n'; //@out
""")

_bag_rule = ("[W, w, v, …] gồm sức chứa 0 ≤ W ≤ 24 và 1–11 cặp khối lượng, giá trị. "
             "Mỗi vật có 1 ≤ w ≤ 999 và 0 ≤ v ≤ 999.")


def _bag_ok(a):
    return (len(a) >= 3 and len(a) % 2 == 1 and 0 <= a[0] <= 24
            and min(a[1::2]) > 0 and min(a[2::2]) >= 0)


def _knapsack(unlimited):
    # Ascending capacities allow reuse of the current item. Descending ones forbid it.
    if unlimited:
        py_loop = "for c in range(w, W+1):  #@capacity Duyệt tăng để có thể dùng lại loại vật này"
        cpp_loop = "for (int c = w; c <= W; ++c) { //@capacity"
    else:
        py_loop = "for c in range(W, w-1, -1):  #@capacity Duyệt giảm để mỗi vật chỉ được chọn một lần"
        cpp_loop = "for (int c = W; c >= w; --c) { //@capacity"
    py = """
W = a[0]
dp = [0] * (W+1)
for i in range(1, len(a), 2):
    w, v = a[i:i+2]  #@item Đọc khối lượng và giá trị
    """ + py_loop + """
        take = dp[c-w] + v  #@take Ghép vật với lời giải cho phần sức chứa còn lại
        dp[c] = max(dp[c], take)  #@best So sánh chọn vật và bỏ qua vật
print(dp[W])  #@out In giá trị tối đa
"""
    cpp = r"""
int W = a[0];
vector<int> dp(W+1);
for (int i = 1; i < (int)a.size(); i += 2) {
    int w = a[i], v = a[i+1]; //@item
    """ + cpp_loop + r"""
        int take = dp[c-w]+v; //@take
        dp[c] = max(dp[c], take); //@best
    }
}
cout << dp[W] << '\n'; //@out
"""
    return py, cpp


_bag_sample = [8, 2,3, 3,4, 4,7, 5,8]
_add(104, _bag_sample.copy(), [0, 1,5], _bag_rule,
     "Bài toán ba lô 0/1 cho phép lấy mỗi vật tối đa một lần. In tổng giá trị lớn nhất "
     "có khối lượng không vượt quá W.", "O(n(W+1))", "O(W+1)", _bag_ok, *_knapsack(False))

_add(105, [6, 10,8,19,19,4,13, 18,8,19,19,8,13,6], [3, 0,1,2], _strings,
     "Khoảng cách chỉnh sửa là số phép chèn, xóa hoặc thay một ký hiệu ít nhất để biến X thành Y. "
     "In số phép tối thiểu khi mỗi phép có chi phí 1.", "O((m+1)(n+1))", "O((m+1)(n+1))",
     _strings_ok, _strings_py + """
for i in range(m+1):
    dp[i][0] = i  #@empty_y Xóa toàn bộ tiền tố X
for j in range(n+1):
    dp[0][j] = j  #@empty_x Chèn toàn bộ tiền tố Y
for i in range(1, m+1):
    for j in range(1, n+1):
        cost = int(x[i-1] != y[j-1])  #@cost Chi phí giữ nguyên hoặc thay ký hiệu cuối
        delete = dp[i-1][j] + 1
        insert = dp[i][j-1] + 1
        change = dp[i-1][j-1] + cost  #@diag Xét hai tiền tố cùng ngắn hơn một ký hiệu
        dp[i][j] = min(delete, insert, change)  #@choose Chọn cách chỉnh sửa ít tốn nhất
print(dp[m][n])  #@out In khoảng cách chỉnh sửa
""", _strings_cpp + r"""
for (int i = 0; i <= m; ++i) dp[i][0] = i; //@empty_y
for (int j = 0; j <= n; ++j) dp[0][j] = j; //@empty_x
for (int i = 1; i <= m; ++i) {
    for (int j = 1; j <= n; ++j) {
        int cost = x[i-1] != y[j-1]; //@cost
        int del = dp[i-1][j]+1;
        int ins = dp[i][j-1]+1;
        int change = dp[i-1][j-1]+cost; //@diag
        dp[i][j] = min({del,ins,change}); //@choose
    }
}
cout << dp[m][n] << '\n'; //@out
""")


def _number(limit):
    return lambda a: len(a) == 1 and 0 <= a[0] <= limit


_add(106, [6], [0], "Nhập duy nhất chỉ số hàng n, 0 ≤ n ≤ 16.",
     "Dựng tam giác Pascal bằng cách cộng hai ô ở hàng trên. In hàng n gồm các hệ số nhị thức "
     "C(n,0) đến C(n,n), bắt đầu từ hàng 0.", "O(n²)", "O(n²)", _number(16), """
n = a[0]
dp = []
for i in range(n+1):
    dp.append([0] * (i+1))  #@row Tạo hàng mới dài hơn hàng trước một ô
    dp[i][0] = dp[i][i] = 1  #@ends Đặt hai hệ số biên bằng 1
    for j in range(1, i):
        dp[i][j] = dp[i-1][j-1] + dp[i-1][j]  #@sum Cộng hai hệ số phía trên
print(*dp[n])  #@out In hàng hệ số nhị thức cần tìm
""", r"""
int n = a[0];
vector<vector<int>> dp;
for (int i = 0; i <= n; ++i) {
    dp.emplace_back(i+1,0); //@row
    dp[i][0] = dp[i][i] = 1; //@ends
    for (int j = 1; j < i; ++j) {
        dp[i][j] = dp[i-1][j-1]+dp[i-1][j]; //@sum
    }
}
for (int x : dp[n]) cout << x << ' '; //@out
cout << '\n';
""")

_grid_rule = ("[h, w, …] gồm số hàng h và số cột w dương, h×w ≤ 22, "
              "rồi đúng h×w giá trị theo từng hàng từ trái sang phải. ")


def _grid_ok(a):
    return len(a) >= 3 and a[0] > 0 and a[1] > 0 and a[0]*a[1] == len(a)-2


_grid_py = """
h, w = a[:2]
grid = [a[2+i*w:2+(i+1)*w] for i in range(h)]
dp = [[0] * w for _ in range(h)]  #@table Tạo bảng cùng kích thước với lưới
"""
_grid_cpp = r"""
int h = a[0], w = a[1];
vector<vector<int>> grid(h, vector<int>(w));
for (int i = 0; i < h; ++i)
    for (int j = 0; j < w; ++j) grid[i][j] = a[2+i*w+j];
vector<vector<int>> dp(h, vector<int>(w)); //@table
"""
_add(107, [4,5, 1,0,1,1,1, 1,1,1,1,1, 0,1,1,1,1, 1,1,1,0,1], [1,3, 0,0,0],
     _grid_rule + "Mỗi ô bằng 0 hoặc 1.",
     "Mỗi ô dp lưu độ dài cạnh hình vuông toàn số 1 lớn nhất có góc dưới phải tại ô đó. "
     "In diện tích hình vuông lớn nhất trên lưới.", "O(hw)", "O(hw)",
     lambda a: _grid_ok(a) and all(x in (0, 1) for x in a[2:]), _grid_py + """
best = 0
for i in range(h):
    for j in range(w):
        if grid[i][j] == 0:  #@cell Ô 0 không thể kết thúc hình vuông toàn số 1
            continue
        dp[i][j] = 1
        if i > 0 and j > 0:
            dp[i][j] += min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])  #@grow Mở rộng theo ba ô lân cận
        best = max(best, dp[i][j])  #@best Giữ độ dài cạnh lớn nhất
print(best * best)  #@out Bình phương cạnh để in diện tích
""", _grid_cpp + r"""
int best = 0;
for (int i = 0; i < h; ++i) {
    for (int j = 0; j < w; ++j) {
        if (grid[i][j] == 0) continue; //@cell
        dp[i][j] = 1;
        if (i > 0 && j > 0) {
            dp[i][j] += min({dp[i-1][j], dp[i][j-1], dp[i-1][j-1]}); //@grow
        }
        best = max(best, dp[i][j]); //@best
    }
}
cout << best*best << '\n'; //@out
""")

_add(108, [3,3, 1,3,1, 1,5,1, 4,2,1], [1,4, 5,-2,0,3],
     _grid_rule + "Giá trị mỗi ô từ −999 đến 999.",
     "Đi từ góc trên trái đến góc dưới phải, mỗi bước sang phải hoặc xuống dưới. "
     "In tổng nhỏ nhất của các ô trên đường, tính cả hai đầu.", "O(hw)", "O(hw)",
     _grid_ok, _grid_py + """
for i in range(h):
    for j in range(w):
        if i == 0 and j == 0:
            dp[i][j] = grid[i][j]  #@start Tính chi phí ô xuất phát
            continue
        top = dp[i-1][j] if i > 0 else 1000000  #@above Xét đường từ trên nếu có
        left = dp[i][j-1] if j > 0 else 1000000  #@left Xét đường từ trái nếu có
        dp[i][j] = min(top, left) + grid[i][j]  #@extend Nối ô hiện tại với đường rẻ hơn
print(dp[h-1][w-1])  #@out In tổng nhỏ nhất khi tới đích
""", _grid_cpp + r"""
for (int i = 0; i < h; ++i) {
    for (int j = 0; j < w; ++j) {
        if (i == 0 && j == 0) {
            dp[i][j] = grid[i][j]; //@start
            continue;
        }
        int top = i > 0 ? dp[i-1][j] : 1000000; //@above
        int left = j > 0 ? dp[i][j-1] : 1000000; //@left
        dp[i][j] = min(top,left)+grid[i][j]; //@extend
    }
}
cout << dp[h-1][w-1] << '\n'; //@out
""")

_add(109, _bag_sample.copy(), [7, 3,5], _bag_rule,
     "Ba lô không giới hạn cho phép lấy nhiều bản sao của mỗi loại vật. "
     "In giá trị lớn nhất với tổng khối lượng không vượt quá W.",
     "O(n(W+1))", "O(W+1)", _bag_ok, *_knapsack(True))

_coin_rule = ("[S, c₁, …] gồm số tiền 0 ≤ S ≤ 40 và 1–10 mệnh giá nguyên phân biệt "
              "từ 1 đến 999. Mỗi mệnh giá được dùng tùy ý.")


def _coins_ok(a):
    return (2 <= len(a) <= 11 and 0 <= a[0] <= 40 and min(a[1:]) > 0
            and len(set(a[1:])) == len(a)-1)


_add(110, [5, 1,2,5], [0, 2,3], _coin_rule,
     "Đếm cách đổi đúng S, không phân biệt thứ tự đồng xu. Xét từng mệnh giá để mỗi tổ hợp "
     "chỉ được cộng một lần. In số tổ hợp.", "O(n(S+1))", "O(S+1)", _coins_ok, """
S = a[0]
dp = [0] * (S+1)
dp[0] = 1  #@base Có một cách tạo tổng 0 là không chọn xu
for i in range(1, len(a)):
    coin = a[i]  #@coin Xét thêm một mệnh giá
    for s in range(coin, S+1):
        dp[s] += dp[s-coin]  #@add Thêm các tổ hợp dùng ít nhất một xu mới
print(dp[S])  #@out In số tổ hợp tạo đúng số tiền
""", r"""
int S = a[0];
vector<int> dp(S+1);
dp[0] = 1; //@base
for (int i = 1; i < (int)a.size(); ++i) {
    int coin = a[i]; //@coin
    for (int s = coin; s <= S; ++s) {
        dp[s] += dp[s-coin]; //@add
    }
}
cout << dp[S] << '\n'; //@out
""")

_array_rule = "Nhập trực tiếp 1–24 số nguyên từ −999 đến 999."
_add(111, [-2,1,-3,4,-1,2,1,-5,4], [-8,-3,-6,-2], _array_rule,
     "Kadane lưu tổng lớn nhất của đoạn liên tiếp kết thúc tại mỗi vị trí. "
     "In tổng lớn nhất của một đoạn không rỗng, kể cả khi mọi số đều âm.",
     "O(n)", "O(n)", lambda a: True, """
dp = [0] * len(a)
dp[0] = best = a[0]  #@base Bắt đầu bằng đoạn chỉ có phần tử đầu
for i in range(1, len(a)):
    extend = dp[i-1] + a[i]  #@extend Tính tổng nếu nối dài đoạn trước
    dp[i] = max(a[i], extend)  #@choose Chọn bắt đầu lại hoặc nối tiếp
    best = max(best, dp[i])  #@record Giữ tổng lớn nhất trên mọi điểm kết thúc
print(best)  #@out In tổng đoạn con lớn nhất
""", r"""
vector<int> dp(a.size());
int best = dp[0] = a[0]; //@base
for (int i = 1; i < (int)a.size(); ++i) {
    int extend = dp[i-1]+a[i]; //@extend
    dp[i] = max(a[i], extend); //@choose
    best = max(best, dp[i]); //@record
}
cout << best << '\n'; //@out
""")

_add(112, [10,9,2,5,3,7,101,18], [4,4,4,4], _array_rule,
     "Với mỗi vị trí, tìm dãy con tăng nghiêm ngặt dài nhất kết thúc tại đó. "
     "Các phần tử có thể không liên tiếp. In độ dài lớn nhất.", "O(n²)", "O(n)", lambda a: True, """
n = len(a)
dp = [1] * n
best = 1
for i in range(n):
    for j in range(i):
        if a[j] < a[i]:  #@less Chỉ nối với phần tử nhỏ hơn ở phía trước
            dp[i] = max(dp[i], dp[j]+1)  #@extend Thử nối a[i] vào dãy kết thúc tại j
    best = max(best, dp[i])  #@best So sánh với các điểm kết thúc trước đó
print(best)  #@out In độ dài dãy con tăng dài nhất
""", r"""
int n = a.size();
vector<int> dp(n, 1);
int best = 1;
for (int i = 0; i < n; ++i) {
    for (int j = 0; j < i; ++j) {
        if (a[j] < a[i]) { //@less
            dp[i] = max(dp[i], dp[j]+1); //@extend
        }
    }
    best = max(best, dp[i]); //@best
}
cout << best << '\n'; //@out
""")


def _two_terms(first, explanation):
    py = f"""
n = a[0]
dp = [0] * (n+1)
dp[0] = {first}  #@zero {explanation}
if n >= 1:
    dp[1] = 1  #@one Đặt giá trị tại chỉ số 1
for i in range(2, n+1):
    dp[i] = dp[i-1] + dp[i-2]  #@sum Cộng hai kết quả liền trước
print(dp[n])  #@out In kết quả tại chỉ số n
"""
    cpp = rf"""
int n = a[0];
vector<int> dp(n+1);
dp[0] = {first}; //@zero
if (n >= 1) dp[1] = 1; //@one
for (int i = 2; i <= n; ++i) {{
    dp[i] = dp[i-1]+dp[i-2]; //@sum
}}
cout << dp[n] << '\n'; //@out
"""
    return py, cpp


_add(113, [10], [0], "Nhập một số nguyên n, 0 ≤ n ≤ 46.",
     "Tính và in số Fibonacci F(n) từ F(0) = 0 và F(1) = 1. "
     "Lưu từng số đã tính để sử dụng cho hai vị trí kế tiếp.",
     "O(n)", "O(n)", _number(46), *_two_terms(0, "Khởi tạo số Fibonacci đầu tiên"))

_add(114, [6], [0], "Nhập số bậc n, 0 ≤ n ≤ 45.",
     "Mỗi lần leo 1 hoặc 2 bậc. Phân loại cách leo theo bước cuối để đếm và in số cách lên đúng "
     "bậc n. Có một cách đứng yên khi n bằng 0.",
     "O(n)", "O(n)", _number(45), *_two_terms(1, "Có một cách đến bậc 0 là đứng yên"))

_add(115, [1,100,1,1,1,100,1,1,100,1], [10,15],
     "Nhập chi phí của 2–24 bậc, mỗi chi phí từ 0 đến 999. Đỉnh nằm ở vị trí n ngay sau bậc cuối.",
     "Có thể bắt đầu ở bậc 0 hoặc 1. Trả chi phí của bậc đang đứng rồi lên 1 hoặc 2 bậc. "
     "In chi phí thấp nhất để tới đỉnh.", "O(n)", "O(n)", lambda a: len(a) >= 2 and min(a) >= 0, """
n = len(a)
dp = [0] * (n+1)  #@base Miễn phí khi bắt đầu tại 0 hoặc 1
for i in range(2, n+1):
    one = dp[i-1] + a[i-1]  #@one Tính chi phí nếu bước lên một bậc
    two = dp[i-2] + a[i-2]  #@two Tính chi phí nếu bước lên hai bậc
    dp[i] = min(one, two)  #@choose Chọn cách đến vị trí i rẻ hơn
print(dp[n])  #@out In chi phí tối thiểu để lên đỉnh
""", r"""
int n = a.size();
vector<int> dp(n+1); //@base
for (int i = 2; i <= n; ++i) {
    int one = dp[i-1]+a[i-1]; //@one
    int two = dp[i-2]+a[i-2]; //@two
    dp[i] = min(one,two); //@choose
}
cout << dp[n] << '\n'; //@out
""")

_add(116, [11, 1,2,5], [3, 2,4], _coin_rule,
     "Thử từng mệnh giá làm đồng xu cuối để tối thiểu hóa số xu tạo đúng S. "
     "In số xu ít nhất hoặc −1 nếu không thể đổi.", "O(n(S+1))", "O(S+1)", _coins_ok, """
S = a[0]
dp = [S+1] * (S+1)
dp[0] = 0  #@base Không cần xu nào cho tổng 0
for s in range(1, S+1):
    for i in range(1, len(a)):
        coin = a[i]
        if coin <= s:  #@fit Kiểm tra mệnh giá có vượt quá số tiền đang xét
            dp[s] = min(dp[s], dp[s-coin]+1)  #@minimize Thử dùng thêm một xu mệnh giá này
print(dp[S] if dp[S] <= S else -1)  #@out In số xu tối thiểu hoặc báo không đổi được
""", r"""
int S = a[0];
vector<int> dp(S+1, S+1);
dp[0] = 0; //@base
for (int s = 1; s <= S; ++s) {
    for (int i = 1; i < (int)a.size(); ++i) {
        int coin = a[i];
        if (coin <= s) { //@fit
            dp[s] = min(dp[s], dp[s-coin]+1); //@minimize
        }
    }
}
cout << (dp[S] <= S ? dp[S] : -1) << '\n'; //@out
""")

_add(117, [5], [0], "Nhập một số nguyên n, 0 ≤ n ≤ 19.",
     "Số Catalan C(n) đếm các dạng cây nhị phân có n nút khi phân biệt con trái và con phải. "
     "Chia n−1 nút còn lại cho hai cây con rồi cộng số cách ghép. In C(n).",
     "O(n²)", "O(n)", _number(19), """
n = a[0]
dp = [0] * (n+1)
dp[0] = 1  #@base Có một dạng cây rỗng
for i in range(1, n+1):
    for left in range(i):
        right = i-1-left  #@split Dành một nút làm gốc rồi chia phần còn lại
        ways = dp[left] * dp[right]  #@pairs Ghép độc lập hai cây con
        dp[i] += ways  #@add Cộng số dạng cây của cách chia này
print(dp[n])  #@out In số Catalan thứ n
""", r"""
int n = a[0];
vector<int> dp(n+1);
dp[0] = 1; //@base
for (int i = 1; i <= n; ++i) {
    for (int left = 0; left < i; ++left) {
        int right = i-1-left; //@split
        int ways = dp[left]*dp[right]; //@pairs
        dp[i] += ways; //@add
    }
}
cout << dp[n] << '\n'; //@out
""")

_add(118, [2,7,9,3,1], [0], "Nhập giá trị của 1–24 ngôi nhà theo một hàng, mỗi giá trị từ 0 đến 999.",
     "Chọn các nhà sao cho không có hai nhà kề nhau. So sánh bỏ qua nhà hiện tại với chọn nó "
     "và bỏ nhà trước. In tổng giá trị lớn nhất.", "O(n)", "O(n)", lambda a: min(a) >= 0, """
n = len(a)
dp = [0] * (n+1)
dp[1] = a[0]  #@first Xét riêng nhà đầu tiên
for i in range(2, n+1):
    skip = dp[i-1]  #@skip Giữ kết quả khi bỏ qua nhà này
    take = dp[i-2] + a[i-1]  #@take Chọn nhà này và bỏ nhà liền trước
    dp[i] = max(skip, take)  #@choose Tối ưu trên i nhà đầu
print(dp[n])  #@out In tổng giá trị lớn nhất
""", r"""
int n = a.size();
vector<int> dp(n+1);
dp[1] = a[0]; //@first
for (int i = 2; i <= n; ++i) {
    int skip = dp[i-1]; //@skip
    int take = dp[i-2]+a[i-1]; //@take
    dp[i] = max(skip, take); //@choose
}
cout << dp[n] << '\n'; //@out
""")
