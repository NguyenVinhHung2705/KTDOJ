# Quản trị KTDOJ

Đăng nhập ở [KTDOJ](http://127.0.0.1:8080/), mở menu tài khoản và chọn **Quản trị**. Nếu đã đổi `WEB_PORT`, thay `8080` bằng cổng đang dùng.

## Chọn đúng màn hình

| Cần làm gì | Đường dẫn và thao tác |
|---|---|
| Tạo đề, xem hàng đợi hoặc hoạt động gần đây | [Tổng quan](http://127.0.0.1:8080/#/manage). Nhấn `/` để tìm chức năng. Gõ `bai tap` rồi nhấn Enter để mở kết quả đầu tiên. |
| Tìm, lọc và chỉnh sửa dữ liệu | [Danh mục quản trị](http://127.0.0.1:8080/#/manage). Chọn tên mục để mở danh sách, chọn **Thêm mới** hoặc dấu **+** trên tổng quan. Tìm danh mục hỗ trợ tiếng Việt không dấu. Ô tìm trong bảng tra theo các trường của từng mục. |
| Nhập bài từ nguồn ngoài | [Nhập đề và sinh test](http://127.0.0.1:8080/#/imports). Xem [hướng dẫn nhập đề](nhap-de.md) trước khi công bố. |
| Chia sẻ PDF hoặc ghi chú | [Chia sẻ](http://127.0.0.1:8080/#/knowledge). Khách có thể mở tài liệu và chọn tải bản gốc. |
| Kiểm tra máy chấm đang nhận ngôn ngữ nào | [Máy chấm](http://127.0.0.1:8080/#/status). Để đổi cấu hình, mở **Chấm bài → Máy chấm** trong danh mục quản trị. |

Trên điện thoại, chọn **Điều hướng quản trị** để đổi mục. Trên máy tính, nút góc trên thanh bên thu gọn danh mục và ghi nhớ lựa chọn trên trình duyệt. Có thể vuốt ngang trong bảng khi thiếu chỗ.

Mỗi trang chứa tối đa 50 bản ghi. Nhấn tiêu đề cột có biểu tượng sắp xếp để đảo thứ tự. Chọn ô đầu dòng để hiện các thao tác có quyền thực hiện. Mở liên kết ở cột dữ liệu đầu tiên để xem thông tin và lịch sử. Thời gian hiển thị theo giờ Việt Nam. Khi dữ liệu đã thay đổi ở cửa sổ khác, tải lại và đối chiếu trước khi lưu lại.

Đường dẫn cũ như `/admin/submissions/submission/` chuyển sang [danh sách bài nộp](http://127.0.0.1:8080/#/manage/submissions.submission). Biểu mẫu dùng phiên đăng nhập chung với KTDOJ.

## Phân quyền

KTDOJ có hai vai trò tài khoản là người dùng và quản trị viên. Khách có thể xem nội dung công khai. Các quyền Django theo từng nghiệp vụ vẫn được kiểm tra riêng. Khi nâng cấp, hệ thống gỡ nhóm giảng viên cũ, giữ nguyên tài khoản, tác giả và tài liệu đã đăng.

Quản trị viên cấp cao vào **Thành viên → Tài khoản**, tìm người dùng rồi mở hồ sơ. Chọn **User** hoặc **Admin** cho vai trò chính. Admin có quyền vào trang quản trị. Mở **Quyền nâng cao** để kiểm tra nhóm quyền, quyền riêng và toàn quyền. Khi hạ vai trò, hãy xem lại các quyền nghiệp vụ vẫn được gán cho tài khoản. Khi thay đổi trạng thái, nhóm hay quyền riêng, điền **Nhật ký → Lý do thay đổi** trước khi lưu. Sau khi cấp quyền, tải lại trang của người được cấp để nhận danh mục mới.

| Nhu cầu | Quyền cần kiểm tra |
|---|---|
| Đăng hoặc xóa bài chia sẻ | Chỉ quản trị viên có tài khoản đang hoạt động và `is_superuser` mới được đăng hoặc xóa, kể cả với tài liệu do người khác đăng trước đây. |
| Mở trang quản trị | Tài khoản hoạt động có `is_staff`. Mỗi mục, nút thêm và thao tác còn phụ thuộc vào quyền Django của tài khoản. |
| Biên soạn và cập nhật đề | Cấp `is_staff` cùng `problems.view_problem`, `problems.add_problem` và `problems.change_problem` theo nhiệm vụ. Người biên soạn thông thường chỉ thấy đề do mình làm tác giả. Để xem lịch sử đề cần quyền xem `ProblemRevision`. |
| Nhập đề | Cần `is_staff` và `problems.add_problem`. Cần quyền sửa để hoàn thiện bản nháp ở trang quản trị. Thu thập VNOJ theo đợt dành cho superuser. |
| Nhập và công khai tự động | Superuser quản lý [nguồn và mã bài được phép](http://127.0.0.1:8080/#/manage/administration.autosource), bắt đầu hoặc dừng từng đợt. Xem [điều kiện kiểm chứng và giới hạn chi phí](nhap-de.md#nhập-và-công-khai-tự-động). |
| Model AI | Superuser [đổi model và giới hạn lượt gọi](nhap-de.md#đổi-model-ai-và-giới-hạn-lượt-gọi), [đồng bộ danh mục Gemini và ước tính số lượt](nhap-de.md#model-sinh-văn-bản-và-lượt-gọi) trên trang nhập đề. URL và khóa API do máy chủ quản lý. |
| Chấm lại | Cần quyền vào danh sách bài nộp và `submissions.rejudge`. |
| Xem hoạt động hệ thống | Cần `administration.view_audit`. Mục **Thao tác quản trị** cần quyền xem nhật ký của Django. |
| Quản lý tài khoản và nhóm quyền | Dành cho superuser có quyền vào quản trị. Không thể vô hiệu hóa quản trị viên khả dụng cuối cùng. |

### Đăng tài liệu

Chọn **Chia sẻ**, nhập tiêu đề và nội dung hoặc chọn một tệp. Hỗ trợ PDF, TXT, MD, DOCX, XLSX, PPTX và ZIP, tối đa 8 MiB. Kiểm tra tệp trước khi đăng vì nội dung được công khai ngay. Ô tìm kiếm tra tiêu đề và nội dung, trả tối đa 100 bài gần nhất phù hợp. Tìm kiếm trong lúc soạn giữ nguyên tệp và nội dung đang nhập. Bản đang soạn chưa được lưu khi tải lại trang.

Chọn tên tệp để đọc trong KTDOJ. Với PDF, dùng mũi tên hoặc nhập số trang để chuyển trang và dùng dấu cộng hoặc trừ để thu phóng. TXT và Markdown hiển thị dưới dạng văn bản. DOCX, XLSX và PPTX hiển thị phần văn bản trích xuất, có thể rút gọn khi tệp lớn. ZIP hiển thị danh sách tệp. Chọn **Tải về** cạnh tên tệp hoặc trong cửa sổ đọc để lưu bản gốc.

## Tạo và kiểm tra bài tập

1. Mở **Tạo bài tập**. Nếu danh sách chủ đề trống, tạo chủ đề trước ở **Kho bài tập → Chủ đề** hoặc nhờ người có quyền tạo.
2. Chọn mã viết thường, không dấu và chưa sử dụng. Kiểm tra mã trước khi lưu lần đầu vì biểu mẫu sẽ khóa mã sau đó. Ghi rõ nguồn, chủ đề và độ khó.
3. Dùng các liên kết đầu biểu mẫu để đến **Nội dung đề**, **Giới hạn và bộ test**, **Hướng dẫn giải** và **Xuất bản**. Giữ trạng thái **Bản nháp** trong lúc biên soạn.
4. Kiểm tra giới hạn chạy và bộ test. Cần ít nhất một ví dụ để công khai. Với bài tính điểm theo nhóm, xem [quy tắc subtask](nhap-de.md#chấm-theo-subtask). Giữ nguyên các tham chiếu `files` khi chỉ sửa nội dung đề.
5. So sánh lời giải chuẩn và một lời giải sai đã biết với đáp án. Kiểm tra lại đề, dữ liệu vào, kết quả ra và ví dụ rồi chuyển sang **Công khai**. Các lần lưu tạo phiên bản để tra cứu ở **Kho bài tập → Phiên bản đề**.

### Ví dụ bộ test cho bài cộng hai số

Dán vào **Bộ test (JSON)** của bản nháp mới để kiểm tra biểu mẫu. Ví dụ này chưa đủ để đánh giá đầy đủ lời giải.

```json
[
  {"input": "2 3", "output": "5", "weight": 1, "sample": true},
  {"input": "-7 2", "output": "-5", "weight": 1, "sample": false}
]
```

## Tổ chức thi và theo dõi chấm bài

- Tạo kỳ thi chính thức ở **Thi đấu → Cuộc thi**. Kiểm tra lịch, hạn đăng ký, bộ đề công khai, luật tính điểm và tùy chọn thi ảo trước khi công bố. Kỳ đã công bố và có đăng ký hoặc đã bắt đầu sẽ khóa thay đổi điều lệ. Muốn tổ chức lại, sao chép thành bản nháp rồi đặt lịch mới. [Cuộc thi riêng tư](demo.md#tổ-chức-cuộc-thi-riêng-tư) được tạo từ trang thi của người dùng.
- Trên tổng quan, **Đang chờ** và **Đang xử lý** tự cập nhật khoảng 15 giây một lần. Nút **Làm mới** tải lại các số liệu tổng quan. Hai số trung bình tính theo lượt kết thúc trong 60 phút gần nhất. Dấu gạch ngang cho biết chưa có số liệu.
- Để chấm lại, vào **Chấm bài → Bài nộp**, kiểm tra đúng mã bài nộp và người nộp. Chọn dòng cần xử lý rồi chọn **Chấm lại theo phiên bản đã nộp**. Đối chiếu mã lượt và thời gian ở **Lượt chấm**. Lượt này dùng phiên bản khi nộp, nên việc sửa bộ test mới không thay đổi bộ test dùng để chấm lại bài cũ.

## Khi gặp sự cố

| Hiện tượng | Việc cần kiểm tra |
|---|---|
| Không thấy nút tạo hoặc một mục trong danh sách | Xóa nội dung tìm kiếm, kiểm tra tài khoản đang đăng nhập và quyền tương ứng. Nếu chỉ cần đăng tài liệu, dùng **Chia sẻ**. |
| Không thấy đề vừa tạo | Kiểm tra tác giả, bộ lọc và trạng thái bản nháp. Đề công khai mới xuất hiện trong kho luyện tập. |
| Máy chấm thiếu ngôn ngữ | Kiểm tra công tắc của từng ngôn ngữ và kết quả kiểm tra khi khởi động theo [hướng dẫn máy chấm](judge-server.md). |
| Backend thoát khi khởi động | Chạy `docker compose ps -a`, `docker compose logs --tail 100 backend` và `docker compose logs --tail 50 db`. Xem lỗi đầu tiên trước khi dựng lại. Che thông tin riêng tư khi chia sẻ log. Giữ nguyên volume dữ liệu. |
| Vừa sửa mã nhưng vẫn thấy trang cũ | Dựng lại dịch vụ theo [hướng dẫn chạy thử](../README.md#chạy-thử-trên-máy), chờ dịch vụ sẵn sàng rồi tải lại bằng Ctrl + F5. Kiểm tra đang mở đúng cổng. |
