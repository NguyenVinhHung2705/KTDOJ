# Nhập đề từ URL

Đăng nhập bằng tài khoản quản trị có quyền `problems.add_problem`. Mở [Quản trị → Nhập đề từ URL](http://127.0.0.1:8080/#/imports). Mỗi biên soạn viên chỉ xem được hàng đợi của mình. Quản trị viên cấp cao có thể xem toàn bộ.

1. Dán tối đa 50 URL HTTPS. Nếu là trang danh sách hoặc cuộc thi, mở kết quả và chọn các bài muốn nhập. Mỗi URL được xử lý riêng.
2. Vào từng bài, chọn **Đối chiếu** để xem bản gốc cạnh bản tiếng Việt. Kiểm tra công thức, ví dụ, nguồn, quyền sử dụng, chủ đề và giới hạn. Đề có hình ảnh cần đối chiếu trên trang gốc.
3. Kiểm tra nguồn từng test. Có thể bổ sung cặp vào/ra dạng JSON hoặc gói Polygon. Chọn ngôn ngữ của lời giải chuẩn. Có thể thêm lời giải thứ hai ở ngôn ngữ còn lại và mã sai ở ngôn ngữ chính.
4. Chọn **Lưu và chấm thử**. Các lời giải đúng phải đạt AC, mã sai nếu có phải bị phát hiện. Lưu thay đổi sẽ xóa kết quả cũ.
5. Xác nhận quyền sử dụng và chất lượng nội dung rồi chọn **Duyệt và tạo bản nháp**. Bài chỉ xuất hiện trong kho sau khi được công khai ở trang quản trị. Nếu đã chọn thuật toán, bài công khai xuất hiện trong phần luyện tập tương ứng.

## Nguồn và giới hạn

| Nguồn | URL minh họa | Phạm vi |
|---|---|---|
| VNOJ | https://oj.vnoi.info/problem/vsteps | Bài, cuộc thi, trang danh sách |
| Codeforces | https://codeforces.com/problemset/problem/4/A | Bài, danh sách, URL cuộc thi khi nguồn cho phép |
| CSES | https://cses.fi/problemset/task/1068/ | Bài và danh sách |
| Library Checker | https://judge.yosupo.jp/problem/aplusb | Nội dung và ví dụ từ API công khai |
| ICPC Nhật Bản | https://fileserv.icpc.jp/domestic2024/contest/all_ja.html#section_A | Đề HTML trong kho thi nội địa. Có bộ đọc ZIP công khai cho năm 2023 và 2024. |

Công cụ chỉ truy cập các đường dẫn được hỗ trợ, kiểm tra robots.txt, không đăng nhập vào OJ và không chạy mã tải về. Khi nguồn từ chối hoặc đổi cấu trúc, hãy xem lỗi của từng bài. Có thể thử lại hoặc cung cấp HTML tĩnh được phép sử dụng cho các nguồn HTML. URL trùng sẽ dẫn đến mục đã có nếu người dùng có quyền. Nội dung hoặc mã bài trùng sẽ chặn tạo nháp.

Bốn nhãn nguồn test gồm **Ví dụ gốc**, **Chính thức**, **Tự sinh** và **Thủ công**. Chỉ bộ test được công khai và tải được mới có thể mang nhãn chính thức từ nguồn. Test bổ sung qua trang duyệt được ghi là thủ công. Mỗi bài cần một ví dụ và ít nhất một đầu vào chấm khác ví dụ. Máy chấm dùng so sánh chuẩn. Bài tương tác, sai số thực, đáp án không duy nhất và checker riêng cần được kiểm tra thủ công. Bộ nhận diện tự động có thể bỏ sót.

- Tối đa 100 test, 16 MiB mỗi tệp vào hoặc ra và 256 MiB dữ liệu test mỗi bài. Gói Polygon tối đa 272 MiB. Vượt ngưỡng sẽ báo lỗi. Ô chạy thử của học viên vẫn giới hạn 16 KiB.
- KTDOJ cho phép 1–3 giây và 32–256 MiB mỗi test. Trang duyệt hiển thị giới hạn gốc bên cạnh cấu hình đề xuất. Kiểm tra lại các bài bị làm tròn thời gian hoặc giảm bộ nhớ.
- `importer` lấy tác vụ từ PostgreSQL. `review-judge` chấm qua socket riêng, tắt mạng, không ghi lịch sử nộp hay điểm học viên. Khi hủy, kết quả trả về muộn bị loại. Lượt chấm đang chạy có thể vẫn chiếm máy đến khi kết thúc.
- Sao lưu cả PostgreSQL và volume `testdata`. Phần lớn dữ liệu test được lưu theo mã SHA-256. Khi xóa hoặc hủy lượt nhập, các tệp còn có thể được phiên bản khác sử dụng. Chưa có cơ chế tự dọn tệp không còn tham chiếu.

## Bản dịch và test tự sinh

Ba mô-đun `recipes*.py` trong [administration](../backend/apps/administration/) có sẵn bộ sinh xác định cho 30 mã bên dưới. Các bài CSES và Codeforces trong nhóm này có nội dung tiếng Việt biên soạn sẵn. Những bài khác cần được bổ sung thủ công khi không có dữ liệu thích hợp.

Tùy chọn AI mặc định tắt. Muốn dùng, đặt `IMPORT_AI_URL` (đường dẫn HTTPS đầy đủ tương thích Chat Completions), `IMPORT_AI_MODEL` và `IMPORT_AI_KEY` trong `.env`, rồi chạy `docker compose up -d importer`. Chỉ bật tùy chọn khi được phép gửi tiêu đề, đề, định dạng vào và ra đến nhà cung cấp. Có thể phát sinh phí. Lời giải và test do dịch vụ đề xuất phải được người biên soạn xem trước khi chấm. Việc mã chuẩn đạt AC trên các test cùng nguồn chưa đủ để kết luận đáp án đúng.

## Lô kiểm tra cục bộ ngày 25/12/2026

| Nguồn | Mã bài | Ví dụ | Tự sinh | AC Python / C++17 |
|---|---|---:|---:|---:|
| VNOJ | vsteps, qbmax, nklineup, nktick, bonus, nkseq, qbschool, v8org, qbstr, qbgame | 11 | 227 | 10 / 10 |
| CSES | 1068, 1083, 1069, 1094, 1617, 1618, 1621, 1643, 1634, 1635 | 10 | 222 | 10 / 10 |
| Codeforces | 4A, 71A, 231A, 158A, 50A, 282A, 263A, 112A, 339A, 281A | 20 | 224 | 10 / 10 |
| **Tổng** | **30 bài** | **41** | **673** | **30 / 30** |

Cả 30 đề được tải theo URL, chưa tạo bản nháp và chưa xuất bản. Không có test chấm chính thức trong lô này. Không gọi dịch vụ AI. Bộ kiểm tra giới hạn lặp lại dữ liệu của bài 1069 thành 100 test, cả hai lời giải đạt AC và mã in sai bị WA ở 100/100 test. Bộ đọc dữ liệu chấm ICPC mới được thử với ZIP mô phỏng.

Kiểm tra lại bằng `docker compose exec -T backend python manage.py test tests.test_imports tests.test_sources tests.test_case_storage`. Kiểm thử tự động dùng nguồn giả lập. Dữ liệu thử nghiệm tải trực tiếp nằm trong Docker trên máy demo, không đồng bộ qua Git.
