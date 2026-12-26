"""Các chương trình minh họa thuật toán 1–44. Chỉ số bắt đầu từ 0."""

from textwrap import indent


SPECS = {}


def _add(idx, sample, edge, rule, intro, time, space, valid, py, cpp):
    def check(a):
        return (1 <= len(a) <= 24
                and all(type(x) is int and -999 <= x <= 999 for x in a)
                and valid(a))

    SPECS[idx] = dict(sample=sample, edge=edge, rule=rule, intro=intro,
                      time=time, space=space, valid=check, py=py, cpp=cpp)


_ARRAY = "Nhập 1–18 số nguyên trong [-999, 999]."
_PRINT = "print(*a)  #@output In mảng kết quả.\n"
_COUT = r"""for (int j = 0; j < (int)a.size(); ++j) {
    cout << a[j] << (j + 1 == (int)a.size() ? '\n' : ' ');  //@output
}
"""


def _array(idx, sample, edge, intro, time, space, py, cpp,
           rule=_ARRAY, valid=lambda a: len(a) <= 18):
    _add(idx, sample, edge, rule, intro, time, space, valid,
         py + _PRINT, cpp + _COUT)


_array(1, [5, 1, 4, 2, 8, 0], [-2, 0, 0, 3],
       "Đổi chỗ hai số kề nhau nếu sai thứ tự. Mỗi lượt đưa số lớn nhất còn lại về cuối. Dừng sớm nếu mảng đã tăng dần.",
       "O(n²)", "O(1)", """
for end in range(len(a) - 1, 0, -1):
    changed = False  #@start Bắt đầu lượt mới.
    for j in range(end):
        if a[j] > a[j + 1]:  #@compare So sánh hai số kề nhau.
            a[j], a[j + 1] = a[j + 1], a[j]  #@swap Chuyển số lớn hơn sang phải.
            changed = True
    if not changed:  #@check Dừng nếu cả lượt không có đổi chỗ.
        break
""", r"""
for (int end = (int)a.size() - 1; end > 0; --end) {
    bool changed = false;  //@start
    for (int j = 0; j < end; ++j) {
        if (a[j] > a[j + 1]) {  //@compare
            swap(a[j], a[j + 1]);  //@swap
            changed = true;
        }
    }
    if (!changed) break;  //@check
}
""")


_array(2, [64, 25, 12, 22, 11], [2, -2, -2],
       "Chọn số nhỏ nhất trong phần chưa sắp xếp và đưa nó về đầu phần đó để tạo mảng tăng dần.",
       "O(n²)", "O(1)", """
for i in range(len(a) - 1):
    best = i  #@start Tạm chọn vị trí đầu của đoạn còn lại.
    for j in range(i + 1, len(a)):
        if a[j] < a[best]:  #@compare Tìm giá trị nhỏ hơn ứng viên.
            best = j  #@select Ghi nhớ vị trí nhỏ nhất mới.
    a[i], a[best] = a[best], a[i]  #@place Đặt số nhỏ nhất vào vị trí i.
""", r"""
for (int i = 0; i + 1 < (int)a.size(); ++i) {
    int best = i;  //@start
    for (int j = i + 1; j < (int)a.size(); ++j) {
        if (a[j] < a[best]) {  //@compare
            best = j;  //@select
        }
    }
    swap(a[i], a[best]);  //@place
}
""")


def _insertion(shell):
    loop = """for i in range(gap, len(a)):
    key = a[i]  #@pick Giữ lại giá trị cần chèn.
    j = i
    while j >= gap and a[j - gap] > key:  #@compare Kiểm tra phần tử đứng trước trong nhóm.
        a[j] = a[j - gap]  #@shift Dịch giá trị lớn hơn về sau.
        j -= gap
    a[j] = key  #@insert Chèn giá trị vào khoảng trống.
"""
    c_loop = r"""for (int i = gap; i < (int)a.size(); ++i) {
    int key = a[i];  //@pick
    int j = i;
    while (j >= gap && a[j - gap] > key) {  //@compare
        a[j] = a[j - gap];  //@shift
        j -= gap;
    }
    a[j] = key;  //@insert
}
"""
    if shell:
        py = "gap = len(a) // 2\nwhile gap > 0:  #@gap Xét các nhóm chỉ số cách nhau gap.\n"
        cpp = "for (int gap = a.size() / 2; gap > 0; gap /= 2) {  //@gap\n"
        return (py + indent(loop, "    ") + "    gap //= 2\n",
                cpp + indent(c_loop, "    ") + "}\n")
    return loop.replace("gap", "1"), c_loop.replace("gap", "1")


_array(3, [8, 3, 5, 1, 4], [1, 1, -1],
       "Duy trì đoạn đầu đã tăng dần. Với mỗi phần tử mới, dịch các số lớn hơn sang phải để chèn nó đúng chỗ.",
       "O(n²)", "O(1)", *_insertion(False))


_array(4, [4, 2, 7, 3, 1, 6, 5], [3, 3, 3, 3],
       "Chọn phần tử cuối làm chốt, gom các số nhỏ hơn chốt về bên trái rồi sắp xếp đệ quy hai phần. Trung bình mất O(n log n), trường hợp xấu nhất mất O(n²).",
       "O(n²)", "O(n)", """
def quick(left, right):
    if left >= right:  #@base Đoạn có nhiều nhất một phần tử đã có thứ tự.
        return
    pivot = a[right]  #@pivot Chọn chốt ở cuối đoạn.
    p = left
    for j in range(left, right):
        if a[j] < pivot:  #@compare Xét phần tử thuộc phía nhỏ hơn chốt.
            a[p], a[j] = a[j], a[p]  #@swap Mở rộng phần bên trái.
            p += 1
    a[p], a[right] = a[right], a[p]  #@place Đặt chốt vào vị trí cuối cùng của nó.
    quick(left, p - 1)  #@left Sắp xếp bên trái.
    quick(p + 1, right)  #@right Sắp xếp bên phải.

quick(0, len(a) - 1)
""", r"""
function<void(int,int)> quick = [&](int left, int right) {
    if (left >= right) return;  //@base
    int pivot = a[right];  //@pivot
    int p = left;
    for (int j = left; j < right; ++j) {
        if (a[j] < pivot) {  //@compare
            swap(a[p], a[j]);  //@swap
            ++p;
        }
    }
    swap(a[p], a[right]);  //@place
    quick(left, p - 1);  //@left
    quick(p + 1, right);  //@right
};
quick(0, a.size() - 1);
""")


_array(5, [8, 3, 7, 4, 9, 2, 6], [0, -1, 0, -1],
       "Chia đôi mảng đến từng phần tử. Trộn hai nửa đã tăng dần bằng cách luôn lấy số nhỏ hơn ở hai đầu đọc, ưu tiên nửa trái khi bằng nhau.",
       "O(n log n)", "O(n)", """
def sort_part(lo, hi):
    if hi - lo <= 1:  #@base Đoạn từ lo đến trước hi đã có thứ tự.
        return
    mid = (lo + hi) // 2  #@split Chia đoạn thành hai nửa.
    sort_part(lo, mid)
    sort_part(mid, hi)
    i, j = lo, mid
    buf = []  #@merge Bắt đầu trộn hai nửa đã sắp xếp.
    while i < mid or j < hi:
        if j == hi or (i < mid and a[i] <= a[j]):  #@choose Chọn đầu đọc có giá trị nhỏ hơn.
            buf.append(a[i])  #@left Lấy từ nửa trái.
            i += 1
        else:
            buf.append(a[j])  #@right Lấy từ nửa phải.
            j += 1
    a[lo:hi] = buf  #@copy Ghi đoạn đã trộn vào mảng.

sort_part(0, len(a))
""", r"""
function<void(int,int)> sort_part = [&](int lo, int hi) {
    if (hi - lo <= 1) return;  //@base
    int mid = (lo + hi) / 2;  //@split
    sort_part(lo, mid);
    sort_part(mid, hi);
    int i = lo, j = mid;
    vector<int> buf;  //@merge
    while (i < mid || j < hi) {
        if (j == hi || (i < mid && a[i] <= a[j])) {  //@choose
            buf.push_back(a[i]);  //@left
            ++i;
        } else {
            buf.push_back(a[j]);  //@right
            ++j;
        }
    }
    copy(buf.begin(), buf.end(), a.begin() + lo);  //@copy
};
sort_part(0, a.size());
""")


_array(6, [4, 10, 3, 5, 1, 8], [2, 1],
       "Dựng đống cực đại để số lớn nhất nằm ở gốc. Đổi gốc với phần tử cuối đống, thu nhỏ đống rồi khôi phục tính chất đống.",
       "O(n log n)", "O(1)", """
def sift(root, size):
    while 2 * root + 1 < size:
        child = 2 * root + 1  #@child Tìm con trái của nút hiện tại.
        if child + 1 < size and a[child + 1] > a[child]:  #@choose Chọn con lớn hơn.
            child += 1
        if a[root] >= a[child]:  #@check Dừng nếu cha đã lớn nhất.
            break
        a[root], a[child] = a[child], a[root]  #@swap Đẩy giá trị nhỏ xuống dưới.
        root = child

n = len(a)
for i in range(n // 2 - 1, -1, -1):
    sift(i, n)  #@build Dựng đống từ nút trong cuối cùng về gốc.
for end in range(n - 1, 0, -1):
    a[0], a[end] = a[end], a[0]  #@extract Đưa số lớn nhất còn lại về cuối.
    sift(0, end)  #@repair Sửa lại đống sau khi thu nhỏ.
""", r"""
auto sift = [&](int root, int size) {
    while (2 * root + 1 < size) {
        int child = 2 * root + 1;  //@child
        if (child + 1 < size && a[child + 1] > a[child]) ++child;  //@choose
        if (a[root] >= a[child]) break;  //@check
        swap(a[root], a[child]);  //@swap
        root = child;
    }
};
int n = a.size();
for (int i = n / 2 - 1; i >= 0; --i) {
    sift(i, n);  //@build
}
for (int end = n - 1; end > 0; --end) {
    swap(a[0], a[end]);  //@extract
    sift(0, end);  //@repair
}
""")


_array(7, [4, -1, 2, 2, 1, 0, -1], [7, 7, 7],
       "Đếm số lần xuất hiện của từng giá trị rồi ghi lại theo thứ tự tăng. Trừ giá trị nhỏ nhất để xử lý cả số âm. k là số giá trị nguyên từ min đến max.",
       "O(n + k)", "O(k)", """
lo, hi = min(a), max(a)  #@range Xác định miền giá trị.
count = [0] * (hi - lo + 1)
for x in a:
    count[x - lo] += 1  #@count Tăng tần suất của x.
pos = 0
for i in range(len(count)):
    for j in range(count[i]):  #@repeat Lặp theo số lần xuất hiện.
        a[pos] = lo + i  #@write Ghi giá trị tiếp theo vào mảng.
        pos += 1
""", r"""
int lo = *min_element(a.begin(), a.end()), hi = *max_element(a.begin(), a.end());  //@range
vector<int> count(hi - lo + 1);
for (int x : a) {
    ++count[x - lo];  //@count
}
int pos = 0;
for (int i = 0; i < (int)count.size(); ++i) {
    for (int j = 0; j < count[i]; ++j) {  //@repeat
        a[pos] = lo + i;  //@write
        ++pos;
    }
}
""", "Nhập 1–24 số nguyên trong [-999, 999], số lớn nhất trừ số nhỏ nhất không quá 23.",
       lambda a: max(a) - min(a) <= 23)


_array(8, [170, 45, 75, 90, 802, 24, 2, 66], [0, 10, 0, 100],
       "Sắp xếp ổn định theo từng chữ số, từ hàng đơn vị lên cao. Mỗi lượt giữ thứ tự cũ giữa các số có cùng chữ số đang xét. d là số chữ số của số lớn nhất.",
       "O(d(n + 10))", "O(n + 10)", """
place = 1
limit = max(a)
while place <= limit:
    bins = [[] for _ in range(10)]  #@reset Tạo mười nhóm cho hàng đang xét.
    for x in a:
        digit = (x // place) % 10  #@digit Tách chữ số tại hàng hiện tại.
        bins[digit].append(x)  #@group Đưa x vào cuối nhóm tương ứng.
    pos = 0
    for group in bins:
        for x in group:
            a[pos] = x  #@write Ghép các nhóm từ 0 đến 9.
            pos += 1
    place *= 10  #@advance Chuyển sang hàng cao hơn.
""", r"""
int place = 1;
int limit = *max_element(a.begin(), a.end());
while (place <= limit) {
    vector<vector<int>> bins(10);  //@reset
    for (int x : a) {
        int digit = (x / place) % 10;  //@digit
        bins[digit].push_back(x);  //@group
    }
    int pos = 0;
    for (const auto& group : bins) {
        for (int x : group) {
            a[pos] = x;  //@write
            ++pos;
        }
    }
    place *= 10;  //@advance
}
""", "Nhập 1–24 số nguyên trong [0, 999].", lambda a: min(a) >= 0)


_array(9, [42, 32, 33, 52, 37, 47, 51, 12], [99, 90, 99, 91],
       "Chia số vào mười nhóm theo hàng chục. Sắp xếp chèn trong từng nhóm và ghép theo thứ tự nhóm. Trường hợp xấu nhất xảy ra khi các số dồn vào một nhóm.",
       "O(n²)", "O(n + 10)", """
bins = [[] for _ in range(10)]
for x in a:
    b = x // 10  #@index Chọn nhóm theo hàng chục.
    bins[b].append(x)  #@group Thêm số vào nhóm.
pos = 0
for group in bins:
    for i in range(1, len(group)):
        key = group[i]  #@pick Chọn số cần chèn trong nhóm.
        j = i
        while j > 0 and group[j - 1] > key:
            group[j] = group[j - 1]  #@shift Dịch số lớn hơn sang phải.
            j -= 1
        group[j] = key  #@insert Chèn vào đúng vị trí.
    for x in group:
        a[pos] = x  #@write Nối nhóm đã có thứ tự vào kết quả.
        pos += 1
""", r"""
vector<vector<int>> bins(10);
for (int x : a) {
    int b = x / 10;  //@index
    bins[b].push_back(x);  //@group
}
int pos = 0;
for (auto& group : bins) {
    for (int i = 1; i < (int)group.size(); ++i) {
        int key = group[i];  //@pick
        int j = i;
        while (j > 0 && group[j - 1] > key) {
            group[j] = group[j - 1];  //@shift
            --j;
        }
        group[j] = key;  //@insert
    }
    for (int x : group) {
        a[pos] = x;  //@write
        ++pos;
    }
}
""", "Nhập 1–18 số nguyên trong [0, 99].", lambda a: len(a) <= 18 and min(a) >= 0 and max(a) <= 99)


_array(10, [12, 34, 54, 2, 3, 6, 7, 8], [4, 3, 2, 1],
       "Sắp xếp chèn các nhóm có chỉ số cách đều nhau. Giảm một nửa khoảng cách sau mỗi lượt, đến khoảng cách 1 thì hoàn tất sắp xếp tăng dần.",
       "O(n²)", "O(1)", *_insertion(True))


_KEY = "x = a.pop()  #@key Tách giá trị cần tìm ở cuối mảng.\n"
_KEY_CPP = "int x = a.back();  //@key\na.pop_back();\n"
_SORTED = "Nhập 1–23 số nguyên không giảm rồi đến khóa x. Mọi số thuộc [-999, 999]."


def _sorted_key(a):
    return len(a) >= 2 and a[:-1] == sorted(a[:-1])


def _search(idx, sample, edge, intro, time, py, cpp):
    rule = _SORTED
    valid = _sorted_key
    if idx == 11:
        rule = "Nhập 1–23 số nguyên rồi đến khóa x. Mọi số thuộc [-999, 999]."
        valid = lambda a: len(a) >= 2
    if idx not in (13, 14):
        intro += " In chỉ số từ 0 của một phần tử bằng x, hoặc -1 nếu không tìm thấy."
        py = "ans = -1\n" + py
        cpp = "int ans = -1;\n" + cpp
    _add(idx, sample, edge, rule, intro, time, "O(1)", valid,
         _KEY + py + "print(ans)  #@output In chỉ số kết quả.\n",
         _KEY_CPP + cpp + "cout << ans << '\\n';  //@output\n")


_search(11, [8, 3, 5, 3, 2, 3], [6, 1, -4, 0],
        "Duyệt lần lượt từ trái qua phải và dừng tại lần xuất hiện đầu tiên của x.",
        "O(n)", """
for i in range(len(a)):
    if a[i] == x:  #@compare Đối chiếu phần tử hiện tại với khóa.
        ans = i  #@found Lưu vị trí khớp đầu tiên.
        break
""", r"""
for (int i = 0; i < (int)a.size(); ++i) {
    if (a[i] == x) {  //@compare
        ans = i;  //@found
        break;
    }
}
""")


_BINARY = """
while lo <= hi:
    mid = (lo + hi) // 2  #@middle Chọn điểm giữa đoạn còn lại.
    if a[mid] == x:  #@compare Kiểm tra khóa tại điểm giữa.
        ans = mid
        break
    if a[mid] < x:
        lo = mid + 1  #@right Bỏ nửa trái và điểm giữa.
    else:
        hi = mid - 1  #@left Bỏ nửa phải và điểm giữa.
"""
_BINARY_CPP = r"""
while (lo <= hi) {
    int mid = (lo + hi) / 2;  //@middle
    if (a[mid] == x) {  //@compare
        ans = mid;
        break;
    }
    if (a[mid] < x) {
        lo = mid + 1;  //@right
    } else {
        hi = mid - 1;  //@left
    }
}
"""

_search(12, [1, 3, 5, 7, 9, 11, 13, 11], [1, 2, 4, 8, 3],
        "So sánh với phần tử giữa để loại một nửa khoảng tìm kiếm sau mỗi lần thử.",
        "O(log n)", "lo, hi = 0, len(a) - 1\n" + _BINARY,
        "int lo = 0, hi = (int)a.size() - 1;\n" + _BINARY_CPP)


def _bound(idx, op, intro, edge):
    py = """
lo, hi = 0, len(a)
while lo < hi:
    mid = (lo + hi) // 2  #@middle Chia đôi khoảng từ lo đến trước hi.
    if a[mid] OP x:  #@compare Kiểm tra xem vị trí chèn phải nằm sau mid.
        lo = mid + 1  #@right Bỏ các vị trí đến hết mid.
    else:
        hi = mid  #@left Giữ mid làm vị trí chèn có thể có.
ans = lo
"""
    cpp = r"""
int lo = 0, hi = a.size();
while (lo < hi) {
    int mid = (lo + hi) / 2;  //@middle
    if (a[mid] OP x) {  //@compare
        lo = mid + 1;  //@right
    } else {
        hi = mid;  //@left
    }
}
int ans = lo;
"""
    _search(idx, [1, 3, 3, 3, 7, 9, 3], edge,
            intro + " In chỉ số từ 0, hoặc n nếu phải chèn ở cuối.",
            "O(log n)", py.replace("OP", op), cpp.replace("OP", op))


_bound(13, "<", "Tìm nhị phân vị trí đầu tiên có giá trị ≥ x để chèn trước các phần tử bằng x.", [2, 4, 6, 1])
_bound(14, "<=", "Tìm nhị phân vị trí đầu tiên có giá trị > x để chèn sau các phần tử bằng x.", [2, 4, 6, 6])


_search(15, [1, 3, 4, 7, 9, 10, 14, 15, 20, 15], [3, 5, 7, 9, 12],
        "Nhảy qua từng khối dài khoảng √n khi cuối khối còn nhỏ hơn x. Quét tuần tự trong khối đầu tiên có thể chứa x.",
        "O(√n)", """
from math import isqrt
n = len(a)
step = isqrt(n)
lo = 0
while lo < n:
    hi = min(lo + step, n) - 1  #@block Tìm cuối khối, kể cả khối ngắn cuối cùng.
    if a[hi] >= x:  #@check Kiểm tra xem có thể dừng nhảy chưa.
        for i in range(lo, hi + 1):
            if a[i] == x:  #@scan Dò từng vị trí trong khối.
                ans = i
                break
        break
    lo = hi + 1  #@jump Nhảy sang khối tiếp theo.
""", r"""
int n = a.size(), step = (int)sqrt(n);
int lo = 0;
while (lo < n) {
    int hi = min(lo + step, n) - 1;  //@block
    if (a[hi] >= x) {  //@check
        for (int i = lo; i <= hi; ++i) {
            if (a[i] == x) {  //@scan
                ans = i;
                break;
            }
        }
        break;
    }
    lo = hi + 1;  //@jump
}
""")


_search(16, [10, 12, 18, 20, 28, 30, 42, 28], [5, 5, 5, 5],
        "Ước lượng vị trí khóa theo tỷ lệ giữa hai giá trị biên. Cách này hiệu quả khi dữ liệu phân bố đều, nhưng có thể cần quét tuyến tính.",
        "O(n)", """
lo, hi = 0, len(a) - 1
while lo <= hi and a[lo] <= x <= a[hi]:  #@range Chỉ tiếp tục nếu x nằm trong miền giá trị.
    if a[lo] == a[hi]:  #@flat Hai đầu đều bằng x, tránh chia cho 0.
        ans = lo
        break
    pos = lo + (x - a[lo]) * (hi - lo) // (a[hi] - a[lo])  #@estimate Nội suy vị trí.
    if a[pos] == x:  #@compare Kiểm tra vị trí dự đoán.
        ans = pos
        break
    if a[pos] < x:
        lo = pos + 1  #@right Tăng cận dưới.
    else:
        hi = pos - 1  #@left Giảm cận trên.
""", r"""
int lo = 0, hi = (int)a.size() - 1;
while (lo <= hi && a[lo] <= x && x <= a[hi]) {  //@range
    if (a[lo] == a[hi]) {  //@flat
        ans = lo;
        break;
    }
    int pos = lo + (x - a[lo]) * (hi - lo) / (a[hi] - a[lo]);  //@estimate
    if (a[pos] == x) {  //@compare
        ans = pos;
        break;
    }
    if (a[pos] < x) {
        lo = pos + 1;  //@right
    } else {
        hi = pos - 1;  //@left
    }
}
""")


_search(17, [1, 2, 3, 5, 8, 13, 21, 34, 55, 21], [7, 7],
        "Nhân đôi chỉ số thăm dò đến khi chạm hoặc vượt khóa hay ra khỏi mảng. Tìm nhị phân trong khoảng vừa xác định.",
        "O(log n)", """
bound = 1
while bound < len(a) and a[bound] < x:
    bound *= 2  #@double Nhân đôi chỉ số thăm dò.
lo = bound // 2
hi = min(bound, len(a) - 1)  #@limit Giới hạn khoảng tìm kiếm trong mảng.
""" + _BINARY, r"""
int bound = 1;
while (bound < (int)a.size() && a[bound] < x) {
    bound *= 2;  //@double
}
int lo = bound / 2;
int hi = min(bound, (int)a.size() - 1);  //@limit
""" + _BINARY_CPP)


_search(18, [1, 2, 4, 6, 7, 9, 10, 12, 16, 7], [2, 4, 3],
        "Chọn hai mốc chia đoạn đã sắp xếp thành ba phần. So sánh với cả hai mốc để giữ lại phần có thể chứa khóa.",
        "O(log n)", """
lo, hi = 0, len(a) - 1
while lo <= hi:
    step = (hi - lo) // 3  #@divide Tính khoảng cách từ mỗi biên đến mốc.
    p, q = lo + step, hi - step
    if a[p] == x:  #@first So sánh tại mốc trái.
        ans = p
        break
    if a[q] == x:  #@second So sánh tại mốc phải.
        ans = q
        break
    if x < a[p]:
        hi = p - 1  #@left Giữ phần trái.
    elif x > a[q]:
        lo = q + 1  #@right Giữ phần phải.
    else:
        lo, hi = p + 1, q - 1  #@middle Giữ phần giữa.
""", r"""
int lo = 0, hi = (int)a.size() - 1;
while (lo <= hi) {
    int step = (hi - lo) / 3;  //@divide
    int p = lo + step, q = hi - step;
    if (a[p] == x) {  //@first
        ans = p;
        break;
    }
    if (a[q] == x) {  //@second
        ans = q;
        break;
    }
    if (x < a[p]) {
        hi = p - 1;  //@left
    } else if (x > a[q]) {
        lo = q + 1;  //@right
    } else {
        lo = p + 1, hi = q - 1;  //@middle
    }
}
""")


_NUMBERS = "Nhập 1–24 số nguyên trong [-999, 999]."


def _any_array(a):
    return True  # _add đã kiểm tra độ dài và miền giá trị chung.


_array(19, [1, 2, 3, 4, 5], [-7],
       "Đảo ngược mảng tại chỗ bằng cách đổi từng cặp đối xứng rồi tiến hai đầu vào giữa.",
       "O(n)", "O(1)", """
left, right = 0, len(a) - 1
while left < right:  #@check Kiểm tra còn cặp cần đổi hay không.
    a[left], a[right] = a[right], a[left]  #@swap Đổi chỗ hai phần tử đối xứng.
    left += 1  #@move Tiến hai đầu vào giữa.
    right -= 1
""", r"""
int left = 0, right = (int)a.size() - 1;
while (left < right) {  //@check
    swap(a[left], a[right]);  //@swap
    ++left;  //@move
    --right;
}
""", _NUMBERS, _any_array)


_array(20, [0, 1, 0, 3, 12], [0, 0, 0],
       "Dồn các số khác 0 về đầu theo thứ tự ban đầu. Mỗi lần đổi chỗ, số 0 được chuyển về phần phía sau.",
       "O(n)", "O(1)", """
write = 0
for i in range(len(a)):
    if a[i] != 0:  #@check Bỏ qua các số 0.
        a[write], a[i] = a[i], a[write]  #@swap Đưa số khác 0 về vị trí trống đầu tiên.
        write += 1  #@advance Mở rộng đoạn đã dồn.
""", r"""
int write = 0;
for (int i = 0; i < (int)a.size(); ++i) {
    if (a[i] != 0) {  //@check
        swap(a[write], a[i]);  //@swap
        ++write;  //@advance
    }
}
""", _NUMBERS, _any_array)


_add(21, [1, 2, 4, 7, 11, 15, 9], [1, 3, 6, 2],
     "Nhập 2–23 số nguyên không giảm rồi đến tổng x. Mọi số thuộc [-999, 999].",
     "Dùng hai đầu của mảng đã sắp xếp để tăng hoặc giảm tổng. In hai chỉ số khác nhau từ 0 có tổng giá trị bằng x, hoặc -1 -1 nếu không có.",
     "O(n)", "O(1)", lambda a: len(a) >= 3 and _sorted_key(a), _KEY + """
left, right = 0, len(a) - 1
while left < right:
    total = a[left] + a[right]  #@sum Tính tổng của cặp hiện tại.
    if total == x:  #@match Dừng khi tổng bằng x.
        break
    if total < x:
        left += 1  #@increase Bỏ số nhỏ để tăng tổng.
    else:
        right -= 1  #@decrease Bỏ số lớn để giảm tổng.
if left >= right:
    left = right = -1  #@miss Đánh dấu không có cặp phù hợp.
print(left, right)  #@output In cặp chỉ số.
""", _KEY_CPP + r"""
int left = 0, right = (int)a.size() - 1;
while (left < right) {
    int total = a[left] + a[right];  //@sum
    if (total == x) break;  //@match
    if (total < x) {
        ++left;  //@increase
    } else {
        --right;  //@decrease
    }
}
if (left >= right) {
    left = right = -1;  //@miss
}
cout << left << ' ' << right << '\n';  //@output
""")


_array(22, [2, 0, 2, 1, 1, 0], [2, 2, 0, 0],
       "Phân hoạch mảng thành ba vùng 0, 1, 2 trong một lượt. Phần chưa xét nằm từ mid đến high, kể cả hai đầu.",
       "O(n)", "O(1)", """
low = mid = 0
high = len(a) - 1
while mid <= high:
    if a[mid] == 0:  #@inspect Phân loại phần tử đầu vùng chưa xét.
        a[low], a[mid] = a[mid], a[low]  #@zero Mở rộng vùng 0 ở đầu.
        low += 1
        mid += 1
    elif a[mid] == 1:
        mid += 1  #@one Giữ số 1 ở giữa.
    else:
        a[mid], a[high] = a[high], a[mid]  #@two Đưa 2 về cuối và xét lại vị trí mid.
        high -= 1
""", r"""
int low = 0, mid = 0, high = (int)a.size() - 1;
while (mid <= high) {
    if (a[mid] == 0) {  //@inspect
        swap(a[low], a[mid]);  //@zero
        ++low;
        ++mid;
    } else if (a[mid] == 1) {
        ++mid;  //@one
    } else {
        swap(a[mid], a[high]);  //@two
        --high;
    }
}
""", "Nhập 1–24 số, mỗi số là 0, 1 hoặc 2.", lambda a: all(x in (0, 1, 2) for x in a))


_add(23, [1, 8, 6, 2, 5, 4, 8, 3, 7], [0, 9],
     "Nhập 2–24 chiều cao nguyên trong [0, 999]. Hai cột kề nhau cách nhau một đơn vị.",
     "Tìm diện tích chứa nước lớn nhất giữa hai cột. Chiều cao bị giới hạn bởi cột thấp hơn nên giữ cột đó và giảm chiều rộng sẽ không cải thiện kết quả.",
     "O(n)", "O(1)", lambda a: len(a) >= 2 and min(a) >= 0, """
left, right = 0, len(a) - 1
best = 0
while left < right:
    area = (right - left) * min(a[left], a[right])  #@area Tính diện tích giữa hai cột.
    best = max(best, area)  #@best Cập nhật diện tích lớn nhất.
    if a[left] <= a[right]:
        left += 1  #@left Bỏ cột trái thấp hơn hoặc bằng.
    else:
        right -= 1  #@right Bỏ cột phải thấp hơn.
print(best)  #@output In diện tích lớn nhất.
""", r"""
int left = 0, right = (int)a.size() - 1, best = 0;
while (left < right) {
    int area = (right - left) * min(a[left], a[right]);  //@area
    best = max(best, area);  //@best
    if (a[left] <= a[right]) {
        ++left;  //@left
    } else {
        --right;  //@right
    }
}
cout << best << '\n';  //@output
""")


_array(24, [0, 0, 1, 1, 1, 2, 2, 3], [-2, -2, -2],
       "Giữ một bản sao của mỗi giá trị bằng cách so với số vừa ghi. Thu ngắn mảng và in các giá trị phân biệt theo thứ tự tăng.",
       "O(n)", "O(1)", """
write = 1
for i in range(1, len(a)):
    if a[i] != a[write - 1]:  #@compare Kiểm tra xem giá trị có mới không.
        a[write] = a[i]  #@save Ghi giá trị mới vào đoạn đầu.
        write += 1
while len(a) > write:
    a.pop()  #@trim Bỏ vị trí dư ở cuối.
""", r"""
int write = 1;
for (int i = 1; i < (int)a.size(); ++i) {
    if (a[i] != a[write - 1]) {  //@compare
        a[write] = a[i];  //@save
        ++write;
    }
}
while ((int)a.size() > write) {
    a.pop_back();  //@trim
}
""", "Nhập 1–24 số nguyên không giảm trong [-999, 999].", lambda a: a == sorted(a))


_add(25, [1, 2, 3, 4, 2], [2, -1, 1],
     "Nhập n số với 1 ≤ n ≤ 24. Bắt đầu ở 0, a[i] là chỉ số kế tiếp từ 0 đến n−1 hoặc -1 nếu kết thúc.",
     "Rùa đi một bước, thỏ đi hai bước. Nếu gặp nhau, đưa rùa về đầu rồi cho cả hai đi cùng tốc độ để tìm lối vào chu trình. In chỉ số này hoặc -1 nếu không có chu trình.",
     "O(n)", "O(1)", lambda a: all(-1 <= x < len(a) for x in a), """
slow = fast = 0
entry = -1
while fast != -1 and a[fast] != -1:  #@check Kiểm tra thỏ có thể đi tiếp.
    slow = a[slow]  #@slow Rùa đi một bước.
    fast = a[a[fast]]  #@fast Thỏ đi hai bước.
    if slow == fast:  #@meet Kiểm tra điểm gặp trong chu trình.
        slow = 0  #@reset Đưa rùa về đầu đường đi.
        while slow != fast:
            slow, fast = a[slow], a[fast]  #@walk Tiến đồng thời đến lối vào.
        entry = slow  #@entry Ghi nhận lối vào chu trình.
        break
print(entry)  #@output In chỉ số lối vào hoặc -1.
""", r"""
int slow = 0, fast = 0, entry = -1;
while (fast != -1 && a[fast] != -1) {  //@check
    slow = a[slow];  //@slow
    fast = a[a[fast]];  //@fast
    if (slow == fast) {  //@meet
        slow = 0;  //@reset
        while (slow != fast) {
            slow = a[slow], fast = a[fast];  //@walk
        }
        entry = slow;  //@entry
        break;
    }
}
cout << entry << '\n';  //@output
""")


_WINDOW_RULE = "Nhập n số trong [-999, 999] rồi đến độ dài k, với 1 ≤ k ≤ n ≤ 23."
_WINDOW = """
k = a.pop()  #@size Tách độ dài cửa sổ.
total = 0
for i in range(k):
    total += a[i]  #@initial Cộng từng số của cửa sổ đầu tiên.
"""
_WINDOW_CPP = r"""
int k = a.back();  //@size
a.pop_back();
int total = 0;
for (int i = 0; i < k; ++i) {
    total += a[i];  //@initial
}
"""
_SLIDE = """
for right in range(k, len(a)):
    total -= a[right - k]  #@remove Trừ số rời khỏi cửa sổ.
    total += a[right]  #@add Cộng số mới ở bên phải.
"""
_SLIDE_CPP = r"""
for (int right = k; right < (int)a.size(); ++right) {
    total -= a[right - k];  //@remove
    total += a[right];  //@add
"""


def _window(a):
    return 1 <= a[-1] < len(a)


_add(26, [2, 1, 5, 1, 3, 2, 3], [-5, -2, -4, 2], _WINDOW_RULE,
     "Tìm tổng lớn nhất của k phần tử liên tiếp. Khởi tạo bằng tổng cửa sổ đầu tiên để xử lý cả mảng toàn số âm.",
     "O(n)", "O(1)", _window, _WINDOW + "best = total\n" + _SLIDE + """
    best = max(best, total)  #@best Giữ tổng lớn nhất đã gặp.
print(best)  #@output In tổng lớn nhất.
""", _WINDOW_CPP + "int best = total;\n" + _SLIDE_CPP + r"""
    best = max(best, total);  //@best
}
cout << best << '\n';  //@output
""")


_add(27, [1, 3, -1, -3, 5, 3, 3], [2, 4, 6, 3], _WINDOW_RULE,
     "Tính tổng của mọi đoạn liên tiếp dài k từ trái sang phải. Mỗi lần dịch cửa sổ chỉ cần một phép trừ và một phép cộng.",
     "O(n)", "O(n)", _window, _WINDOW + "sums = [total]\n" + _SLIDE + """
    sums.append(total)  #@save Lưu tổng cửa sổ mới.
print(*sums)  #@output In các tổng theo thứ tự cửa sổ.
""", _WINDOW_CPP + "vector<int> sums{total};\n" + _SLIDE_CPP + r"""
    sums.push_back(total);  //@save
}
for (int j = 0; j < (int)sums.size(); ++j) {
    cout << sums[j] << (j + 1 == (int)sums.size() ? '\n' : ' ');  //@output
}
""")


_add(28, [2, 3, 1, 2, 4, 3, 7], [0, 2, 0, 3],
     "Nhập 1–23 số nguyên trong [0, 999] rồi đến ngưỡng S trong [1, 999].",
     "Mở rộng đến khi tổng đạt S rồi thu hẹp từ trái khi tổng vẫn đủ lớn. Các số không âm bảo đảm tổng không tăng khi thu hẹp. In độ dài ngắn nhất hoặc 0 nếu không có.",
     "O(n)", "O(1)", lambda a: len(a) >= 2 and min(a) >= 0 and a[-1] > 0, """
target = a.pop()  #@target Tách ngưỡng tổng.
left = total = 0
best = len(a) + 1
for right in range(len(a)):
    total += a[right]  #@extend Mở rộng cửa sổ về bên phải.
    while total >= target:  #@check Kiểm tra tổng còn đủ lớn không.
        best = min(best, right - left + 1)  #@best Cập nhật độ dài ngắn nhất.
        total -= a[left]  #@shrink Loại số ngoài cùng bên trái.
        left += 1
if best > len(a):
    best = 0
print(best)  #@output In độ dài ngắn nhất hoặc 0.
""", r"""
int target = a.back();  //@target
a.pop_back();
int left = 0, total = 0, best = a.size() + 1;
for (int right = 0; right < (int)a.size(); ++right) {
    total += a[right];  //@extend
    while (total >= target) {  //@check
        best = min(best, right - left + 1);  //@best
        total -= a[left];  //@shrink
        ++left;
    }
}
if (best > (int)a.size()) best = 0;
cout << best << '\n';  //@output
""")


_ALPHABET = "Nhập 1–24 mã ký tự từ 0 đến 25 tương ứng với a đến z."


def _letters(a):
    return all(0 <= x <= 25 for x in a)


_add(29, [0, 1, 2, 0, 1, 2, 1, 1], [0, 1, 1, 0], _ALPHABET,
     "Tìm độ dài chuỗi con liên tiếp dài nhất có các ký tự đôi một khác nhau. Dùng lần xuất hiện gần nhất để dịch biên trái qua ký tự trùng.",
     "O(n)", "O(1)", _letters, """
last = [-1] * 26
left = best = 0
for right in range(len(a)):
    x = a[right]  #@read Đọc ký tự mới.
    left = max(left, last[x] + 1)  #@shift Loại lần xuất hiện cũ nếu còn trong cửa sổ.
    last[x] = right  #@remember Ghi nhớ vị trí mới nhất của ký tự.
    best = max(best, right - left + 1)  #@best Cập nhật độ dài lớn nhất.
print(best)  #@output In độ dài chuỗi con dài nhất không lặp.
""", r"""
vector<int> last(26, -1);
int left = 0, best = 0;
for (int right = 0; right < (int)a.size(); ++right) {
    int x = a[right];  //@read
    left = max(left, last[x] + 1);  //@shift
    last[x] = right;  //@remember
    best = max(best, right - left + 1);  //@best
}
cout << best << '\n';  //@output
""")


_add(30, [1, 0, 1, 0, 3], [0, 1, 1, 0], _ALPHABET,
     "Manacher tìm độ dài chuỗi con đối xứng dài nhất. Chèn -1 vào hai đầu và giữa các ký tự để xét cả độ dài chẵn và lẻ. Bán kính sau khi chèn chính là độ dài trong chuỗi gốc.",
     "O(n)", "O(n)", _letters, """
t = [-1]
for x in a:
    t.extend([x, -1])  #@expand Chèn dấu phân cách sau mỗi ký tự.
radius = [0] * len(t)
center = right = 0
for i in range(len(t)):
    if i < right:  #@inside Xét tâm nằm trong đoạn đối xứng đã biết.
        mirror = 2 * center - i
        radius[i] = min(radius[mirror], right - i)  #@mirror Tận dụng bán kính đối xứng trong biên phải.
    l, r = i - radius[i] - 1, i + radius[i] + 1
    while l >= 0 and r < len(t) and t[l] == t[r]:  #@match So khớp hai ký tự ngoài bán kính.
        radius[i] += 1  #@grow Mở rộng đối xứng thêm một đơn vị.
        l -= 1
        r += 1
    if i + radius[i] > right:
        center, right = i, i + radius[i]  #@update Cập nhật tâm có biên phải xa nhất.
print(max(radius))  #@output In độ dài đối xứng lớn nhất.
""", r"""
vector<int> t{-1};
for (int x : a) {
    t.insert(t.end(), {x, -1});  //@expand
}
vector<int> radius(t.size());
int center = 0, right = 0;
for (int i = 0; i < (int)t.size(); ++i) {
    if (i < right) {  //@inside
        int mirror = 2 * center - i;
        radius[i] = min(radius[mirror], right - i);  //@mirror
    }
    int l = i - radius[i] - 1, r = i + radius[i] + 1;
    while (l >= 0 && r < (int)t.size() && t[l] == t[r]) {  //@match
        ++radius[i];  //@grow
        --l;
        ++r;
    }
    if (i + radius[i] > right) {
        center = i, right = i + radius[i];  //@update
    }
}
cout << *max_element(radius.begin(), radius.end()) << '\n';  //@output
""")


_HASH = "base, mod = 31, 1000000007\n"
_HASH_CPP = "const long long base = 31, mod = 1000000007;\n"

_add(31, [0, 1, 17, 0, 2, 0, 3, 0, 1, 17, 0], [0], _ALPHABET,
     "Nén chuỗi thành một số để so sánh nhanh. Bắt đầu từ 0, nhân mã băm với 31, cộng mã ký tự tăng một rồi lấy dư cho 1 000 000 007. Hai chuỗi khác nhau vẫn có thể trùng mã.",
     "O(n)", "O(1)", _letters, _HASH + """
h = 0
for i in range(len(a)):
    code = a[i] + 1  #@encode Đổi mã 0–25 thành hệ số 1–26.
    h = (h * base + code) % mod  #@hash Ghép hệ số mới vào đa thức.
print(h)  #@output In mã băm của toàn chuỗi.
""", _HASH_CPP + r"""
long long h = 0;
for (int i = 0; i < (int)a.size(); ++i) {
    int code = a[i] + 1;  //@encode
    h = (h * base + code) % mod;  //@hash
}
cout << h << '\n';  //@output
""")


_add(32, [1, 0, 1, 0, 1, 0, 2, 0], [2, 2, 2, 2], _ALPHABET,
     "Duval tách chuỗi thành các từ Lyndon theo thứ tự từ điển không tăng. Mỗi từ nhỏ hơn mọi hậu tố khác rỗng ngắn hơn nó. In độ dài từng từ từ trái sang phải.",
     "O(n)", "O(n)", _letters, """
n = len(a)
lengths = []
i = 0
while i < n:
    j, k = i + 1, i  #@start Bắt đầu xét từ tại i.
    while j < n and a[k] <= a[j]:  #@compare So ký tự mới với phần đầu đang lặp.
        if a[k] < a[j]:
            k = i  #@reset Đoạn mới lớn hơn, so lại từ đầu.
        else:
            k += 1  #@repeat Tiếp tục phần trùng nhau.
        j += 1
    width = j - k  #@width Tính độ dài một từ Lyndon.
    while i <= k:
        lengths.append(width)  #@save Ghi độ dài của từng bản lặp liên tiếp.
        i += width
print(*lengths)  #@output In dãy độ dài các từ.
""", r"""
int n = a.size(), i = 0;
vector<int> lengths;
while (i < n) {
    int j = i + 1, k = i;  //@start
    while (j < n && a[k] <= a[j]) {  //@compare
        if (a[k] < a[j]) {
            k = i;  //@reset
        } else {
            ++k;  //@repeat
        }
        ++j;
    }
    int width = j - k;  //@width
    while (i <= k) {
        lengths.push_back(width);  //@save
        i += width;
    }
}
for (int j = 0; j < (int)lengths.size(); ++j) {
    cout << lengths[j] << (j + 1 == (int)lengths.size() ? '\n' : ' ');  //@output
}
""")


_add(33, [17, 0, 3, 0, 17], [0, 1, 2, 0], _ALPHABET,
     "Kiểm tra chuỗi có đọc xuôi và ngược giống nhau hay không. So sánh các cặp đối xứng từ hai đầu. In 1 nếu đúng, 0 nếu sai.",
     "O(n)", "O(1)", _letters, """
left, right = 0, len(a) - 1
ok = 1
while left < right:
    if a[left] != a[right]:  #@compare So sánh cặp đối xứng hiện tại.
        ok = 0  #@fail Dừng ở cặp khác nhau đầu tiên.
        break
    left += 1  #@move Thu hẹp đoạn cần kiểm tra.
    right -= 1
print(ok)  #@output In kết quả đối xứng.
""", r"""
int left = 0, right = (int)a.size() - 1, ok = 1;
while (left < right) {
    if (a[left] != a[right]) {  //@compare
        ok = 0;  //@fail
        break;
    }
    ++left;  //@move
    --right;
}
cout << ok << '\n';  //@output
""")


def _pattern(idx, sample, edge, intro, time, py, cpp):
    def valid(a):
        return (a.count(-1) == 1 and a[0] != -1 and a[-1] != -1
                and all(-1 <= x <= 25 for x in a))

    _add(idx, sample, edge,
         "Nhập văn bản, một số -1 rồi mẫu. Hai chuỗi đều khác rỗng, dùng mã 0–25 cho a–z. Tổng cộng 3–24 số.",
         intro + " In các vị trí bắt đầu từ 0, kể cả khi chồng lấn, hoặc -1 nếu không khớp. n là độ dài văn bản, m là độ dài mẫu.",
         time, "O(n + m)", valid, """
n = a.index(-1)  #@split Xác định ranh giới văn bản và mẫu.
pattern = a[n + 1:]
del a[n:]
m = len(pattern)
hits = []
""" + py + """
if not hits:
    hits.append(-1)
print(*hits)  #@output In các vị trí khớp hoặc -1.
""", r"""
int n = find(a.begin(), a.end(), -1) - a.begin();  //@split
vector<int> pattern(a.begin() + n + 1, a.end());
a.resize(n);
int m = pattern.size();
vector<int> hits;
""" + cpp + r"""
if (hits.empty()) hits.push_back(-1);
for (int j = 0; j < (int)hits.size(); ++j) {
    cout << hits[j] << (j + 1 == (int)hits.size() ? '\n' : ' ');  //@output
}
""")


_pattern(34, [0, 1, 0, 1, 0, -1, 0, 1, 0], [0, -1, 0, 1],
         "Thử đặt mẫu ở từng vị trí còn đủ chỗ và đối chiếu trực tiếp cho đến khi sai hoặc khớp hết.",
         "O(nm)", """
for i in range(n - m + 1):
    j = 0  #@start Đặt đầu mẫu tại vị trí i.
    while j < m and a[i + j] == pattern[j]:  #@compare So từng cặp ký tự tương ứng.
        j += 1
    if j == m:
        hits.append(i)  #@match Ghi vị trí khớp toàn bộ mẫu.
""", r"""
for (int i = 0; i <= n - m; ++i) {
    int j = 0;  //@start
    while (j < m && a[i + j] == pattern[j]) {  //@compare
        ++j;
    }
    if (j == m) {
        hits.push_back(i);  //@match
    }
}
""")


_pattern(35, [0, 1, 0, 1, 0, 1, 0, 2, -1, 0, 1, 0, 2], [1, 1, 1, 1, -1, 1, 1],
         "KMP lập bảng độ dài tiền tố thực sự dài nhất cũng là hậu tố của từng đoạn đầu mẫu. Khi gặp sai khác, dùng bảng để giữ phần đã khớp mà không lùi trên văn bản.",
         "O(n + m)", """
pi = [0] * m
j = 0
for i in range(1, m):
    while j > 0 and pattern[i] != pattern[j]:
        j = pi[j - 1]  #@shorten Thử tiền tố ngắn hơn của mẫu.
    if pattern[i] == pattern[j]:  #@prefix So ký tự để kéo dài tiền tố.
        j += 1
    pi[i] = j  #@store Lưu độ dài tiền tố cũng là hậu tố.
j = 0
for i in range(n):
    while j > 0 and a[i] != pattern[j]:
        j = pi[j - 1]  #@fallback Giữ lại phần khớp có thể tái sử dụng.
    if a[i] == pattern[j]:  #@scan So ký tự văn bản với mẫu.
        j += 1
    if j == m:
        hits.append(i - m + 1)  #@match Ghi vị trí bắt đầu của lần khớp.
        j = pi[j - 1]  #@resume Giữ hậu tố để tìm lần khớp chồng lấn.
""", r"""
vector<int> pi(m);
int j = 0;
for (int i = 1; i < m; ++i) {
    while (j > 0 && pattern[i] != pattern[j]) {
        j = pi[j - 1];  //@shorten
    }
    if (pattern[i] == pattern[j]) ++j;  //@prefix
    pi[i] = j;  //@store
}
j = 0;
for (int i = 0; i < n; ++i) {
    while (j > 0 && a[i] != pattern[j]) {
        j = pi[j - 1];  //@fallback
    }
    if (a[i] == pattern[j]) ++j;  //@scan
    if (j == m) {
        hits.push_back(i - m + 1);  //@match
        j = pi[j - 1];  //@resume
    }
}
""")


_add(36, [0, 0, 1, 0, 0, 1, 0, 0, 0], [2, 2, 2, 2], _ALPHABET,
     "In mảng Z với Z[0] = 0. Tại i > 0, Z[i] là độ dài đoạn bắt đầu ở i khớp với đầu chuỗi. Tận dụng đoạn khớp có biên phải xa nhất để giảm số lần so sánh.",
     "O(n)", "O(n)", _letters, """
n = len(a)
z = [0] * n
left = right = 0
for i in range(1, n):
    if i < right:  #@inside Kiểm tra i trong đoạn khớp từ left đến trước right.
        z[i] = min(right - i, z[i - left])  #@reuse Sao chép phần khớp chắc chắn.
    while i + z[i] < n and a[z[i]] == a[i + z[i]]:  #@compare Kiểm tra ký tự tiếp theo.
        z[i] += 1  #@grow Kéo dài đoạn khớp.
    if i + z[i] > right:
        left, right = i, i + z[i]  #@update Cập nhật đoạn vươn xa nhất.
print(*z)  #@output In độ dài khớp tại từng vị trí.
""", r"""
int n = a.size(), left = 0, right = 0;
vector<int> z(n);
for (int i = 1; i < n; ++i) {
    if (i < right) {  //@inside
        z[i] = min(right - i, z[i - left]);  //@reuse
    }
    while (i + z[i] < n && a[z[i]] == a[i + z[i]]) {  //@compare
        ++z[i];  //@grow
    }
    if (i + z[i] > right) {
        left = i, right = i + z[i];  //@update
    }
}
for (int j = 0; j < (int)z.size(); ++j) {
    cout << z[j] << (j + 1 == (int)z.size() ? '\n' : ' ');  //@output
}
""")


_pattern(37, [1, 0, 1, 0, 1, 0, 1, -1, 0, 1, 0], [0, 1, 2, -1, 1, 0],
         "Rabin–Karp cập nhật mã băm khi trượt cửa sổ. Khi mã bằng nhau, đối chiếu trực tiếp để loại va chạm. Nếu phải đối chiếu nhiều lần, thời gian có thể đến O(nm).",
         "O(nm)", _HASH + """
if m <= n:
    power = 1
    goal = window = 0
    for j in range(m):
        goal = (goal * base + pattern[j] + 1) % mod  #@goal Tính dần mã băm mẫu.
        window = (window * base + a[j] + 1) % mod  #@initial Tính mã cửa sổ đầu tiên.
        if j > 0:
            power = power * base % mod  #@power Tính trọng số ký tự đầu.
    for i in range(n - m + 1):
        if window == goal:  #@hash So sánh hai mã băm.
            j = 0
            while j < m and a[i + j] == pattern[j]:  #@verify Xác nhận từng ký tự.
                j += 1
            if j == m:
                hits.append(i)  #@match Ghi vị trí khớp thật sự.
        if i + m < n:
            window = (window - (a[i] + 1) * power) % mod  #@remove Bỏ ký tự đầu cửa sổ.
            window = (window * base + a[i + m] + 1) % mod  #@slide Ghép ký tự mới bên phải.
""", _HASH_CPP + r"""
if (m <= n) {
    long long power = 1, goal = 0, window = 0;
    for (int j = 0; j < m; ++j) {
        goal = (goal * base + pattern[j] + 1) % mod;  //@goal
        window = (window * base + a[j] + 1) % mod;  //@initial
        if (j > 0) {
            power = power * base % mod;  //@power
        }
    }
    for (int i = 0; i <= n - m; ++i) {
        if (window == goal) {  //@hash
            int j = 0;
            while (j < m && a[i + j] == pattern[j]) {  //@verify
                ++j;
            }
            if (j == m) {
                hits.push_back(i);  //@match
            }
        }
        if (i + m < n) {
            window = (window + mod - (a[i] + 1) * power % mod) % mod;  //@remove
            window = (window * base + a[i + m] + 1) % mod;  //@slide
        }
    }
}
""")


def _fold(idx, sample, edge, intro, expression, explanation):
    py = f"""
def visit(i):
    if i == 0:  #@base Đoạn đầu chỉ còn một phần tử.
        return a[0]
    prev = visit(i - 1)  #@call Giải bài toán trên đoạn ngắn hơn một phần tử.
    result = {expression}  #@combine {explanation}
    return result  #@back Trả kết quả cho mức gọi trước.

ans = visit(len(a) - 1)
print(ans)  #@output In kết quả trên toàn mảng.
"""
    cpp = r"""
function<int(int)> visit = [&](int i) {
    if (i == 0) return a[0];  //@base
    int prev = visit(i - 1);  //@call
    int result = EXPRESSION;  //@combine
    return result;  //@back
};
int ans = visit(a.size() - 1);
cout << ans << '\n';  //@output
"""
    _add(idx, sample, edge, _NUMBERS, intro, "O(n)", "O(n)", _any_array,
         py, cpp.replace("EXPRESSION", expression))


_fold(38, [3, -2, 7, 1, 4], [-5],
      "Tính tổng đệ quy của đoạn đầu rồi cộng phần tử cuối. Khi đoạn chỉ còn một phần tử, tổng bằng chính phần tử đó.",
      "prev + a[i]", "Cộng phần tử hiện tại vào tổng đã biết.")

_fold(39, [4, 9, 2, 11, 7], [-8, -2, -5],
      "Tìm số lớn nhất bằng cách so sánh phần tử cuối với cực đại của đoạn trước. Dùng phần tử đầu làm cơ sở để xử lý cả mảng toàn số âm.",
      "max(prev, a[i])", "So sánh cực đại trước đó với số hiện tại.")


def _single(lo, hi):
    return lambda a: len(a) == 1 and lo <= a[0] <= hi


_add(40, [5], [0], "Nhập đúng một số nguyên n trong [0, 12].",
     "Tính n! bằng công thức n! = n × (n−1)!. Lời gọi dừng tại 0! = 1 rồi nhân dần khi quay về.",
     "O(n)", "O(n)", _single(0, 12), """
def factorial(n):
    if n == 0:  #@base Kiểm tra trường hợp 0! bằng 1.
        return 1
    prev = factorial(n - 1)  #@call Tính giai thừa của số liền trước.
    result = n * prev  #@multiply Nhân với n để có n!.
    return result  #@back Trả kết quả cho mức gọi trước.

ans = factorial(a[0])
print(ans)  #@output In giai thừa.
""", r"""
function<int(int)> factorial = [&](int n) {
    if (n == 0) return 1;  //@base
    int prev = factorial(n - 1);  //@call
    int result = n * prev;  //@multiply
    return result;  //@back
};
int ans = factorial(a[0]);
cout << ans << '\n';  //@output
""")


_add(41, [3], [1], "Nhập đúng một số nguyên n trong [1, 6] là số đĩa.",
     "Chuyển tháp từ cọc 1 sang cọc 3 nhờ cọc 2. Dời n−1 đĩa trên cùng sang cọc phụ trước khi chuyển đĩa lớn nhất. Mỗi dòng in cọc nguồn và cọc đích của một bước.",
     "O(2ⁿ)", "O(n)", _single(1, 6), """
rods = [list(range(a[0], 0, -1)), [], []]

def move(n, src, dst, aux):
    if n == 0:  #@base Dừng khi không còn đĩa để chuyển.
        return
    move(n - 1, src, aux, dst)  #@clear Chuyển các đĩa nhỏ sang cọc phụ.
    disk = rods[src - 1].pop()  #@lift Nhấc đĩa trên cùng khỏi cọc nguồn.
    rods[dst - 1].append(disk)  #@place Đặt đĩa lên cọc đích.
    print(src, dst)  #@output In hai cọc của bước vừa thực hiện.
    move(n - 1, aux, dst, src)  #@stack Xếp các đĩa nhỏ lên trên đĩa vừa chuyển.

move(a[0], 1, 3, 2)
""", r"""
vector<vector<int>> rods(3);
for (int d = a[0]; d >= 1; --d) rods[0].push_back(d);
function<void(int,int,int,int)> move = [&](int n, int src, int dst, int aux) {
    if (n == 0) return;  //@base
    move(n - 1, src, aux, dst);  //@clear
    int disk = rods[src - 1].back();  //@lift
    rods[src - 1].pop_back();
    rods[dst - 1].push_back(disk);  //@place
    cout << src << ' ' << dst << '\n';  //@output
    move(n - 1, aux, dst, src);  //@stack
};
move(a[0], 1, 3, 2);
""")


_add(42, [4], [3], "Nhập đúng một số nguyên n trong [1, 5] là cạnh bàn cờ và số quân hậu.",
     "Đặt mỗi hàng một hậu, tránh cột và hai đường chéo đã dùng. Quay lui để liệt kê mọi nghiệm. Mỗi dòng in chỉ số cột từ 0 theo thứ tự hàng. In -1 nếu vô nghiệm.",
     "O(n × n!)", "O(n)", _single(1, 5), """
n = a[0]
cols = [0] * n
down = [0] * (2 * n - 1)
up = [0] * (2 * n - 1)
board = []

def place(row):
    if row == n:  #@base Kiểm tra đã đặt đủ n quân hậu chưa.
        print(*board)  #@output In một cách đặt hợp lệ.
        return 1
    count = 0
    for col in range(n):
        d, u = row - col + n - 1, row + col  #@diagonal Xác định hai đường chéo.
        if cols[col] or down[d] or up[u]:  #@check Bỏ qua ô bị tấn công.
            continue
        board.append(col)  #@choose Đặt hậu vào cột đang xét.
        cols[col] = down[d] = up[u] = 1
        count += place(row + 1)  #@recurse Đặt hậu ở hàng kế tiếp.
        board.pop()  #@undo Nhấc hậu để thử cột khác.
        cols[col] = down[d] = up[u] = 0
    return count

if place(0) == 0:
    print(-1)  #@none Báo không có cách đặt hợp lệ.
""", r"""
int n = a[0];
vector<int> cols(n), down(2 * n - 1), up(2 * n - 1), board;
function<int(int)> place = [&](int row) {
    if (row == n) {  //@base
        for (int j = 0; j < (int)board.size(); ++j) {
            cout << board[j] << (j + 1 == (int)board.size() ? '\n' : ' ');  //@output
        }
        return 1;
    }
    int count = 0;
    for (int col = 0; col < n; ++col) {
        int d = row - col + n - 1, u = row + col;  //@diagonal
        if (cols[col] || down[d] || up[u]) continue;  //@check
        board.push_back(col);  //@choose
        cols[col] = down[d] = up[u] = 1;
        count += place(row + 1);  //@recurse
        board.pop_back();  //@undo
        cols[col] = down[d] = up[u] = 0;
    }
    return count;
};
if (place(0) == 0) {
    cout << -1 << '\n';  //@none
}
""")


_add(43, [1, 2, 3], [-7], "Nhập 1–4 số nguyên đôi một khác nhau trong [-999, 999].",
     "Liệt kê mỗi hoán vị trên một dòng. Cố định lần lượt từng phần tử vào vị trí đang xét rồi đổi lại sau khi duyệt xong nhánh.",
     "O(n × n!)", "O(n)", lambda a: len(set(a)) == len(a) <= 4, """
def permute(i):
    if i == len(a):  #@base Kiểm tra đã cố định hết các vị trí.
        print(*a)  #@output In hoán vị hiện tại.
        return
    for j in range(i, len(a)):
        a[i], a[j] = a[j], a[i]  #@choose Chọn phần tử tại j cho vị trí i.
        permute(i + 1)  #@recurse Hoán vị các phần tử còn lại.
        a[i], a[j] = a[j], a[i]  #@undo Khôi phục mảng để thử lựa chọn khác.

permute(0)
""", r"""
function<void(int)> permute = [&](int i) {
    if (i == (int)a.size()) {  //@base
        for (int j = 0; j < (int)a.size(); ++j) {
            cout << a[j] << (j + 1 == (int)a.size() ? '\n' : ' ');  //@output
        }
        return;
    }
    for (int j = i; j < (int)a.size(); ++j) {
        swap(a[i], a[j]);  //@choose
        permute(i + 1);  //@recurse
        swap(a[i], a[j]);  //@undo
    }
};
permute(0);
""")


_add(44, [1, 2, 3], [0], "Nhập 1–6 số nguyên đôi một khác nhau trong [-999, 999].",
     "Với mỗi phần tử, lần lượt thử bỏ qua và chọn để sinh mọi tập con. Mỗi dòng in số phần tử rồi đến các giá trị được chọn theo thứ tự đầu vào. Dòng chỉ có 0 biểu diễn tập rỗng.",
     "O(n × 2ⁿ)", "O(n)", lambda a: len(set(a)) == len(a) <= 6, """
chosen = []

def subsets(i):
    if i == len(a):  #@base Kiểm tra đã xét hết các phần tử.
        print(len(chosen), *chosen)  #@output In kích thước và các phần tử của tập con.
        return
    subsets(i + 1)  #@skip Duyệt nhánh bỏ qua phần tử này.
    chosen.append(a[i])  #@choose Chọn phần tử hiện tại.
    subsets(i + 1)  #@take Duyệt nhánh có phần tử vừa chọn.
    chosen.pop()  #@undo Bỏ lựa chọn để quay lui.

subsets(0)
""", r"""
vector<int> chosen;
function<void(int)> subsets = [&](int i) {
    if (i == (int)a.size()) {  //@base
        cout << chosen.size();  //@output
        for (int x : chosen) cout << ' ' << x;
        cout << '\n';
        return;
    }
    subsets(i + 1);  //@skip
    chosen.push_back(a[i]);  //@choose
    subsets(i + 1);  //@take
    chosen.pop_back();  //@undo
};
subsets(0);
""")
