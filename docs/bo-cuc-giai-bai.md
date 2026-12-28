# Bố cục giải bài và kiểm soát lỗi

Mở [Tổng hai số nguyên](http://127.0.0.1:8080/#/problem/aplusb). Khung trái chứa đề, gợi ý, lời giải, thảo luận và bài nộp. Hai khung phải dùng để viết mã, nhập dữ liệu và xem kết quả. Cách nhóm chức năng tham khảo [hướng dẫn thực hành của LeetCode](https://support.leetcode.com/hc/en-us/articles/360012016874-Start-your-Coding-Practice).

- Kéo đường phân cách để chỉnh kích thước. Chọn đường phân cách rồi dùng mũi tên để chỉnh từng bước, Home hoặc End để đến giới hạn.
- Kéo tên tab lên tab khác hoặc thả vào phần nội dung của khung đích. Nếu khung chỉ còn một tab, hai tab đổi chỗ.
- Trong **Bố cục**, chọn mẫu, đổi vị trí từng tab hoặc dùng nút lên và xuống. Chọn **Đặt lại bố cục** để khôi phục ba khung ban đầu. Thay đổi có hiệu lực ngay. **Xong** và Esc đóng bảng tùy chỉnh.
- Nhấn biểu tượng phóng to ở góc khung. Nhấn Esc để trở về. Từ thanh tab, dùng ←, →, Home, End hoặc danh sách xổ xuống.
- Dưới 800 px, tất cả tab dùng chung một khung. Việc đổi kích thước cửa sổ giữ nguyên cấu hình màn hình rộng.

## Thanh công cụ và đồng hồ cá nhân

Khi luyện tập, dùng các mũi tên cạnh **Kho bài tập** để chuyển bài hoặc chọn biểu tượng trộn để mở một bài ngẫu nhiên. **Chạy thử** và **Nộp bài** nằm trên thanh công cụ, kể cả khi phóng to một khung.

Nhấn đồng hồ trên thanh công cụ để chọn **Stopwatch** (bấm giờ từ 0) hoặc **Timer** (đếm ngược). Timer mặc định là 25 phút. Chọn nhanh 5, 15, 25 hoặc 45 phút, hoặc nhập giờ, phút, giây rồi nhấn **Bắt đầu đếm ngược**. Có thể tạm dừng, tiếp tục hoặc đặt lại. Khi hết giờ, trang hiện thông báo và giữ nguyên mã đang viết. Người dùng tự quyết định lúc nộp bài.

Đồng hồ lưu trong trình duyệt theo tài khoản, bài và phiên thi. Đồng hồ đang chạy vẫn tính thời gian khi chuyển tab, đóng trang hoặc tải lại. Chỉ đồng hồ của cuộc thi quyết định hạn nộp.

## Số người đang làm

Chấm xanh ở chân tab **Đề bài** cho biết số tài khoản đã đăng nhập đang mở bài, bao gồm chính bạn. Mỗi tài khoản chỉ được tính một lần trong cùng phạm vi. Luyện tập, từng cuộc thi và chế độ thi ảo được đếm riêng. Khách có thể xem số người luyện tập.

Trang cập nhật khoảng 8 giây một lần khi tab hiển thị. Tài khoản hết hiệu lực trong bộ đếm sau 25 giây kể từ lần cập nhật cuối. Dấu gạch ngang cho biết chưa lấy được số liệu.

## Gợi ý code và thụt dòng

Trong tab **Mã nguồn**, mở danh sách **Ngôn ngữ** để chọn C++, Python 3, C11, Java 17, Rust 2021 hoặc Pascal. **Mở tệp** tự chọn ngôn ngữ theo đuôi `.cpp`, `.py`, `.c`, `.java`, `.rs` hoặc `.pas`. Mỗi ngôn ngữ có bản nháp riêng. Dùng tệp UTF-8 tối đa 64 KiB.

C++ mặc định là C++17. Có thể chọn C++03, C++11, C++14, C++17, C++20 hoặc C++23 trong cùng danh sách. Đổi chuẩn giữ nguyên mã, snippet và thiết lập trình soạn thảo. Mở tệp `.cpp` khi đang viết C++ sẽ giữ chuẩn đang chọn. Chạy thử và nộp bài sử dụng đúng chuẩn đó. GCC 12 hỗ trợ một phần C++23, một số tính năng mới có thể chưa biên dịch được.

Java cần một lớp công khai chứa hàm `main`, chẳng hạn `public class Main`, và không khai báo `package`. Rust dùng thư viện chuẩn, biên dịch trực tiếp bằng `rustc` với phiên bản cú pháp 2021. Pascal dùng Free Pascal.

Thử gõ `std::` trong C++, `arr.` sau khi gán `arr = []` trong Python, `pri` trong C, `System.out.` trong Java, `Vec::` trong Rust hoặc `wri` trong Pascal. Trình soạn thảo gợi ý dựa trên mã trong trình duyệt và một số kiểu thông dụng. Với kiểu tự định nghĩa, biểu thức phức tạp hoặc mã chưa hoàn chỉnh, trình soạn thảo có thể chưa xác định được phương thức.

- Bấm **Ctrl + Space** để mở gợi ý thủ công, **↑** hoặc **↓** để di chuyển, **Enter** hoặc **Tab** để chèn và **Esc** để đóng.
- Gõ `for`, `if`, `readarr` hoặc `readints` rồi chọn mẫu. Dùng **Tab** và **Shift + Tab** để chuyển giữa các vị trí cần điền. Khi không có gợi ý hay mẫu đang hoạt động, hai phím này tăng hoặc giảm thụt dòng. **Ctrl + /** bật hoặc tắt bình luận.
- Chọn biểu tượng bánh răng hoặc **Spaces: 4** để chỉnh độ thụt từ 1 đến 8 dấu cách. Mặc định là 4. Có thể tắt gợi ý tự động, mô tả, đóng ngoặc hoặc thụt dòng tự động. Khi tắt gợi ý tự động, **Ctrl + Space** vẫn hoạt động.
- Mỗi tài khoản có cài đặt riêng theo ngôn ngữ trên trình duyệt này, dùng chung cho luyện tập và các lượt thi. Đổi độ thụt không định dạng lại bản nháp hoặc tệp đã mở.

## Snippet cá nhân

1. Đăng nhập và chọn ngôn ngữ ở tab **Mã nguồn**. Nhấn **Snippet** cạnh **Mở tệp**. Trên màn hình hẹp, nút này có biểu tượng `{}`.
2. Chọn **Tạo mới**, nhập từ khóa như `docnhanh`, dán đoạn mã vào **Nội dung snippet** rồi nhấn **Lưu snippet**.
3. Gõ `docnhanh` trong editor và nhấn **Enter**. Snippet cá nhân khớp chính xác sẽ đứng đầu danh sách. Nếu đã tắt gợi ý tự động, nhấn **Ctrl + Space** trước khi chọn.

Editor thay từ khóa bằng toàn bộ nội dung và giữ độ thụt của dòng đang viết cho các dòng tiếp theo. Các ký tự như `$` và dấu ngoặc được giữ nguyên. Dùng **Ctrl + Z** để hoàn tác. Gợi ý ẩn trong chuỗi và bình luận.

Để sửa hoặc xóa, mở **Snippet** và chọn từ khóa đã lưu. Danh sách dùng chung cho các bài trong cùng ngôn ngữ, lưu theo tài khoản trên trình duyệt hiện tại. Xóa dữ liệu trang sẽ xóa cả snippet.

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
| 18 | Tệp sai loại, lỗi mã hóa, quá dài hoặc ghi đè bản nháp | Kiểm tra .cpp, .py, .c, .java, .rs, .pas, UTF-8, tên tối đa 160 byte và nội dung tối đa 64 KiB. Hỏi trước khi thay bản đã sửa. | Edge / thủ công |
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
node frontend/test-editor.mjs
node frontend/test-solve.mjs
docker compose exec -T backend python manage.py test tests --noinput
```

Kịch bản trình duyệt dùng Edge và chặn các yêu cầu API để tránh tạo bài nộp tính điểm. Có thể chọn kênh Chromium đã cài bằng biến môi trường `BROWSER_CHANNEL`. Khi kiểm tra tích hợp, đăng nhập tài khoản demo, mở bài cộng hai số, dùng **Chạy thử** với `2 3` rồi đối chiếu đầu ra `5` và trạng thái RUN.

## Giới hạn còn lại

- Đã kiểm tra độ rộng 320–1366 px bằng Edge. Cần kiểm tra thêm Safari, Firefox, cảm ứng thật, bàn phím ảo và trình đọc màn hình.
- Lưu trữ cục bộ phụ thuộc trình duyệt. Xóa dữ liệu trang hoặc đóng khi chưa lưu có thể làm mất bản nháp. Hai cửa sổ ghi đúng cùng thời điểm vẫn có thể xung đột. Bố cục lưu theo lần chỉnh cuối.
- Đổi tab giữ nội dung đang viết. Tải lại trang có thể làm mất thảo luận chưa gửi, thay đổi trên ô mẫu, lịch sử hoàn tác và kết quả thử đang xem.
- Mã chống gửi trùng của trình soạn chỉ tồn tại trong lần mở trang hiện tại. Sau khi tải lại hoặc đổi cửa sổ, cần tra lịch sử nếu chưa biết máy chủ đã nhận bài hay chưa.
