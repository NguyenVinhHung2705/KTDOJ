"""Original KTDOJ practice material for the local pilot. Keep test data server-side."""

from bisect import bisect_left
from collections import Counter, deque
from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import accumulate
from math import gcd, isqrt

from django.db import transaction

from .models import Problem, Topic


SOURCE = "KTDOJ · Bài tự biên soạn (thử nghiệm)"
INTRO = "Nhập môn"
NUMBERS = "Số học"
ARRAYS = "Mảng"
STRINGS = "Xâu ký tự"
SEARCH = "Sắp xếp và tìm kiếm"
GREEDY = "Tham lam"
STRUCTURES = "Cấu trúc dữ liệu"
DP = "Quy hoạch động"
GRAPHS = "Đồ thị"

# A prerequisite must appear before the topic that refers to it.
TOPICS = (
    (INTRO, "Đọc dữ liệu, tính toán với số nguyên và xử lý các trường hợp biên.", None),
    (NUMBERS, "Dùng phép chia hết, ước chung và cặp ước để đếm các cách chia.", None),
    (ARRAYS, "Duyệt các phần tử liền kề và dùng tổng tiền tố để xử lý đoạn.", None),
    (STRINGS, "Nhận diện các đoạn giống nhau và tìm chu kỳ của một thông điệp.", None),
    (SEARCH, "Khai thác thứ tự để tra cứu, đếm cặp và tìm ngưỡng tối ưu.", ARRAYS),
    (GREEDY, "Chọn từng bước và chứng minh có thể đổi chỗ mà vẫn giữ phương án tối ưu.", SEARCH),
    (STRUCTURES, "Dùng ngăn xếp và cây chỉ số để cập nhật, truy vấn dữ liệu.", ARRAYS),
    (DP, "Chọn trạng thái, phép chuyển và thứ tự tính cho bài toán trên dãy hoặc đoạn.", ARRAYS),
    (GRAPHS, "Mô hình hóa mạng lưới, tìm đường đi và nối các thành phần.", STRUCTURES),
)


@dataclass(frozen=True, slots=True)
class Exercise:
    code: str
    title: str
    topic: str
    difficulty: str
    points: int
    seconds: int
    statement: str
    input_format: str
    output_format: str
    hint: str
    solution: str
    oracle: Callable[[str], int | str]
    inputs: tuple[str, ...]
    grouped: bool = False

    def tests(self) -> list[dict]:
        """Derive the answer from exactly the text the runner will feed to stdin."""
        cases = []
        weights = (40,) * 4 + (60,) * 4 if self.grouped else (5, 5) + (15,) * 6
        for i, (stdin, weight) in enumerate(zip(self.inputs, weights, strict=True)):
            case = {
                "input": stdin,
                "output": f"{self.oracle(stdin)}\n",
                "weight": weight,
                "sample": i < 2,
            }
            if self.grouped:
                case["batch"] = "1" if i < 4 else "2"
            cases.append(case)
        return cases


def _line(values: Iterable) -> str:
    return " ".join(map(str, values)) + "\n"


def _array(values: Sequence[int], *parameters: int) -> str:
    return _line((len(values), *parameters)) + _line(values)


def _table(rows: Sequence[tuple]) -> str:
    return _line((len(rows),)) + "".join(map(_line, rows))


def _sum(stdin: str) -> int:
    a, b = map(int, stdin.split())
    return a + b


def _bus(stdin: str) -> int:
    start, gap, arrival = map(int, stdin.split())
    return next((t - arrival for t in range(start, 1440, gap) if t >= arrival), -1)


def _beacon(stdin: str) -> int:
    n, on, off = map(int, stdin.split())
    cycles, rest = divmod(n, on + off)
    return cycles * on + min(rest, on)


def _rope(stdin: str) -> str:
    a, b = map(int, stdin.split())
    size = gcd(a, b)
    return f"{size} {a // size + b // size}"


def _frames(stdin: str) -> int:
    area, delta = map(int, stdin.split())
    return sum(
        area % x == 0 and area // x - x <= delta
        for x in range(1, isqrt(area) + 1)
    )


def _basics() -> Iterator[Exercise]:
    yield Exercise(
        "aplusb", "Tổng hai số nguyên", INTRO, "Dễ", 10, 1,
        "Trong hai lượt chơi, An nhận lần lượt a và b điểm. Điểm âm là điểm bị trừ. "
        "Tính tổng số điểm An nhận sau cả hai lượt.",
        "Một dòng gồm hai số nguyên a và b, cách nhau bởi một dấu cách (−10⁹ ≤ a, b ≤ 10⁹).",
        "In một số nguyên là tổng a + b.",
        "Đọc cả hai số với dấu của chúng.",
        "Tách dòng vào thành hai số nguyên có dấu. Cộng trực tiếp a với b rồi in kết quả. "
        "Chẳng hạn, nhận −8 điểm rồi thêm 5 điểm thì tổng là −3. Hai lượt trái dấu có thể "
        "triệt tiêu nhau nên không lấy trị tuyệt đối. Tổng nằm trong [−2 × 10⁹, 2 × 10⁹], "
        "vừa kiểu số nguyên có dấu 32 bit. Thời gian và bộ nhớ phụ đều O(1).",
        _sum,
        ("2 3\n", "-8 5\n", "0 0\n", "-73 -29\n", "18 -18\n", "1000000000 1000000000\n",
         "-1000000000 -1000000000\n", "999999999 -1000000000\n"),
    )
    yield Exercise(
        "chuyenxe", "Chờ xe buýt ở cổng trường", INTRO, "Dễ", 15, 1,
        "Tính từ 0 giờ, xe buýt đầu tiên rời cổng trường ở phút a. Cứ sau đúng d phút "
        "lại có một chuyến, đến hết phút 1439. Mai tới ở phút t và lên được xe rời bến "
        "đúng lúc đó. Mai phải chờ ít nhất bao nhiêu phút để đi trong ngày?",
        "Một dòng gồm ba số nguyên a, d, t (0 ≤ a, t ≤ 1439 và 1 ≤ d ≤ 1440).",
        "In số phút chờ, hoặc −1 nếu hôm đó đã hết xe.",
        "Nếu đến sau chuyến đầu, hãy làm tròn lên số khoảng d phút đã trôi qua.",
        "Đặt x = max(0, t − a). Chuyến thứ k tính từ 0 khởi hành lúc a + k × d. "
        "Cần k nhỏ nhất sao cho k × d ≥ x, tức k = (x + d − 1) chia nguyên cho d. "
        "Cách này cho k = 0 nếu Mai đến sớm và không bỏ qua xe khi x chia hết cho d. "
        "Nếu giờ khởi hành vượt 1439 thì in −1, ngược lại trừ t để lấy thời gian chờ. "
        "Thời gian O(1), bộ nhớ phụ O(1).",
        _bus,
        ("360 15 392\n", "1410 30 1411\n", "0 1 0\n", "400 60 17\n", "30 7 44\n",
         "1439 1440 1439\n", "10 1440 11\n", "3 4 1438\n"),
    )
    yield Exercise(
        "denben", "Đèn hiệu bến sông", INTRO, "Dễ", 20, 1,
        "Từ lúc bật nguồn, đèn sáng a giây rồi tắt b giây và lặp lại chu kỳ đó. "
        "Trong n giây đầu tiên, đèn sáng tổng cộng bao nhiêu giây?",
        "Một dòng gồm ba số nguyên n, a, b (1 ≤ n ≤ 10¹⁸, 1 ≤ a, b ≤ 10⁹).",
        "In tổng số giây đèn sáng.",
        "Chia n thành các chu kỳ trọn vẹn và một đoạn cuối.",
        "Mỗi chu kỳ dài a + b giây, trong đó đúng a giây có ánh sáng. Chia n cho a + b "
        "được thương q và dư r. Phần dư luôn bắt đầu ở pha sáng nên chỉ min(r, a) giây "
        "đầu của nó được tính. Kết quả là q × a + min(r, a). Dùng phép chia số nguyên "
        "64 bit để giữ chính xác ngay cả khi n rất lớn. Thời gian O(1), bộ nhớ phụ O(1).",
        _beacon,
        ("13 3 2\n", "4 6 1\n", "1 1 1\n", "30 4 6\n", "18 3 2\n", "19 3 2\n",
         "999999999999999999 1 1\n", "1000000000000000000 1000000000 7\n"),
    )
    yield Exercise(
        "catday", "Cắt dây treo lồng đèn", NUMBERS, "Dễ", 20, 1,
        "Hai cuộn dây dài a và b xăng-ti-mét. Cắt riêng từng cuộn thành các đoạn dài "
        "bằng nhau, nguyên xăng-ti-mét, không nối dây và không để thừa. "
        "Tìm độ dài lớn nhất của một đoạn và tổng số đoạn thu được.",
        "Một dòng gồm hai số nguyên a và b (1 ≤ a, b ≤ 10¹⁸).",
        "In độ dài lớn nhất và tổng số đoạn, cách nhau bởi một dấu cách.",
        "Độ dài của cả hai cuộn phải chia hết cho độ dài mỗi đoạn.",
        "Gọi g là độ dài một đoạn. Cắt vừa cả hai cuộn khi và chỉ khi g là ước chung "
        "của a và b, nên chọn g = ƯCLN(a, b). Thuật toán Euclid thay (a, b) bằng "
        "(b, a mod b) cho đến khi b = 0 vì hai cặp có cùng các ước chung. Khi đó a "
        "là ƯCLN. Giữ hai độ dài gốc để cộng hai thương nguyên a/g và b/g. "
        "Dùng số nguyên 64 bit. Thời gian O(log(min(a, b) + 1)), bộ nhớ phụ O(1).",
        _rope,
        ("36 48\n", "7 11\n", "1 1\n", "42 6\n", "144 233\n", "1000000000000000000 1\n",
         "1000000000000000000 1000000000000000000\n", "900000000000000000 630000000000000000\n"),
    )
    yield Exercise(
        "khunganh", "Khung ảnh ghép gạch", NUMBERS, "Trung bình", 40, 2,
        "Nhóm mỹ thuật dùng hết n viên gạch vuông đơn vị để lát kín một hình chữ nhật "
        "có hai cạnh nguyên dương. Hai cạnh được chênh nhau nhiều nhất d đơn vị. "
        "Đếm số kích thước hợp lệ, coi hai cách xoay cùng một hình là một.",
        "Một dòng gồm hai số nguyên n và d (1 ≤ n ≤ 10¹², 0 ≤ d ≤ 10¹²).",
        "In số cặp cạnh thỏa mãn, tính cả hình vuông nếu có.",
        "Chỉ duyệt cạnh ngắn hơn hoặc bằng cạnh còn lại.",
        "Viết hai cạnh theo thứ tự x ≤ y. Từ xy = n suy ra x² ≤ n. Thử x từ 1 đến "
        "căn bậc hai nguyên của n, bỏ qua x nếu n không chia hết cho x. Với mỗi ước x, y = n/x "
        "là lựa chọn duy nhất. Đếm cặp này khi y − x ≤ d. Mọi hình hợp lệ có đúng một "
        "đại diện như vậy, kể cả khi x = y. Dùng số nguyên 64 bit cho phép nhân. "
        "Thời gian O(√n), bộ nhớ phụ O(1).",
        _frames,
        ("36 5\n", "15 0\n", "1 0\n", "17 16\n", "100 0\n", "72 9\n",
         "1000000000000 1000000000000\n", "999998000001 1\n"),
    )


def _peaks(stdin: str) -> int:
    n, *heights = map(int, stdin.split())
    return sum(heights[i - 1] < heights[i] > heights[i + 1] for i in range(1, n - 1))


def _rain_input(values: Sequence[int], queries: Sequence[tuple[int, int]]) -> str:
    return _array(values, len(queries)) + "".join(map(_line, queries))


def _rain(stdin: str) -> str:
    _, readings, *queries = stdin.splitlines()
    prefix = list(accumulate(map(int, readings.split()), initial=0))
    totals = []
    for query in queries:
        left, right = map(int, query.split())
        totals.append(prefix[right] - prefix[left - 1])
    return "\n".join(map(str, totals))


def _balanced(stdin: str) -> int:
    _, *votes = map(int, stdin.split())
    counts = Counter(accumulate((1 if v else -1 for v in votes), initial=0))
    return sum(c * (c - 1) // 2 for c in counts.values())


def _labels(stdin: str) -> str:
    s = stdin.strip()
    runs = []
    start = 0
    for end in range(1, len(s) + 1):
        if end == len(s) or s[end] != s[start]:
            runs.append(f"{s[start]}{end - start}")
            start = end
    return "".join(runs)


def _period(stdin: str) -> int:
    s = stdin.strip()
    return (s + s).find(s, 1)


def _sequences() -> Iterator[Exercise]:
    yield Exercise(
        "dinhdoi", "Đếm đỉnh trên đường mòn", ARRAYS, "Dễ", 20, 1,
        "Một máy đo ghi độ cao tại n cọc liên tiếp dọc đường mòn. Một cọc là đỉnh "
        "khi nó có đủ hai cọc kề bên và cao hơn hẳn cả hai. Đường mòn có bao nhiêu đỉnh?",
        "Dòng đầu ghi số nguyên n (1 ≤ n ≤ 3000).\n"
        "Dòng thứ hai ghi n số nguyên h₁, …, hₙ theo thứ tự đi (−10⁹ ≤ hᵢ ≤ 10⁹).",
        "In số cọc là đỉnh.",
        "Hai cọc đầu và cuối không đủ hàng xóm để trở thành đỉnh.",
        "Xét lần lượt các cọc từ 2 đến n − 1. Tăng bộ đếm khi h[i − 1] < h[i] và "
        "h[i] > h[i + 1]. Hai dấu so sánh đều nghiêm ngặt nên đoạn bằng phẳng không "
        "sinh đỉnh. Khi n < 3, vòng lặp rỗng và kết quả bằng 0. Có thể chỉ giữ ba độ "
        "cao liên tiếp khi đọc. Thời gian O(n), bộ nhớ phụ O(1).",
        _peaks,
        (_array([1, 5, 2, 4, 3]), _array([3, 8, 8, 1]), _array([0]), _array([9, 4]),
         _array([-8, -3, -4, -4, -2, -9]), _array([10**9, -(10**9), 10**9]),
         _array(range(3000)), _array([3, 0] * 1500)),
    )
    yield Exercise(
        "luongmua", "Sổ mưa của trạm đảo", ARRAYS, "Trung bình", 40, 1,
        "Trong n ngày, trạm đảo ghi lượng nước thu được mỗi ngày, tính bằng mi-li-lít. "
        "Với từng yêu cầu l, r, hãy tính tổng lượng nước từ ngày l đến hết ngày r. "
        "Các ngày được đánh số từ 1.",
        "Dòng đầu ghi n và q (1 ≤ n, q ≤ 1000).\n"
        "Dòng hai ghi n số nguyên aᵢ (0 ≤ aᵢ ≤ 10⁹).\n"
        "Mỗi dòng trong q dòng tiếp theo ghi hai số nguyên l, r (1 ≤ l ≤ r ≤ n).",
        "In q dòng theo thứ tự yêu cầu, mỗi dòng là một tổng.",
        "Nếu biết tổng đến ngày r, cần trừ đi tổng đến ngày nào?",
        "Đặt P[0] = 0 và P[i] = P[i − 1] + a[i]. Theo cách cộng này, P[i] chứa đúng "
        "lượng nước của i ngày đầu. Lấy P[r] − P[l − 1] sẽ loại các ngày trước l, "
        "vẫn giữ cả hai đầu mút. P[0] giúp xử lý l = 1 cùng công thức. Tổng có thể đạt "
        "10¹² nên dùng số nguyên 64 bit. Thời gian O(n + q), bộ nhớ O(n).",
        _rain,
        (_rain_input([2, 0, 7, 4, 3], [(1, 3), (3, 5), (4, 4)]),
         _rain_input([8], [(1, 1)]), _rain_input([0] * 7, [(2, 6), (1, 7)]),
         _rain_input([1, 2, 3], [(3, 3), (1, 2), (3, 3), (1, 1)]),
         _rain_input([10**9] * 1000, [(1, 1000), (500, 501), (1000, 1000)]),
         _rain_input(range(31), [(i, 31) for i in range(1, 32)]),
         _rain_input([10, 0, 0, 20], [(2, 3), (2, 4), (1, 4)]),
         _rain_input([(i * 7351) % 100000 for i in range(1000)],
                     [(i % 500 + 1, 1000 - (i * 47) % 499) for i in range(1000)])),
    )
    yield Exercise(
        "canbang", "Hai bè trong đội hát", ARRAYS, "Trung bình", 55, 1,
        "Các thành viên xếp thành một hàng, mỗi người hát bè 0 hoặc bè 1. "
        "Đếm số đoạn liên tiếp không rỗng có số người hát hai bè bằng nhau. "
        "Hai đoạn khác nhau nếu khác vị trí bắt đầu hoặc kết thúc.",
        "Dòng đầu ghi số nguyên n (1 ≤ n ≤ 8000).\n"
        "Dòng hai ghi n số 0 hoặc 1, cách nhau bởi dấu cách, theo thứ tự trong hàng.",
        "In số đoạn cân bằng.",
        "Đổi mỗi số 0 thành −1 rồi tìm những cặp tổng tiền tố bằng nhau.",
        "Sau i người, gọi P[i] là số người bè 1 trừ số người bè 0. Đoạn từ l đến r "
        "cân bằng khi P[r] = P[l − 1]. Ban đầu ghi nhận một lần giá trị 0 ở vị trí 0. "
        "Với mỗi P[r], cộng tần suất cũ của nó vào đáp án rồi mới tăng tần suất, nhờ đó "
        "không đếm đoạn rỗng. Mỗi đoạn chỉ được tính tại đầu phải của nó. Dùng mảng "
        "2n + 1 ô với chỉ số P[i] + n. Thời gian O(n), bộ nhớ O(n).",
        _balanced,
        (_array([0, 1, 0, 1]), _array([1, 1, 0]), _array([0]), _array([1] * 8000),
         _array([1, 0]), _array([0, 0, 1, 1, 1, 0, 0]), _array([0] * 4000 + [1] * 4000),
         _array([1, 0] * 4000)),
    )
    yield Exercise(
        "nhanvo", "Cuộn nhãn vở", STRINGS, "Dễ", 25, 1,
        "Mỗi chữ cái trên cuộn nhãn biểu thị một màu. Với mỗi dãy dài nhất gồm các "
        "nhãn cùng màu đứng liền nhau, ghi chữ cái đại diện rồi đến số nhãn của dãy. "
        "Giữ nguyên thứ tự và ghi cả số 1 cho màu đứng riêng.",
        "Một dòng chứa xâu s gồm từ 1 đến 4000 chữ cái in thường từ a đến z.",
        "In các cặp chữ và số nối liền nhau, không có dấu cách.",
        "Chốt một dãy khi gặp màu mới hoặc khi đã đọc hết cuộn.",
        "Giữ màu hiện tại và bộ đếm, khởi tạo bằng ký tự đầu cùng số đếm 1. Đọc thêm "
        "một ký tự cùng màu thì tăng đếm. Nếu khác, xuất cặp cũ và bắt đầu dãy mới "
        "với số đếm 1. Sau vòng lặp phải xuất cặp còn lại. Mỗi lần xuất khớp đúng "
        "một dãy cực đại, kể cả khi màu cũ xuất hiện lại sau đó. Thời gian O(n), "
        "bộ nhớ phụ O(1) khi ghi trực tiếp, với n là độ dài xâu.",
        _labels,
        ("aaabbacccc\n", "abca\n", "z\n", "m" * 12 + "nnm\n", "ababababaa\n",
         "q" * 4000 + "\n", "az" * 2000 + "\n", "a" * 999 + "b" * 1000 + "a" * 1001 + "\n"),
    )
    yield Exercise(
        "tramphat", "Bản tin lặp ở trạm phát", STRINGS, "Trung bình", 55, 2,
        "Trạm phát một từ giống hệt nhau liên tiếp một hoặc nhiều lần. Bản ghi s "
        "bắt đầu và kết thúc đúng ranh giới từ. Tìm độ dài ngắn nhất có thể của từ đó.",
        "Một dòng chứa xâu s gồm từ 1 đến 12000 chữ cái in thường từ a đến z.",
        "In độ dài từ ngắn nhất có thể lặp thành toàn bộ s.",
        "Độ dài cần tìm phải là ước của độ dài bản ghi.",
        "Gọi n là độ dài xâu. Nếu lặp một từ dài d thì n chia hết cho d "
        "và s[i] = s[i mod d] tại mọi vị trí i tính từ 0. Ngược lại, hai điều kiện này "
        "chia s thành các bản sao trọn vẹn của d ký tự đầu. Thử d tăng dần từ 1 đến n, "
        "chỉ so sánh ký tự khi n chia hết cho d. Dừng ở lần đúng đầu tiên, muộn nhất "
        "là d = n. Có tối đa 2√n ước do các ước đi thành cặp, nên mất O(n√n) thời gian "
        "và O(1) bộ nhớ phụ.",
        _period,
        ("muamuamua\n", "ababa\n", "a\n", "aaaaaa\n", "abcaabcaabca\n", "abcabcabd\n",
         "bananax" * 1700 + "\n", "a" * 11999 + "b\n"),
    )


def _extensions():
    datasets = ([4,1,3,8,2], [6,6,9,3], [5], [1,1], [7,6,5,4,3,2,1],
                [1,5,1,9,4,3,6,2], [1]*200, [(i*3763) % 1000 + 1 for i in range(600)])
    arrays = tuple(_array(xs) for xs in datasets)
    fmt = "Dòng một ghi n (1 ≤ n ≤ 1 000). Dòng hai ghi n số nguyên từ 1 tới 10⁹."
    def values(data):
        return list(map(int, data.split()))[1:]

    def lis(s):
        tops = []
        for v in values(s):
            i = bisect_left(tops, v)
            if i == len(tops):
                tops.append(v)
            else:
                tops[i] = v
        return len(tops)

    def merge(s):
        from heapq import heapify
        heap = values(s)
        heapify(heap)
        cost = 0
        while len(heap) > 1:
            total = heappop(heap) + heappop(heap)
            heappush(heap, total)
            cost += total
        return cost

    def nearest(s):
        stack, ans = [], []
        for i, v in enumerate(values(s), 1):
            while stack and stack[-1][0] >= v:
                stack.pop()
            ans.append(str(stack[-1][1] if stack else 0))
            stack.append((v,i))
        return " ".join(ans)

    def garden(s):
        prev = best = 0
        for v in values(s):
            prev, best = best, max(best, prev + v)
        return best

    def earn(s):
        a = values(s)
        return max((j-i for i in range(len(a)) for j in range(i+1,len(a)) if a[j]>a[i]), default=0)

    rows = [
        ("trungvi","Điểm hẹn trên con đường",SEARCH,"Dễ",30,
         "Chọn một vị trí nguyên trên đường thẳng để tổng quãng đường từ n bạn tới đó nhỏ nhất. Dữ liệu là vị trí của các bạn. Nếu có nhiều phương án, chọn vị trí nhỏ nhất.",
         "In tọa độ điểm hẹn.","Ghép cặp vị trí xa nhất bên trái và bên phải.",
         "Sắp tăng các tọa độ. Mỗi cặp đối xứng đạt chi phí tối thiểu tại bất kỳ điểm nào giữa hai đầu cặp. Trung vị dưới thỏa mãn mọi cặp và nhỏ nhất. O(n log n).",
         lambda s:sorted(values(s))[(len(values(s))-1)//2]),
        ("capbang","Những đôi tất",SEARCH,"Trung bình",45,
         "Mỗi số là màu của một chiếc tất. Đếm số cặp chỉ số i < j có màu giống nhau. Một chiếc có thể xuất hiện trong nhiều cặp.",
         "In số cặp.","Đếm tần suất từng màu.","Mỗi màu xuất hiện k lần đóng góp k(k−1)/2. Cộng các giá trị này trong một lượt duyệt bảng tần suất.",
         lambda s:sum(c*(c-1)//2 for c in Counter(values(s)).values())),
        ("xephang","Xếp hàng nhận sách",GREEDY,"Trung bình",50,
         "Có một quầy phục vụ lần lượt n bạn. Mỗi số là số phút phục vụ một bạn. Mọi người có mặt từ phút 0. Chọn thứ tự sao cho tổng thời gian đợi trước khi được phục vụ là nhỏ nhất.",
         "In tổng thời gian đợi nhỏ nhất.","Xét lợi ích khi đổi chỗ hai bạn đứng kề nhau.",
         "Đổi một cặp ngược thứ tự để người cần ít phút hơn đi trước chỉ làm giảm tổng thời gian chờ. Sắp tăng rồi cộng các tổng tiền tố, bỏ tổng cuối.",
         lambda s:sum(list(accumulate(sorted(values(s))))[:-1])),
        ("noicap","Nối cáp quang",GREEDY,"Khó",90,
         "Mỗi số là độ dài một đoạn cáp. Mỗi lần được nối hai đoạn bất kỳ và chi phí bằng tổng độ dài hai đoạn. Tìm chi phí nhỏ nhất để thu được một đoạn.",
         "In chi phí tối thiểu.","Đưa hai đoạn ngắn nhất xuống sâu nhất trong cây ghép.",
         "Trong cây tối ưu ta có thể đổi lá để hai trọng số nhỏ nhất là anh em sâu nhất. Ghép chúng rồi giải bài toán nhỏ hơn. Dùng hàng đợi ưu tiên cho O(n log n).",merge),
        ("thapcanh","Tháp thấp hơn gần nhất",STRUCTURES,"Trung bình",55,
         "Các tháp đứng thành một hàng, được đánh số từ 1. Với mỗi chiều cao, tìm vị trí gần nhất bên trái có chiều cao nhỏ hơn hẳn.",
         "In n vị trí, dùng 0 khi không có tháp phù hợp.","Các tháp cao hơn bị che vĩnh viễn.",
         "Duyệt trái qua phải, loại đỉnh ngăn xếp cao hơn hoặc bằng chiều cao mới. Đỉnh còn lại chính là đáp án. Đưa vị trí mới vào ngăn xếp. Mỗi phần tử vào và ra nhiều nhất một lần.",nearest),
        ("chieucao","Dòng tháp phía chân trời",STRUCTURES,"Khó",95,
         "Tìm khoảng cách j − i lớn nhất giữa hai vị trí i < j mà tháp j cao hơn tháp i.",
         "In khoảng cách hoặc 0 nếu không tồn tại.","Giữ các chỉ số lập kỷ lục nhỏ nhất khi đi từ trái qua phải.",
         "Lưu các cực tiểu tiền tố giảm nghiêm ngặt trong ngăn xếp. Quét j từ phải qua trái. Khi đỉnh thấp hơn a[j], cập nhật đáp án rồi bỏ đỉnh vì không thể gặp j xa hơn. O(n).",earn),
        ("vuontao","Vườn táo ven đê",DP,"Trung bình",60,
         "Mỗi số là sản lượng của một cây táo. Chọn các cây để tổng sản lượng lớn nhất, không được chọn hai cây cạnh nhau.",
         "In tổng lớn nhất.","Chia theo việc hái hoặc bỏ cây cuối.",
         "Đặt F[i] là đáp án của i cây đầu, F[0]=0, F[1]=a[1]. Với i ≥ 2, F[i] = max(F[i−1], F[i−2]+a[i]). Chỉ cần lưu hai giá trị gần nhất.",garden),
        ("daytang","Bước nhảy trên dãy",DP,"Khó",100,
         "Xóa một số phần tử tùy ý để các số còn lại tăng nghiêm ngặt theo thứ tự ban đầu. Giữ lại nhiều phần tử nhất có thể.",
         "In số phần tử giữ lại.","Với mỗi độ dài, lưu số kết thúc nhỏ nhất.",
         "Duyệt dãy. Tìm vị trí đầu tiên có giá trị lớn hơn hoặc bằng số mới trong danh sách kết thúc, rồi thay thế hoặc nối thêm. Kích thước danh sách là đáp án. O(n log n).",lis),
    ]
    for code,title,topic,level,points,statement,out,hint,solution,oracle in rows:
        yield Exercise(code,title,topic,level,points,2,statement,fmt,out,hint,solution,oracle,arrays,points>=90)
    def connected(s, mode):
        n, m, *edges = map(int,s.split())
        adj = [[] for _ in range(n+1)]
        for u,v in zip(edges[::2],edges[1::2]):
            adj[u].append(v)
            adj[v].append(u)
        distance = {1:0}
        q = deque([1])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in distance:
                    distance[v] = distance[u]+1
                    q.append(v)
        return len(distance) if mode == "dao" else distance.get(n,-1)
    graphs = tuple(_line([n,len(es)])+"".join(map(_line,es)) for n,es in [
        (4,[(1,2),(2,4)]),(3,[(2,3)]),(1,[]),(5,[]),(4,[(1,4),(1,3),(3,4)]),
        (120,[(i,i+1) for i in range(1,120)]),(200,[(1,i) for i in range(2,200)]),
        (7,[(1,2),(2,3),(3,4),(4,7),(2,5),(5,7)])])
    for code,title,goal in [("dao","Quần đảo mùa gió","Đếm số đảo có thể tới từ đảo 1, kể cả đảo 1."),
                            ("phathang","Chuyến giao hàng ngắn nhất","Tìm số cầu ít nhất cần qua để đi từ đảo 1 đến đảo n. Nếu không thể, in −1.")]:
        yield Exercise(code,title,GRAPHS,"Trung bình",60,1,
            "Có n đảo đánh số từ 1 đến n và m cầu hai chiều. "+goal,
            "Dòng đầu là n, m (1 ≤ n ≤ 200, 0 ≤ m ≤ 500). Mỗi dòng trong m dòng sau là hai đầu cầu u, v.",
            "In một số nguyên theo yêu cầu.","Bắt đầu duyệt theo lớp từ đảo 1.",
            "Đưa đảo 1 vào hàng đợi và gán khoảng cách 0. Duyệt các đảo chưa đến kề với đầu hàng, đánh dấu ngay khi thêm, tăng khoảng cách 1. " +
            ("Đếm số đảo đã đánh dấu." if code=="dao" else "Lần đầu đến n cho đường đi ngắn nhất do thứ tự duyệt tăng theo khoảng cách."),
            lambda s,mode=code:connected(s,mode),graphs)


@transaction.atomic
def seed_catalog():
    topics = {}
    for name, desc, parent in TOPICS:
        topics[name], _ = Topic.objects.get_or_create(name=name, defaults={
            "description":desc, "prerequisite":topics.get(parent)})
    for item in (*_basics(), *_sequences(), *_extensions()):
        if Problem.objects.filter(code=item.code).exists():
            continue
        Problem.objects.create(code=item.code, title=item.title, topic=topics[item.topic],
            difficulty=item.difficulty, points=item.points, seconds=item.seconds, status="public",
            source=SOURCE, statement=item.statement,input_format=item.input_format,output_format=item.output_format,
            hint=item.hint,solution=item.solution,tests=item.tests())
