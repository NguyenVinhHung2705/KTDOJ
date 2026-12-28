# KTDOJ — Hệ thống luyện tập thuật toán

KTDOJ là đồ án tốt nghiệp về nền tảng web dành cho người mới học thuật toán, sinh viên học cấu trúc dữ liệu và giải thuật, cùng các cá nhân và đội luyện thi ICPC.

Mục tiêu của KTDOJ là giúp người học hiểu cách chương trình thực thi và biết nên luyện gì tiếp sau mỗi lần nộp bài.

**Bản demo Docker** chạy trên máy cục bộ. Người học có thể chọn [chuẩn C++](docs/bo-cuc-giai-bai.md#gợi-ý-code-và-thụt-dòng), Python 3.12, C11, Java 17, Rust 2021 hoặc Pascal, tham gia thi, đọc tài liệu, xem mô phỏng và theo dõi tiến độ. Bộ dữ liệu ban đầu có 20 bài tự biên soạn thuộc 9 chủ đề, 160 test và 3 kỳ thi mẫu. [Kịch bản nghiệm thu và giới hạn](docs/demo.md) ghi rõ các tham số thử nghiệm.

## Chạy thử trên máy

Cần Git, Docker Compose hỗ trợ Linux container và uv hoặc Python 3. Từ thư mục gốc của dự án, chạy

```sh
git submodule update --init judge-server
uv run scripts/init_env.py
docker compose up -d --build --wait
uv run scripts/bootstrap_admin.py
```

Tệp `.env` được tạo một lần với khóa Django và mật khẩu PostgreSQL riêng. Nếu máy đã có Python 3, có thể dùng `python scripts/init_env.py` thay cho lệnh uv.

Mẫu cấu hình bật hai máy chấm học viên bằng `COMPOSE_PROFILES=parallel`. Máy ít RAM có thể để trống giá trị này để chạy một máy chấm. Xem [cách chuyển cấu hình, giới hạn truy cập và đề xuất triển khai](docs/trien-khai-ktdoj.md).

Chỉ chạy `bootstrap_admin.py` khi khởi tạo quản trị viên đầu tiên. Mật khẩu ngẫu nhiên được lưu tại `.env.admin` trên máy. Đăng nhập ở [KTDOJ](http://127.0.0.1:8080/) rồi mở [Quản trị](http://127.0.0.1:8080/#/manage). Học viên dùng nút **Đăng ký** trên trang chủ. Giữ riêng các tệp `.env` và `.env.*`.

Các lần chạy sau dùng `docker compose up -d --wait`. Khi thay đổi mã nguồn, thêm `--build`. Nginx chuyển yêu cầu [kiểm tra API](http://127.0.0.1:8080/api/health/) đến Django. API trả về `{"status":"ok"}` khi truy vấn PostgreSQL thành công. Có thể đổi `WEB_PORT` trong `.env` nếu cổng 8080 đang bận.

Chạy kiểm thử bằng `docker compose exec -T backend python manage.py test tests --noinput`. Xem [cách kiểm tra web và máy chấm](docs/demo.md#kiểm-tra-lại). Dừng các dịch vụ bằng `docker compose down`. Khi sao lưu, giữ đồng bộ cả hai volume `postgres_data` và `testdata`. Ảnh đại diện và tệp chia sẻ nằm trong PostgreSQL, còn dữ liệu test tách tệp nằm trong `testdata`.

## Lối vào thường dùng

- [Người dùng](http://127.0.0.1:8080/#/users) cho phép tìm theo tên không dấu, xếp theo rating, PP hoặc số bài đã giải và mở hồ sơ. Vào hồ sơ của mình để đổi ảnh đại diện.
- [Bài nộp](http://127.0.0.1:8080/#/submissions) cho phép lọc và xem kết quả chấm. Xem [cách dùng editor, gợi ý và snippet](docs/bo-cuc-giai-bai.md).
- [Chia sẻ](http://127.0.0.1:8080/#/knowledge) cho phép mọi người đọc bài viết và tải tài liệu. Chỉ quản trị viên có thể đăng hoặc xóa bài chia sẻ.
- [Tổng quan quản trị](http://127.0.0.1:8080/#/manage) tập hợp tác vụ theo quyền. Nhấn `/` để tìm chức năng trong danh mục. Các đường dẫn `/admin/` cũ chuyển đến trang quản trị React. Xem [hướng dẫn cấp quyền, tạo bài và chấm lại](docs/quan-tri.md).

- Nhấn **Ctrl+K** hoặc **⌘K**, hoặc chọn kính lúp để tìm trang, bài tập, cuộc thi công khai và người dùng. Có thể gõ không dấu. Dùng ↑ ↓ và Enter để mở kết quả, Esc để đóng. Phím tắt ưu tiên trình soạn thảo khi đang nhập liệu.
- Dùng nút **Giao diện** trên thanh điều hướng để chọn **Sáng**, **Tối** hoặc **Theo hệ thống**. Khi giải bài trên điện thoại, mở **Danh mục** để tìm hai tiện ích này.

## Xác thực đăng ký

Tài khoản mới chỉ đăng nhập được sau khi người dùng mở thư và bấm **Xác nhận**. Liên kết dùng một lần, có hiệu lực 5 phút. Có thể yêu cầu gửi lại từ trang đăng nhập sau 60 giây, tối đa 3 lần trong 15 phút. Mỗi liên kết mới thay thế liên kết cũ.

Để tự động gửi qua Gmail, đặt `GMAIL_ADDRESS` và `GMAIL_APP_PASSWORD` trong `.env`. Dùng [mật khẩu ứng dụng Google](https://support.google.com/mail/answer/185833?hl=vi) của hộp thư gửi. Đặt `KTDOJ_PUBLIC_URL` theo địa chỉ người nhận dùng để mở web. Chạy `docker compose up -d backend` sau khi đổi cấu hình.

Khi bỏ trống cả hai biến Gmail, thư xác thực và khôi phục chỉ lưu ở `/tmp/ktdoj-mail` trong container backend. Xem bằng `docker compose exec backend ls -t /tmp/ktdoj-mail` rồi dùng `docker compose exec backend cat /tmp/ktdoj-mail/<tên-tệp>`. Giữ kín các liên kết này.

## Hành trình luyện bài

Trong **Bài tập**, đăng nhập để xem tiến độ theo nhóm bài đang lọc. Chọn **Chưa AC** để luyện cả bài chưa nộp và bài đã thử nhưng chưa giải được. **Ngẫu nhiên** chọn trong toàn bộ kết quả. Dùng nút Quay lại của trình duyệt để trở về đúng bộ lọc và trang. Xem [đối chiếu với các OJ khác](docs/khao-sat-oj.md).

Người học chọn bài theo chủ đề và độ khó, viết mã trên trình duyệt rồi chạy thử với ví dụ trong đề hoặc dữ liệu tự tạo. Khi nộp chính thức, người học nhận mã bài nộp để theo dõi kết quả, điểm và tài nguyên đã sử dụng.

Hai chức năng được thiết kế để hỗ trợ người học sau bước chấm bài.

- **Trực quan hóa thuật toán và mã nguồn.** Người học có thể phát lại từng bước chạy trên đầu vào đã chọn, quan sát biến và ngăn xếp lời gọi. Khi một vòng lặp cho kết quả sai, người học có thể đặt điểm dừng để so sánh giá trị biến giữa các lần lặp.
- **Lộ trình học cá nhân.** Từ kết quả đánh giá và lịch sử giải bài, hệ thống gợi ý chủ đề, bài tập tiếp theo và giải thích lý do lựa chọn. Người học quyết định có áp dụng thay đổi vào kế hoạch của mình hay không.

## Phạm vi chức năng

| Phân hệ | Chức năng chính |
|---|---|
| Tài khoản và người dùng | Các trang riêng `#/login`, `#/register`, `#/forgot-password`, đặt lại mật khẩu và quản lý hồ sơ. Đăng nhập thành công đưa người dùng về trang vừa mở. |
| Luyện tập và giải bài | Tìm bài, đọc đề, viết mã, chạy thử, nộp bài, so sánh các lần nộp và trao đổi lời giải. |
| Thi đấu lập trình | Thi cá nhân hoặc theo đội, thi ảo với bảng điểm phát lại theo thời gian và [tạo kỳ thi riêng qua liên kết](docs/demo.md#tổ-chức-cuộc-thi-riêng-tư). Hỗ trợ ICPC, IOI và VNOJ. |
| Trực quan hóa | 126 thuật toán, 18 nhóm, mã mẫu C++17 và Python. Theo dõi biến, đặt điểm dừng, xem từng bước. Chế độ [Mã của bạn](backend/apps/visualization/README.md) hỗ trợ một phần Python, C++17 và C. |
| Lộ trình học cá nhân | Đánh giá đầu vào, học theo chủ đề, theo dõi tiến độ và điều chỉnh kế hoạch. |
| Xếp hạng và thành tích | Theo dõi Rating cá nhân, điểm luyện tập (PP), số bài đã giải và chuỗi ngày luyện tập. |
| Biên soạn và quản trị | [Nhập và công khai tự động](docs/nhap-de.md#nhập-và-công-khai-tự-động) từ VNOJ, URL hoặc bài chờ duyệt. Hỗ trợ [gói Polygon](docs/nhap-de.md#nhập-gói-polygon), điểm subtask, cuộc thi, nội dung học và quyền truy cập. |

## Kiến trúc và công nghệ

KTDOJ tổ chức giao diện và backend trong cùng một kho Git. Backend là một ứng dụng Django gồm 10 mô-đun nghiệp vụ dùng chung PostgreSQL. Judge Bridge và máy chấm chạy thành các tiến trình riêng.

Giao diện dùng React, TypeScript, Vite, shadcn/ui và Tailwind CSS 4. Backend cung cấp API qua Django REST Framework và quản lý phiên bằng Django Authentication. Nginx phục vụ giao diện và chuyển tiếp API đến Django. Docker Compose quản lý bảy dịch vụ. `importer` xử lý hàng đợi nhập đề và `review-judge` chấm lời giải tham chiếu riêng.

Máy chấm hỗ trợ thời gian lẻ và tối đa 1.024 MiB mỗi test. Mặc định hai máy chấm chạy luân phiên để giảm đỉnh RAM. Xem [giới hạn tài nguyên](docs/judge-server.md#giới-hạn-tài-nguyên) trước khi chuyển lên máy chủ nhỏ.

Submodule `judge-server/` hiện trỏ đến [bản fork của KTDOJ](https://github.com/NguyenVinhHung2705/judge-server), tách từ [VNOI Judge Server](https://github.com/VNOI-Admin/judge-server). [Bộ thử A + B](docs/judge-server.md) kiểm tra giao thức riêng. Trong ứng dụng, bài nộp đi qua PostgreSQL, Judge Bridge và máy chấm cách ly.

## Tài liệu dự án

- [Kiểm thử giao diện và máy chấm](docs/reviews/kiem-thu-giao-dien.md) gồm phạm vi, cách chạy trên Edge và các tình huống dùng dữ liệu thử.

- [Đồng bộ model Gemini sinh văn bản và theo dõi lượt gọi](docs/nhap-de.md#model-sinh-văn-bản-và-lượt-gọi)

- [Kiến trúc hệ thống](docs/architecture.md) mô tả cấu trúc thư mục, trách nhiệm của từng mô-đun và luồng chấm bài.
- [Cách máy chấm hoạt động](docs/judge-server.md) giải thích luồng nhận bài, chạy test và trả kết quả cho Judge Bridge.
- [Yêu cầu sản phẩm](PRD-KTDOJ.md) trình bày đối tượng sử dụng, mục tiêu và tiêu chí hoàn thành của từng nhóm chức năng.
- [Đặc tả chức năng](Danh_sach_chuc_nang.md) mô tả 70 ca sử dụng, phân quyền, quy tắc chấm điểm và tiêu chí nghiệm thu.
