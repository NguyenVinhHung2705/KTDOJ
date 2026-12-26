# VNOI Judge Server chấm bài như thế nào?

Máy chấm nhận mã nguồn từ Judge Bridge, chạy bài theo bộ kiểm thử và trả kết quả từng test. Phần dưới mô tả mã nguồn tại [commit 23759617](https://github.com/NguyenVinhHung2705/judge-server/tree/2375961747a412db42e63dc13a8010ba4df68e29). KTDOJ đã kiểm chứng giao thức v1 bằng [Bridge thử nghiệm](../backend/judge_bridge/README.md). Trên web, Django lưu bài nộp và lượt chấm trong cùng giao dịch PostgreSQL. [Bridge](../backend/apps/submissions/management/commands/bridge.py) lấy một lượt, kiểm tra phiên bản và checksum rồi gửi tới [worker](../infrastructure/judge/worker.py) qua Unix socket trong volume `exchange`. Worker tạo thư mục tạm, bộ test, khóa ngẫu nhiên và tiến trình VNOI riêng cho mỗi lượt. Giao thức TCP dưới đây chạy trên loopback của container `judge`.

## Luồng chấm bài

Bridge và máy chấm giao tiếp qua TCP. Mỗi [gói tin](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/packet.py#L171-L187) bắt đầu bằng 4 byte biểu diễn độ dài phần dữ liệu nén theo thứ tự byte mạng. Phần còn lại là JSON mã hóa UTF-8 và nén bằng zlib. Bộ thử giới hạn mỗi gói ở 1 MiB trước và sau giải nén.

1. **Kết nối.** Máy chấm chủ động kết nối tới Bridge. Gói [`handshake`](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/packet.py#L296-L328) gửi định danh, khóa xác thực, phiên bản, môi trường thực thi và thông tin bài hoặc kho dữ liệu. Bridge xác nhận bằng `handshake-success`.
2. **Nhận bài.** Bridge gửi [`submission-request`](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/packet.py#L264-L280) gồm mã định danh, mã bài, ngôn ngữ, mã nguồn, giới hạn thời gian, bộ nhớ và tùy chọn chấm. Máy chấm phản hồi `submission-acknowledged`. Mỗi [tiến trình Judge](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/judge.py#L131-L157) xử lý một bài tại một thời điểm.
3. **Chuẩn bị.** Máy chấm tìm [thư mục bài](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/judgeenv.py#L288-L305), đọc `init.yml` và chọn [cách chấm](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/problem.py#L208-L222). Dữ liệu test phải có sẵn trong kho máy chấm truy cập được. Nếu biên dịch thất bại, máy gửi `compile-error` và [dừng lượt chấm](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/judge.py#L463-L485).
4. **Chạy test.** Sau `grading-begin`, với bài nhập xuất thông thường, [bộ chấm](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/graders/standard.py#L17-L109) chạy chương trình trong môi trường giới hạn tài nguyên. Bộ kiểm tra đầu ra (checker) quyết định kết quả và điểm. Tùy cấu hình, một số test có thể bị bỏ qua sau khi một test sai hoặc nhóm tiên quyết không đạt.
5. **Trả kết quả.** Mỗi gói [`test-case-status`](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/packet.py#L198-L227) có thể chứa nhiều test, kèm vị trí, trạng thái, điểm, thời gian, bộ nhớ và phản hồi. Máy gửi hết kết quả còn đợi trước khi phát [`grading-end`](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/packet.py#L372-L376). Gói cuối chỉ chứa tên sự kiện và `submission-id`.

## Kiểm chứng độc lập với A + B

Ngày 23/12/2026, [bộ thử](../infrastructure/judge/smoke.py) chạy máy chấm thật trên Linux x86-64 trong Docker với C++17, g++ 12.2.0. [Bốn test độc lập](../infrastructure/judge/problems/aplusb/init.yml) gồm số dương, số âm, hai số 0 và tổng vượt giới hạn số nguyên 32 bit có dấu. Mỗi test có 25 điểm. Bài cho điểm từng phần, giới hạn 1 giây và 256 MiB mỗi test.

| Lượt | Tình huống | Kết quả từng test | Kết luận |
|---|---|---|---|
| 1001 | Cộng đúng bằng số nguyên 64 bit | AC AC AC AC | AC · 100/100 |
| 1002 | Trừ thay vì cộng khi số đầu âm | AC WA AC AC | WA · 75/100 |
| 1003 | Cùng mã với 1002, bật dừng sớm | AC WA SC SC | WA · 25/100 |
| 1004 | Sai cú pháp | Chưa chạy test | CE · Có lỗi biên dịch |
| 1005 | Quá thời gian ngay test đầu | TLE SC SC SC | TLE · 0/100 |
| 1006 | Xác nhận mã lượt rồi yêu cầu hủy | Dừng khi đang chấm | AB · Không chốt điểm |
| 1007 | Tự kết nối lại sau khi mất TCP lúc rảnh | AC AC AC AC | AC · 100/100 |
| 1008 | Ngắt TCP sau test đầu | Chỉ nhận AC đầu tiên | Thu hồi lượt, không chốt điểm |
| 1009 | Chấm lại mã của 1008 trên tiến trình mới | AC TLE SC SC | TLE · 25/100 |

Lượt 1001 nhận lần lượt `submission-acknowledged`, `compile-message`, `grading-begin`, `test-case-status` và `grading-end`. Lượt 1004 kết thúc ngay tại `compile-error`. Bridge xác thực lại và kiểm tra `ping-response` sau khi kết nối lại ở lượt 1007.

SC là test bị bỏ qua. Ở lượt 1009, hai gói kết quả được tổng hợp theo vị trí test. Khi [cờ trạng thái](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/result.py#L13-L34) cùng chứa TLE và WA, Bridge chọn TLE theo mục 3.3 của [đặc tả](../Danh_sach_chuc_nang.md). Thời gian và bộ nhớ lấy giá trị lớn nhất theo từng chỉ số. [Cơ chế giám sát](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/cptbox/tracer.py#L378-L397) kiểm tra định kỳ nên thời gian ghi nhận có thể vượt ngưỡng trước khi tiến trình bị dừng.

### Chạy lại từ thư mục gốc

```sh
git submodule update --init judge-server
docker compose -f infrastructure/judge/compose.yaml build smoke
docker compose -f infrastructure/judge/compose.yaml run --rm smoke
docker compose -f infrastructure/judge/compose.yaml run --rm smoke python smoke.py --interrupt
```

Lệnh chạy đầu kiểm tra 7 lượt. Lệnh có `--interrupt` chạy riêng hai lượt 1008 và 1009. [Container](../infrastructure/judge/compose.yaml) chạy với tài khoản thường, chỉ có mạng loopback, hệ thống tệp chỉ đọc và 128 MiB tạm tại `/tmp`. Giới hạn cho toàn container là 1 CPU, 512 MiB RAM và 64 tiến trình. Khóa xác thực sinh riêng mỗi lần khởi động máy chấm. Bộ thử chỉ dùng mã mẫu, không mở cổng ra máy chủ và không ghi vào PostgreSQL.

## Lưu ý khi tích hợp

- **Mất kết nối.** Khi rảnh, máy chấm kết nối lại sau khoảng 4 giây và xác thực lại. Khi đang chấm, lỗi [gửi kết quả](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/packet.py#L249-L256) làm máy chấm thoát với mã 1. Bộ thử khởi động tiến trình mới và thử lại đúng một lần. Trong ứng dụng, mỗi lượt có hạn 165 giây. Bridge chỉ nhận kết quả đúng mã phiên còn hạn và thử lại tối đa một lần khi có lỗi hệ thống.
- **Định danh.** Bộ thử dùng `submission-id` riêng cho từng lượt. Gói kết quả không mang phiên bản bộ test. KTDOJ liên kết mã lượt với bài nộp và bản chụp bộ test trong PostgreSQL.
- **Hủy và đóng phiên.** [Lệnh hủy](https://github.com/NguyenVinhHung2705/judge-server/blob/2375961747a412db42e63dc13a8010ba4df68e29/dmoj/packet.py#L288-L289) tác động lên lượt đang chạy. Bridge phải xác nhận đúng lượt và ngừng giao bài mới khi hủy. Có lần máy chấm ghi cảnh báo ép dừng tiến trình con bằng `SIGKILL` sau khi trả AB. Bộ thử đợi tiến trình con kết thúc và kiểm tra `ping` trước khi ngắt kết nối.

Ứng dụng web dùng [cấu hình demo](demo.md). Bài `aplusb` trên web có 8 test và tối đa 10 điểm. Bộ thử giao thức độc lập dùng 4 test và tối đa 100 điểm.
