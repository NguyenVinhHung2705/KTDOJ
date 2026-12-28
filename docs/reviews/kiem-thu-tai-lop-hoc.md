# KTDOJ · Kiểm thử lớp học ngày 27/12/2026

## So sánh trước và sau khi bật chấm song song

Hai đợt dùng cùng máy, cùng bài A + B, tài khoản thử riêng, cùng lộ trình 1, 10, 25, 50 người và cùng nhịp gửi. Ở mốc 50, nhóm cuối gửi 2 lượt chạy thử và 8 bài chấm trong khoảng 4 giây. Số liệu hàng đợi lấy từ PostgreSQL. Thời gian trả kết quả trên máy chủ tính từ lúc tạo bài đến khi có điểm, bao gồm cả thời gian chờ.

| Chỉ số tại mốc 50 học viên | Một máy ban đầu | Hai máy và hàng đợi mới |
|---|---:|---:|
| Số lượt chờ cao nhất | 7 | 4 |
| Thời gian chờ lâu nhất | 12,09 giây | 4,03 giây |
| Kết quả trên máy chủ lâu nhất | 13,86 giây | 6,01 giây |
| Thời gian lâu nhất để ứng dụng nhận kết quả | 14,88 giây | 6,23 giây |
| P95 phản hồi HTTP | 37 ms | 37 ms |

Đợt hai kéo dài 124,5 giây. Cả 932 yêu cầu HTTP đều thành công. Cả 43 lần kiểm tra đều cho đúng số người. Cả 6 lần chạy thử đều trả đúng kết quả và cả 12 bài nộp đều AC, chia đều 9 lượt cho mỗi máy, không có lượt thử lại. Số yêu cầu xem kết quả giảm từ 98 xuống 45 do chấm xong sớm hơn. Nhật ký cơ sở dữ liệu xác nhận hai máy chạy đồng thời.

Trong 31 lần lấy mẫu, tổng RAM cao nhất đo đồng thời của 7 container thử nghiệm khoảng 521 MiB. A + B dùng rất ít bộ nhớ. Không dùng con số này làm giới hạn RAM cho server. Sau khi dừng cặp máy thứ hai ở môi trường thử, một bài C++17 mới vẫn AC trên máy còn lại.

Đây là hai lần đo trên localhost. Mức giảm 67% thời gian chờ lâu nhất phản ánh cả thay đổi cách lấy việc lẫn việc tăng số máy chấm. Chưa đo tải kéo dài, bài sát giới hạn 1 GiB hoặc cả 50 người nộp đồng thời.

## Chi tiết đợt đầu với một máy chấm

**50 tài khoản cùng mở bài Tổng hai số nguyên, 984 yêu cầu API thành công, 0 lỗi.** Ở mốc 50 người, 95% yêu cầu trả về trong 37 ms. Thời gian chờ chủ yếu nằm ở hàng đợi chấm khi nhiều người gửi bài gần nhau.

## Kịch bản và phạm vi

- Bản thử riêng trên localhost dùng cùng image web, backend, PostgreSQL và máy chấm với KTDOJ đang chạy. Cơ sở dữ liệu mới có 20 bài mẫu. Không dùng dữ liệu người học thật, trình nhập đề hay dịch vụ AI.
- Docker có 12 CPU và 31,2 GiB RAM. Backend chạy 3 worker Gunicorn. Một máy chấm giới hạn 1 CPU, 2 GiB RAM, chấm lần lượt.
- Trong 125 giây, 50 phiên HTTP riêng biệt lần lượt đăng nhập qua Nginx, vào kho bài, đọc đề, cập nhật trạng thái mở bài khoảng 8 giây/lần và duy trì phiên đăng nhập 30 giây/lần. Nhóm cuối có đủ 50 người trong khoảng 33 giây.
- Số phiên đang hoạt động khác số yêu cầu cùng xử lý. Bộ mô phỏng ghi nhận tối đa 4 yêu cầu HTTP đang chờ phản hồi cùng lúc. Một trình duyệt Edge riêng mở trang với tư cách khách để quan sát bộ đếm.
- Độ trễ API tính từ lúc gửi đến khi đọc xong phản hồi. Riêng thời gian chấm lấy từ mốc tạo, bắt đầu và kết thúc trong PostgreSQL. Các phép đo API không tính thao tác kiểm tra độc lập bằng Edge và PowerShell.

## Kết quả theo số người

| Phiên đang mở | Yêu cầu khi đã đủ người | Trung vị | P95 | Lâu nhất | Chạy thử | Nộp bài |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 13 | 18 ms | 28 ms | 28 ms | 0 | 0 |
| 10 | 47 | 26 ms | 33 ms | 36 ms | 2 | 0 |
| 25 | 113 | 28 ms | 36 ms | 62 ms | 2 | 4 |
| 50 | 359 | 28 ms | 37 ms | 60 ms | 2 | 8 |

Bảng trên tách riêng khoảng thời gian đã đủ người ở mỗi mốc. Tính thêm 452 yêu cầu trong lúc học viên lần lượt vào lớp, tổng cộng có 984 phản hồi HTTP 200. Trung vị toàn đợt là 27 ms, P95 là 194 ms và cao nhất là 249 ms. P95 là thời gian mà 95% yêu cầu hoàn thành trong đó.

| Thao tác | Số yêu cầu | P95 |
|---|---:|---:|
| Mở phiên | 50 | 11 ms |
| Đăng nhập | 50 | 238 ms |
| Mở kho bài | 50 | 31 ms |
| Mở đề | 50 | 30 ms |
| Duy trì phiên | 136 | 21 ms |
| Cập nhật người đang làm | 446 | 32 ms |
| Đọc số người | 43 | 19 ms |
| Kiểm tra máy chấm | 43 | 20 ms |
| Gửi yêu cầu chạy thử | 6 | 40 ms |
| Gửi bài chấm | 12 | 40 ms |
| Xem kết quả | 98 | 41 ms |

**Bộ đếm đúng cả 43 lần đối chiếu.** Edge quan sát lần lượt 25, 30, 40, 49 và 50 người. Sau khi kết thúc, số người trở về 0 khi kiểm tra sau 29 giây. Máy chấm trực tuyến và hàng đợi trống.

![Trình duyệt Edge hiển thị 50 người đang làm bài trên bản thử](ktdoj-classroom-50.png)

## Hàng đợi chấm

Cả 6 lần chạy thử C++17 và Python 3 đều xuất đúng kết quả. Cả 12 bài nộp đều AC. Không có lượt nào phải chấm lại do lỗi.

| Số người | Tổng lượt gửi trong nhóm | Thời gian chờ lâu nhất | Từ gửi tới có kết quả trên máy chủ, lâu nhất |
|---:|---:|---:|---:|
| 10 | 2 | 1,21 giây | 2,25 giây |
| 25 | 6 | 6,59 giây | 7,92 giây |
| 50 | 10 | 12,09 giây | 13,86 giây |

Ở nhóm 50 người, 10 học viên gửi trong khoảng 4 giây. Có lúc 7 lượt đang chờ. Lượt cuối chờ 12,09 giây, chấm trong 1,76 giây và được bộ mô phỏng nhìn thấy kết quả sau 14,88 giây do kiểm tra định kỳ.

## Tài nguyên và khuyến nghị

Mức cao nhất ghi nhận trong 27 lần lấy mẫu bằng Docker trong khi chạy thử. Đỉnh của từng dịch vụ có thể xảy ra khác thời điểm. Tổng RAM lớn nhất đo đồng thời của 5 container xấp xỉ 405 MiB.

| Dịch vụ | CPU cao nhất theo Docker | RAM cao nhất |
|---|---:|---:|
| Web | 0,71% | 11,8 MiB |
| Backend | 82,00% | 210,7 MiB |
| PostgreSQL | 27,10% | 45,5 MiB |
| Bridge | 1,95% | 63,0 MiB |
| Máy chấm | 98,26% | 88,9 MiB |

Kịch bản này cho thấy trang giải bài đáp ứng tốt khi một lớp 50 người cùng mở bài đơn giản trên máy hiện tại. Nếu cần rút ngắn thời gian chờ khi gần hết giờ thi, ưu tiên đo và cải thiện số bài có thể chấm trong một phút. Cần đo lại với bài nhiều test, thời gian thi dài và cấu hình máy chủ dự kiến trước khi quyết định tăng số máy chấm.

Phép thử chưa xác định sức tải tối đa, khả năng chịu DDoS, độ trễ qua Internet hay trường hợp 50 người đồng loạt đăng nhập hoặc nộp bài.
