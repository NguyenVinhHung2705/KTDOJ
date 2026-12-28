import { python } from '@codemirror/lang-python'
import { cpp } from '@codemirror/lang-cpp'

const pythonSamples = [
  {
    name: 'BFS · Hàng đợi', input: '0',
    code: `adj = [[1,2], [3,4], [4], [], []]
start = int(input())
visited = [0,0,0,0,0]
queue = [start]
visited[start] = 1
while len(queue):
    u = queue.pop(0)
    print(u)
    for v in adj[u]:
        if not visited[v]:
            visited[v] = 1
            queue.append(v)`,
  },
  {
    name: 'DFS · Cây và đệ quy', input: '',
    code: `tree = [[1,2], [3,4], [5], [], [], []]
visited = [0,0,0,0,0,0]
def dfs(u):
    visited[u] = 1
    print(u)
    for v in tree[u]:
        if not visited[v]:
            dfs(v)
dfs(0)`,
  },
  {
    name: 'Mảng và tham chiếu', input: '8 3 5 1',
    code: `a = numbers()
b = a
for i in range(len(b)):
    b[i] += 2
    print(i, a)
print("Tổng", sum(a))`,
  },
  {
    name: 'Giai thừa đệ quy', input: '5',
    code: `def fact(n):
    if n <= 1:
        return 1
    return n * fact(n - 1)

n = int(input())
answer = fact(n)
print(answer)`,
  },
  {
    name: 'Sắp xếp nổi bọt', input: '9 2 7 3 4',
    code: `a = list(map(int, input().split()))
for end in range(len(a) - 1, 0, -1):
    for j in range(end):
        if a[j] > a[j + 1]:
            a[j], a[j + 1] = a[j + 1], a[j]
    print(a)`,
  },
  {
    name: 'Vòng tham chiếu', input: '',
    code: `a = [1, 2]
b = [a]
a.append(b)
b[0][1] = 8
print(a)
print(b[0] is a)`,
  },
  {
    name: 'Tìm kiếm nhị phân', input: '1 4 6 8 9 15 24\n15',
    code: `a = numbers()
x = int(input())
l, r = 0, len(a) - 1
while l <= r:
    mid = (l + r) // 2
    if a[mid] == x:
        print(mid)
        break
    if a[mid] < x:
        l = mid + 1
    else:
        r = mid - 1
else:
    print(-1)`,
  },
  {
    name: 'Lỗi chỉ số', input: '10 20 30',
    code: `a = numbers()
for i in range(len(a) + 1):
    print(a[i])`,
  },
]

const cppSamples = [
  {
    name: 'Ước chung lớn nhất · Euclid', input: '12 18',
    code: `#include <bits/stdc++.h>
using namespace std;

int main() {
    long long a, b;
    cin >> a >> b;
    long long tmp = gcd(a, b);
    if (tmp == 0) return 0;
    cout << tmp << " " << (a / tmp) + (b / tmp);
    return 0;
}`,
  },
  {
    name: 'BFS · Tìm đường trên lưới', input: '4 5\n..*..\n*...*\n..*..\n.***C',
    code: `#include <bits/stdc++.h>
using namespace std;

int bfs(const vector<vector<char>>& a) {
    int r = a.size(), c = a[0].size();
    if (a[0][0] == '*') return -1;
    vector<vector<int>> dist(r, vector<int>(c, -1));
    queue<pair<int, int>> q;
    int dx[] = {1, 0, -1, 0};
    int dy[] = {0, 1, 0, -1};
    dist[0][0] = 0;
    q.push({0, 0});
    while (!q.empty()) {
        auto [i, j] = q.front();
        q.pop();
        if (a[i][j] == 'C') return dist[i][j];
        for (int k = 0; k < 4; k++) {
            int x = i + dx[k], y = j + dy[k];
            if (x < 0 || y < 0 || x >= r || y >= c) continue;
            if (a[x][y] == '*' || dist[x][y] != -1) continue;
            dist[x][y] = dist[i][j] + 1;
            q.push({x, y});
        }
    }
    return -1;
}

int main() {
    int r, c;
    cin >> r >> c;
    if (r <= 0 || c <= 0) return 0;
    vector<vector<char>> a(r, vector<char>(c));
    for (int i = 0; i < r; i++)
        for (int j = 0; j < c; j++)
            cin >> a[i][j];
    cout << bfs(a) << endl;
}`,
  },
  {
    name: 'Tìm kiếm nhị phân', input: '23',
    code: `#include <iostream>
using namespace std;
int main() {
    int a[] = {3, 8, 11, 14, 23, 27, 31, 42};
    int x; cin >> x;
    int left = 0, right = 7;
    while (left <= right) {
        int mid = (left + right) / 2;
        if (a[mid] == x) {
            cout << mid;
            return 0;
        }
        if (a[mid] < x) left = mid + 1;
        else right = mid - 1;
    }
    cout << -1;
}`,
  },
  {
    name: 'Quy hoạch động · Đếm đường đi', input: '',
    code: `#include <iostream>
int main() {
    int dp[4][5] = {0};
    for (int i = 0; i < 4; i++) {
        for (int j = 0; j < 5; j++) {
            if (i == 0 || j == 0) dp[i][j] = 1;
            else dp[i][j] = dp[i-1][j] + dp[i][j-1];
        }
    }
    std::cout << dp[3][4];
}`,
  },
  {
    name: 'Ngăn xếp và hàng đợi', input: '8 4 7',
    code: `#include <bits/stdc++.h>
using namespace std;
int main() {
    stack<int> st;
    queue<int> q;
    for (int i = 0; i < 3; i++) {
        int x; cin >> x;
        st.push(x);
        q.push(x);
    }
    while (!st.empty()) {
        cout << st.top() << " " << q.front() << endl;
        st.pop();
        q.pop();
    }
}`,
  },
  {
    name: 'Bitmask · Bật và tắt bit', input: '12',
    code: `#include <iostream>
int main() {
    int n; std::cin >> n;
    int mask = 1 << 1;
    n = n | mask;
    n = n & ~(1 << 2);
    std::cout << __builtin_popcount(n);
}`,
  },
  {
    name: 'Sắp xếp nổi bọt', input: '',
    code: `#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int main() {
    vector<int> a = {8, 3, 6, 1, 5, 2};
    int n = a.size();
    for (int end = n - 1; end > 0; --end) {
        for (int j = 0; j < end; ++j) {
            if (a[j] > a[j + 1]) {
                swap(a[j], a[j + 1]);
            }
        }
    }
    for (int x : a)
        cout << x << " ";
    return 0;
}`,
  },
  {
    name: 'Tổng tiền tố', input: '6\n3 -5 7 1 -4 2',
    code: `#include <iostream>
#include <vector>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    for (int i = 1; i < n; ++i)
        a[i] += a[i - 1];
    cout << a[n - 1] << endl;
    return 0;
}`,
  },
  {
    name: 'Giai thừa đệ quy', input: '5',
    code: `#include <iostream>
int fact(int n) {
    if (n <= 1) return 1;
    return n * fact(n - 1);
}

int main() {
    int n;
    std::cin >> n;
    std::cout << fact(n) << std::endl;
    return 0;
}`,
  },
]

const cSamples = [
  {
    name: 'Đảo ngược mảng', input: '',
    code: `#include <stdio.h>
int main(void) {
    int a[] = {7, 3, 9, 2, 5, 1};
    int n = 6;
    for (int i = 0; i < n / 2; ++i) {
        int j = n - 1 - i;
        int temp = a[i];
        a[i] = a[j];
        a[j] = temp;
    }
    for (int k = 0; k < n; ++k)
        printf("%d ", a[k]);
    return 0;
}`,
  },
  {
    name: 'Tìm phần tử lớn nhất', input: '3 8 -5 12 1',
    code: `#include <stdio.h>
int main() {
    int a[5];
    for (int i = 0; i < 5; ++i)
        scanf("%d", &a[i]);
    int best = 0;
    for (int j = 1; j < 5; ++j) {
        if (a[j] > a[best]) best = j;
    }
    printf("a[%d] = %d\\n", best, a[best]);
    return 0;
}`,
  },
  {
    name: 'Tổng mảng đệ quy', input: '',
    code: `#include <stdio.h>
int sum(int a[], int n) {
    if (n == 0) return 0;
    return a[n - 1] + sum(a, n - 1);
}

int main() {
    int a[] = {2, 5, 3, 4};
    int total = sum(a, 4);
    printf("%d\\n", total);
    return 0;
}`,
  },
]

export const languages = [
  {
    label: 'Python', runtime: 'python-mini-1', extensions: [python()], examples: pythonSamples,
    input: 'numbers() đọc một dòng số nguyên. Dùng int(input()) cho một số.',
    help: 'Danh sách, range, len, sum, min, max, append, pop, print và phép chia //.',
  },
  {
    label: 'C++17', runtime: 'cpp17-mini-1', extensions: [cpp()], examples: cppSamples,
    input: 'Dùng cin và cout. Với lưới char, nhập số hàng, số cột rồi từng hàng ký tự ASCII, có thể viết liền.',
    help: 'Hỗ trợ số nguyên an toàn 53 bit, char, vector một hoặc hai chiều, pair, tuple, stack, queue, deque, priority_queue, lambda đệ quy và các thao tác như sort(all(a)). Với BFS, hãy thử lưới nhỏ đến 10×10.',
  },
  {
    label: 'C', runtime: 'c-mini-1', extensions: [cpp()], examples: cSamples,
    input: 'Dùng scanf("%d", &x) để đọc một số nguyên và printf("%d", x) để in kết quả.',
    help: 'int main(), int, long long, mảng một hoặc hai chiều, hàm nhận mảng một chiều, scanf và printf với %d, %lld.',
  },
]

export const samples = languages.flatMap(language => language.examples.map(example => ({
  ...example, language,
})))
