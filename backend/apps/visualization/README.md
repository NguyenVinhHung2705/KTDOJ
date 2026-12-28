# Trực quan hóa KTDOJ

Phạm vi thử nghiệm C-08 cho demo Docker cục bộ. Các giá trị dưới đây dùng để kiểm tra UC-TQ-01 đến UC-TQ-06 và có thể thay đổi sau thử nghiệm. Mô-đun không chấm điểm hoặc đọc bài nộp và test của hệ thống chấm.

## Dùng thử

### Thư viện thuật toán

Mở `#/visualize` hoặc vào thẳng một thuật toán như `#/visualize/dijkstra`. [Danh mục](catalog.json) đối chiếu 126 mục thuộc 18 nhóm của [CAIRA](https://learn-algorithms-caira.coregenaihub.com/thuat-toan/). Các chương trình mẫu được viết cho KTDOJ. Khách có thể đổi dữ liệu, xem mã, đặt điểm dừng và phát từng bước. Chỉ hiển thị liên kết luyện tập nếu bài tương ứng có trong kho hiện hành.

Mỗi chương trình đọc một dòng số nguyên theo hướng dẫn riêng, tối đa 24 số trong khoảng −999 đến 999. Với nhóm chuỗi, có thể nhập chữ a–z hoặc văn bản và mẫu phân cách bằng `|`. Giao diện chuyển thành 0–25 và dùng −1 phân cách. Khi chạy mã ngoài KTDOJ, dùng dãy số trong ô đầu vào sau khi áp dụng. Chương trình C++17 đọc đến EOF, dùng GCC và libstdc++.

- `GET /api/visualization/algorithms/` trả danh mục. `POST /api/visualization/algorithms/<slug>/` nhận `{}` cho mẫu, `{"input":[3,1,2]}` cho tùy chỉnh hoặc `{"random":true}` để đổi dữ liệu.
- Máy chủ chỉ dùng chương trình Python có sẵn trong ba bộ ví dụ. Bộ ghi lấy trạng thái trước các lệnh đã đánh dấu. C++17 dùng ánh xạ cùng thao tác, không chạy trình gỡ lỗi C++ trong phiên mô phỏng. Tên biến hiển thị theo bản Python. Đổi ngôn ngữ giữ nguyên bước và điểm dừng.
- Giới hạn 2.000 sự kiện có đánh dấu, 30.000 lượt kiểm tra vòng lặp và lời gọi, khoảng 2 MB dữ liệu sự kiện. Nhấn Space để phát hoặc dừng, dùng ← và → để chuyển bước khi con trỏ ở ngoài trường nhập và các nút điều khiển.
- Trong thư mục `backend`, chạy `python -m tests.check_examples` với g++ hỗ trợ C++17 để so sánh hai chương trình và mô phỏng trên 5 ca mỗi thuật toán. Dùng `python manage.py test tests.test_lessons` để kiểm tra API, ánh xạ dòng và các kết quả chuẩn. Từ thư mục gốc, chạy `node frontend/test-library.mjs` trên bản Docker đang mở ở cổng 8080.

### Mô phỏng nhanh và mã cá nhân

Chọn **Mô phỏng nhanh** và nhấn **Phát**. Bốn mô phỏng chạy ngay trong trình duyệt. Đổi thuật toán để lấy dữ liệu mẫu hoặc nhập từ 1 đến 14 số nguyên trong khoảng 1–99, cách nhau bằng khoảng trắng hoặc dấu phẩy. Tìm kiếm nhị phân yêu cầu thứ tự không giảm. Sắp xếp nổi bọt, sắp xếp chọn và đảo mảng bằng ngăn xếp cũng nhận phần tử trùng nhau. Thay đổi dữ liệu tạo chuỗi bước mới.

Dùng **Cột và ô** để so độ lớn hoặc **Chỉ ô** để tập trung vào giá trị. Chọn một chỉ số để ghim, chọn lại để bỏ ghim.

Đăng nhập, chọn **Mã của bạn**, chọn Python, C++17 hoặc C. Thử mã mẫu hoặc nhập mã rồi nhấn **Tạo bản ghi**. Trong **Mô phỏng**, nhấn Space để phát hoặc dừng, dùng ← và → để chuyển bước. Kéo vạch chia hoặc dùng các phím mũi tên khi đặt tiêu điểm lên vạch. Trên màn hình nhỏ, nhấn **Xem mã nguồn** để đặt điểm dừng.

- Chọn mẫu C++17 **Ước chung lớn nhất · Euclid** với đầu vào `12 18`. Ở dòng `gcd`, hình minh họa chạy lần lượt hai phép chia dư trên trị tuyệt đối. Thu gọn để bỏ qua. Các phép chia này cùng thuộc một sự kiện, không làm tăng số bước thực thi. Bấm **Đầu vào** để thử số khác.
- Chọn một biến số để xem lịch sử từ đầu đến bước hiện tại. Bấm một mốc để quay lại. Nút **Dự đoán** dừng trước phép gán, nhánh hoặc giá trị trả về phù hợp tiếp theo. Chọn **Giảng dạy** để ẩn mã và phóng to hình.
- Bấm **Tự động** để chọn cách vẽ và gán các biến đã xuất hiện. Dùng `adj` hoặc `graph` cho danh sách kề Python hoặc ma trận kề C/C++, `tree` cho danh sách con, `visited` cho trạng thái thăm, `u` cho đỉnh đang xét. Chỉ số bắt đầu từ 0. Chế độ cây cũng nhận mảng cha với −1 ở gốc. Mũi tên trên bảng DP nối các ô đọc với ô ghi khi bước có một đích. Đổi cách vẽ chỉ thay đổi bản trình bày.
- Chọn **Debug** để xem biến, tham chiếu và đầu ra trước hoặc sau cùng một lệnh. Chọn khung để ghim phạm vi, chọn lại để bỏ ghim. Mẫu Python **Mảng và tham chiếu** minh họa hai tên cùng trỏ đến một mảng.
- Tab **So sánh** chạy hai trong ba thuật toán Bubble Sort, Quick Sort và Selection Sort với cùng 2–14 số nguyên từ −999 đến 999. Mỗi bên dừng khi hoàn thành. Số phép toán phụ thuộc dữ liệu và cách cài đặt.

Các trường tùy chọn trong sự kiện của `ktdoj.trace.1` gồm `operations` (tối đa 16 phép tính đầu, có `truncated` nếu lược bớt), `condition`, `reads`, `structures`, `comparisons`, `swaps` và `builtins`. Thống kê cộng các phép so sánh tường minh, lệnh swap hoặc gán hoán đổi Python, lời gọi có sẵn được mô phỏng và sự kiện gọi hàm, lượt lặp. Phần giải thích dùng dữ liệu tại chỗ. Chạy `node frontend/test-visual-studio.mjs` trên localhost cổng 8080 để kiểm thử với phiên mô phỏng và Python trong `backend/.venv` (hoặc đặt `VIZ_PYTHON`).

## C và C++17 Mini v1

Các macro `pii` và `pll` có thể dùng cho cặp cùng kiểu `int` hoặc `long long`, kể cả khi đọc và cập nhật từng trường. `unsigned long long` chỉ dùng được trong miền từ 0 đến 2⁵³ − 1. Các hằng lớn hơn như `LINF` trong một số bộ macro có thể giữ trong định nghĩa nhưng chưa tính được khi đem ra sử dụng.

Trong C++17, có thể đọc đến hết dữ liệu bằng `while (cin >> x)`, dùng toán tử ba ngôi, tăng giảm trong biểu thức, gán liên tiếp và che tên biến ở khối lồng nhau. Mô phỏng được hàm mẫu một tham số kiểu với tham chiếu số nguyên như `maximize`, `minimize`, lambda bắt biến bằng `[&]` và đệ quy qua `function`. Từng lời gọi có khung riêng. Lambda không bắt biến dùng `[]`.

- Dùng `vector<bool>`, `vector<pair<int,int>>`, `vector<tuple<int,int,int>>`, vector hai chiều có độ dài hàng khác nhau, `deque` hoặc `priority_queue`. Hàng đợi ưu tiên hiển thị các phần tử theo thứ tự ưu tiên với đỉnh ở cuối. Có thể duyệt theo tham chiếu, tách cặp hoặc bộ ba theo giá trị và truy cập `first`, `second`.
- Dùng ngay `begin()` và `end()` trong biểu thức, kể cả macro `all(a)`. Các thao tác gồm `sort`, `stable_sort`, `reverse`, `find`, `count`, `min_element`, `max_element`, `lower_bound`, `upper_bound`, `binary_search`, `accumulate`, `iota`, `fill`, `copy`, `insert`, `erase` và `resize`. Mỗi khoảng phải nằm trong cùng một vector và đúng thứ tự. Chưa hỗ trợ lưu iterator trong biến.
- Với bản ghi C/C++ vượt 500 bước và có các mốc cần giữ, `manifest.compact_steps` báo chế độ gom lệnh. Bộ ghi giữ ảnh chụp lúc gọi và trả về từ hàm, nhập xuất, ghi mảng và thay đổi cấu trúc. Bộ đếm `grouped` cho biết số sự kiện gộp vào mốc sau. Dùng đầu vào nhỏ hơn để dừng ở từng dòng. Nếu có quá nhiều mốc hoặc hết ngân sách, bản ghi vẫn có thể dừng sớm.

`c_parser.py` phân tích mã và `c_machine.py` diễn giải các lệnh trên bộ nhớ logic. Không gọi trình biên dịch hoặc chạy tệp thực thi. Thư viện trong `#include` chỉ được nhận diện theo danh sách cho phép. Bản ghi dùng cho học tập, không xác nhận mã có thể biên dịch hoặc đạt điểm trên máy chấm.

- Cả hai hỗ trợ `int main()`, `int` 32 bit, `long long` trong miền số nguyên an toàn 53 bit, mảng một chiều, hàm, đệ quy, `if/else`, `for`, `while`, `break`, `continue` và chia nguyên về 0.
- Dùng `scanf` và `printf` với chuỗi định dạng cố định chứa `%d` hoặc `%lld`. Mỗi số đầu vào cách nhau bằng khoảng trắng hoặc xuống dòng.
- C++17 hỗ trợ thêm `cin`, `cout`, `endl`, `auto` với số nguyên, `vector<int>`, `vector<long long>`, `size`, `empty`, `back`, `push_back`, `emplace_back` với một số nguyên, `pop_back`, `swap`, `min`, `max`, `gcd`, `lcm` và duyệt theo giá trị như `for (int x : a)`. Có thể ghép các lệnh cấu hình `sync_with_stdio` và `tie` bằng dấu phẩy trong macro `fastIO`.
- Dùng `#define` cho kiểu, ký tự, hằng số hoặc macro có tham số. Hỗ trợ hằng hệ 16, toán tử bit nguyên, `__builtin_popcount` và `__builtin_popcountll`. Nối các dòng định nghĩa bằng dấu `\` ở cuối dòng. `#x` tạo chuỗi từ đối số gốc, `##` ghép tên hoặc số nguyên và `#undef` hủy định nghĩa. Đặt điểm dừng ở dòng gọi macro. Chưa hỗ trợ tham số biến đổi, chỉ thị điều kiện hoặc thư viện ngoài danh sách cho phép.
- Có thể giữ các định nghĩa hàm trợ giúp C++ không được tham chiếu, kể cả hàm mẫu. Khi gọi hàm, chữ ký và thân hàm phải thuộc tập cú pháp được hỗ trợ. Có thể giữ `freopen` trong nhánh bị tắt bằng hằng như `if (0)`. Nếu bật chuyển hướng tệp, bản ghi sẽ báo lỗi. Luôn dùng ô **Đầu vào** để cung cấp dữ liệu.
- Ví dụ với `a = 12`, `b = 18`, `gcd(a,b)` trả về 6 và `a / 6 + b / 6` bằng 5. Nếu hai số đều bằng 0 thì `gcd(0,0)` bằng 0. Hãy kiểm tra ước chung trước khi chia.
- C và C++17 nhận mảng số nguyên hai chiều có kích thước rõ ràng như `int dp[4][5] = {0};`. Có thể dùng các hàng khởi tạo trong ngoặc nhọn. Mỗi hàng là một đối tượng trong bộ nhớ logic. C++17 hỗ trợ `stack` và `queue` rỗng chứa `int` hoặc `long long`, với `push`, `pop`, `size`, `empty`, `top` cho ngăn xếp, `front` và `back` cho hàng đợi.
- Mẫu **BFS · Tìm đường trên lưới** dùng `vector<vector<char>>`, `vector<vector<int>>`, `queue<pair<int,int>>`, `q.push({x, y})` và `auto [i,j] = q.front()`. Khởi tạo lưới bằng số hàng và một vector mẫu. Các hàng độc lập. Hàm có thể nhận vector hai chiều theo giá trị, tham chiếu hoặc tham chiếu hằng. Hỗ trợ `size()` và `empty()` trên cả lưới và từng hàng.
- Với `cin >> a[i][j]` kiểu `char`, mỗi lần đọc lấy một ký tự ASCII khác khoảng trắng. Có thể nhập liền `..*C` hoặc cách nhau `. . * C`. Khi sử dụng quy ước của mẫu, dấu `*` là vật cản và `C` là đích. Lưới hiển thị khoảng cách từ bảng `dist` hoặc `distance` cùng kích thước, cùng ô đang xét và hàng đợi tọa độ. Ví dụ đầu vào `4 5` với bốn hàng `..*..`, `*...*`, `..*..`, `.***C` cho kết quả 7.
- Nếu có hàng đợi tọa độ và lưới ký tự trên 12 ô, bộ ghi tự gom các lệnh trung gian. Trường `manifest.compact_grid` báo chế độ này. Bản ghi giữ các lần nhập, xuất, gọi và trả về, khởi tạo cấu trúc, ghi ô và thêm hoặc lấy tọa độ. Chỉ những dòng có sự kiện được giữ lại mới dừng được khi phát. Số lần lặp, so sánh và lời gọi được cộng vào mốc kế tiếp. Dùng lưới nhỏ để xem từng lệnh. Mảng tĩnh hai chiều toàn cục C++ có kích thước hằng, không dùng và không có biểu thức khởi tạo ngoài điền 0 sẽ không chiếm bộ nhớ mô phỏng.
- Chưa hỗ trợ truyền mảng tĩnh hai chiều, stack hoặc queue vào hàm, mảng trên hai chiều, con trỏ tùy ý, số thực, lớp và thư viện tùy ý. Máy mô phỏng không tái hiện mọi quy tắc chuyển kiểu hoặc tràn số của trình biên dịch.

## Python Mini v1

Trình diễn giải trong Django kiểm tra token và duyệt cây cú pháp bằng danh sách cho phép, kể cả nhánh chưa đi qua. Chỉ xử lý giá trị nguyên thủy và định danh mảng do từng phiên tạo. Không chạy chương trình Python gốc, gọi lệnh hệ điều hành, truy cập tệp, mạng, môi trường hoặc cấp quyền truy cập đối tượng Python cho mã người học.

| Thành phần | Hỗ trợ thử nghiệm |
| --- | --- |
| Kiểu | Số nguyên từ −(2⁵³−1) đến 2⁵³−1, True, False, None, chuỗi đơn giản, danh sách có thể chứa tham chiếu hoặc vòng. Tên ASCII tối đa 32 ký tự, không bắt đầu bằng `__`. |
| Tính toán | `+ - * // %` trên số nguyên, so sánh số nguyên, bằng và khác trên giá trị vô hướng, `is` và `is not` cho danh sách hoặc None, `and or not`. |
| Biến và mảng | Gán, gán kết hợp, gán đồng thời theo cặp như `a, b = b, a`, đọc và ghi theo chỉ số kể cả âm, `append`, `pop`, `len`, `sum`, `min`, `max`. Ba hàm tổng hợp nhận một mảng số nguyên. |
| Điều khiển | `if/elif/else`, `for` trên mảng hoặc `range` với 1–3 đối số, `while`, `break`, `continue`, `pass`, `else` của vòng lặp. |
| Hàm | `def` ở cấp ngoài, tham số vị trí, phạm vi cục bộ và đọc biến toàn cục, đệ quy, `return`. |
| Vào và ra | `print`, `input()`, `int(input())`, `numbers()` hoặc đúng mẫu `list(map(int, input().split()))` để đọc một dòng số nguyên. Xuống dòng sau mỗi lần in. |
| Ngoài phạm vi | Thư viện, lớp, truy cập thuộc tính tùy ý, hàm động, ngoại lệ do người dùng định nghĩa, cắt mảng, biểu thức tạo danh sách, số thực, chia `/`, lũy thừa, nội suy và ký tự thoát trong chuỗi. |

## Ngân sách mỗi yêu cầu cho cả ba ngôn ngữ

| Tài nguyên | Trần thử nghiệm |
| --- | --- |
| Nguồn / đầu vào | 4.096 ký tự, 160 dòng / 1.024 ký tự |
| Phân tích | 768 token, 512 nút AST, độ lồng 24, hằng số viết bằng tối đa 32 ký tự |
| Thực thi | 500 sự kiện, 12.000 lần kiểm tra thao tác, 24.000 khi gom bản ghi dài, 48.000 khi ghi gọn lưới, 20 khung kể cả khung toàn cục |
| Bộ nhớ logic | Tổng cộng 64 mảng, 64 phần tử mỗi mảng, 512 ô cấp phát tích lũy kể cả ô đã lấy ra |
| Văn bản | 256 ký tự mỗi giá trị chuỗi, 2.048 ký tự đầu ra tích lũy |
| Bản ghi | Ngân sách 1 MiB cho các sự kiện và trạng thái JSON UTF-8 dạng gọn, chưa kể phần bao và manifest |
| Thời gian | Mốc 500 ms theo đồng hồ đơn điệu, kiểm tra định kỳ khi duyệt lệnh, biểu thức, vòng lặp, ghi bước và in giá trị |

`language.py` chứa các trần và bộ kiểm tra. `interpreter.py` chỉ thực hiện các phép toán đã liệt kê. `range` được duyệt lần lượt. In mảng lồng kiểm tra giới hạn trong khi duyệt và dùng `[...]` cho vòng tham chiếu. Mỗi bản chụp duyệt một lần trên từng mảng còn được tham chiếu từ biến hoặc giá trị trả về. Mỗi ô có dữ liệu đầy đủ trong bản chụp được giữ lại. Nếu bước mới vượt trần, trình diễn giải bỏ cả bước và dừng.

Đây là xử lý đồng bộ trong tiến trình Django. Ngưỡng thời gian có tính hợp tác và ngân sách bộ nhớ tính theo cấu trúc dữ liệu. Chưa có giới hạn CPU/RAM cấp hệ điều hành riêng cho từng yêu cầu hay kiểm chứng tải đồng thời. Cần đánh giá C-02/C-10 trước khi cân nhắc mở rộng phạm vi hoặc cho truy cập công cộng.

## Giao thức và phát lại

Đăng ký `apps.visualization.urls` dưới `/api/`. `POST /api/visualization/trace/` yêu cầu phiên đăng nhập còn hiệu lực và CSRF. Ví dụ thân JSON

```json
{"runtime":"python-mini-1","code":"a = numbers()\nprint(sum(a))","input":"8 3 5 1"}
```

- Trường `runtime` nhận `python-mini-1`, `cpp17-mini-1` hoặc `c-mini-1`. Khi có truy cập mảng, `events[i].accesses` ánh xạ mã mảng và chỉ số về `read` hoặc `write`. Ghi được ưu tiên nếu cùng ô được đọc và ghi trong một bước.
- Sai kiểu, phiên bản hoặc độ dài trường trả HTTP 400. Chẩn đoán chương trình nằm trong `error` gồm loại, dòng, cột và lý do. Lỗi lúc chạy định vị theo dòng bắt đầu câu lệnh. Trình phát tách lỗi API khỏi lỗi chương trình.
- `schema` là `ktdoj.trace.1`. Mỗi POST có `id` mới, `owner` là mã người gửi. `manifest` mang phiên bản, giới hạn và SHA-256 của nguồn và đầu vào UTF-8 nguyên văn. Phản hồi đặt `Cache-Control: private, no-store`. Không có API đọc lại theo ID hoặc lưu mã vào cơ sở dữ liệu. Giao diện giữ bản soạn và phản hồi trong bộ nhớ trang. Rời trang có thể mất dữ liệu.
- `complete` ghi đủ, `partial` giữ tiền tố hợp lệ khi vượt trần, `error` báo lỗi cú pháp, cấu trúc, thực thi hoặc chạm trần trước bước đầu. Lỗi thực thi có thể kèm các bước đã ghi trước khi lỗi xảy ra.
- `lines` liệt kê các dòng bắt đầu câu lệnh. Sự kiện `events[i]` có `before=i` và `after=i+1` trỏ tới `states`. Mỗi trạng thái gồm khung theo thứ tự từ toàn cục đến khung hiện hành, biến riêng, mảng theo ID ổn định, số dòng đầu vào đã đọc, đầu ra tích lũy và giá trị trả về nếu khác None. Khung rời hàm còn thấy trong trạng thái trước. Mã đối tượng chỉ mô tả bộ nhớ logic.
- Phép gán ghi sau khi tính vế phải. Nhánh ghi khi có kết quả điều kiện. Vòng lặp ghi lúc vào lượt và khi kết thúc bình thường. Lời gọi hàm ghi khi đẩy khung ở dòng gọi, lúc trở về ở dòng `return` hoặc dòng `def` nếu trả về ngầm, rồi hoàn tất lệnh của bên gọi. Một sự kiện kết thúc ở ảnh sau, ảnh trước là ảnh sau của sự kiện liền trước.
- `first` chỉ sự kiện đầu mỗi lần đi qua câu lệnh. Phát từ vị trí hiện tại kiểm tra điểm dừng trên sự kiện kế tiếp có `first`. Điều khiển chỉ di chuyển một con trỏ tại trình duyệt, từ 0,5× đến 4×. Bước trước, bước tiếp, thanh kéo và phát lại không gọi lại API. Sửa nguồn hoặc đầu vào bỏ phiên cùng các điểm dừng cũ.

## Kiểm tra

Từ `backend`, chạy `python -X utf8 -m tests.check_macro_solutions --verbose` để kiểm tra mẫu, ca biên và ba ca sinh theo hạt giống cố định cho mỗi bài. Thêm `--extra 12 --native` để đối chiếu 17 ca mỗi bài với cả g++17 và đáp án thư viện. Có thể đặt ID bài ở cuối lệnh để chạy lại riêng một nhóm.

Trình kiểm tra chỉ biên dịch các bài mẫu trong kho khi có `--native`. Nó ghép bộ macro thi đấu vào mã trong bộ nhớ, đổi tên biến trùng macro ở bài 53 và 55 rồi kiểm tra đầu ra theo từng từ, thứ tự trạng thái và dòng mã. Web luôn dùng trình thông dịch giới hạn tài nguyên cho mã người dùng.

Trong thư mục `backend` đã cấu hình môi trường kiểm thử, chạy `python manage.py test tests.test_visualization tests.test_c_visualization`. Các ca kiểm tra gồm tham chiếu chung và vòng, đệ quy và trùng tên, đầu vào, hoán đổi, điều kiện, lặp, lỗi, giới hạn, manifest, đăng nhập và CSRF.
