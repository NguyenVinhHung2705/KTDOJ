# Demo KTDOJ trên Docker

Mở [kho bài](http://127.0.0.1:8080/) và [trạng thái máy chấm](http://127.0.0.1:8080/#/status). Hướng dẫn cài đặt lần đầu ở [README](../README.md). Trên máy đã cài, chạy `docker compose up -d --wait` từ thư mục dự án sau khi bật Docker Desktop.

Xem [cách tùy chỉnh bố cục giải bài và kiểm tra lỗi](bo-cuc-giai-bai.md) khi nghiệm thu trình soạn thảo. Dùng [hướng dẫn quản trị](quan-tri.md) để chuẩn bị quyền và tài khoản thử.

## Kịch bản nghiệm thu

| Phân hệ | Thao tác | Kết quả cần thấy |
|---|---|---|
| Tài khoản | Đăng ký, xác thực email trong 5 phút, đăng nhập, sửa tên và giới thiệu, mở hồ sơ từ cửa sổ riêng tư | Hiển thị thông tin công khai. Email chỉ hiện ở trang tài khoản của chủ sở hữu. |
| Luyện tập | Mở [Tổng hai số nguyên](http://127.0.0.1:8080/#/problem/aplusb), chọn Python 3.12, nhập `print(sum(map(int,input().split())))`, chạy mẫu rồi nộp | Mẫu `2 3` cho `5`. Lượt thử mang mã RUN. Lượt nộp đúng đạt AC, 10/10 điểm với 8 test. |
| Bài nộp | Mở [Bài nộp](http://127.0.0.1:8080/#/submissions), chọn **Của tôi**, lọc theo bài và ngôn ngữ. Nhấn vào ô điểm hoặc mã lượt nộp rồi quay lại danh sách. | Trang đầu tự cập nhật mỗi 4 giây. Mỗi dòng hiện điểm, kết quả, thời gian chạy và bộ nhớ. Khi quay lại, trang và bộ lọc được giữ nguyên. |
| Thi đấu | Mở một kỳ đang nhận đăng ký, đồng ý điều lệ và chọn bài từ phiên thi. Với kỳ đã kết thúc, dùng **Bắt đầu thi ảo** nếu còn lượt | Bảng thi ảo phát lại kết quả thí sinh gốc theo thời gian đã thi. **Đến vị trí của tôi** tìm hàng Virtual, kể cả khi bạn từng thi chính thức. Điểm đối thủ đóng băng theo lịch gốc đến hết phiên, điểm của bạn vẫn cập nhật. Hạng mô phỏng không ảnh hưởng Rating. |
| Trực quan hóa | Mở [Trực quan](http://127.0.0.1:8080/#/visualize), phát một mô phỏng. Chọn **Mã của bạn → C++17 → Sắp xếp nổi bọt**. Tạo bản ghi, dừng tại `swap` rồi đổi giữa **Trước bước** và **Sau bước**. Thử tiếp **C → Đảo ngược mảng**. | Biến, ngăn xếp, ô nhớ và đầu ra tương ứng với bước đang xem. |
| Lộ trình | Trên tài khoản mới, bắt đầu đánh giá. Nộp ba bài từ danh sách, cập nhật và hoàn tất. Chọn mục tiêu, xem trước rồi áp dụng | Bài có kết quả sau giờ bắt đầu mới được tính cho lần đánh giá. Lộ trình đã lưu có lịch sử và lý do ưu tiên. |
| Xếp hạng | Xem hồ sơ sau hai lượt AC cùng một bài | Số bài đã giải tăng một lần. Nếu chỉ giải bài cộng số, điểm luyện tập bằng 10,05. Rating chỉ xuất hiện sau khi chốt kỳ cá nhân đủ điều kiện. |
| Hồ sơ | Mở [hồ sơ demo](http://127.0.0.1:8080/#/profile/ktdemo), đổi sáng/tối, chọn năm trên lịch và mở bộ huy hiệu. Chọn các tab phía dưới để xem bài đã giải, điểm PP và lịch sử thi. | Lịch đếm lượt luyện tập công khai đã chấm theo UTC+7. Chuỗi ngày chỉ tính ngày đạt AC. Mỗi bài tính một lần trong tổng số bài đã giải và một lần cho mỗi ngôn ngữ đã đạt AC. Khi chưa có rating, biểu đồ phân bố theo số bài đã giải. |
| Người dùng | Mở [Người dùng](http://127.0.0.1:8080/#/users), tìm tên không dấu, đổi giữa rating, PP và số bài giải, mở hồ sơ | Tối đa 50 dòng mỗi trang. Tìm theo tên giữ hạng trong bảng đầy đủ của tiêu chí đang xem. |
| Ảnh đại diện | Mở hồ sơ của mình, chọn JPG, PNG hoặc WebP tối đa 10 MiB, kéo và thu phóng trước khi lưu. Kiểm tra lại sau khi tải trang. | Ảnh vuông, dung lượng gửi lên sau cắt tối đa 512 KiB. Có thể khôi phục ảnh mặc định. |
| Chia sẻ | Dùng tài khoản quản trị viên, nhập tiêu đề và chọn PDF. Tìm một bài khác trong khi soạn rồi quay lại biểu mẫu. Đăng bài và kiểm tra bằng tài khoản người dùng. | Nội dung và tệp đang soạn vẫn còn. Khách và người dùng đọc và tải được tài liệu. Chỉ quản trị viên thấy nút đăng và xóa. |
| Quản trị | Mở [tổng quan](http://127.0.0.1:8080/#/manage), nhấn `/`, gõ `bai tap` và nhấn Enter. Đối chiếu với [danh sách bài tập](http://127.0.0.1:8080/#/manage/problems.problem) ở tài khoản cấp cao và người biên soạn | Mỗi tài khoản thấy đúng các mục, nút thêm và danh sách đề được phép truy cập. Các bộ lọc nằm phía trên bảng trên điện thoại. |
| Chấm lại | Tra mã bài nộp thử, chọn **Chấm lại theo phiên bản đã nộp** và xem **Lượt chấm** | Có thêm mã lượt, mốc thời gian và nhật ký. Kết quả hợp lệ cũ vẫn hiện trong khi chờ. |

Máy dùng để kiểm thử có học viên `ktdemo`, thí sinh `ktcontest` và quản trị viên `ktadmin`. Thông tin đăng nhập lần lượt nằm trong `.env.demo`, `.env.contest` và `.env.admin` tại thư mục gốc, được Git bỏ qua. Hai tài khoản học viên được tạo qua đăng ký trên máy demo. Khi cài mới, đăng ký tài khoản riêng để thử từ đầu.

Ba kỳ mẫu có lịch tính từ lần khởi tạo dữ liệu đầu tiên. Khởi động lại giữ nguyên giờ thi. Khi kỳ mẫu đã qua, vào **Quản trị → Thi đấu → Cuộc thi**, chọn kỳ, dùng thao tác **Sao chép bộ đề và điều lệ vào bản nháp**, chỉnh lịch và công bố trước giờ bắt đầu.

## Tổ chức cuộc thi riêng tư

1. Đăng nhập, mở **Cuộc thi → Tạo cuộc thi**. Mọi tài khoản đều có thể tổ chức thi cá nhân. Chọn **Tôi cũng tham gia thi** nếu muốn có tên trên bảng điểm.
2. Nhấn **Thêm bài**, tìm theo tên hoặc mã, chọn từ 1 đến 26 bài công khai rồi **Xác nhận chọn**. Kéo thả hoặc dùng các nút mũi tên để đổi thứ tự A–Z.
3. Chọn thể thức ICPC, IOI hoặc VNOJ, thời lượng từ 5 đến 1.440 phút và số phút đóng băng cuối giờ. Chọn **Hẹn giờ** theo giờ Việt Nam (GMT+7) hoặc bắt đầu ngay. **Lưu nháp** để tiếp tục soạn trong **Cuộc thi của tôi**.
4. Nhấn **Tạo cuộc thi → Sao chép liên kết**. Người nhận mở link, đăng nhập và chọn **Tham gia**. Phòng không hiện trong lịch thi công khai. Nếu vào muộn, thí sinh vẫn kết thúc cùng giờ với cả phòng.
5. Trước giờ thi, chủ phòng có thể sửa lịch, đổi bộ đề hoặc loại và chặn thí sinh. Nút **Tạo lại** vô hiệu hóa link cũ và giữ nguyên thành viên hiện tại. Khi thi, chủ phòng có thể gửi thông báo và xuất bảng điểm CSV. Kết quả không tính Rating.

Danh sách bài trong phòng chỉ mở khi đến giờ. Từng bài vẫn có trong kho luyện tập công khai. KTDOJ khóa gợi ý, lời giải và thảo luận với thí sinh đang thi.

Khi mở lại bài từ kho, chọn **Tiếp tục thi**. Nếu bạn đang thi cùng bài ở nhiều phòng, chọn phòng theo tên, mã cuộc thi và thời gian còn lại. Trong trình soạn thảo, **Đổi cuộc thi** đưa bạn về danh sách này. Bản nháp được lưu riêng theo tài khoản, bài, phiên thi và ngôn ngữ trên trình duyệt đang dùng. Rời trang không dừng đồng hồ.

Bạn có thể nộp lại sau AC nếu còn giờ và còn lượt nộp. Khi hết giờ, mở **Luyện tập** để làm tiếp với bản nháp và lịch sử luyện tập riêng. Nếu còn phiên khác đang thi cùng bài, bạn có thể chọn phiên đó. Các lượt luyện tập không thay đổi bảng điểm cuộc thi.

Docker Compose mặc định chỉ phục vụ trên `127.0.0.1:8080`. Để thử trên cùng máy, mở link trong cửa sổ riêng tư và đăng nhập bằng tài khoản khác. Để mời người dùng máy khác, cần có địa chỉ website mà họ truy cập được và đặt `KTDOJ_PUBLIC_URL` thành địa chỉ đó trước khi tạo lại container backend. Chỉ đổi biến này sẽ không mở cổng mạng.

## Kết quả kiểm thử ngày 27/12/2026

| Hạng mục | Kết quả trên bản Docker cục bộ |
|---|---|
| Hạ tầng | 7 dịch vụ đang chạy. `/api/health/` trả `ok`. Kiểm tra Compose, Django và migration đều đạt. |
| Backend | 213/213 kiểm thử đạt với cơ sở dữ liệu thử riêng, gồm các chuẩn C++, đọc tài liệu, phân quyền nhập, đổi model, gộp lời giải và test khi còn một lượt AI, giữ bài đã sửa, điểm subtask và chặn test yếu. |
| Nhập tự động | `tests.check_automatic` dùng máy kiểm chứng thật và AI mô phỏng, chuyển thành công dữ liệu 400.001 byte, kiểm tra 512 và 1.024 MiB, đăng một bài mẫu 0,38 giây trong cơ sở dữ liệu thử. `test-imports.mjs` kiểm tra quyền nguồn, quét VNOJ, URL, chọn bài cũ và dữ liệu kiểm chứng trên Edge. |
| Chấm tích hợp | `tests.check_languages` đạt với máy chấm thật và cơ sở dữ liệu thử riêng. Đã chạy thử, nộp luyện tập, thi riêng, thi chính thức và thi ảo với 6 ngôn ngữ. Bài C11 đúng một nhóm đạt PAC 4/10. |
| Frontend | TypeScript và Vite dựng thành công. Vite cảnh báo có gói JavaScript sau nén mã lớn hơn 500 kB. |
| Trình duyệt | 12 kịch bản Edge bên dưới đều đạt. Trang quản trị được kiểm tra ở 320, 390, 768, 960, 1024, 1025 và 1366 px. Phiên đăng nhập chạy ở chế độ ngắn. |

Kiểm thử tự động nhập đề dùng nguồn và phản hồi AI mô phỏng. Đợt này chưa kiểm tra gửi Gmail, gọi AI bên ngoài, tải đồng thời, phục hồi từ bản sao lưu hoặc chạy trên thiết bị cảm ứng thật.

## Kết quả kiểm thử ngày 25/12/2026

| Hạng mục | Kết quả |
|---|---|
| `python -m tests.check_examples` trong thư mục backend | 126 cặp C++17 và Python, mỗi cặp chạy mẫu, biên và 3 lượt ngẫu nhiên. Cả 630 lượt có đầu ra khớp với mô phỏng. Đối chiếu theo các giá trị, bỏ qua khác biệt khoảng trắng. |
| `python manage.py test tests` trong Docker | Đạt 138/138, gồm kiểm tra dữ liệu đầu vào, ánh xạ dòng và kết quả độc lập cho một số thuật toán. |
| `node frontend/test-library.mjs` | Edge mở được 126 trang, chuyển C++17 sang Python và tới bước cuối trên dữ liệu mẫu. Đã thử đổi điểm dừng, nhập chuỗi KMP, lọc bài, quay về trang trước và thời gian chờ đăng nhập. Các trang đại diện được kiểm tra tại 360, 390, 768, 1024, 1366 và 1920 px. |
| `node frontend/test-solve.mjs` | Đạt các nhóm kiểm tra bố cục, bản nháp, dữ liệu thử, quyền khách, khóa cuộc thi và xung đột nhiều tab với API mô phỏng. |
| `node frontend/test-submissions.mjs` | Kiểm tra danh sách công khai và cá nhân, tiến độ chấm, bộ lọc, phân trang, liên kết chi tiết và bố cục trên điện thoại với API mô phỏng. |
| `node frontend/test-profile.mjs` | Đối chiếu hồ sơ công khai với xếp hạng rồi kiểm tra hai giao diện, quyền chỉnh sửa, huy hiệu, lịch năm nhuận và các tab bằng dữ liệu mô phỏng. |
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
| C-02 | C++03/11/14/17/20/23, Python 3.12, C11, Java 17, Rust 2021 và Pascal, nhập xuất chuẩn, mã UTF-8 tối đa 64 KiB, dữ liệu chạy thử 16 KiB. Mỗi bài 1–100 test, tối đa 16 MiB mỗi tệp và 256 MiB mỗi bộ test, 0,1–10 giây và 32–1.024 MiB mỗi test. Quản trị có thể bật, tắt ngôn ngữ và chọn 1–20 lượt gửi mỗi phút cho mỗi người. |
| C-03, C-04 | Thi cá nhân hoặc đội 2–3 người. Một phiên thi ảo cá nhân mỗi kỳ. Kỳ mẫu dùng bài công khai nên phù hợp để luyện tập. Gợi ý, lời giải và thảo luận bị khóa trong phiên của người dự thi. |
| C-05 | Checker chuẩn. Test độc lập được cộng điểm. Mỗi nhóm lấy điểm thấp nhất của các test cùng trọng số. IOI lấy điểm tốt nhất theo từng nhóm qua các lượt rồi quy đổi theo điểm tối đa bài thi. [Nhập đề từ URL](nhap-de.md) có bước kiểm chứng trước khi tạo nháp. Nhập Polygon hỗ trợ ZIP đến 272 MiB, một bộ test văn bản và các nhóm độc lập. Nội dung đề, checker riêng và nhóm phụ thuộc cần kiểm tra riêng trước khi phát hành. |
| C-06 | [Mô hình Rating](../backend/apps/rankings/rating.py) theo [tham chiếu V10](https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/ratings.py). Kiểm tra bằng ca hòa, loại thí sinh và tính lại theo thứ tự thời gian. Cần đối chiếu thêm với bộ kết quả chuẩn độc lập và chốt quy trình hủy kỳ đã tính Rating. |
| C-07 | Đánh giá đầu vào bằng 3 bài. Bản học thử yêu cầu 2 bài có kết quả trước khi nhận xét và 2 AC để hoàn thành chủ đề. Thành thạo bằng số bài AC chia số bài đã thử có kết quả hợp lệ. Bản xem trước hết hạn sau 30 phút hoặc khi dữ liệu thay đổi. |
| C-08 | Thư viện 126 thuật toán có mã C++17 và Python, tối đa 2.000 bước có đánh dấu. Có thêm 4 mô phỏng nhanh. Mục **Mã của bạn** có 12 ví dụ. [Python, C++17 và C](../backend/apps/visualization/README.md) dùng tập cú pháp giới hạn, tối đa 500 sự kiện, 20 khung gọi và 1 MiB bản ghi. Trình diễn giải chạy trong Django. |
| C-09 | Phiên Django, CSRF, duy trì phiên bằng tín hiệu mỗi 30 giây và khi rời trang. Phiên hết hạn sau 300 giây từ tín hiệu cuối. Có thể hết hạn sớm so với lúc đóng nếu mất tín hiệu. Áp dụng cả trang quản trị. Gmail SMTP tự gửi liên kết dùng một lần khi có cấu hình. Xác thực đăng ký có hạn 5 phút, khôi phục mật khẩu có hạn 15 phút. Ở chế độ cục bộ, thư trong `/tmp/ktdoj-mail` mất khi thay container. Giới hạn đăng nhập dùng bộ nhớ cục bộ từng tiến trình. |
| C-10 | Một máy chấm bài nộp và một máy kiểm chứng đề, mỗi máy 1 CPU, tối đa 2 GiB RAM và 64 tiến trình theo [cấu hình mặc định](judge-server.md#giới-hạn-tài-nguyên). Mặc định chỉ một máy thực thi mỗi lúc. Tối đa 60 lượt nộp đang xử lý hoặc chờ. Thời hạn phụ thuộc số test và giới hạn từng test, thử lại một lần khi IE. Chấm lại dùng bộ test của phiên bản đã nộp. Cần thử tải đồng thời, phục hồi dữ liệu và đánh giá môi trường cách ly trước khi mở truy cập rộng. |
| C-11 | Ngày hoạt động lấy theo giờ nhận bài ở Việt Nam. Chỉ lượt luyện tập công khai đạt AC được tính. Chuỗi đang hoạt động có thể kết thúc hôm nay hoặc hôm qua. |

## Kiểm tra lại

```sh
docker compose config --quiet
docker compose ps
docker compose exec -T backend python manage.py check
docker compose exec -T backend python manage.py makemigrations --check --dry-run
docker compose exec -T backend python manage.py migrate --check
docker compose exec -T backend python manage.py test tests --noinput
docker compose run --rm --no-deps -T -e IMPORT_AI_KEY= importer python manage.py test tests.check_automatic --noinput
```

Django tạo cơ sở dữ liệu kiểm thử riêng. Chạy lần lượt các lệnh dùng cơ sở dữ liệu thử, kể cả `test-manage.mjs` và [kiểm thử sáu ngôn ngữ](judge-server.md#ngôn-ngữ-cho-luyện-tập-và-thi-đấu), để tránh hai tiến trình cùng tạo hoặc xóa một cơ sở dữ liệu.

### Kiểm tra bằng Edge

Chạy từ thư mục gốc với Node.js, npm và Edge đã cài. Khởi động Docker ở `http://127.0.0.1:8080` và dựng lại các image sau khi sửa mã. Lệnh build npm kiểm tra mã cục bộ, còn trình duyệt tải bản do Docker phục vụ. Cài phụ thuộc bằng `npm --prefix frontend ci` khi thiết lập môi trường.

```sh
npm --prefix frontend run build
node frontend/test-library.mjs
node frontend/test-editor.mjs
node frontend/test-solve.mjs
node frontend/test-private.mjs
node frontend/test-virtual.mjs
node frontend/test-submissions.mjs
node frontend/test-users.mjs
node frontend/test-profile.mjs
node frontend/test-knowledge.mjs
node frontend/test-shell.mjs
node frontend/test-manage.mjs
node frontend/test-imports.mjs
```

Các kịch bản trên dùng API mô phỏng hoặc đọc dữ liệu công khai. `test-manage.mjs` gọi Docker để dựng dữ liệu API quản trị bằng tài khoản thử, sau đó dùng Edge kiểm tra điều hướng, liên kết trong biểu mẫu, bộ lọc và luồng xem trước Polygon. Thêm `--screenshots` sau tên tệp này để lưu ảnh vào thư mục tạm. Riêng `node frontend/test-session.mjs` cần tài khoản demo thực trong `.env.demo`. Xem [kiểm tra phiên đăng nhập](#kiểm-tra-phiên-đăng-nhập) để chạy bản đầy đủ.
