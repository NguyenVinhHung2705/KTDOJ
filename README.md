# KTDOJ — Hệ thống luyện tập thuật toán

KTDOJ là đồ án tốt nghiệp về nền tảng web dành cho người mới học thuật toán, sinh viên học cấu trúc dữ liệu và giải thuật, cùng các cá nhân và đội luyện thi ICPC.

Mục tiêu của KTDOJ là giúp người học hiểu cách chương trình thực thi và biết nên luyện gì tiếp sau mỗi lần nộp bài.

**Trạng thái dự án** — Dự án đang ở giai đoạn đặc tả và lựa chọn công nghệ. Kho tài liệu hiện chưa có mã nguồn ứng dụng hoặc bản chạy thử.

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

## Công nghệ dự kiến

Ứng dụng web dự kiến dùng React, TypeScript và Vite cho giao diện. Backend sử dụng Python với Django REST Framework, lưu dữ liệu trong PostgreSQL và quản lý phiên đăng nhập bằng Django Authentication. Phương án triển khai dự kiến sử dụng Ubuntu Server, Docker Compose và Nginx.

KTDOJ dự kiến fork [VNOI Judge Server](https://github.com/VNOI-Admin/judge-server) để biên dịch, chạy chương trình trong môi trường cách ly và chấm theo bộ kiểm thử. Judge Bridge kết nối backend với máy chấm, chuyển yêu cầu chấm và nhận kết quả. Phạm vi ngôn ngữ hỗ trợ chấm bài và phạm vi trực quan hóa sẽ được xác định riêng.

## Tài liệu dự án

- [Yêu cầu sản phẩm](PRD-ten_du_an.md) trình bày đối tượng sử dụng, mục tiêu và tiêu chí hoàn thành của từng nhóm chức năng.
- [Đặc tả chức năng](Danh_sach_chuc_nang.md) mô tả 70 ca sử dụng, phân quyền, quy tắc chấm điểm và tiêu chí nghiệm thu.
