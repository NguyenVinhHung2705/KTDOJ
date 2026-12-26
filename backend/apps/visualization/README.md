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

Đăng nhập, chọn **Mã của bạn**, chọn Python, C++17 hoặc C. Thử một trong 12 ví dụ hoặc nhập mã và nhấn **Tạo bản ghi**. Ở ví dụ Python đầu tiên, chọn dòng 4, phát rồi tiếp tục để so sánh các lượt lặp. Biến `a` và `b` cùng trỏ đến mảng `#1`. Nút **Trước bước** và **Sau bước** chuyển ngăn xếp, mảng và đầu ra của cùng sự kiện. Chọn một khung để ghim phạm vi, chọn lại để theo dõi khung trên cùng. Dấu `—` chỉ biến chưa có hoặc đã ra khỏi phạm vi. Ô màu cam biểu thị thao tác đọc, ô xanh lục biểu thị thao tác ghi hoặc thay đổi. Ở ví dụ C++17 **Sắp xếp nổi bọt**, dừng tại `swap` đầu tiên để xem `a[0]` đổi từ 8 sang 3 và `a[1]` từ 3 sang 8.

## C và C++17 Mini v1

`c_parser.py` phân tích mã và `c_machine.py` diễn giải các lệnh trên bộ nhớ logic. Không gọi trình biên dịch hoặc chạy tệp thực thi. Thư viện trong `#include` chỉ được nhận diện theo danh sách cho phép. Bản ghi dùng cho học tập, không xác nhận mã có thể biên dịch hoặc đạt điểm trên máy chấm.

- Cả hai hỗ trợ `int main()`, `int` 32 bit, `long long` trong miền số nguyên an toàn 53 bit, mảng một chiều, hàm, đệ quy, `if/else`, `for`, `while`, `break`, `continue` và chia nguyên về 0.
- Dùng `scanf` và `printf` với chuỗi định dạng cố định chứa `%d` hoặc `%lld`. Mỗi số đầu vào cách nhau bằng khoảng trắng hoặc xuống dòng.
- C++17 hỗ trợ thêm `cin`, `cout`, `endl`, `vector<int>`, `size`, `empty`, `back`, `push_back`, `pop_back`, `swap`, `min`, `max` và duyệt theo giá trị như `for (int x : a)`. Các lệnh cấu hình `sync_with_stdio(false)` và `cin.tie(nullptr)` không thay đổi dữ liệu mô phỏng.
- Dùng `#define` cho bí danh kiểu (`#define ll long long`), ký tự (`#define nl '\n'`), hằng số và macro có tham số (`#define SQR(x) ((x)*(x))`). `#undef` hủy định nghĩa. Viết mỗi định nghĩa và mỗi lần gọi trên một dòng. Đặt điểm dừng ở dòng dùng macro. Chưa hỗ trợ `#`, `##`, tham số biến đổi, chỉ thị điều kiện hoặc nạp thư viện ngoài danh sách cho phép.
- Chưa hỗ trợ con trỏ tùy ý, số thực, mảng nhiều chiều, lớp và thư viện tùy ý. Máy mô phỏng không tái hiện mọi quy tắc chuyển kiểu hoặc tràn số của trình biên dịch.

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
| Thực thi | 500 sự kiện, 12.000 lần kiểm tra thao tác, 20 khung kể cả khung toàn cục |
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

Trong thư mục `backend` đã cấu hình môi trường kiểm thử, chạy `python manage.py test tests.test_visualization tests.test_c_visualization`. Các ca kiểm tra gồm tham chiếu chung và vòng, đệ quy và trùng tên, đầu vào, hoán đổi, điều kiện, lặp, lỗi, giới hạn, manifest, đăng nhập và CSRF.
