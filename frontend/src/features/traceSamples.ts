import { python } from '@codemirror/lang-python'
import { cpp } from '@codemirror/lang-cpp'

const pythonSamples = [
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
    input: 'Đọc số nguyên bằng cin, ghi kết quả bằng cout. Các số cách nhau bằng khoảng trắng hoặc xuống dòng.',
    help: 'int main(), int, long long, mảng một chiều, vector<int>, for (int x : a), size, push_back, pop_back, back, empty, swap, min và max.',
  },
  {
    label: 'C', runtime: 'c-mini-1', extensions: [cpp()], examples: cSamples,
    input: 'Dùng scanf("%d", &x) để đọc một số nguyên và printf("%d", x) để in kết quả.',
    help: 'int main(), int, long long, mảng một chiều, hàm nhận mảng, scanf và printf với %d, %lld.',
  },
]

export const samples = languages.flatMap(language => language.examples.map(example => ({
  ...example, language,
})))
