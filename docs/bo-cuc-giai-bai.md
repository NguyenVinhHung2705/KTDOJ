# Bố cục giải bài và kiểm soát lỗi

Mở [Tổng hai số nguyên](http://127.0.0.1:8080/#/problem/aplusb). Khung trái chứa đề, gợi ý, lời giải, thảo luận và bài nộp. Hai khung phải dùng để viết mã, nhập dữ liệu và xem kết quả. Cách nhóm chức năng tham khảo [hướng dẫn thực hành của LeetCode](https://support.leetcode.com/hc/en-us/articles/360012016874-Start-your-Coding-Practice).

- Kéo đường phân cách để chỉnh kích thước. Chọn đường phân cách rồi dùng mũi tên để chỉnh từng bước, Home hoặc End để đến giới hạn.
- Kéo tên tab lên tab khác hoặc thả vào phần nội dung của khung đích. Nếu khung chỉ còn một tab, hai tab đổi chỗ.
- Trong **Bố cục**, chọn mẫu, đổi vị trí từng tab hoặc dùng nút lên và xuống. Chọn **Đặt lại bố cục** để khôi phục ba khung ban đầu. Thay đổi có hiệu lực ngay. **Xong** và Esc đóng bảng tùy chỉnh.
- Nhấn biểu tượng phóng to ở góc khung. Nhấn Esc để trở về. Từ thanh tab, dùng ←, →, Home, End hoặc danh sách xổ xuống.
- Dưới 800 px, tất cả tab dùng chung một khung. Việc đổi kích thước cửa sổ giữ nguyên cấu hình màn hình rộng.

## Test tự nhập

1. Trong **Dữ liệu thử**, nhấn **+** để thêm test hoặc **Nhân bản test** để lấy dữ liệu của test đang chọn. Có thể tạo tối đa 10 test bên cạnh các mẫu của đề.
2. Nhập đầu vào. Nếu đã biết kết quả, bật **Đầu ra mong đợi** và điền giá trị cần đối chiếu. Mỗi ô tối đa 16 KiB. Một ô đầu vào trống vẫn là một test hợp lệ.
3. **Chạy thử** chạy test đang chọn. **Chạy tất cả** chạy lần lượt các mẫu và các test tự nhập với bản mã tại thời điểm bấm. Mỗi test dùng một lượt trong hạn mức gửi. **Dừng** bỏ qua các test chưa gửi sau lượt hiện tại.
4. Trong **Kết quả**, chọn từng test để xem đầu ra và tài nguyên. Trình duyệt so sánh văn bản sau khi chuẩn hóa xuống dòng và bỏ qua một dấu xuống dòng ở cuối. Những khoảng trắng khác vẫn có ý nghĩa. Kết quả đối chiếu chỉ dùng để tự kiểm tra.
5. Dùng biểu tượng thùng rác để xóa test tự nhập. Các mẫu gốc có nút khôi phục. Test tự nhập của tài khoản đã đăng nhập được lưu trong phiên thẻ trình duyệt theo bài và lượt thi. Đầu ra mong đợi chỉ dùng trên trình duyệt.

**Ví dụ.** Với bài cộng hai số, thêm test `11 -6` và kỳ vọng `5`. Nhân bản rồi sửa thành `-10 1` và kỳ vọng `-8`. Nếu mã tính tổng đúng, test đầu khớp và test sau báo khác kỳ vọng vì đầu ra là `-9`.

## Rủi ro và cách xử lý

Các dòng dưới đây ghi những tình huống đã nhận diện. Cột cuối chỉ cách kiểm tra. **Edge** là ca tự động với API giả lập, **Django** là kiểm thử máy chủ, **Docker** là lần chạy trên máy chấm cục bộ. **Thủ công** là bước nên kiểm tra khi nghiệm thu, chưa có ca tự động riêng.

| Mã | Tình huống | Biện pháp và kết quả mong đợi | Kiểm tra |
|---|---|---|---|
| 01 | Kéo sát mép làm mất khung | Giới hạn độ rộng và chiều cao theo kích thước thực. Khung còn chỗ để chuyển tab và cuộn. | Edge |
| 02 | Thả chuột ngoài thanh kéo, thao tác bị ngắt | Thanh kéo giữ con trỏ. Hủy thao tác trả về kích thước đầu. Chỉ ghi kích thước khi kết thúc. | Thủ công |
| 03 | Kéo tab cuối khỏi khung | Đổi với tab đích để luôn còn ba nhóm có nội dung. | Edge |
| 04 | Thả tab vào vùng soạn mã | Đổi vị trí trong lưới, giữ nguyên văn bản và lịch sử hoàn tác. | Edge |
| 05 | Thả nhầm tệp vào trang | Chặn thả tệp trong vùng làm bài và hướng dẫn dùng **Mở tệp**. | Thủ công |
| 06 | Đổi bố cục làm mất nội dung hoặc vị trí đọc | Mỗi tab giữ khung nội dung riêng. Kiểm tra cả đoạn thảo luận đang viết và thao tác hoàn tác. | Edge |
| 07 | Phóng to che các khung còn lại | Nút khôi phục và Esc đưa về các khung. Khi chạy thử, mở khung kết quả nếu bị che. | Edge / thủ công |
| 08 | Quá nhiều tab, tên bị khuất | Thanh tab cuộn ngang, tự đưa tab đang dùng vào tầm nhìn, có danh sách chuyển nhanh. | Edge |
| 09 | Không dùng chuột hoặc khó kéo chính xác | Dùng phím điều hướng, bộ chọn vị trí và nút đổi thứ tự trong **Bố cục**. | Edge |
| 10 | Thu cửa sổ, xoay màn hình, tràn chiều ngang | Dùng một khung ở màn hình hẹp, cuộn riêng từng vùng, khôi phục lưới khi đủ rộng. | Edge |
| 11 | Cấu hình lưu bị sai kiểu, thiếu hoặc lặp tab | Kiểm tra tên mẫu, tỷ lệ và tập tab được phép. Dữ liệu sai trở về bố cục ban đầu. | Edge |
| 12 | Muốn bỏ tùy chỉnh nhưng giữ mã | Đặt lại bố cục chỉ thay vị trí và kích thước. | Edge |
| 13 | Trình duyệt chặn lưu hoặc hết dung lượng | Tiếp tục làm việc trong bộ nhớ, hiện cảnh báo. Sao chép mã trước khi rời trang. | Edge |
| 14 | Hai cửa sổ sửa cùng bản nháp | So sánh phiên bản đang lưu trước khi ghi. Cảnh báo thay đổi từ cửa sổ khác và yêu cầu xác nhận khi ghi đè. | Edge |
| 15 | Lẫn mã giữa tài khoản, bài, ngôn ngữ hoặc lượt thi | Chia khóa lưu theo từng phạm vi. Đổi ngôn ngữ có xác nhận khi đã sửa mã. | Edge |
| 16 | Đổi tài khoản ở cửa sổ khác ngay trước lúc gửi | Máy chủ đối chiếu tài khoản mở bản soạn với phiên hiện tại. Nếu khác, trả 409 và không tạo lượt. | Django |
| 17 | Khách truy cập hoặc ngôn ngữ tạm dừng | Khách chỉ đọc và được mời đăng nhập. Khi không có ngôn ngữ, khóa thao tác gửi. Máy chủ kiểm tra lại khi nhận. | Edge |
| 18 | Tệp sai loại, lỗi mã hóa, quá dài hoặc ghi đè bản nháp | Kiểm tra .cpp, .py, UTF-8, tên tối đa 160 byte và nội dung tối đa 64 KiB. Hỏi trước khi thay bản đã sửa. | Edge / thủ công |
| 19 | Mã rỗng, có ký tự NUL hoặc quá 64 KiB | Khóa chạy và nộp, chỉ đường đến tab cần sửa. Máy chủ kiểm tra lại. | Thủ công |
| 20 | Đầu vào vượt 16 KiB, có ký tự nhiều byte | Tính theo byte UTF-8, khóa chạy thử khi vượt trần. Nộp chính thức bỏ qua đầu vào thử. | Edge |
| 21 | Đổi mẫu làm mất dữ liệu tự nhập | Tách từng mẫu và ô tự nhập. Ô tự nhập hợp lệ của người đăng nhập được giữ trong phiên thẻ trình duyệt nếu có thể. | Edge |
| 22 | Nhầm đáp án mẫu với kết quả tự nhập | Chỉ hiện đáp án mẫu khi chạy đúng dữ liệu của mẫu đó. Gắn nhãn riêng cho đầu ra mong đợi do người dùng nhập. Chạy thử không mang kết luận AC. | Edge / Docker |
| 23 | Thay mã hoặc đầu vào sau khi bấm chạy | Giữ bản đã gửi, cảnh báo kết quả cũ khi mã, ngôn ngữ hoặc đầu vào khác. | Edge / Docker |
| 24 | Bấm hai lần hoặc thử lại sau lỗi | Khóa yêu cầu đang gửi. Dùng lại mã yêu cầu nếu thử lại cùng nội dung sau lỗi trong cùng trang. Máy chủ trả mã lượt cũ nếu đã nhận. | Edge / Django |
| 25 | Mất mạng, quá thời gian chờ, máy chấm bận | Giữ bản soạn, báo lỗi. Kiểm tra lịch sử trước khi tạo yêu cầu mới. Gửi có ngưỡng chờ 25 giây trên trình duyệt hỗ trợ. | Edge / thủ công |
| 26 | Lỗi tải kết quả sau khi đã nhận mã lượt | **Thử tải lại** đọc lại chính lượt đó, không gửi lại chương trình. | Edge |
| 27 | Chuyển trang khi đang nộp | Phản hồi muộn không tự chuyển hướng khỏi trang mới. Bài đã nhận vẫn có thể được chấm. | Edge |
| 28 | Mở lại bố cục luyện tập trong lúc thi | Tách cấu hình theo trạng thái khóa, loại tab bị cấm, chặn chạy và nộp từ đường dẫn luyện tập đang bị khóa. | Edge |
| 29 | Nộp nhầm phiên hoặc gửi kèm dữ liệu thử | Nút nộp thi hiển thị riêng. Gửi đúng mã lượt thi, trường đầu vào thử để trống. | Edge |
| 30 | Kết quả đang đóng băng | Hiện trạng thái đóng băng, không hiển thị đầu ra hoặc điểm của lượt bị đóng băng. | Edge |
| 31 | Sao chép bị trình duyệt từ chối | Hiện nội dung để sao chép thủ công. | Thủ công |
| 32 | Dữ liệu quá dài, không có mẫu hoặc không có đầu ra | Cuộn riêng nội dung dài, luôn có ô tự nhập và thông báo khi đầu ra trống. | Thủ công |
| 33 | Gửi dở nhóm mới phát hiện dữ liệu quá dài | Kiểm tra tất cả trước khi gửi, mở test lỗi đầu tiên. | Edge |
| 34 | Gửi hàng loạt khi người dùng đã dừng | Xử lý tuần tự và dừng trước lượt kế tiếp. Lỗi gửi, lỗi tải kết quả, lỗi biên dịch, lỗi hệ thống hoặc đóng băng cũng dừng nhóm. | Edge / thủ công |
| 35 | Kết quả bị gán nhầm sau khi nhân bản, sửa hoặc xóa test | Giữ mã test và dữ liệu lúc gửi. Báo kết quả cũ nếu nội dung hoặc kỳ vọng thay đổi. | Edge / Docker |

## Kiểm tra lại

Từ thư mục gốc, sau khi cài phụ thuộc frontend và khởi động Docker, chạy các lệnh sau.

```sh
npm --prefix frontend run build
node frontend/test-solve.mjs
docker compose exec -T backend python manage.py test tests --noinput
```

Kịch bản trình duyệt dùng Edge và chặn các yêu cầu API để tránh tạo bài nộp tính điểm. Có thể chọn kênh Chromium đã cài bằng biến môi trường `BROWSER_CHANNEL`. Khi kiểm tra tích hợp, đăng nhập tài khoản demo, mở bài cộng hai số, dùng **Chạy thử** với `2 3` rồi đối chiếu đầu ra `5` và trạng thái RUN.

## Giới hạn còn lại

- Đã kiểm tra độ rộng 320–1366 px bằng Edge. Cần kiểm tra thêm Safari, Firefox, cảm ứng thật, bàn phím ảo và trình đọc màn hình.
- Lưu trữ cục bộ phụ thuộc trình duyệt. Xóa dữ liệu trang hoặc đóng khi chưa lưu có thể làm mất bản nháp. Hai cửa sổ ghi đúng cùng thời điểm vẫn có thể xung đột. Bố cục lưu theo lần chỉnh cuối.
- Đổi tab giữ nội dung đang viết. Tải lại trang có thể làm mất thảo luận chưa gửi, thay đổi trên ô mẫu, lịch sử hoàn tác và kết quả thử đang xem.
- Mã chống gửi trùng của trình soạn chỉ tồn tại trong lần mở trang hiện tại. Sau khi tải lại hoặc đổi cửa sổ, cần tra lịch sử nếu chưa biết máy chủ đã nhận bài hay chưa.
