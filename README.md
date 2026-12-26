# KTDOJ — Hệ thống luyện tập thuật toán

KTDOJ là đồ án tốt nghiệp về nền tảng web dành cho người mới học thuật toán, sinh viên học cấu trúc dữ liệu và giải thuật, cùng các cá nhân và đội luyện thi ICPC.

Mục tiêu của KTDOJ là giúp người học hiểu cách chương trình thực thi và biết nên luyện gì tiếp sau mỗi lần nộp bài.

**Bản demo Docker** chạy trên máy cục bộ. Người học có thể nộp C++17 và Python 3.12, tham gia thi, xem mô phỏng và theo dõi tiến độ. Bộ dữ liệu ban đầu có 20 bài tự biên soạn thuộc 9 chủ đề, 160 test và 3 kỳ thi mẫu. [Kịch bản nghiệm thu và giới hạn](docs/demo.md) ghi rõ các tham số thử nghiệm.

## Chạy thử trên máy

Cần Git, Docker Compose hỗ trợ Linux container và uv hoặc Python 3. Từ thư mục gốc của dự án, chạy

```sh
git submodule update --init judge-server
uv run scripts/init_env.py
docker compose up -d --build --wait
uv run scripts/bootstrap_admin.py
```

Tệp `.env` được tạo một lần với khóa Django và mật khẩu PostgreSQL riêng. Nếu máy đã có Python 3, có thể dùng `python scripts/init_env.py` thay cho lệnh uv.

Chỉ chạy `bootstrap_admin.py` khi khởi tạo quản trị viên đầu tiên. Mật khẩu ngẫu nhiên được lưu tại `.env.admin` trên máy. Đăng nhập ở [KTDOJ](http://127.0.0.1:8080/) rồi mở [Quản trị](http://127.0.0.1:8080/#/manage). Học viên dùng nút **Đăng ký** trên trang chủ. Giữ riêng các tệp `.env` và `.env.*`.

Các lần chạy sau dùng `docker compose up -d --wait`. Khi thay đổi mã nguồn, thêm `--build`. Nginx chuyển yêu cầu [kiểm tra API](http://127.0.0.1:8080/api/health/) đến Django. API trả về `{"status":"ok"}` khi truy vấn PostgreSQL thành công. Có thể đổi `WEB_PORT` trong `.env` nếu cổng 8080 đang bận.

Chạy kiểm thử bằng `docker compose exec backend python manage.py test tests`. Dừng các dịch vụ bằng `docker compose down`. Khi sao lưu, giữ cả hai volume `postgres_data` và `testdata`.

## Xác thực đăng ký

Tài khoản mới chỉ đăng nhập được sau khi người dùng mở thư và bấm **Xác nhận**. Liên kết dùng một lần, có hiệu lực 5 phút. Có thể yêu cầu gửi lại từ trang đăng nhập sau 60 giây, tối đa 3 lần trong 15 phút. Mỗi liên kết mới thay thế liên kết cũ.

Để tự động gửi qua Gmail, đặt `GMAIL_ADDRESS` và `GMAIL_APP_PASSWORD` trong `.env`. Dùng [mật khẩu ứng dụng Google](https://support.google.com/mail/answer/185833?hl=vi) của hộp thư gửi. Đặt `KTDOJ_PUBLIC_URL` theo địa chỉ người nhận dùng để mở web. Chạy `docker compose up -d backend` sau khi đổi cấu hình.

Khi bỏ trống cả hai biến Gmail, thư xác thực và khôi phục chỉ lưu ở `/tmp/ktdoj-mail` trong container backend. Xem bằng `docker compose exec backend ls -t /tmp/ktdoj-mail` rồi dùng `docker compose exec backend cat /tmp/ktdoj-mail/<tên-tệp>`. Giữ kín các liên kết này.

## Hành trình luyện bài

Người học chọn bài theo chủ đề và độ khó, viết mã trên trình duyệt rồi chạy thử với ví dụ trong đề hoặc dữ liệu tự tạo. Khi nộp chính thức, người học nhận mã bài nộp để theo dõi kết quả, điểm và tài nguyên đã sử dụng.

Hai chức năng được thiết kế để hỗ trợ người học sau bước chấm bài.

- **Trực quan hóa thuật toán và mã nguồn.** Người học có thể phát lại từng bước chạy trên đầu vào đã chọn, quan sát biến và ngăn xếp lời gọi. Khi một vòng lặp cho kết quả sai, người học có thể đặt điểm dừng để so sánh giá trị biến giữa các lần lặp.
- **Lộ trình học cá nhân.** Từ kết quả đánh giá và lịch sử giải bài, hệ thống gợi ý chủ đề, bài tập tiếp theo và giải thích lý do lựa chọn. Người học quyết định có áp dụng thay đổi vào kế hoạch của mình hay không.

## Phạm vi chức năng

| Phân hệ | Chức năng chính |
|---|---|
| Tài khoản và người dùng | Các trang riêng `#/login`, `#/register`, `#/forgot-password`, đặt lại mật khẩu và quản lý hồ sơ. Đăng nhập thành công đưa người dùng về trang vừa mở. |
| Luyện tập và giải bài | Tìm bài, đọc đề, viết mã, chạy thử, nộp bài, so sánh các lần nộp và trao đổi lời giải. |
| Thi đấu lập trình | Thi cá nhân hoặc theo đội, thi ảo và theo dõi bảng điểm theo thể thức ICPC, IOI hoặc VNOJ. |
| Trực quan hóa | 126 thuật toán, 18 nhóm, mã mẫu C++17 và Python. Theo dõi biến, đặt điểm dừng, xem từng bước. Chế độ [Mã của bạn](backend/apps/visualization/README.md) hỗ trợ một phần Python, C++17 và C. |
| Lộ trình học cá nhân | Đánh giá đầu vào, học theo chủ đề, theo dõi tiến độ và điều chỉnh kế hoạch. |
| Xếp hạng và thành tích | Theo dõi Rating cá nhân, điểm luyện tập (PP), số bài đã giải và chuỗi ngày luyện tập. |
| Biên soạn và quản trị | [Nhập đề từ URL và kiểm chứng test](docs/nhap-de.md). Quản lý bài tập, bộ kiểm thử, cuộc thi, nội dung học, quyền truy cập và máy chấm. |

## Kiến trúc và công nghệ

KTDOJ tổ chức giao diện và backend trong cùng một kho Git. Backend là một ứng dụng Django gồm 10 mô-đun nghiệp vụ dùng chung PostgreSQL. Judge Bridge và máy chấm chạy thành các tiến trình riêng.

Giao diện dùng React, TypeScript và Vite. Backend cung cấp API qua Django REST Framework và quản lý phiên bằng Django Authentication. Nginx phục vụ giao diện và chuyển tiếp API đến Django. Docker Compose quản lý bảy dịch vụ. `importer` xử lý hàng đợi nhập đề và `review-judge` chấm lời giải tham chiếu riêng.

Submodule `judge-server/` hiện trỏ đến [bản fork của KTDOJ](https://github.com/NguyenVinhHung2705/judge-server), tách từ [VNOI Judge Server](https://github.com/VNOI-Admin/judge-server). [Bộ thử A + B](docs/judge-server.md) kiểm tra giao thức riêng. Trong ứng dụng, bài nộp đi qua PostgreSQL, Judge Bridge và máy chấm cách ly.

## Tài liệu dự án

- [Kiến trúc hệ thống](docs/architecture.md) mô tả cấu trúc thư mục, trách nhiệm của từng mô-đun và luồng chấm bài.
- [Cách máy chấm hoạt động](docs/judge-server.md) giải thích luồng nhận bài, chạy test và trả kết quả cho Judge Bridge.
- [Yêu cầu sản phẩm](PRD-KTDOJ.md) trình bày đối tượng sử dụng, mục tiêu và tiêu chí hoàn thành của từng nhóm chức năng.
- [Đặc tả chức năng](Danh_sach_chuc_nang.md) mô tả 70 ca sử dụng, phân quyền, quy tắc chấm điểm và tiêu chí nghiệm thu.
