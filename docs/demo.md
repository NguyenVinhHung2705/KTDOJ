# Demo KTDOJ trên Docker

Mở [kho bài](http://127.0.0.1:8080/) và [trạng thái máy chấm](http://127.0.0.1:8080/#/status). Hướng dẫn cài đặt lần đầu ở [README](../README.md). Trên máy đã cài, chạy `docker compose up -d --wait` từ thư mục dự án sau khi bật Docker Desktop.

Xem [cách tùy chỉnh bố cục giải bài và kiểm tra lỗi](bo-cuc-giai-bai.md) khi nghiệm thu trình soạn thảo.

## Kịch bản nghiệm thu

| Phân hệ | Thao tác | Kết quả cần thấy |
|---|---|---|
| Tài khoản | Đăng ký, xác thực email trong 5 phút, đăng nhập, sửa tên và giới thiệu, mở hồ sơ từ cửa sổ riêng tư | Hiển thị thông tin công khai. Email chỉ hiện ở trang tài khoản của chủ sở hữu. |
| Luyện tập | Mở [Tổng hai số nguyên](http://127.0.0.1:8080/#/problem/aplusb), chọn Python 3.12, nhập `print(sum(map(int,input().split())))`, chạy mẫu rồi nộp | Mẫu `2 3` cho `5`. Lượt thử mang mã RUN. Lượt nộp đúng đạt AC, 10/10 điểm với 8 test. |
| Thi đấu | Mở một kỳ đang nhận đăng ký, đồng ý điều lệ và chọn bài từ phiên thi. Với kỳ đã kết thúc, dùng **Bắt đầu thi ảo** nếu còn lượt | Điểm và lịch sử gắn với phiên. Thi ảo dùng đồng hồ và bảng riêng. Với IOI, lượt đạt trọn nhóm 40 và trượt nhóm 60 cho 40/100 dù verdict là WA. |
| Trực quan hóa | Mở [Trực quan](http://127.0.0.1:8080/#/visualize), phát một mô phỏng. Chọn **Mã của bạn → C++17 → Sắp xếp nổi bọt**. Tạo bản ghi, dừng tại `swap` rồi đổi giữa **Trước bước** và **Sau bước**. Thử tiếp **C → Đảo ngược mảng**. | Biến, ngăn xếp, ô nhớ và đầu ra tương ứng với bước đang xem. |
| Lộ trình | Trên tài khoản mới, bắt đầu đánh giá. Nộp ba bài từ danh sách, cập nhật và hoàn tất. Chọn mục tiêu, xem trước rồi áp dụng | Bài có kết quả sau giờ bắt đầu mới được tính cho lần đánh giá. Lộ trình đã lưu có lịch sử và lý do ưu tiên. |
| Xếp hạng | Xem hồ sơ sau hai lượt AC cùng một bài | Số bài đã giải tăng một lần. Nếu chỉ giải bài cộng số, điểm luyện tập bằng 10,05. Rating chỉ xuất hiện sau khi chốt kỳ cá nhân đủ điều kiện. |
| Quản trị | Đăng nhập quản trị, mở [bảng điều khiển](http://127.0.0.1:8080/#/manage), tra bài nộp và chấm lại | Có thêm mã lượt, mốc thời gian và nhật ký. Kết quả hợp lệ cũ vẫn hiện trong khi chờ. |

Máy dùng để kiểm thử có học viên `ktdemo`, thí sinh `ktcontest` và quản trị viên `ktadmin`. Thông tin đăng nhập lần lượt nằm trong `.env.demo`, `.env.contest` và `.env.admin` tại thư mục gốc, được Git bỏ qua. Hai tài khoản học viên được tạo qua đăng ký trên máy demo. Khi cài mới, đăng ký tài khoản riêng để thử từ đầu.

Ba kỳ mẫu có lịch tính từ lần khởi tạo dữ liệu đầu tiên. Khởi động lại giữ nguyên giờ thi. Khi kỳ mẫu đã qua, vào **Quản trị → Cuộc thi**, chọn kỳ, dùng thao tác **Sao chép bộ đề và điều lệ vào bản nháp**, chỉnh lịch và công bố trước giờ bắt đầu.

## Kết quả kiểm thử ngày 25/12/2026

| Hạng mục | Kết quả |
|---|---|
| `python -m tests.check_examples` trong thư mục backend | 126 cặp C++17 và Python, mỗi cặp chạy mẫu, biên và 3 lượt ngẫu nhiên. Cả 630 lượt có đầu ra khớp với mô phỏng. Đối chiếu theo các giá trị, bỏ qua khác biệt khoảng trắng. |
| `python manage.py test tests` trong Docker | Đạt 138/138, gồm kiểm tra dữ liệu đầu vào, ánh xạ dòng và kết quả độc lập cho một số thuật toán. |
| `node frontend/test-library.mjs` | Edge mở được 126 trang, chuyển C++17 sang Python và tới bước cuối trên dữ liệu mẫu. Đã thử đổi điểm dừng, nhập chuỗi KMP, lọc bài, quay về trang trước và thời gian chờ đăng nhập. Các trang đại diện được kiểm tra tại 360, 390, 768, 1024, 1366 và 1920 px. |
| `node frontend/test-solve.mjs` | Đạt các nhóm kiểm tra bố cục, bản nháp, dữ liệu thử, quyền khách, khóa cuộc thi và xung đột nhiều tab với API mô phỏng. |
| `node frontend/test-session.mjs --full` | Quay lại sau 296 giây còn phiên, sau 303 giây máy chủ từ chối cookie cũ. Tab nền còn phiên sau 304 giây. |

Kết quả khớp đầu ra không bảo đảm đúng mọi đầu vào hoặc mọi khung hình. Thư viện phát các bước đã đánh dấu trong mã Python, ánh xạ sang câu lệnh tương ứng của C++17. Chỉ chương trình mẫu có sẵn sử dụng cơ chế này.

## Kiểm tra phiên đăng nhập

Đăng nhập trên hai tab cùng trình duyệt. Đóng một tab, giữ tab kia ở nền hơn 5 phút rồi quay lại. Phiên vẫn còn nếu trình duyệt tiếp tục gửi tín hiệu. Đóng tab cuối, chờ đủ 5 phút và mở lại để kiểm tra yêu cầu đăng nhập. Đăng xuất chủ động có hiệu lực ngay trên tất cả tab dùng chung phiên.

Chạy `node frontend/test-session.mjs --full` từ thư mục gốc để thử các mốc thời gian thật bằng Edge với tài khoản trong `.env.demo`. Chạy `docker compose exec -T backend python manage.py test tests.test_session_presence` để kiểm tra mốc 299 và 300 giây bằng đồng hồ mô phỏng.

## Cấu hình thử nghiệm

Các giá trị này phục vụ demo trên máy hiện tại. Các quyết định chính thức theo [đặc tả, mục C-01 đến C-12](../Danh_sach_chuc_nang.md) cần có người phụ trách xác nhận.

| Mã | Cấu hình và giới hạn |
|---|---|
| C-01, C-12 | 20 bài tự biên soạn, 9 chủ đề, mỗi bài 2 ví dụ và 6 test ẩn. [Mã sinh bài và đáp án](../backend/apps/problems/catalog.py). Còn thiếu khảo sát hai nhóm người học và kiểm tra độc lập toàn bộ đáp án. |
| C-02 | C++17 với GCC 12.2 và Python 3.12, nhập xuất chuẩn, mã UTF-8 tối đa 64 KiB, dữ liệu chạy thử 16 KiB. Mỗi bài 1–100 test, tối đa 16 MiB mỗi tệp và 256 MiB mỗi bộ test, 1–3 giây và 32–256 MiB mỗi test. Quản trị có thể bật, tắt ngôn ngữ và chọn 1–20 lượt gửi mỗi phút cho mỗi người. |
| C-03, C-04 | Thi cá nhân hoặc đội 2–3 người. Một phiên thi ảo cá nhân mỗi kỳ. Kỳ mẫu dùng bài công khai nên phù hợp để luyện tập. Gợi ý, lời giải và thảo luận bị khóa trong phiên của người dự thi. |
| C-05 | Checker chuẩn. Test độc lập được cộng điểm. Mỗi nhóm lấy điểm thấp nhất của các test cùng trọng số. IOI lấy điểm tốt nhất theo từng nhóm qua các lượt rồi quy đổi theo điểm tối đa bài thi. [Nhập đề từ URL](nhap-de.md) có bước kiểm chứng trước khi tạo nháp. Nhập Polygon hỗ trợ ZIP đến 272 MiB, một bộ test văn bản và các nhóm độc lập. Nội dung đề, checker riêng và nhóm phụ thuộc cần kiểm tra riêng trước khi phát hành. |
| C-06 | [Mô hình Rating](../backend/apps/rankings/rating.py) theo [tham chiếu V10](https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/ratings.py). Kiểm tra bằng ca hòa, loại thí sinh và tính lại theo thứ tự thời gian. Cần đối chiếu thêm với bộ kết quả chuẩn độc lập và chốt quy trình hủy kỳ đã tính Rating. |
| C-07 | Đánh giá đầu vào bằng 3 bài. Bản học thử yêu cầu 2 bài có kết quả trước khi nhận xét và 2 AC để hoàn thành chủ đề. Thành thạo bằng số bài AC chia số bài đã thử có kết quả hợp lệ. Bản xem trước hết hạn sau 30 phút hoặc khi dữ liệu thay đổi. |
| C-08 | Thư viện 126 thuật toán có mã C++17 và Python, tối đa 2.000 bước có đánh dấu. Có thêm 4 mô phỏng nhanh. Mục **Mã của bạn** có 12 ví dụ. [Python, C++17 và C](../backend/apps/visualization/README.md) dùng tập cú pháp giới hạn, tối đa 500 sự kiện, 20 khung gọi và 1 MiB bản ghi. Trình diễn giải chạy trong Django. |
| C-09 | Phiên Django, CSRF, duy trì phiên bằng tín hiệu mỗi 30 giây và khi rời trang. Phiên hết hạn sau 300 giây từ tín hiệu cuối. Có thể hết hạn sớm so với lúc đóng nếu mất tín hiệu. Áp dụng cả trang quản trị. Gmail SMTP tự gửi liên kết dùng một lần khi có cấu hình. Xác thực đăng ký có hạn 5 phút, khôi phục mật khẩu có hạn 15 phút. Ở chế độ cục bộ, thư trong `/tmp/ktdoj-mail` mất khi thay container. Giới hạn đăng nhập dùng bộ nhớ cục bộ từng tiến trình. |
| C-10 | Một máy chấm bài nộp và một máy kiểm chứng đề, mỗi máy 1 CPU, 640 MiB RAM và 64 tiến trình. Tối đa 60 lượt nộp đang xử lý hoặc chờ. Thời hạn phụ thuộc số test và giới hạn từng test, thử lại một lần khi IE. Chấm lại dùng bộ test của phiên bản đã nộp. Cần thử tải đồng thời, phục hồi dữ liệu và đánh giá môi trường cách ly trước khi mở truy cập rộng. |
| C-11 | Ngày hoạt động lấy theo giờ nhận bài ở Việt Nam. Chỉ lượt luyện tập công khai đạt AC được tính. Chuỗi đang hoạt động có thể kết thúc hôm nay hoặc hôm qua. |

## Kiểm tra lại

```sh
docker compose ps
docker compose exec -T backend python manage.py check
docker compose exec -T backend python manage.py makemigrations --check --dry-run
docker compose exec -T backend python manage.py test tests --noinput
docker compose logs --tail 30 bridge judge
```

Django tạo cơ sở dữ liệu kiểm thử riêng. Các bước trên trình duyệt dùng dữ liệu thật của bản demo. [Bộ kiểm tra giao thức](judge-server.md) chạy riêng với thang điểm 100.
