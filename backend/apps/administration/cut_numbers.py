"""Local VNOJ recipe for vnoicup26_r2_a. All three programs run only on the review judge."""

SOLUTION = r"""Mỗi thao tác chọn một đoạn gồm ba phần tử liên tiếp. Một phần tử đã chọn có giá trị $-1$, nên các đoạn phải đôi một không giao nhau. Ngược lại, với mọi tập đoạn như vậy, ta có thể chọn chúng theo bất kỳ thứ tự nào.

Gọi $f[i]$ là tổng lớn nhất khi chỉ xét $i$ phần tử đầu. Ta có $f[0]=f[1]=f[2]=0$ với các chỉ số tồn tại. Với $i\ge 3$:

- Nếu bỏ qua $a_i$, kết quả tốt nhất là $f[i-1]$.
- Nếu chọn $a_i$, đoạn cuối phải gồm $a_{i-2},a_{i-1},a_i$. Các đoạn còn lại nằm trong $i-3$ phần tử đầu. Ta đạt được $f[i-3]+a_{i-2}+a_{i-1}+a_i$.

Hai trường hợp bao quát mọi phương án và đều thực hiện được. Do đó lấy giá trị lớn hơn tại mỗi bước sẽ cho đáp án tối ưu $f[n]$.

Mỗi test case cần $O(n)$ thời gian và $O(n)$ bộ nhớ. Dùng số nguyên 64 bit vì tổng có thể vượt giới hạn 32 bit."""

REFERENCE = """import sys
it = iter(map(int, sys.stdin.buffer.read().split()))
for _ in range(next(it)):
    n = next(it)
    a = [next(it) for _ in range(n)]
    f = [0] * (n + 1)
    for i in range(3, n + 1):
        f[i] = max(f[i - 1], f[i - 3] + a[i - 3] + a[i - 2] + a[i - 1])
    print(f[n])
"""

ALTERNATE = r"""#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;
int main() {
    int t;
    cin >> t;
    while (t--) {
        int n;
        cin >> n;
        vector<long long> s(n + 1), best(n + 3);
        for (int i = 0; i < n; ++i) {
            cin >> s[i + 1];
            s[i + 1] += s[i];
        }
        for (int i = n - 3; i >= 0; --i)
            best[i] = max(best[i + 1], s[i + 3] - s[i] + best[i + 3]);
        cout << best[0] << '\n';
    }
}
"""

# A single contiguous block misses optima with gaps between triples.
WRONG = """for _ in range(int(input())):
    n = int(input())
    a = list(map(int, input().split()))
    length = n // 3 * 3
    print(max(sum(a[i:i+length]) for i in range(n-length+1)))
"""


def oracle(values):
    # Minimize discarded weight. State is the length of the current kept run modulo three.
    full, one, two = 0, 10**18, 10**18
    for x in values:
        full, one, two = min(full + x, two), full, one
    return sum(values) - full


def build(r, add):
    def batch(rows):
        data = [str(len(rows))]
        for row in rows:
            data.extend([str(len(row)), " ".join(map(str, row))])
        add("\n".join(data), "\n".join(str(oracle(row)) for row in rows))

    high = 10**9
    batch([[1], [high, high], [high]*3, [1, high, 1, high]])
    batch([[10, 10, 10, 1, 10, 10, 10], [high, 1, 1, 1, 1, high]])
    batch([[i+1]*5 for i in range(1000)])
    batch([[high]*5000])
    batch([[1]*4999])
    batch([list(range(1, 5001))])
    batch([list(range(5000, 0, -1))])
    batch([[high, 1, 1, high, 1]*1000])
    for n in [*range(3, 17), 97, 128, 1024, 4998, 4999, 5000]:
        batch([[r.randint(1, high if n > 16 else 20) for _ in range(n)] for _ in range(min(12, 5000//n))])
    return dict(topic="Quy hoạch động", difficulty="Trung bình", algorithm="", points=500,
                scoring="all", solution=SOLUTION, reference=REFERENCE, alternate=ALTERNATE, wrong=WRONG)
