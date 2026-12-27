# KTDOJ · Kế hoạch cải thiện trải nghiệm học viên

## Mục tiêu

Một người lần đầu vào KTDOJ có thể tự chọn bài, chạy ví dụ, gửi bài để tính điểm và biết bước tiếp theo. Ưu tiên luồng luyện tập trên máy tính lẫn điện thoại. Giữ nguyên cách tính điểm, quyền xem lời giải và quy tắc thi.

## Thứ tự thực hiện và tiêu chí nghiệm thu

| Bước | Trở ngại | Thay đổi đã áp dụng | Cách kiểm tra |
| --- | --- | --- | --- |
| 1. Tìm đường | Nhiều hàng điều hướng, mục thường dùng nằm trong menu | Một thanh chính trên máy tính. Điện thoại có lối tắt Bài tập, Lộ trình, Cuộc thi và Bài nộp. Khi giải bài, dành chỗ cho đề và mã nguồn. | Mở từng mục bằng bàn phím và trên màn hình nhỏ. Đóng menu bằng Esc, kiểm tra tiêu điểm quay lại nút mở. |
| 2. Chọn bài | Người mới phải tự đoán nên chọn bài nào | Gợi ý bài dễ, ưu tiên chủ đề Nhập môn. Người quay lại có thể làm tiếp bài chưa giải. Khách có thể xem đề mẫu ngay trong Lộ trình. | Mở kho bài khi chưa đăng nhập. Đăng nhập, mở một bài khác, quay lại kho rồi đổi tài khoản. Kiểm tra gợi ý tương ứng từng người. |
| 3. Tìm nhanh | Khó thấy điều kiện đang lọc và cách bỏ lọc | Tìm không dấu, mở bằng Enter nếu khớp mã hoặc chỉ có một kết quả, bỏ từng điều kiện và khôi phục tìm kiếm khi danh sách trống. | Tìm tên không dấu, lọc độ khó rồi bỏ riêng độ khó. Kiểm tra từ khóa còn nguyên và nút Quay lại giữ đúng trang. |
| 4. Viết và thử | Khách mất ngữ cảnh khi đăng nhập, dễ nhầm chạy thử với nộp lấy điểm | Trên điện thoại chọn **Viết mã** ngay dưới đề. Đăng nhập từ đó sẽ mở lại trình soạn thảo của bài vừa chọn. Hiển thị đầu ra cạnh đáp án, giải thích bước tiếp theo. | Chạy một chương trình sai mẫu, chọn **Sửa mã**, chạy lại khớp mẫu. Kiểm tra chưa có bài nộp tính điểm cho tới khi chọn **Nộp bài**. |
| 5. Đọc kết quả | Người mới chưa biết ý nghĩa của WA, CE hay TLE | Giải thích tiếng Việt và gợi ý cụ thể ngay trên kết quả cá nhân. Quay lại đúng bài để sửa hoặc chọn bài tiếp theo sau khi giải đúng. | Kiểm tra bản nháp sau WA, sửa và nộp lại. Kiểm tra cả chế độ thi, đóng băng và chọn phiên khi có nhiều cuộc thi. |

Bài luyện tập mở gần nhất được ghi theo tài khoản trong trình duyệt. Bài thi dùng phiên riêng. Khi đổi thiết bị hoặc xóa dữ liệu trang, gợi ý vẫn dựa được vào tiến độ từ máy chủ. Kết quả khớp ví dụ chỉ áp dụng cho dữ liệu đã chạy.

## Xem giao diện

[Kho bài trên máy tính](kho-bai-may-tinh.png) · [Kho bài trên điện thoại](kho-bai-dien-thoai.png) · [Lộ trình cho khách](lo-trinh-dien-thoai.png)

## Kiểm thử có thể chạy lại

Với web tại `http://127.0.0.1:8080`, đã cài gói frontend và Microsoft Edge, chạy từ thư mục gốc dự án.

```powershell
node frontend/test-first-use.mjs
node frontend/test-catalog.mjs
node frontend/test-navigation.mjs
node frontend/test-solve.mjs
node frontend/test-submissions.mjs
node frontend/test-challenge.mjs
```

Kịch bản [lần đầu sử dụng](../../frontend/test-first-use.mjs) dùng trình duyệt thật với API mô phỏng để kiểm soát kết quả và tránh ghi bài nộp thật. Kịch bản kiểm tra độ tràn của kho bài với tên dài ở 320, 390, 768, 981, 1031, 1171 và 1366 px. Các ảnh minh họa chụp trang dành cho khách với dữ liệu cục bộ.

## Kiểm chứng với người mới

Đề xuất quan sát 5 học viên chưa từng dùng KTDOJ, gồm cả người dùng điện thoại và máy tính. Giao mục tiêu bằng lời, không chỉ vị trí nút. Cho từng người tìm một bài nhập môn, kiểm tra chương trình mẫu có sẵn, nộp để lấy điểm, giải thích kết quả và quay lại bài hôm trước. Dùng mã mẫu để tách khó khăn khi lập trình khỏi khó khăn khi điều hướng.

Ghi lại bước đầu tiên người dùng phải hỏi, số lần đi nhầm và việc họ có nhầm chạy thử với nộp bài hay không. Mục tiêu đề xuất là ít nhất 4 trong 5 người hoàn thành từng nhiệm vụ mà không cần trợ giúp và cả 5 người phân biệt được hai thao tác. Đây là tiêu chí cho buổi quan sát sắp tới. Các kiểm thử tự động chỉ xác nhận hành vi của giao diện.
