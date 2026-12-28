# Rà soát giao diện KTDOJ

## 1. Khảo sát trước khi sửa

Đối chiếu AGENTS.md ở gốc và frontend, PRD, danh sách chức năng, kiến trúc và bố cục giải bài. Ứng dụng dùng React, TypeScript, Vite và định tuyến bằng hash trong main.tsx. CSS dùng chung nằm ở styles.css và navigation.css, các tính năng có CSS riêng. Lucide cung cấp biểu tượng, KaTeX hiển thị toán, CodeMirror phục vụ soạn mã và PDF.js dựng tài liệu. Trang hồ sơ có giao diện sáng và tối riêng. API và phiên đăng nhập thuộc lớp khác. Phạm vi là ứng dụng React, bao gồm quản trị KTDOJ. Trang quản trị Django riêng nằm ngoài phạm vi này.

Khảo sát các luồng tìm đề, giải và nộp, tìm thành viên, đọc xếp hạng, thi cá nhân và đội, học và mô phỏng, đọc tài liệu, đăng nhập, đề xuất, theo dõi máy chấm và quản trị.

| Ưu tiên | Quan sát | Hệ quả |
| --- | --- | --- |
| P0 | Chưa thấy đường dẫn công khai nào hỏng ở hai cỡ màn hình ban đầu | Giữ nguyên hợp đồng dữ liệu và nghiệp vụ |
| P1 | Khi chờ phiên có thể hiện trang trắng. Một số lỗi tải dữ liệu chỉ có một dòng chữ. Khách mở đề xuất chỉ thấy nút đăng nhập | Khó biết đang ở đâu và làm sao tiếp tục |
| P1 | Bảng người dùng giữ năm cột đến màn hình rất hẹp, chữ còn 11px. Chọn lịch thi phải đi qua cả hàng nút và bộ lọc | Khó đọc tên dài và tìm cuộc thi |
| P1 | Chuyển trang bằng hash thiếu điểm nhận tiêu điểm ổn định. Một số vùng bảng cuộn và thông báo thiếu tên hoặc tín hiệu cho công nghệ hỗ trợ | Khó thao tác bằng bàn phím |
| P2 | Bảng người dùng và xếp hạng có hai cách trình bày, tab đơn trông như điều hướng nhưng dẫn lại cùng trang. Lịch thi lặp nhãn và khung từng sự kiện | Phải đọc lại cấu trúc khi đổi trang |
| P2 | Điểm, tỷ lệ AC, kết quả chấm và môi trường chạy cách xa nhau hoặc khó đối chiếu | Chậm khi tìm bài và đọc kết quả |
| P3 | Viền, góc, màu trạng thái và chuyển động định nghĩa ở nhiều nơi. CSS của hồ sơ được tải sớm | Khó duy trì nhất quán |

## 2. Định hướng và phác thảo

Đưa dữ liệu luyện tập lên trước. Học sinh mới thấy ngay bài khởi đầu và đọc được ý nghĩa kết quả. Người luyện thi so sánh nhanh các dòng bằng số thẳng cột. Giáo viên tìm được hành động duyệt và lỗi cần xử lý. Tên bài, tên người, mô tả căn trái. Số liệu dùng chữ số có độ rộng đều. Nội dung đọc dài giới hạn theo độ rộng dòng, trình giải bài và trình đọc dùng trọn vùng làm việc.

| Vai trò | Màu |
| --- | --- |
| Đỏ KTDOJ, hành động chính | #9E1A23 |
| Chữ chính | #1B1E23 |
| Nền | #F6F6F4 |
| Mặt đọc | #FFFFFF |
| Đạt | #087454 |
| Cần chú ý | #895209 |

Be Vietnam Pro hỗ trợ tiếng Việt, 12–13px cho thông tin phụ, 14–16px cho nội dung, 18px cho nhóm và 23–28px cho tiêu đề. Giữ phông đơn cách cho mã nguồn và mã bài. Khoảng cách theo nhịp 4, 8, 12, 16, 24 và 32px. Viền mảnh để phân hàng, bóng chủ yếu cho lớp nổi. Nút có chữ cho thao tác chính, biểu tượng có tên cho tiện ích. Trạng thái luôn kèm chữ. Bàn phím và giảm chuyển động được xét trong từng nhóm.

```
Máy tính
[KTDOJ]   [các mục chính]                       [tài khoản]
Kho bài tập  số bài                [Ngẫu nhiên] | Bài đầu / Tiếp tục
[Tìm bài] [độ khó] [chủ đề] [bộ lọc]           | [Mở bài]
Mã    Tên bài       Chủ đề   Điểm  Tỷ lệ  AC    | Học và đọc
...   ...           ...         10   71%   5    |

Điện thoại
Cuộc thi              [+ Tạo]
[Lịch sử] [Đội] [Của tôi]
[Tìm cuộc thi]   [Bộ lọc]
Đang diễn ra
Tên cuộc thi   [Vào cuộc thi]
Giờ, thời lượng, số người

Người dùng          [Xếp hạng]
[Tìm người dùng] [Sắp theo]
Hạng   Tên người dùng
       Rating    PP    Đã giải
```

**Rà lại phương án.** Một hàng thẻ thống kê chung sẽ lặp thông tin có sẵn và đẩy đề xuống dưới. Thay vào đó, dành điểm nhấn cho tỷ lệ đúng gắn trực tiếp với bài, nhóm lịch theo trạng thái có thật, đưa tiêu chí sắp xếp ra khỏi hàng dữ liệu trên màn hình nhỏ. Giữ ba vùng có thể sắp xếp của trình giải bài và thanh công cụ đọc tài liệu. Giữ cách tính điểm, nguồn dữ liệu, quyền và các đường dẫn hiện có.

Triển khai lần lượt phần dùng chung, điều hướng, danh sách, vùng làm việc, tài khoản và quản trị. Sau đó so ảnh, chạy các kịch bản và kiểm tra bản đóng gói.

## 3. Các thay đổi đã áp dụng

- Dùng chung màu, cỡ chữ, khoảng cách, viền điều khiển, lớp nổi, nút, thẻ trạng thái, phản hồi chờ và lỗi. Khi phiên hoặc dữ liệu chưa trả về, trang báo đang tải. Khi yêu cầu đọc lỗi, người dùng có thể thử lại. Trang cần đăng nhập có tiêu đề và chỉ dẫn.
- Bổ sung điểm nhận tiêu điểm khi đổi trang, giữ tiêu điểm đã đặt trong biểu mẫu, hỗ trợ Home, End, Escape ở danh mục, liên kết bỏ qua điều hướng ở màn hình đăng nhập và giảm chuyển động theo hệ điều hành.
- Kho bài hiển thị tỷ lệ AC bằng số và thanh ngắn khi có lượt nộp. Khoảng điểm không hợp lệ được liên kết với cả hai ô nhập. Giữ lọc, sắp xếp, lưu bài và lịch sử tìm kiếm.
- Bảng người dùng trên điện thoại đặt hạng và tên trên một dòng, chỉ số bên dưới. Có thể sắp xếp ngay ở đầu bảng. Hai trang người dùng và xếp hạng dẫn sang nhau. Tên và điểm được căn riêng.
- Lịch thi nhóm theo trạng thái, kèm số cuộc thi trong nhóm. Trên điện thoại, tìm kiếm luôn hiện, bộ lọc chi tiết có thể thu gọn và hiển thị số điều kiện đang bật. Bảng điểm cuộn có tên và nhận tiêu điểm. Biểu mẫu riêng tư báo thiếu tên bằng tiếng Việt.
- Trang nộp bài bỏ tab lặp khi khách chỉ xem được một danh sách. Thông số tài nguyên chuyển xuống dưới tên bài trên màn hình hẹp. Máy tính đủ cao giữ bộ lọc trong tầm với khi cuộn. Chi tiết test chuyển sang từng dòng có nhãn trên điện thoại.
- Tăng vùng chạm khi chuyển tab trên màn hình giải bài. Mỗi nút sao chép cho biết rõ mẫu nào hoặc mã nguồn, hỗ trợ bàn phím và báo kết quả tại chỗ. Thêm xác nhận trước khi xóa thảo luận.
- Trang lộ trình có thanh tiến độ theo chủ đề. Thư viện có đường quay lại sau tìm kiếm rỗng. Trang tài liệu tách lỗi và thông báo thành công, có thể xóa tìm kiếm từ danh sách có kết quả. Giữ trình đọc PDF và tải tệp.
- Rút gọn đầu biểu mẫu tài khoản, tách nhãn ô mật khẩu khỏi nút hiển thị. Tăng tương phản hồ sơ sáng và tối, tải phần CSS biểu đồ và nội dung hồ sơ theo trang. CSS đầu vào giảm từ 53.535 xuống khoảng 41.965 byte so với bản cùng đợt ngay trước khi tách, đo trên tệp minify chưa nén.
- Máy chấm gom số liệu vào một khối, hiển thị cặp ngôn ngữ và mã môi trường liền nhau. Quản trị có số kết quả tìm chức năng. Trang nhập đề có nút đi thẳng tới danh sách, đánh dấu hàng đã chọn, làm nổi lỗi, hỗ trợ xóa bộ lọc khi danh sách rỗng. Giữ nguyên xác nhận đăng công khai và các giới hạn sẵn có.

## 4. Phạm vi tệp

Các đường dẫn sau tính từ frontend. Một số tệp đã có chỉnh sửa cục bộ trước đợt này. Danh sách chỉ mô tả phần việc giao diện vừa thực hiện.

| Nhóm | Tệp |
| --- | --- |
| Thành phần dùng chung | src/Feedback.tsx (Pending, SignInPrompt), src/main.tsx, src/styles.css, src/navigation.css |
| Tài khoản và hồ sơ | src/features/Account.tsx, Profile.tsx, Profile.css, ProfileShell.css |
| Kho bài và học | src/features/Catalog.tsx, Catalog.css, Learn.tsx, Learn.css, Knowledge.tsx, Library.tsx, Library.css, Visualize.css |
| Cộng đồng | src/features/Users.tsx, Users.css, Rankings.tsx, Rankings.css |
| Cuộc thi | src/features/Contests.tsx, Contests.css, PrivateContest.tsx |
| Giải và chấm | src/features/Problem.tsx, SolveLayout.css, Submissions.tsx, SubmissionFeed.tsx, SubmissionFeed.css, Tools.tsx |
| Quản trị | src/features/Manage.tsx, Manage.css, Imports.tsx, Imports.css |
| Kiểm thử | test-interface.mjs mới, test-private.mjs, test-users.mjs |

## 5. Đối chiếu bằng trình duyệt

Playwright trên Edge ở localhost. Chụp 16 đường dẫn ở cả 390 và 1.440px trước và sau đợt thay đổi. Kiểm tra lại các màn hình chịu ảnh hưởng sau các chỉnh sửa cuối. Ảnh minh họa đã thu nhỏ bằng tỷ lệ hiển thị của trình duyệt. Bản lưu chỉ gồm màn hình công khai không có thông tin tài khoản và mẫu quản trị cô lập.

| Trước, 390px | Sau, 390px |
| --- | --- |
| ![Lịch thi trước](giao-dien/truoc-390-contests.png) | ![Lịch thi sau](giao-dien/sau-390-contests.png) |

| Trước, 1.440px | Sau, 1.440px |
| --- | --- |
| [Kho bài tập](giao-dien/truoc-1440-problems.png) | [Kho bài tập](giao-dien/sau-1440-problems.png) |
| [Máy chấm](giao-dien/truoc-1440-status.png) | [Máy chấm](giao-dien/sau-1440-status.png) |

Xem thêm [phản hồi sao chép mẫu](giao-dien/sao-chep.png) và [quản trị trên điện thoại](giao-dien/quan-tri.png).

Không phát hiện tràn ngang toàn trang trong ma trận đã chạy. Đã xem phông chữ, tiêu đề, nội dung dài, trình đơn, ảnh hồ sơ sáng và tối, trạng thái mã nguồn và khung đề ở nhiều kích thước. Phép đo màu trên nền đặc phát hiện nhãn độ khó và số dòng mô phỏng thiếu tương phản. Sau điều chỉnh, nhãn độ khó trên nền sáng đạt từ 5,67∶1, số dòng trên nền đánh dấu đạt 5,35∶1, chữ trắng trên nút chính đạt 8,00∶1 và viền ô nhập chuẩn so với nền trắng đạt 3,55∶1.

## 6. Kết quả kỹ thuật

- Build bằng npm.cmd --prefix frontend run build đạt. TypeScript strict và tsc --noEmit riêng đạt. Kiểm tra cú pháp node --check cho 18 tệp kiểm thử và git diff --check trên frontend đạt.
- 18 kịch bản Playwright mặc định đạt. Nhóm điều hướng gồm navigation, interface, first-use, session. Nhóm cộng đồng và học gồm users, profile, catalog, knowledge, library, visual-studio. Nhóm thi và chấm gồm private, virtual, solve, editor, challenge, submissions. Nhóm quản trị gồm manage và imports. Kịch bản manage chạy thêm bài kiểm thử tích hợp giao diện quản trị của Django với cơ sở dữ liệu thử nghiệm.
- Kiểm tra mới chạy 11 tuyến ở 320, 390, 768, 1.024 và 1.920px. Kiểm tra điều hướng sẵn có chạy thêm ở 1.366px. Đã thử cả lỗi dịch vụ mô phỏng, khôi phục, bộ lọc, chuyển trang bằng bàn phím, giảm chuyển động, đăng nhập quay lại đích, bản nháp, AC và WA, thi ảo, bảng điểm đóng băng, PDF, nhập đề và editor.
- Bài kiểm thử cuộc thi riêng tư từng điền nhầm ô tìm kiếm cũ khi chuyển trang do trùng nhãn. Sự kiện kiểm tra hợp lệ của trình duyệt cho thấy tên trong biểu mẫu trống và chưa có yêu cầu lưu nào. Đã giới hạn bộ chọn trong biểu mẫu mới và xác nhận giá trị đã điền. Qua ba lượt liên tiếp. Kiểm tra điều hướng người dùng nay so nội dung tiếng Việt gốc để không phụ thuộc phép viết hoa qua CSS.
- Đã dựng lại dịch vụ web trên Docker localhost và kiểm tra trạng thái hoạt động. Graphify đã cập nhật cấu trúc mã.

## 7. Giới hạn xác minh

Kho không khai báo lệnh lint hoặc bộ unit test riêng cho frontend. Kết quả trên không thay thế các phép kiểm tra này. Phiên dùng kịch bản mặc định nhiều tab. Chưa chạy chế độ chờ hết hạn dài --full. Màn hình di động dùng viewport mô phỏng. Chưa kiểm tra Safari, Firefox, thiết bị thật hay trình đọc màn hình. Đo tương phản trên các trạng thái đã lấy mẫu, chưa chứng nhận WCAG toàn hệ thống. Không gửi đề tới AI, xuất bản bài hay chạy thao tác quản trị ghi lên dữ liệu thật trong kịch bản thử.

Vite vẫn cảnh báo về một tệp JavaScript khoảng 587 kB sau minify. Chưa đánh giá hiệu năng thực địa trên mạng chậm.

## 8. Quyết định và đánh đổi

- Giữ màu thương hiệu, phông chữ, đường dẫn, dữ liệu, API và quyền hiện tại. Không thêm thư viện. Dùng kiểu thông báo tại chỗ để giữ lỗi gần hành động gây lỗi.
- Tối ưu số hàng trên máy tính và khả năng đọc trên điện thoại. Một hàng người dùng cao hơn trên điện thoại. Bộ lọc chi tiết của lịch thi cần thêm một lần mở để đổi điều kiện.
- Giữ giao diện tối ở hồ sơ và editor vốn đã hỗ trợ. Duy trì ba vùng giải bài thay đổi được kích thước. Các bảng điểm nhiều bài vẫn cho cuộn ngang trong vùng riêng.
- Tách CSS nội dung hồ sơ giúp giảm tải ban đầu, đổi lại có thêm một yêu cầu CSS khi mở hồ sơ lần đầu. Giữ CSS điều hướng hồ sơ trong gói dùng chung để tránh xê dịch trước khi tải xong.
