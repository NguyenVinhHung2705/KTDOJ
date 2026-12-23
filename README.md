# KTDOJ — Hệ thống luyện tập thuật toán

KTDOJ là đồ án tốt nghiệp về nền tảng web dành cho người mới học thuật toán, sinh viên học cấu trúc dữ liệu và giải thuật, cùng các cá nhân và đội luyện thi ICPC.

Mục tiêu của KTDOJ là giúp người học hiểu cách chương trình thực thi và biết nên luyện gì tiếp sau mỗi lần nộp bài.

**Trạng thái dự án** — Bản khởi tạo đã có giao diện kiểm tra kết nối, API Django và PostgreSQL. Các chức năng luyện tập, thi đấu và chấm bài dưới đây đang ở giai đoạn đặc tả.

## Chạy thử trên máy

Cần Docker Compose và uv. Từ thư mục gốc của dự án, chạy

```sh
uv run scripts/init_env.py
docker compose up -d --build --wait
```

Tệp `.env` được tạo một lần với khóa Django và mật khẩu PostgreSQL riêng. Nếu máy đã có Python 3, có thể dùng `python scripts/init_env.py` thay cho lệnh uv.

Mở [KTDOJ](http://127.0.0.1:8080/) để kiểm tra kết nối. Nginx chuyển yêu cầu [kiểm tra API](http://127.0.0.1:8080/api/health/) đến Django. API trả về `{"status":"ok"}` khi truy vấn PostgreSQL thành công. Có thể đổi `WEB_PORT` trong `.env` nếu cổng 8080 đang bận.

Chạy kiểm thử bằng `docker compose exec backend python manage.py test tests`. Dừng các dịch vụ bằng `docker compose down`. Dữ liệu PostgreSQL được giữ trong Docker volume.

## Hành trình luyện bài

Người học chọn bài theo chủ đề và độ khó, viết mã trên trình duyệt rồi chạy thử với ví dụ trong đề hoặc dữ liệu tự tạo. Khi nộp chính thức, người học nhận mã bài nộp để theo dõi kết quả, điểm và tài nguyên đã sử dụng.

Hai chức năng được thiết kế để hỗ trợ người học sau bước chấm bài.

- **Trực quan hóa thuật toán và mã nguồn.** Người học có thể phát lại từng bước chạy trên đầu vào đã chọn, quan sát biến và ngăn xếp lời gọi. Khi một vòng lặp cho kết quả sai, người học có thể đặt điểm dừng để so sánh giá trị biến giữa các lần lặp.
- **Lộ trình học cá nhân.** Từ kết quả đánh giá và lịch sử giải bài, hệ thống dự kiến gợi ý chủ đề, bài tập tiếp theo và giải thích lý do lựa chọn. Người học quyết định có áp dụng thay đổi vào kế hoạch của mình hay không.

## Phạm vi chức năng

| Phân hệ | Chức năng chính |
|---|---|
| Tài khoản và người dùng | Đăng ký, đăng nhập, khôi phục mật khẩu và quản lý hồ sơ. |
| Luyện tập và giải bài | Tìm bài, đọc đề, viết mã, chạy thử, nộp bài, so sánh các lần nộp và trao đổi lời giải. |
| Thi đấu lập trình | Thi cá nhân hoặc theo đội, thi ảo và theo dõi bảng điểm theo thể thức ICPC, IOI hoặc VNOJ. |
| Trực quan hóa | Xem mô phỏng có sẵn và phát lại quá trình thực thi mã nguồn của người học. |
| Lộ trình học cá nhân | Đánh giá đầu vào, học theo chủ đề, theo dõi tiến độ và điều chỉnh kế hoạch. |
| Xếp hạng và thành tích | Theo dõi Rating cá nhân, điểm luyện tập (PP), số bài đã giải và chuỗi ngày luyện tập. |
| Biên soạn và quản trị | Quản lý bài tập, bộ kiểm thử, cuộc thi, nội dung học, quyền truy cập và máy chấm. |

## Kiến trúc và công nghệ

KTDOJ tổ chức giao diện và backend trong cùng một kho Git. Backend là một ứng dụng Django gồm 10 mô-đun nghiệp vụ dùng chung PostgreSQL. Judge Bridge và máy chấm chạy thành các tiến trình riêng.

Giao diện dùng React, TypeScript và Vite. Backend cung cấp API qua Django REST Framework và quản lý phiên bằng Django Authentication. Hệ thống dự kiến triển khai trên Ubuntu Server với Docker Compose và Nginx.

Submodule `judge-server/` hiện trỏ đến [bản fork của KTDOJ](https://github.com/NguyenVinhHung2705/judge-server), tách từ [VNOI Judge Server](https://github.com/VNOI-Admin/judge-server). Khi cần đọc mã máy chấm sau khi clone, chạy `git submodule update --init judge-server`. Bản chạy thử chưa khởi động Judge Bridge hoặc máy chấm.

## Tài liệu dự án

- [Kiến trúc hệ thống](docs/architecture.md) mô tả cấu trúc thư mục, trách nhiệm của từng mô-đun và luồng chấm bài.
- [Cách máy chấm hoạt động](docs/judge-server.md) giải thích luồng nhận bài, chạy test và trả kết quả cho Judge Bridge.
- [Yêu cầu sản phẩm](PRD-KTDOJ.md) trình bày đối tượng sử dụng, mục tiêu và tiêu chí hoàn thành của từng nhóm chức năng.
- [Đặc tả chức năng](Danh_sach_chuc_nang.md) mô tả 70 ca sử dụng, phân quyền, quy tắc chấm điểm và tiêu chí nghiệm thu.
