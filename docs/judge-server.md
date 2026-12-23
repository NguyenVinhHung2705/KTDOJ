# VNOI Judge Server chấm bài như thế nào?

Máy chấm nhận mã nguồn từ Judge Bridge, chạy bài theo bộ kiểm thử và trả kết quả từng test. Phần dưới mô tả mã nguồn tại [commit 23759617](https://github.com/NguyenVinhHung2705/judge-server/tree/2375961747a412db42e63dc13a8010ba4df68e29). KTDOJ đã ghim phiên bản này nhưng chưa triển khai Bridge.

## Luồng chấm bài

1. **Kết nối.** Máy chấm chủ động mở kết nối TCP tới Bridge. Gói [`handshake`](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/packet.py#L296-L328) gửi định danh, khóa xác thực, phiên bản, môi trường thực thi và thông tin bài hoặc kho dữ liệu. Bridge xác nhận bằng `handshake-success`.
2. **Nhận bài.** Bridge gửi [`submission-request`](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/packet.py#L264-L280) gồm mã định danh, mã bài, ngôn ngữ, mã nguồn, giới hạn thời gian, bộ nhớ và tùy chọn chấm. Máy chấm phản hồi `submission-acknowledged`. Mỗi [tiến trình Judge](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/judge.py#L131-L157) xử lý một bài tại một thời điểm.
3. **Chuẩn bị.** Máy chấm tìm [thư mục bài](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/judgeenv.py#L288-L305), đọc `init.yml` và chọn [cách chấm](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/problem.py#L208-L222). Dữ liệu test phải có sẵn trong kho máy chấm truy cập được. Nếu biên dịch thất bại, máy gửi `compile-error` và [dừng lượt chấm](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/judge.py#L463-L485).
4. **Chạy test.** Sau `grading-begin`, với bài nhập xuất thông thường, [bộ chấm](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/graders/standard.py#L17-L109) chạy chương trình trong môi trường giới hạn tài nguyên. Bộ kiểm tra đầu ra (checker) quyết định kết quả và điểm. Tùy cấu hình, một số test có thể bị bỏ qua sau khi một test sai hoặc nhóm tiên quyết không đạt.
5. **Trả kết quả.** Mỗi gói [`test-case-status`](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/packet.py#L198-L227) có thể chứa nhiều test, kèm vị trí, trạng thái, điểm, thời gian, bộ nhớ và phản hồi. Máy gửi hết kết quả còn đợi trước khi phát [`grading-end`](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/packet.py#L372-L376). Gói cuối chỉ chứa tên sự kiện và `submission-id`.

Ví dụ, với bài tính tổng, đầu vào `2 3` và đáp án `5`, chương trình in `6` sẽ nhận WA ở test này nếu checker yêu cầu đúng giá trị. Lượt chấm vẫn có thể kết thúc bằng `grading-end`.

## Phần KTDOJ cần xử lý

- Bridge cần đọc đúng [định dạng gói tin](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/packet.py#L171-L187) gồm 4 byte độ dài theo thứ tự byte mạng, sau đó là JSON mã hóa UTF-8 và nén zlib.
- Backend cần tổng hợp kết quả theo quy tắc tính điểm. Trường [`status`](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/result.py#L13-L34) là tổ hợp cờ số, trong đó AC có giá trị 0. Lỗi biên dịch, lỗi máy chấm và hủy bài có sự kiện riêng.
- Khi chấm lại, cần đối chiếu từng lượt với đúng máy chấm và phiên bản bộ test. Giao thức hiện trả `submission-id` mà không kèm mã lượt và phiên bản bộ test riêng. Cần kiểm thử cách ánh xạ này trước khi cho phép tự động chấm lại.
