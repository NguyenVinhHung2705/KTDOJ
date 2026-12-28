# Vận hành KTDOJ và đề xuất đưa lên Internet

## Chọn máy chủ

Để thử nghiệm với một lớp khoảng 50 học viên, tôi đề xuất bắt đầu bằng **một VPS Linux x86-64 có 4 vCPU, 8 GiB RAM và 80 GB SSD**. Chọn nơi đặt máy gần học viên, chẳng hạn Việt Nam hoặc Singapore. Đây là cấu hình dự kiến để đo tiếp. [Kết quả trên localhost](reviews/kiem-thu-tai-lop-hoc.md) dùng bài A + B rất nhẹ và Docker có 12 CPU, 31,2 GiB RAM.

- Khi phải tiết kiệm, chạy một máy chấm trước, theo dõi bộ nhớ và thời gian chờ rồi mới bật máy thứ hai. Mỗi máy chấm mặc định có trần 2 GiB, giới hạn bộ nhớ mỗi bài 1.024 MiB. Dành RAM riêng cho PostgreSQL, Django, importer và hệ điều hành.
- Dùng chế độ chấm song song cho hai máy học viên, giữ máy kiểm chứng đề chạy riêng theo lượt. Trước một kỳ thi, đo lại với các bài thật, nhiều test, C++, Java và Python, kể cả thời điểm nhiều học viên nộp gần nhau.
- Bản Compose này đặt các máy chấm cùng một máy chủ. Khi mở đăng ký tự do trên diện rộng, nên tách môi trường chạy mã người dùng sang hạ tầng riêng. Việc phân phối bài qua nhiều VPS cần bổ sung kênh truyền riêng có xác thực và đồng bộ bộ test. Không công khai socket, PostgreSQL hay Docker API. Xem [mô hình cách ly Docker](https://docs.docker.com/engine/security/).

## Bật hoặc tắt máy chấm thứ hai

Mỗi máy chấm có một bridge riêng, socket và volume trao đổi riêng. Hai máy đọc chung kho test ở chế độ chỉ đọc. Cặp thứ hai dùng cùng image với máy thứ nhất. Khi cài mới, dựng các image trước khi chạy nếu máy chưa có image `ktdoj-judge`.

1. Thiết lập `COMPOSE_PROFILES=parallel` trong `.env` để chạy hai máy. Tệp mẫu dùng giá trị này. Với dự án cũ, `scripts/init_env.py` giữ nguyên `.env` đã có.
2. Khi không có lượt đang xử lý, chạy các lệnh bên dưới từ thư mục gốc. Xem [hướng dẫn khởi tạo dự án](../README.md#chạy-thử-trên-máy) nếu chưa có môi trường.
3. Kiểm tra `/#/status` hoặc `GET /api/judge/`. Khi máy hoàn tất tự kiểm tra, `workers` phải là 2. Số này chỉ tính máy chấm học viên. Trang quản trị hiển thị số máy, hàng chờ và thời gian trung bình.

```sh
docker compose build backend web judge review-judge
docker compose up -d --wait
docker compose ps
```

Để trở về một máy, chờ cả `queued` và `busy` bằng 0. Chạy `docker compose --profile parallel stop bridge-2 judge-2` rồi đặt `COMPOSE_PROFILES=` trong `.env`. Chỉ đổi biến sẽ không dừng container đang chạy. Trạng thái máy vừa tắt có thể còn hiển thị tối đa 180 giây. [Docker Compose profiles](https://docs.docker.com/compose/how-tos/profiles/) giải thích cách bật các dịch vụ tùy chọn.

Giữ `KTDOJ_SERIAL_GRADING=1` để máy kiểm chứng đề cần quyền truy cập độc quyền. Các máy học viên vẫn có thể chạy cùng nhau. Đặt 0 cho phép kiểm chứng đề đồng thời với chấm bài học viên, làm tăng mức dùng tài nguyên khi cả ba máy cùng bận.

## Hàng đợi và độ tin cậy

- PostgreSQL giữ tối đa 60 lượt đang chờ và xử lý, gồm cả chạy thử và chấm lại. Các tiến trình web cùng khóa giao dịch lúc kiểm tra và nhận suất cuối. Trả HTTP 503 nếu đã đầy. Lượt gửi lại với cùng mã yêu cầu và nội dung sẽ nhận lại mã bài đã tạo.
- [NOTIFY](https://www.postgresql.org/docs/16/sql-notify.html) đánh thức bridge khi giao dịch hoàn tất. Bridge kiểm tra lại bảng hàng đợi sau tối đa 2 giây khi rảnh. [SKIP LOCKED](https://www.postgresql.org/docs/16/sql-select.html) giúp hai bridge nhận hai lượt khác nhau. Máy chỉ nhận ngôn ngữ đã đạt kiểm tra của chính nó.
- Ưu tiên tài khoản chưa có lượt đang chạy. Sau 30 giây, bài cũ giữ thứ tự theo mã lượt, kể cả khi người gửi còn bài khác đang chấm. Đây là ưu tiên, không phải giới hạn thời gian chờ.
- Mỗi lần nhận bài có mã sở hữu và hạn xử lý theo bộ test. Hết hạn hoặc lỗi nội bộ, hệ thống thử lại tối đa một lần. Kết quả đến muộn từ lượt đã mất quyền bị bỏ qua. Có thể xem cột `machine` trên bảng Run của Django Admin.

## Giới hạn truy cập

Nginx dùng ba bộ đếm dùng chung giữa các tiến trình theo IP kết nối. Các nhóm hẹp hơn còn chịu giới hạn chung. Khoảng cho phép tăng đột ngột giúp nhiều học viên chung mạng trường sử dụng cùng lúc. [Nginx limit_req](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html) mô tả tham số `burst` và `nodelay`.

| Phạm vi | Tốc độ duy trì mỗi IP | Số yêu cầu vượt tốc độ cho phép tức thời |
|---|---:|---:|
| API và quản trị | 80 lượt/giây | 200 |
| Đăng nhập, đăng ký, xác minh và khôi phục mật khẩu | 5 lượt/giây | 55 |
| Chạy thử và nộp bài | 12 lượt/giây | 50 |

Khi Nginx từ chối, phản hồi HTTP 429 có thông báo JSON và `Retry-After: 1`. Các giới hạn riêng của Django vẫn áp dụng, gồm số lượt gửi mỗi tài khoản trong một phút do quản trị viên đặt, mặc định 20. Tệp tĩnh và `/api/health/` được miễn các ngưỡng trên. Khi triển khai công khai, giới hạn quyền truy cập đường dẫn kiểm tra sức khỏe tại proxy ngoài nếu chỉ hệ thống giám sát cần dùng.

Kiểm thử riêng cấu hình trên Linux bằng lệnh sau. Container dùng tệp tĩnh, hạ ngưỡng kiểm thử và không có mạng ngoài.

```sh
docker run --rm -i --network none --entrypoint sh ktdoj-web < infrastructure/nginx/test-limits.sh
```

## Đề xuất triển khai HTTPS

1. Cài Docker Engine và Compose trên máy chủ. Giữ web tại `127.0.0.1:8080` và [giới hạn các cổng công khai](https://docs.docker.com/engine/network/port-publishing/). Chỉ cho phép truy cập web qua 80/443 và giới hạn SSH cho người quản trị. Chọn nhà cung cấp có biện pháp lọc lưu lượng lớn tại mạng của họ.
2. Trỏ tên miền về máy chủ. Đặt `KTDOJ_PUBLIC_URL=https://oj.example.edu.vn` bằng tên miền thật. Khi URL dùng HTTPS, backend bật cookie phiên và CSRF chỉ qua HTTPS. Tạo khóa riêng trên máy chủ, giữ tệp bí mật ngoài Git, thay các khóa đã từng chia sẻ. Xem [danh sách kiểm tra Django](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/).
3. Cài Caddy trên máy chủ và cho Caddy chuyển tiếp vào Nginx của KTDOJ. Mẫu dưới đây giả định Caddy trực tiếp nhận lưu lượng Internet. Caddy tự quản lý chứng chỉ và chuyển HTTP sang HTTPS khi tên miền và mạng được cấu hình phù hợp. Xem [Automatic HTTPS](https://caddyserver.com/docs/automatic-https) và [reverse_proxy](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy).

```caddyfile
oj.example.edu.vn {
    reverse_proxy 127.0.0.1:8080
}
```

4. **Xác minh IP trước khi mở cho cả lớp.** Nginx hiện tính theo IP kết nối trực tiếp. Nếu thấy mọi người cùng mang IP của proxy, cấu hình [Real IP](https://nginx.org/en/docs/http/ngx_http_realip_module.html) trong Nginx với `set_real_ip_from` chỉ cho địa chỉ nguồn riêng đã xác minh của proxy và `real_ip_header X-Forwarded-For`. Bảo đảm không có đường vào trực tiếp từ nguồn không tin cậy qua địa chỉ đó. Không tin mọi IP hoặc tự động lấy IP đầu tiên từ trình duyệt. Dựng lại web và kiểm tra với hai mạng khác nhau.
5. Nếu cần chuyển dữ liệu cũ, thử khôi phục trên môi trường riêng trước khi đổi DNS. Tạm ngừng thao tác ghi khi sao lưu đồng bộ PostgreSQL và volume `testdata`. Giữ bản sao lưu mã hóa ở nơi khác, kiểm tra khôi phục định kỳ. [pg_dump](https://www.postgresql.org/docs/16/backup-dump.html) sao lưu cơ sở dữ liệu, các tệp test ngoài cơ sở dữ liệu cần sao lưu riêng.
6. Trước khi mời người dùng, kiểm tra đăng nhập, CSRF, xác minh email, tải PDF, nộp bài, hàng đợi và phân quyền. Theo dõi CPU, RAM, dung lượng đĩa, HTTP 429/503, thời gian chờ và lỗi máy chấm. Cấu hình quản lý khởi động lại dịch vụ sau khi VPS khởi động lại và kiểm tra bằng một lần khởi động có kế hoạch.
