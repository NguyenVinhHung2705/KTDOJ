# Đặc tả chức năng hệ thống luyện tập thuật toán

Giao diện KTDOJ dùng shadcn/ui, hỗ trợ sáng, tối và theo hệ thống. Ctrl+K hoặc ⌘K mở tìm kiếm trang, bài tập, cuộc thi công khai và người dùng. Khu vực [quản trị React](docs/quan-tri.md) dùng thanh bên thu gọn, phân biệt User và Admin, giữ quyền nghiệp vụ theo tài khoản và nhóm.

## 1. Giới thiệu

Để đối chiếu 70 ca sử dụng với bản chạy cục bộ, xem [kiến trúc](docs/architecture.md), [hướng dẫn quản trị](docs/quan-tri.md) và [kịch bản nghiệm thu](docs/demo.md). Bản demo có thêm tài liệu do quản trị viên chia sẻ, ảnh đại diện, bảng người dùng và thi riêng qua liên kết. Các mục bổ sung này giữ nguyên mã UC và tiêu chí gốc.

Hệ thống phục vụ sinh viên học cấu trúc dữ liệu và giải thuật, người mới luyện thuật toán, cùng sinh viên/đội luyện ICPC. Giá trị dự kiến là kết hợp luyện bài, quan sát thực thi và theo dõi học tập. Nhu cầu thực tế và đơn vị sử dụng vẫn cần khảo sát (C-01); chưa coi đây là kết quả đã kiểm chứng.

Giữ bảy phân hệ và đủ 70 use case. Luyện tập, chấm, thi, xếp hạng và quản trị tham chiếu VNOJ; trực quan hóa và lộ trình cá nhân là phần phát triển riêng. Chỉ dùng ba thể thức ICPC, IOI và VNOJ. Organizations, blog, ticket hỗ trợ nằm ngoài phạm vi.

Chưa phê duyệt lựa chọn một điểm nhấn, chỉ dùng Python hoặc thu hẹp thành MVP theo báo cáo. Vì vậy không tự cắt chức năng, áp dụng MoSCoW hay chọn mô hình học. Các phần chưa đủ căn cứ được ghi tại C-01–C-12, kèm điều kiện mở triển khai/nghiệm thu.

UC là mã ca sử dụng, BR là quy tắc nghiệp vụ, NT là tiêu chí nghiệm thu, NFR là yêu cầu phi chức năng. Dữ liệu và ngoại lệ dùng chung theo mục 3; bảng đối chiếu tại mục 7 bảo toàn truy vết.

**Thuật ngữ:** verdict — kết quả chấm; Judge — dịch vụ chấm; sandbox — môi trường cách ly; trace — bản ghi thực thi; checker — bộ kiểm tra đầu ra; batch — nhóm test; Rating — điểm thi đấu; PP — điểm luyện tập; Virtual Contest — phiên thi lại.

## 2. Tác nhân và ma trận quyền

Hai vai trò tài khoản là người dùng và quản trị viên. Các tác nhân trong bảng mô tả nhiệm vụ của từng người hoặc dịch vụ trong mỗi ca sử dụng.

| Mã | Tác nhân | Phạm vi |
| --- | --- | --- |
| A-KH | Khách | Xem tài nguyên công khai, đăng ký/đăng nhập/khôi phục tài khoản |
| A-NH | Người học | Quản lý hồ sơ riêng, chạy/nộp bài, thi, trực quan hóa, học theo lộ trình |
| A-DT | Đội trưởng | Quyền người học; tạo, quản lý và đăng ký đội của mình |
| A-TV | Thành viên đội | Xác nhận tham gia và nộp bài cho đội theo điều lệ |
| A-BS | Người biên soạn | Quản lý bài, ca kiểm thử, cuộc thi và nội dung được phân công |
| A-QT | Quản trị viên | Quản lý tài khoản, quyền, nội dung và cấu hình theo quyền được cấp |
| A-VH | Người vận hành Judge | Giám sát máy chấm, hàng đợi và chấm lại theo quyền được cấp |
| A-JD | Judge — tác nhân phụ | Nhận công việc hợp lệ, trả trạng thái và kết quả thực thi |
| A-TB | Dịch vụ thông báo — tác nhân phụ | Gửi liên kết/mã khôi phục qua kênh được cấu hình |

A-DT/A-TV là vai trò theo từng đội. Các vai trò có thể đồng thời được gán cho một tài khoản; quyền người học không tự suy ra từ quyền vận hành. Tác giả là A-BS hoặc tài khoản được cấp quyền riêng trên bài. A-VH có thể được gán cho A-QT. Mọi đường đọc, tải, diff và xuất dùng cùng quyết định quyền BR-19.

| Tài nguyên/thao tác | Khách | Người học | Đội trưởng/thành viên | Biên soạn | Quản trị/vận hành |
| --- | --- | --- | --- | --- | --- |
| Nội dung, danh sách bài nộp và trạng thái máy chấm công khai | Xem | Xem | Xem | Xem | Xem |
| Hồ sơ riêng | Không | Của mình | Của mình | Chỉ trường được cấp quyền | Chỉ trường được cấp quyền |
| Mã nguồn bài nộp | Không | Của mình; mã khác theo BR-19 | Mã đội theo điều lệ và BR-19 | Theo phân công và quyền đọc code | Theo quyền đọc code được cấp |
| Chạy/nộp bài | Không | Theo quyền truy cập | Cho đội đã đăng ký theo điều lệ | Như người học nếu được phép | Như người học nếu được phép |
| Quản lý đội | Không | Tạo đội | Trưởng đội quản lý; thành viên xác nhận/rời theo luật | Không mặc định | Theo quyền quản trị |
| Dữ liệu test đã công bố | Theo chế độ công bố | Theo BR-19 | Theo BR-19 và điều lệ | Theo BR-19 | Theo quyền được cấp |
| Bài nháp, test chưa công bố, checker và cấu hình nội bộ | Không | Không, trừ quyền tác giả được cấp riêng | Không mặc định có quyền | Trong phạm vi phân công | Trong phạm vi được cấp |
| Kết quả test/nhóm và phản hồi checker | Chỉ phần đã công khai | Theo BR-19 | Theo BR-19 và điều lệ | Theo phân công | Theo quyền được cấp |
| Phân quyền/vận hành Judge | Không | Không | Không | Không mặc định | Theo quyền chuyên biệt |

## 3. Quy tắc nghiệp vụ dùng chung

| Mã | Quy tắc |
| --- | --- |
| BR-01 | Kiểm tra danh tính, quyền và phạm vi tài nguyên tại mọi thao tác. Chưa đăng nhập thì yêu cầu đăng nhập; không có quyền truy cập thì từ chối và không trả dữ liệu hạn chế. |
| BR-02 | Dữ liệu sai không được ghi một phần. Báo lỗi theo trường/thao tác; giữ nội dung nhập không nhạy cảm. Lỗi hệ thống có mã tra cứu, không lộ bí mật. |
| BR-03 | Bản nộp đã nhận có mã, người/đội gửi, ngữ cảnh, giờ nhận máy chủ, payload bất biến và manifest theo mục 3.6. Tệp nộp giữ nguyên nội dung/định dạng gốc, không chỉ lưu code đọc được. Trả mã nhận sau khi lưu bền vững; đưa hàng đợi lỗi không làm mất bản đã nhận. |
| BR-04 | QU → P → G → D; CE, IE, AB là nhánh kết thúc riêng. Mỗi lượt chấm có mã và cấu hình riêng, không dùng trạng thái lượt mới để xóa kết quả hiện hành. QU/P/G không có verdict cuối. Quy tắc retry và kết quả muộn theo mục 3.6. [V05] |
| BR-05 | Chạy thử không ghi nhận AC/điểm. Kết quả chấm hiện hành là căn cứ thành tích; bài phân biệt đã AC chỉ đếm một lần trong cùng phạm vi. |
| BR-06 | Mọi biên dịch, chạy thử/nộp, checker, lời giải tham chiếu, generator nếu dùng, tạo trace và kiểm chứng gói nhập tuân hồ sơ thực thi mục 3.6. Thiếu cấu hình an toàn thì từ chối thực thi; không dùng giới hạn không xác định. Trần cụ thể chờ C-02/C-10. |
| BR-07 | Tách quyền xem mã nguồn, dữ liệu test, kết quả test và phản hồi checker. Test chưa công bố không được lộ qua lỗi hoặc tệp tải về. Quyền công bố theo BR-19; bí mật máy chấm luôn được bảo vệ. [V07] |
| BR-08 | Chấm lại/tính lại tạo thế hệ kết quả mới. Giữ thế hệ hợp lệ cũ trong khi xử lý hoặc lỗi; chỉ công bố một bộ phụ thuộc nhất quán. PP, điểm thi, chuỗi Rating, thống kê và tiến độ dùng cùng thế hệ; lịch sử vẫn truy nguyên được. Quy tắc mục 3.6/3.7. |
| BR-09 | Giờ hợp lệ theo ngữ cảnh: thi thật dùng [bắt đầu contest, kết thúc contest); thi ảo dùng [bắt đầu phiên, kết thúc phiên). Luyện tập dùng quyền truy cập bài, không áp hạn thi thật. Giờ nhận máy chủ là mốc xét hạn; bài nhận đúng hạn vẫn chấm sau hết giờ. Bài đội ghi cả đội, snapshot đội hình và người gửi. |
| BR-10 | Mỗi cuộc thi chọn thể thức tại mục 3.4 và công bố tham số, hạn nộp, quyền xem kết quả, thời điểm đóng băng bảng điểm. Không đổi luật trong lúc thi; sửa sai phải có lịch sử và thông báo. C-03 chỉ còn các tham số tổ chức cụ thể. |
| BR-11 | Snapshot đội dự thi chốt khi bắt đầu; mọi người gửi phải thuộc snapshot và được phép nộp. Thay đổi đội hiện tại không sửa đội hình lịch sử. Quy mô, chuyển đội trưởng, rời/giải thể đội và thành viên tham gia nhiều đội còn C-03; không mở thao tác chưa có chính sách. |
| BR-12 | Virtual Contest có phiên, đồng hồ, bài nộp và bảng điểm riêng; không sửa kết quả/Rating chính thức. Điều kiện tham gia chờ C-04. |
| BR-13 | Trace gắn manifest code/đầu vào/runtime và hợp đồng mục 3.8. Previous và breakpoint điều khiển bản phát lại, không chạy ngược hoặc tạm dừng tiến trình thật. Chưa chốt phạm vi/ngữ nghĩa sự kiện C-08 thì chưa bật tạo trace; không giả lập kết quả cho cấu trúc chưa hỗ trợ. |
| BR-14 | Đánh giá/lộ trình gắn phiên bản bộ bài, tiêu chí, thuật toán và kết quả đầu vào. Tiến độ/năng lực là dữ liệu dẫn xuất phải tính lại khi chấm lại; xác nhận người học chỉ quyết định thay kế hoạch, không giữ kết quả đã sai. Mô hình thiếu hoặc chưa được duyệt thì hiển thị chưa cấu hình/chưa đủ dữ liệu, không gán năng lực 0 hoặc tự sinh gợi ý. |
| BR-15 | Rating cá nhân dùng thuật toán tại mục 3.5, chỉ áp dụng cho cuộc thi được đánh dấu tính Rating. Lưu phiên bản mô hình và kết quả trước/sau. Đội xếp hạng theo kết quả thi; không tự cộng Rating các thành viên thành Rating đội. [V10] |
| BR-16 | Nhật ký ghi thay đổi quyền, ca kiểm thử, cấu hình, chấm lại, điểm và nội dung quan trọng: người, thời gian, đối tượng, thay đổi. Không ghi mật khẩu/token. |
| BR-17 | Nháp, Công khai, Lưu trữ là trạng thái nội dung; phiên bản đã dùng không bị sửa đè. Đổi mức công bố là sự kiện tính lại PP/phạm vi thống kê và quyền đọc; không xóa lịch sử riêng có quyền xem. Dữ liệu từng được tải khi công khai không thể bảo đảm thu hồi khỏi thiết bị bên ngoài. |
| BR-18 | Mỗi bài có điểm tối đa, chế độ điểm từng phần, test/nhóm test và checker. Điểm, verdict và trạng thái giải phải được hiển thị riêng theo mục 3.3. [V04], [V05], [V06] |
| BR-19 | Quyết định quyền dùng chung: xác thực/trạng thái tài khoản → quyền tài nguyên và ngữ cảnh contest → quyền chuyên biệt theo phân công → chế độ công bố. Quyền đọc code của owner/người được cấp và các chế độ solved/đăng nhập công khai/kế thừa phải tôn trọng hạn chế contest; ngoại lệ quản trị chỉ khi được cấp rõ. Dữ liệu test đã công bố khác test còn ẩn; kết quả test/nhóm/tổng và feedback có cấu hình độc lập. Mọi truy cập kiểm tra lại quyền hiện tại, kể cả sau thu hồi. [V05], [V07] |
| BR-20 | PP chọn điểm tốt nhất mỗi bài hiện công khai, mỗi bài một lần. N là số bài phân biệt AC trong cùng tập công khai. Đổi điểm, verdict hoặc mức công bố phải tính lại cả tổng trọng số và N; bài riêng vẫn giữ lịch sử nhưng không đóng góp PP công khai. Không dùng PP như thước đo năng lực theo chủ đề. [V08], [V09] |
| BR-21 | Freeze chỉ hạn chế bộ dữ liệu công bố, không dừng chấm. Trang bảng điểm, danh sách bài nộp, chi tiết, thông báo, API và bản xuất cùng tuân hạn chế. Thời điểm mở và quyền xem kết quả đầy đủ phải được công bố trước thi. Người dùng thấy bản cũ có nhãn đang cập nhật khi tính lại, không thấy bộ số liệu trộn thế hệ. [V11], [V13] |
| BR-22 | Giới hạn thời gian/bộ nhớ được cấu hình theo bài và có thể ghi đè theo ngôn ngữ. Loại nộp gồm mã nguồn hoặc tệp theo runtime; hỗ trợ stdin/stdout và tệp vào/ra theo bài. Thông số triển khai xác định tại C-02. [V07], [V14], [V15] |

### 3.1. Trạng thái và kết quả chấm

| Mã | Ý nghĩa | Ghi chú |
| --- | --- | --- |
| QU / P / G | Chờ / Chuẩn bị / Đang chấm | Chưa có kết quả cuối |
| D | Hoàn tất chấm | Đọc verdict và điểm riêng |
| AC | Được chấp nhận | Đạt trọn bộ kiểm tra của bài |
| PAC | Được chấp nhận một phần | Giữ phần điểm checker cho phép |
| WA | Đầu ra sai | Có thể vẫn có điểm từ các test khác |
| TLE / MLE | Quá thời gian / Quá bộ nhớ | Hiển thị giới hạn áp dụng |
| RTE / IR | Lỗi thực thi / Giá trị trả về không hợp lệ | Giữ hai mã riêng |
| OLE | Quá giới hạn đầu ra | Không tải toàn bộ đầu ra vượt giới hạn |
| CE | Lỗi biên dịch | Không chạy test |
| IE | Lỗi nội bộ của hệ thống chấm | Không coi là người học làm sai |
| SC | Bỏ qua do cơ chế dừng sớm | Không hiển thị như test đã chạy thành công |
| AB | Lượt chấm bị hủy | Không coi là đã giải bài |

Nguồn: FAQ [V01] và danh mục trạng thái/kết quả trong mã nguồn [V05].

### 3.2. Trạng thái và chuyển trạng thái

Mọi thay đổi lưu người/thời điểm/lý do nếu là thao tác quản trị. Thao tác lặp không tạo tác động lần hai; đổi trạng thái trái điều kiện bị từ chối.

| Đối tượng | Luồng và điều kiện |
| --- | --- |
| Tài khoản | Hoạt động ↔ Bị khóa; xác minh nếu được chọn tại C-09. Khóa chặn yêu cầu mới/phiên cũ; không xóa bài đã nhận hoặc lịch sử. Ảnh hưởng tư cách cuộc thi theo điều lệ C-03, không tự đổi verdict. |
| Đăng ký thi | Chờ duyệt → Chấp nhận/Từ chối; nếu không cần duyệt thì Chấp nhận trực tiếp. Chỉ bản Chấp nhận cấp quyền thi; thay đổi sau bắt đầu cần lý do, snapshot và xử lý kết quả theo điều lệ. |
| Lời mời đội | Chờ phản hồi → Chấp nhận/Từ chối/Thu hồi; kiểm tra số thành viên và khóa đội hình tại lúc ghi nhận. Hạn mời nếu áp dụng chờ C-03. |
| Bài/nội dung/mô phỏng | Nháp → Công khai → Lưu trữ; khôi phục dùng phiên bản có kiểm chứng và quyền công bố. Nội dung đang được tham chiếu không bị xóa vật lý làm mất lịch sử. |
| Đề xuất bài/nhãn | Chờ duyệt → Cần bổ sung/Chấp nhận/Từ chối. Người gửi sửa bản của mình ở trạng thái Cần bổ sung rồi gửi lại; bản công khai chỉ thay sau duyệt. |
| Bình luận | Chờ duyệt/Công khai theo C-09; người có quyền có thể Ẩn hoặc Khôi phục trạng thái công bố, có nhật ký. Nội dung ẩn không lộ qua chi tiết/luồng trả lời. |
| Cuộc thi | Nháp → Mở đăng ký → Chờ bắt đầu → Đang diễn ra → Kết thúc → Chốt kết quả; nhánh Hủy bắt buộc lý do. Kết thúc chưa đồng nghĩa đã chốt. Hủy/sửa kỳ đã rated cần chính sách C-06 và tái tính trước công bố. |
| Đánh giá | Chưa bắt đầu → Đang làm → Chờ kết quả → Hoàn tất; nhánh Hết hạn theo C-07. Chưa có policy hết hạn/retake thì không mở phiên có các chế độ đó. |
| Trace | Chờ tạo → Đang tạo → Sẵn sàng/Không đầy đủ/Lỗi; bản bị cắt chỉ xem các bước hợp lệ. Play/Pause/Next/Previous/breakpoint dùng cùng con trỏ phát. |
| Lộ trình | Chưa bắt đầu → Đang học → Hoàn thành theo C-07. Chấm lại có thể làm mất điều kiện hoàn thành; kế hoạch cũ vẫn được lưu, việc mở tiếp nội dung phải kiểm tra lại tiên quyết. |
| Đợt chấm/tái tính | Chờ → Đang xử lý → Sẵn sàng công bố → Đã công bố; có nhánh Lỗi/Hủy. Bản lỗi không thay thế kết quả hiện hành; cấu hình retry/hủy theo mục 3.6. |

### 3.3. Chấm test và tính điểm bài nộp

Áp dụng hành vi tham chiếu từ bộ tổng hợp kết quả [V06]:

Trước công bố, C-05 phải xác định mã test/nhóm, thang điểm hữu hạn không âm, điểm tối đa dương, trọng số, thứ tự và điều kiện phụ thuộc/dừng sớm. Điểm đạt phải trong [0, tối đa]. Nhóm rỗng, tổng tối đa 0, điểm NaN/vô hạn, liên kết không tồn tại hoặc thang điểm nhóm chưa được diễn giải phải bị từ chối. Không coi gói nhập thành công là bộ chấm hợp lệ.

Min/max bên dưới là quy tắc trên điểm thô, không tự chuẩn hóa mỗi test về cùng thang. Nếu các test một batch có thang khác nhau, người biên soạn phải cung cấp cách diễn giải được kiểm chứng tại C-05; chưa có thì không cho kích hoạt. Nhóm/test bị bỏ qua phải ghi SC và lý do; không gán AC/điểm đầy đủ cho phần chưa chạy.

- Test độc lập cộng điểm đạt và điểm tối đa. Với mỗi batch, lấy điểm đạt nhỏ nhất và điểm tối đa lớn nhất của các test trong nhóm, rồi cộng các nhóm.
- Điểm bài nộp = `round(điểm test đạt / tổng điểm test × điểm tối đa của bài, 3)`. Nếu bài không cho điểm phần, kết quả chưa đủ điểm tối đa nhận 0. Tổng điểm test bằng 0 phải bị phát hiện khi kiểm tra bộ test; không chia cho 0.
- Verdict tổng hợp chọn mức cao nhất trong thứ tự tăng: `SC < AC < PAC < WA < MLE < TLE < IR < RTE < OLE`. CE, IE và AB là nhánh kết thúc riêng. Trong một test có nhiều cờ lỗi, thứ tự ưu tiên giải mã là `TLE → MLE → OLE → RTE → IR → WA → SC`, sau đó mới xét PAC/AC.
- Thời gian hiển thị là thời gian lớn nhất của một test, bộ nhớ là mức lớn nhất. Không dùng tổng thời gian các test làm thời gian chạy hiển thị.
- Checker có thể là bộ kiểm tra dựng sẵn hoặc chương trình tùy chỉnh cho nhiều đáp án đúng/điểm phần. Phải kiểm chứng checker trước khi công bố bài. [V04]

Ví dụ: hai batch tối đa 40 và 60 điểm; lượt nộp đạt 40 và 0 thì nhận 40/100 nếu cho điểm phần. Verdict có thể là WA hoặc TLE; không đổi thành AC chỉ vì đã có điểm.

### 3.4. Điểm và thứ hạng cuộc thi

Các thể thức dưới đây được xác nhận trong mã nguồn tham chiếu, không khẳng định mọi thể thức đều đang mở trên website.

| Thể thức | Cách tính | Phá hòa và tham số |
| --- | --- | --- |
| ICPC | Lấy điểm cao nhất mỗi bài; cấu hình mỗi bài 1 điểm, không điểm phần để tính số bài đúng | Điểm giảm dần; tổng phút đạt điểm tốt nhất + phạt tăng dần; tiếp theo là thời điểm đạt điểm cuối cùng. Phạt mặc định 20 phút/lần trước mốc đạt điểm tốt nhất; loại CE, IE và lượt chưa có verdict. Bài 0 điểm không cộng thời gian/phạt vào tổng. [V11] |
| IOI | Cộng điểm tốt nhất của từng batch qua các lần nộp | Mặc định đồng hạng nếu cùng điểm; tùy chọn xét tổng thời gian đạt điểm của các bài. [V12] |
| VNOJ | Cộng điểm bài nộp tốt nhất của mỗi bài | Phạt mặc định 5 phút/lần trước mốc đạt điểm tốt nhất, loại CE/IE; dùng tổng thời gian hoặc lần đạt điểm cuối theo tùy chọn LSO, sau đó là thời điểm đạt điểm cuối. [V13] |

Ví dụ ICPC với phạt 20 phút: A AC phút 30 sau hai WA, B AC phút 50 ngay lần đầu → 2 bài, 120 phút. Nếu cùng số bài và tổng phạt thì xét mốc AC cuối; bằng toàn bộ khóa mới đồng hạng. IOI: hai lượt đạt batch `[40,0]` và `[0,60]` cho tổng 100, dù chưa có lượt nào đạt 100.

Thời điểm bắt đầu thi ảo lấy theo phiên; bài thi thật dùng giờ cuộc thi. ICPC/VNOJ có cấu hình đóng băng bảng điểm. Điều lệ phải nêu thể thức, đơn vị thời gian, độ chính xác điểm và các tùy chọn trước khi thi.

**Điều kiện tích hợp điểm:** điểm một lần nộp trong contest được chuẩn hóa theo điểm tối đa bài contest; điểm phần chỉ áp dụng khi cả bài và cấu hình bài contest cho phép [V05]. Riêng IOI lấy điểm batch qua nhiều lượt: C-05 phải xác định ánh xạ thang điểm thô sang điểm bài contest và cách biểu diễn test không batch. Không mở cuộc thi IOI khi ánh xạ chưa có/không được kiểm chứng; không ngầm coi raw total 10 là tổng điểm contest 100.

**AB/SC:** AB không phải một kết luận chương trình sai; lưu người/lý do hủy. SC là test bị bỏ qua, không chứng minh một lần làm sai độc lập. C-03 phải chốt trường hợp hủy nào được tính vào số lần thử/phạt và việc tiếp tục xử lý bài chỉ có SC; chưa chốt thì không chốt kết quả contest có trường hợp này. Không tự áp mặc định loại CE/IE cho mọi lý do hủy.

**Biên và hòa:** ICPC tính phần nguyên phút đã qua, VNOJ dùng thời gian thực theo nguồn; điểm hiển thị và độ chính xác tính phải được khai báo. Dùng cùng chuỗi khóa phá hòa trên bảng và bản xuất; bằng toàn bộ khóa thì đồng hạng. Bài có giờ nhận đúng giờ kết thúc của ngữ cảnh bị loại khỏi tính điểm.

### 3.5. Rating và điểm luyện tập

**Rating cá nhân:** lấy `recalculate_ratings` trong [V10] làm thuật toán tham chiếu. Đầu vào gồm thứ hạng có xử lý hòa, mean trước thi, số lần đã được tính Rating và lịch sử performance. Thuật toán tính performance kỳ thi, cập nhật mean từ lịch sử rồi suy ra Rating hiển thị; mã nguồn có ghi chú về xử lý hòa theo Elo-MMR.

Mean ban đầu là 1500; giá trị 1200 dùng khi kiểm tra ngưỡng Rating của người chưa có lịch sử, không phải mean ban đầu. Các hằng số, hàm phương sai, cách làm tròn và nhánh dưới hai người giữ theo phiên bản [V10], không thay bằng một công thức Elo đơn giản. Cơ sở lý thuyết tham khảo: [Ebtekar và Liu, Elo-MMR](https://arxiv.org/abs/2101.00400). Chưa coi việc dẫn bài báo là chứng minh mọi chi tiết fork VNOJ tương đương thuật toán nghiên cứu.

Loại thi ảo và người trong danh sách loại trừ. Việc tính người không nộp bài, người bị loại hoặc ngoài khoảng Rating theo cấu hình cuộc thi. Khi sửa kết quả cũ phải tính lại các kỳ phụ thuộc theo thời gian. Các ngưỡng và tên hạng được ghi trong bảng phân loại bên dưới theo [V10].

Để tái lập lịch sử, đề tài dùng thứ tự kỳ (giờ kết thúc UTC tăng dần, mã định danh kỳ bất biến tăng dần nếu trùng giờ). Đây là quy tắc tích hợp của đề tài, không khẳng định nguồn VNOJ có cùng khóa thứ hai. Một đợt tính dùng snapshot kết quả/điều kiện đủ tư cách và phiên bản thuật toán; thay kết quả quá khứ làm vô hiệu mọi mốc sau nó để tính lại theo thứ tự này. Chỉ công bố khi cả chuỗi phụ thuộc cùng thế hệ; đợt cũ trả muộn không được công bố.

Hủy một kỳ đã tính Rating cần chính sách C-06 xác định giữ hay loại kỳ và cách xử lý tư cách. Chưa có chính sách thì không hoàn tất thao tác hủy đã rated; ghi yêu cầu chờ xử lý, không giữ Rating sai như kết quả đã chốt. Bộ kiểm chuẩn phải có người mới, đồng hạng, dưới hai người, hai kỳ trùng giờ, loại thí sinh và hủy/chấm lại quá khứ.

**Điểm luyện tập (PP):** lấy điểm tốt nhất mỗi bài công khai, sắp giảm dần thành S, dùng tối đa 300 bài:

`PP = Σ(0.98514^i × S[i]) + 0.05 × N`, với i bắt đầu từ 0 và N là số bài phân biệt đã AC trong phạm vi tính điểm. Hồ sơ phải cho xem điểm gốc, trọng số và phần đóng góp. Đây là công thức công bố của VNOJ [V08]; cách chọn bài tốt nhất tham chiếu [V09].

**Phân loại Rating:**

| Rating cá nhân | Hạng |
| --- | --- |
| Dưới 1200 | Newbie |
| [1200, 1400) | Pupil |
| [1400, 1600) | Specialist |
| [1600, 1900) | Expert |
| [1900, 2200) | Candidate Master |
| [2200, 2300) | Master |
| [2300, 2400) | International Master |
| [2400, 2600) | Grandmaster |
| [2600, 2900) | International Grandmaster |
| Từ 2900 | Legendary Grandmaster |

Người chưa có lịch sử hiển thị “Chưa có Rating”, không bị gán vào hạng từ mốc lọc 1200. Ngưỡng và tên lấy từ [V10].

### 3.6. Hợp đồng thực thi và tính lại kết quả

| Đối tượng | Dữ liệu và bất biến tối thiểu |
| --- | --- |
| Yêu cầu nộp/chạy | Mã yêu cầu do giao diện tái sử dụng khi truyền lại, chủ gửi, ngữ cảnh và dấu vân tay payload. Cùng chủ/ngữ cảnh/mã và cùng payload trả lại kết quả tiếp nhận cũ; khác payload báo xung đột, không ghi thêm. Nộp mới có chủ ý tạo mã mới. |
| Bản nộp | Mã bản nộp, payload nguyên gốc, giờ nhận bền vững UTC, người/đội/phiên, snapshot quyền dự thi và manifest. Phải kiểm tra lại quyền và hạn khi nhận; giờ bấm ở máy khách không thay giờ nhận. |
| Manifest | Định danh và checksum phiên bản đề, test/batch, checker/grader, ngôn ngữ, runtime/compiler artifact và flags, giới hạn, kiểu vào/ra; thêm schema/serializer và bộ hỗ trợ khi tạo trace. Giữ đủ nội dung cần tái lập, không chỉ tên phiên bản. |
| Lượt chấm | Mã lượt, số thế hệ tăng, manifest mục tiêu, worker được giao, hạn giao việc và trạng thái. Worker phải được xác thực; chỉ kết quả khớp lượt hiện hành/manifest và quyền giao việc mới được xét. |
| Retry/hủy | Lease, thời hạn xử lý, số retry hữu hạn và người có quyền chạy lại do C-10 quy định. Hết lease vô hiệu quyền ghi kết quả của worker cũ; retry tạo lượt mới, không nhân bản bài nộp. Hết retry ghi IE/cần vận hành, không tự retry vô hạn. AB lưu nguyên nhân và áp điều lệ C-03 nếu là contest. |
| Công bố | Kết quả đang chấm không thay verdict cũ đã hợp lệ. Đợt thành công tính đủ dữ liệu phụ thuộc trước khi chuyển phiên bản công khai; thất bại giữ bản trước kèm nhãn đang xử lý/lỗi. Không trộn kết quả mới với PP/Rating/tiến độ cũ như một bộ đã chốt. |
| Vòng đời artifact | Tắt runtime không đổi manifest của bài đã nhận. Nếu artifact cũ mất/không thể chạy an toàn, giữ bài và báo lỗi vận hành; không thay bằng môi trường mới âm thầm. Chấm lại bằng môi trường mới phải có đợt và lý do riêng. Thời gian giữ theo C-10. |

**Hồ sơ an toàn bắt buộc:** mỗi công đoạn compiler, chương trình người dùng, checker, lời giải/generator, tracer và kiểm chứng gói có quyền tệp, CPU, thời gian thực, RAM, số tiến trình, đầu ra, dung lượng tạm và quyền mạng rõ ràng. Chưa có giá trị C-02/C-10 hoặc không áp được giới hạn thì không nhận công việc thực thi.

- Chương trình người học không đọc test ẩn/đáp án/secret; nhận từng đầu vào qua kênh được cấp. Checker chỉ đọc input/đáp án/output của lượt tương ứng; compiler chỉ đọc nguồn và thư viện cho phép, không nhận test.
- Mọi công đoạn chạy không có mạng, không có thông tin xác thực hạ tầng, không ghi ngoài vùng tạm được cấp; không dùng quyền của web server. Quyền đọc test của tài khoản biên soạn không được chuyển thành quyền của code họ gửi.
- Hết hạn, hủy hoặc lỗi phải dừng toàn bộ tiến trình con, thu hồi tài nguyên và giới hạn dữ liệu trả về. Lỗi checker, artifact hoặc cấu hình không quy thành WA của người học.
- Nhập gói kiểm tra đường dẫn, liên kết tượng trưng, số tệp, kích thước sau giải nén và độ sâu trước sử dụng. Không tự chạy chương trình đính kèm ngoài hồ sơ; xác nhận import không tự công bố bài.
- Test đối kháng bắt buộc cho từng đường: đọc tệp trái phép, truy cập mạng, tạo nhiều tiến trình, output/đĩa/RAM quá trần, compile/checker treo, giết worker và trả kết quả muộn. Đây là điều kiện cần kiểm thử, chưa phải kết quả hệ thống đã đạt.

### 3.7. Dữ liệu học tập, thời gian và tính nhất quán

- Lưu timestamp sự kiện theo UTC; hiển thị theo múi giờ công bố. Loại sự kiện Heatmap, ngày nhận/chấm dùng cho Streak và cách tính hôm nay còn C-11; chưa có policy thì không công bố chuỗi như đã xác định.
- Sau chấm lại, sửa tag/độ khó/bộ đánh giá hoặc quyền bài, tái tính phần phụ thuộc theo phiên bản. Tiến độ không được giữ sai chỉ vì người học từ chối kế hoạch mới. Giữ lịch sử đã học nhưng kiểm tra lại tiên quyết trước thao tác học mới.
- Đề/nội dung thay phiên bản không diễn giải lại kết quả đánh giá cũ âm thầm. Yêu cầu tính lại phải ghi phiên bản mục tiêu, lý do và phần ảnh hưởng; không trộn bài đánh giá độc lập với dữ liệu dùng hiệu chỉnh mô hình.
- Tính lại PP khi đổi public/private giữ thông tin chi tiết riêng theo quyền, không tiết lộ tên/điểm bài riêng trong PP công khai. Dữ liệu đã từng công bố có thể đã được lưu bên ngoài; thu hồi quyền chỉ bảo đảm các yêu cầu tiếp theo bị kiểm tra.

### 3.8. Hợp đồng trace và mô hình học tập

**Trace:** một phiên gồm manifest, schema, phiên bản bộ hỗ trợ, trạng thái và nguyên nhân cắt/lỗi. Mỗi sự kiện có thứ tự duy nhất, loại sự kiện, frame/call stack, vị trí mã nguồn, nhãn trạng thái trước/sau sự kiện, biến theo scope, output tích lũy và snapshot hoặc tham chiếu snapshot. Đối tượng dùng định danh ổn định để biểu diễn alias/cycle; giá trị bị rút gọn có nhãn, không giả đầy đủ. Không suy ra địa chỉ/bộ nhớ vật lý khi chưa chọn mức đó.

C-08 phải chọn ngôn ngữ, runtime, thư viện/cấu trúc hỗ trợ, ngữ nghĩa dòng/sự kiện, mô hình bộ nhớ và trần bước/byte/độ sâu/thời gian. Chưa chốt thì chưa bật tạo trace. Trình phát chỉ tiêu thụ schema đã hỗ trợ; Play/Pause/Next/Previous/breakpoint dùng cùng con trỏ. Sửa code cần phiên mới; tiếp tục vượt sự kiện breakpoint hiện tại, lần lặp sau vẫn dừng. Oracle phải có alias, vòng dữ liệu, đệ quy, biến cùng tên, exception và trace cắt theo đúng phạm vi đã chọn.

**Mô hình học:** mỗi phiên bản phải khai báo input (bộ đánh giá, lần làm, tag/độ khó, tiên quyết, kết quả hợp lệ), thuật toán/công thức/tham số, output (năng lực và mức đủ dữ liệu theo chủ đề; danh sách bài/kế hoạch có lý do), phạm vi áp dụng và bộ input/output chuẩn. Phải nêu cách dùng điểm phần, nộp lại, hint, cold-start, hết bài phù hợp, xếp bài hòa và thay đổi dữ liệu.

C-07 chưa chọn mô hình nên không coi ngưỡng 80% là quy tắc đã duyệt; không dùng Rating/PP làm năng lực chủ đề hoặc tự chọn fallback. Khi thiếu bộ mô hình đã duyệt, chỉ hiển thị dữ liệu lịch sử có thật và thông báo chưa cấu hình. Các chế độ đánh giá/đề xuất/điều chỉnh phải chờ đủ điều kiện; chức năng còn nguyên phạm vi.

Quản trị UC-QT-10 quản lý nội dung/mô phỏng và bộ hỗ trợ có phiên bản; UC-QT-12 quản lý tiêu chí/DAG/bộ đánh giá. Người biên soạn chỉ công bố mô phỏng sau kiểm chuẩn, không biến nội dung mô phỏng thành đường chạy code ngoài mục 3.6.

## 4. Đặc tả use case

### 4.1. Quản lý tài khoản và người dùng

#### UC-TK-01 — Đăng ký tài khoản

**Mục tiêu:** Tạo tài khoản. **Tác nhân:** A-KH.

**Kích hoạt:** Chọn Đăng ký. **Tiền điều kiện:** Chưa đăng nhập.

**Đầu vào/ràng buộc:** Định danh, liên hệ, mật khẩu/xác nhận; trường bắt buộc, định dạng theo C-09.

**Đầu ra:** Kết quả và trạng thái tài khoản.

1. Khách nhập thông tin, gửi đăng ký.
2. Hệ thống kiểm tra dữ liệu, trùng định danh và chính sách.
3. Hệ thống tạo tài khoản người học, hướng dẫn đăng nhập/xác minh nếu áp dụng.

**Thay thế/ngoại lệ:** Bước 2: sai/trùng → báo sửa; bước 3: yêu cầu đồng thời cùng định danh → chỉ tạo một tài khoản; lỗi lưu → không báo thành công.

**Hậu điều kiện:** Một tài khoản hợp lệ hoặc không tạo khi lỗi. **Quy tắc:** BR-02; C-09.

**Tiêu chí nghiệm thu (NT-TK-01):** Đăng ký đúng tạo một tài khoản không có quyền quản trị; trùng không tạo thêm; mật khẩu không xuất hiện trong phản hồi/nhật ký.

#### UC-TK-02 — Đăng nhập

**Mục tiêu:** Tạo phiên xác thực. **Tác nhân:** A-KH.

**Kích hoạt:** Gửi đăng nhập. **Tiền điều kiện:** Tài khoản đã đăng ký.

**Đầu vào/ràng buộc:** Định danh, mật khẩu không rỗng.

**Đầu ra:** Phiên và quyền cần thiết.

1. Khách nhập thông tin đăng nhập.
2. Hệ thống xác thực và kiểm tra trạng thái tài khoản.
3. Hệ thống tạo phiên, mở trang được phép.

**Thay thế/ngoại lệ:** Bước 2: sai → thông báo chung không tiết lộ tài khoản tồn tại; bị khóa → từ chối; quá số lần thử → chính sách C-09; bước 3: lỗi tạo phiên → không báo thành công.

**Hậu điều kiện:** Có phiên hợp lệ hoặc vẫn chưa xác thực. **Quy tắc:** BR-01, BR-02; C-09.

**Tiêu chí nghiệm thu (NT-TK-02):** Thông tin đúng truy cập theo quyền; thông tin sai/tài khoản khóa không tạo phiên.

#### UC-TK-03 — Đăng xuất

**Mục tiêu:** Kết thúc phiên hiện tại. **Tác nhân:** A-NH.

**Kích hoạt:** Chọn Đăng xuất hoặc rời trang KTDOJ cuối cùng của phiên đủ 5 phút. **Tiền điều kiện:** Có phiên.

**Đầu vào/ràng buộc:** Phiên hiện tại.

**Đầu ra:** Trạng thái khách. Khi phiên hết hạn, người dùng cần đăng nhập lại.

1. Chọn Đăng xuất để kết thúc phiên ngay trên mọi tab dùng chung phiên đó.
2. Nếu đóng hoặc rời tab cuối, hệ thống cho phép quay lại trong 5 phút. Mở lại trang trước hạn sẽ duy trì phiên. Đọc đề, chuyển sang IDE hoặc đóng bớt tab vẫn giữ đăng nhập khi còn một trang KTDOJ gửi tín hiệu.
3. Nếu trình duyệt tắt đột ngột, mất mạng hoặc tạm ngưng toàn bộ tab, máy chủ tính 300 giây từ tín hiệu hợp lệ cuối cùng. Các yêu cầu tự tải kết quả hoặc bảng xếp hạng không gia hạn phiên.

**Thay thế/ngoại lệ:** Bước 1: phiên đã hết hạn → vẫn về trạng thái khách; máy chủ không liên lạc được → báo chưa xác nhận vô hiệu hóa, chỉ xác nhận thành công sau khi máy chủ xử lý xong.

**Hậu điều kiện:** Phiên đã xác nhận đăng xuất không còn hiệu lực. **Quy tắc:** BR-01, BR-02.

**Tiêu chí nghiệm thu (NT-TK-03):** Phiên còn hiệu lực ở giây 299 và bị từ chối từ giây 300 kể từ tín hiệu cuối. Đăng xuất lặp không làm hỏng dữ liệu. Tất cả vai trò áp dụng cùng quy tắc. Phiên khác trên thiết bị khác, bản nháp đã lưu và bài đã nhận không bị ảnh hưởng.

#### UC-TK-04 — Khôi phục mật khẩu

**Mục tiêu:** Lấy lại quyền truy cập. **Tác nhân chính:** A-KH; **phụ:** A-TB.

**Kích hoạt:** Quên mật khẩu. **Tiền điều kiện:** Có kênh khôi phục đã đăng ký.

**Đầu vào/ràng buộc:** Định danh/liên hệ, mã hoặc token, mật khẩu mới theo C-09.

**Đầu ra:** Thông báo tiếp nhận và kết quả đặt lại.

1. Khách gửi yêu cầu khôi phục.
2. Hệ thống trả thông báo chung; với tài khoản hợp lệ, tạo mã có hạn và nhờ A-TB gửi.
3. Khách gửi mã và mật khẩu mới.
4. Hệ thống kiểm tra, đổi mật khẩu, tiêu thụ mã, vô hiệu hóa phiên cũ.

**Thay thế/ngoại lệ:** Bước 2: gửi lỗi → ghi nhận xử lý; bước 4: mã sai/hết hạn/đã dùng → từ chối, cho yêu cầu lại; lưu lỗi → không đổi mật khẩu hoặc tiêu thụ mã thành công.

**Hậu điều kiện:** Mật khẩu mới có hiệu lực, mã không dùng lại; hoặc giữ nguyên khi lỗi. **Quy tắc:** BR-02; C-09.

**Tiêu chí nghiệm thu (NT-TK-04):** Mã chỉ dùng một lần; mã hết hạn không đổi mật khẩu; thông báo ban đầu không lộ tài khoản tồn tại.

#### UC-TK-05 — Cập nhật hồ sơ

**Mục tiêu:** Sửa thông tin cá nhân. **Tác nhân:** A-NH.

**Kích hoạt:** Sửa hồ sơ. **Tiền điều kiện:** Đăng nhập.

**Đầu vào/ràng buộc:** Tên hiển thị, ảnh, giới thiệu và trường được phép theo C-09.

**Đầu ra:** Hồ sơ cập nhật.

1. Người học mở hồ sơ mình; hệ thống hiển thị trường được sửa.
2. Người học sửa và gửi lưu.
3. Hệ thống kiểm tra quyền/dữ liệu, lưu và hiển thị kết quả.

**Thay thế/ngoại lệ:** Bước 3: định dạng/ảnh sai → báo lỗi; cố sửa quyền hoặc Rating → từ chối; lưu lỗi → giữ dữ liệu cũ.

**Hậu điều kiện:** Chỉ thông tin được phép thay đổi. **Quy tắc:** BR-01, BR-02; C-09.

**Tiêu chí nghiệm thu (NT-TK-05):** Tải lại thấy cập nhật hợp lệ; không sửa được hồ sơ người khác hoặc quyền qua yêu cầu giả mạo.

#### UC-TK-06 — Đổi mật khẩu

**Mục tiêu:** Đổi mật khẩu khi còn truy cập. **Tác nhân:** A-NH.

**Kích hoạt:** Đổi mật khẩu. **Tiền điều kiện:** Đăng nhập.

**Đầu vào/ràng buộc:** Mật khẩu hiện tại, mới và xác nhận theo C-09.

**Đầu ra:** Kết quả đổi mật khẩu.

1. Người học nhập thông tin.
2. Hệ thống xác thực lại và kiểm tra mật khẩu mới.
3. Hệ thống cập nhật, vô hiệu hóa phiên cũ và yêu cầu đăng nhập lại.

**Thay thế/ngoại lệ:** Bước 2: mật khẩu cũ sai/xác nhận không khớp → không cập nhật; bước 3: lưu lỗi → giữ mật khẩu cũ.

**Hậu điều kiện:** Mật khẩu mới thay cũ hoặc dữ liệu không đổi khi lỗi. **Quy tắc:** BR-01, BR-02; C-09.

**Tiêu chí nghiệm thu (NT-TK-06):** Sau thành công, mật khẩu và phiên cũ không dùng được; xác thực lại thất bại không sửa tài khoản.

#### UC-TK-07 — Xem hồ sơ người dùng

**Mục tiêu:** Xem thông tin/thành tích công khai. **Tác nhân:** A-KH, A-NH.

**Kích hoạt:** Mở hồ sơ. **Tiền điều kiện:** Hồ sơ được phép xem.

**Đầu vào/ràng buộc:** Mã người dùng.

**Đầu ra:** Hồ sơ và thống kê được công khai.

1. Người xem chọn người dùng.
2. Hệ thống kiểm tra tồn tại và quyền xem.
3. Hệ thống hiển thị thông tin và liên kết thành tích được phép.

**Thay thế/ngoại lệ:** Bước 2: không tồn tại/không có quyền truy cập → thông báo, không trả dữ liệu riêng; bước 3: chưa có thành tích → trạng thái trống.

**Hậu điều kiện:** Dữ liệu không đổi. **Quy tắc:** BR-01; C-09 về trường công khai.

**Tiêu chí nghiệm thu (NT-TK-07):** Khách xem được hồ sơ công khai nhưng không nhận liên hệ riêng, token hay mã nguồn riêng.

### 4.2. Luyện tập và giải bài

#### UC-LT-01 — Tìm kiếm, lọc và sắp xếp bài

**Mục tiêu:** Tìm bài phù hợp. **Tác nhân:** A-KH, A-NH.

**Kích hoạt:** Mở danh sách. **Tiền điều kiện:** Danh mục đã công bố.

**Đầu vào/ràng buộc:** Từ khóa, nhóm bài, nhãn chủ đề, khoảng điểm, có lời giải, độ khó, tỷ lệ AC, trạng thái giải, thứ tự/trang; lọc cá nhân cần đăng nhập. Có lựa chọn bài ngẫu nhiên.

**Đầu ra:** Danh sách phân trang, tổng kết quả.

1. Người dùng chọn điều kiện.
2. Hệ thống kiểm tra bộ lọc, tìm trong bài được phép xem.
3. Hệ thống trả kết quả theo thứ tự, giữ điều kiện khi chuyển trang.

**Thay thế/ngoại lệ:** Bước 2: bộ lọc sai → sửa; khách lọc cá nhân → đăng nhập; không có bài → danh sách rỗng.

**Hậu điều kiện:** Không đổi dữ liệu. **Quy tắc:** BR-01, BR-05; tỷ lệ AC theo UC-XH-04. Nhóm/nhãn/điểm, lời giải và chọn ngẫu nhiên tham chiếu [V16]; độ khó và danh sách cá nhân là yêu cầu riêng.

**Tiêu chí nghiệm thu (NT-LT-01):** Kết quả thỏa bộ lọc; không lộ bài nháp; chuyển trang giữ điều kiện.

#### UC-LT-02 — Xem đề bài

**Mục tiêu:** Hiểu yêu cầu bài. **Tác nhân:** A-KH, A-NH.

**Kích hoạt:** Chọn bài. **Tiền điều kiện:** Được truy cập bài trong ngữ cảnh hiện tại.

**Đầu vào/ràng buộc:** Mã bài, ngữ cảnh luyện/cuộc thi.

**Đầu ra:** Đề, ví dụ, nguồn bài, điểm tối đa/chế độ điểm phần, giới hạn theo ngôn ngữ, kiểu vào/ra, ngôn ngữ và liên kết PDF/lời giải/bài nộp.

1. Người dùng mở bài.
2. Hệ thống kiểm tra công bố và quyền dự thi nếu có.
3. Hệ thống hiển thị phiên bản đề hợp lệ và thao tác được phép.

**Thay thế/ngoại lệ:** Bước 2: chưa mở/không có quyền truy cập → từ chối; bước 3: thiếu nội dung → báo không thể tải, không lấy ca kiểm thử ẩn thay thế.

**Hậu điều kiện:** Không đổi trạng thái giải. **Quy tắc:** BR-01, BR-07, BR-17, BR-22; giao diện bài tham chiếu [V02].

**Tiêu chí nghiệm thu (NT-LT-02):** Đủ ví dụ/giới hạn; liên kết trực tiếp không mở được đề cuộc thi trước giờ.

#### UC-LT-03 — Viết mã nguồn trực tuyến

**Mục tiêu:** Chuẩn bị mã nguồn. **Tác nhân:** A-NH.

**Kích hoạt:** Mở trình soạn. **Tiền điều kiện:** Đăng nhập, có quyền xem bài.

**Đầu vào/ràng buộc:** Ngôn ngữ/phiên bản hợp lệ, mã nguồn trong giới hạn C-02.

**Đầu ra:** Bản soạn và ngôn ngữ đã chọn.

1. Người học chọn ngôn ngữ, nhập/sửa mã nguồn.
2. Hệ thống cập nhật bản soạn, cảnh báo vượt giới hạn.
3. Người học chọn chạy/nộp; hệ thống chuyển đúng bản soạn sang UC-LT-04/UC-LT-05.

**Thay thế/ngoại lệ:** Bước 1: đổi ngôn ngữ làm thay mã nguồn → xác nhận trước; bước 3: gửi lỗi → giữ bản soạn; ngôn ngữ bị tắt → yêu cầu chọn lại.

**Hậu điều kiện:** Bản soạn sẵn sàng, chưa có kết quả chấm. **Quy tắc:** BR-02, BR-03; C-02.

**Tiêu chí nghiệm thu (NT-LT-03):** Nội dung gửi đúng bản soạn lúc thao tác; lỗi gửi không xóa mã nguồn; sửa mã nguồn không sửa bài đã nộp.

#### UC-LT-04 — Chạy thử mã nguồn

**Mục tiêu:** Thử chương trình với đầu vào đã biết. **Tác nhân chính:** A-NH; **phụ:** A-JD.

**Kích hoạt:** Chạy thử. **Tiền điều kiện:** Có quyền bài/ngôn ngữ.

**Đầu vào/ràng buộc:** Mã nguồn, ngôn ngữ, ca kiểm thử mẫu hoặc đầu vào tự tạo theo C-02.

**Đầu ra:** Mã lượt chạy, trạng thái, đầu ra/lỗi/tài nguyên.

1. Người học chọn đầu vào và gửi chạy.
2. Hệ thống kiểm tra, tạo lượt chạy thử, giao A-JD thực thi cách ly.
3. Hệ thống hiển thị kết quả; chỉ đối chiếu đúng/sai khi có đáp án mẫu.

**Thay thế/ngoại lệ:** Bước 2: quá giới hạn → từ chối; Judge gián đoạn → hiện trạng thái thực tế; bước 3: quá tài nguyên → dừng, báo lỗi; ca kiểm thử tùy ý không có đáp án → chỉ hiện đầu ra.

**Hậu điều kiện:** Có kết quả chạy, không cộng thành tích. **Quy tắc:** BR-05–BR-07; C-02/C-10.

**Tiêu chí nghiệm thu (NT-LT-04):** Ca kiểm thử tùy ý không tự gắn AC; chương trình quá hạn bị dừng; lượt chạy không thành bài tính điểm.

#### UC-LT-05 — Nộp bài

**Mục tiêu:** Gửi mã nguồn chấm chính thức. **Tác nhân:** A-NH, A-DT/A-TV.

**Kích hoạt:** Nộp bài. **Tiền điều kiện:** Đăng nhập, có quyền nộp.

**Đầu vào/ràng buộc:** Bài, mã nguồn hoặc tệp theo ngôn ngữ, ngữ cảnh/đội/phiên thi. Tệp nguồn được đọc vào bản soạn; Output Only/Scratch dùng định dạng tệp được cấu hình.

**Đầu ra:** Mã bài nộp, trạng thái QU.

1. Người học xác nhận code hoặc tệp gốc theo runtime, gửi cùng mã yêu cầu theo mục 3.6.
2. Hệ thống kiểm tra quyền, giới hạn, thời gian máy chủ và ngữ cảnh.
3. Hệ thống lưu bền vững, đưa chấm và trả mã tra cứu.

**Thay thế/ngoại lệ:** Bước 2: hết giờ/chưa đăng ký/vượt giới hạn → từ chối; bước 3: đã lưu nhưng hàng đợi lỗi → giữ để phục hồi; mất phản hồi → tra lịch sử. Mã yêu cầu cùng payload trả lại mã đã nhận; cùng mã khác payload báo xung đột. Nộp mới có chủ ý có mã riêng.

**Hậu điều kiện:** Một bài nộp được nhận hoặc không tạo khi kiểm tra thất bại. **Quy tắc:** BR-01–BR-03, BR-09, BR-11, BR-22; hình thức nộp tệp tham chiếu [V14], runtime theo [V15].

**Tiêu chí nghiệm thu (NT-LT-05):** Mã nguồn đã nhận bất biến; truyền lặp không tạo trùng; nhận trước hạn vẫn chấm khi hết giờ.

#### UC-LT-06 — Chấm tự động

**Mục tiêu:** Xác định kết quả. **Tác nhân phụ:** A-JD; người học nhận kết quả.

**Kích hoạt:** Có công việc chấm. **Tiền điều kiện:** Bản nộp, bộ test/nhóm test, checker và cấu hình phiên bản hợp lệ.

**Đầu vào/ràng buộc:** Mã nộp, mã nguồn, bộ ca kiểm thử/cấu hình phiên bản chỉ dành cho Judge.

**Đầu ra:** Trạng thái QU/P/G/D hoặc nhánh kết thúc, verdict, điểm đạt/tối đa, tài nguyên và chẩn đoán được phép.

1. Hệ thống giao việc, ghi lượt chấm.
2. A-JD biên dịch nếu cần, chạy test/nhóm test và checker trong sandbox; gửi trạng thái và kết quả từng phần.
3. Hệ thống xác thực worker, mã lượt, thế hệ và manifest; tổng hợp theo mục 3.3 và chỉ công bố khi dữ liệu phụ thuộc nhất quán theo mục 3.6.

**Thay thế/ngoại lệ:** Bước 2: CE → kết thúc; lỗi mã nguồn → verdict phù hợp; mất tiến trình chấm → hết lease và retry hữu hạn theo C-10; bước 3: kết quả cũ/trùng → không ghi đè lượt mới hoặc cộng hai lần; lỗi hạ tầng → IE.

**Hậu điều kiện:** Kết quả nhất quán hoặc giữ bài để phục hồi. **Quy tắc:** BR-03–BR-08, BR-18, BR-22; tổng hợp điểm/verdict theo [V06].

**Tiêu chí nghiệm thu (NT-LT-06):** Đúng mã lỗi và điểm test/nhóm; WA/TLE vẫn giữ điểm phần hợp lệ; tắt điểm phần thì chưa trọn điểm nhận 0; kết quả gửi lặp không nhân điểm; IE không thành lỗi người học.

#### UC-LT-07 — Xem kết quả chấm

**Mục tiêu:** Theo dõi lần nộp. **Tác nhân:** A-NH; A-TV theo điều lệ.

**Kích hoạt:** Mở kết quả. **Tiền điều kiện:** Có quyền xem bài nộp.

**Đầu vào/ràng buộc:** Mã nộp/lượt chấm.

**Đầu ra:** Trạng thái, verdict, điểm đạt/tối đa, thời gian lớn nhất một test, bộ nhớ lớn nhất; kết quả từng test/nhóm và phản hồi checker nếu được phép.

1. Người học mở kết quả.
2. Hệ thống kiểm tra quyền, lấy trạng thái mới nhất.
3. Hệ thống hiển thị tiến trình/kết quả, thời điểm và thông tin chấm lại.

**Thay thế/ngoại lệ:** Bước 2: không tồn tại/không có quyền truy cập → từ chối; bước 3: chưa xong → hiện đang xử lý; cập nhật lỗi → đánh dấu dữ liệu cũ, không hiển thị dữ liệu cũ như kết quả mới.

**Hậu điều kiện:** Không sửa bản nộp. **Quy tắc:** BR-01, BR-04, BR-07, BR-08, BR-18, BR-19; [V05]–[V07].

**Tiêu chí nghiệm thu (NT-LT-07):** QU/P/G chưa có verdict cuối; điểm phần không tự thành AC. Cùng tài khoản/ngữ cảnh cho cùng quyền trên màn hình, dữ liệu trả về và tải tệp. Đợt chấm lại lỗi vẫn xem được bản hợp lệ trước, có nhãn thời điểm/thế hệ.

#### UC-LT-08 — Xem lịch sử nộp và mã nguồn

**Mục tiêu:** Tra các lần giải. **Tác nhân:** A-NH; A-TV theo điều lệ.

**Kích hoạt:** Lịch sử nộp. **Tiền điều kiện:** Đăng nhập.

**Đầu vào/ràng buộc:** Bộ lọc bài/thời gian/ngôn ngữ/verdict/ngữ cảnh/trang.

**Đầu ra:** Danh sách và chi tiết được phép.

1. Người học chọn bộ lọc.
2. Hệ thống trả bài nộp trong phạm vi quyền, phân trang.
3. Người học chọn lần nộp; hệ thống hiển thị mã nguồn nguyên bản/kết quả.

**Thay thế/ngoại lệ:** Bước 2: không có → rỗng; bộ lọc sai → sửa; bước 3: không đủ quyền đọc code theo BR-19 → từ chối, dù biết mã định danh.

**Hậu điều kiện:** Lịch sử không đổi. **Quy tắc:** BR-01, BR-03, BR-07, BR-19.

**Tiêu chí nghiệm thu (NT-LT-08):** Không trộn chạy thử; mã nguồn đúng bản đã gửi; quyền xem mã nguồn theo BR-19.

#### UC-LT-09 — Quản lý danh sách bài cá nhân

**Mục tiêu:** Tổ chức bài cần học. **Tác nhân:** A-NH.

**Kích hoạt:** Mở danh sách/Lưu bài. **Tiền điều kiện:** Đăng nhập.

**Đầu vào/ràng buộc:** Tên danh sách, bài, thao tác tạo/đổi tên/thêm/bỏ/xóa; thuộc sở hữu mình.

**Đầu ra:** Danh sách cập nhật.

1. Người học chọn danh sách/thao tác.
2. Hệ thống kiểm tra chủ sở hữu, dữ liệu và quyền xem bài.
3. Hệ thống lưu kết quả; xóa danh sách cần xác nhận.

**Thay thế/ngoại lệ:** Bước 2: bài trùng → không thêm; bài mất quyền xem → hiện không khả dụng; bước 3: hủy xóa → giữ nguyên.

**Hậu điều kiện:** Chỉ danh sách đổi, không xóa bài gốc. **Quy tắc:** BR-01, BR-02, BR-17.

**Tiêu chí nghiệm thu (NT-LT-09):** Thêm hai lần chỉ có một mục; xóa danh sách không mất bài nộp; không sửa danh sách người khác.

#### UC-LT-10 — Xem gợi ý và lời giải

**Mục tiêu:** Hỗ trợ hiểu bài. **Tác nhân:** A-NH.

**Kích hoạt:** Gợi ý/Lời giải. **Tiền điều kiện:** Bài và nội dung được phép xem.

**Đầu vào/ràng buộc:** Bài, loại nội dung, ngữ cảnh.

**Đầu ra:** Nội dung được công bố.

1. Người học chọn gợi ý/lời giải.
2. Hệ thống kiểm tra công bố và hạn chế cuộc thi.
3. Hệ thống hiển thị nội dung/tác giả/phiên bản.

**Thay thế/ngoại lệ:** Bước 2: bị khóa → thông báo chưa mở; chưa có → trạng thái trống; bản nháp → không trả nội dung.

**Hậu điều kiện:** Không tự ghi nhận giải bài. **Quy tắc:** BR-01, BR-05, BR-10, BR-17; C-03.

**Tiêu chí nghiệm thu (NT-LT-10):** Liên kết trực tiếp không vượt khóa cuộc thi; xem lời giải không tạo AC.

#### UC-LT-11 — Thảo luận bài tập

**Mục tiêu:** Trao đổi về bài. **Tác nhân:** A-NH.

**Kích hoạt:** Thảo luận. **Tiền điều kiện:** Có quyền bài, thảo luận đang mở.

**Đầu vào/ràng buộc:** Nội dung không rỗng, bài/chủ đề và bình luận cha nếu có; giới hạn theo cấu hình.

**Đầu ra:** Bài viết/trạng thái duyệt.

1. Người học xem luồng, nhập câu hỏi/trả lời.
2. Hệ thống kiểm tra quyền, nội dung và chính sách đăng.
3. Hệ thống lưu, hiển thị hoặc đưa chờ duyệt.

**Thay thế/ngoại lệ:** Bước 2: bị khóa/dữ liệu sai → từ chối; bình luận cha bị ẩn → không khả dụng; bước 3: lưu lỗi → giữ bản nhập; kiểm duyệt → hiện trạng thái phù hợp.

**Hậu điều kiện:** Có bài gắn đúng tác giả hoặc không đổi khi lỗi. **Quy tắc:** BR-01, BR-02, BR-10; C-03/C-09.

**Tiêu chí nghiệm thu (NT-LT-11):** Gắn đúng tác giả; nội dung không chạy như mã giao diện; khóa thảo luận có hiệu lực với cả yêu cầu trực tiếp.

#### UC-LT-12 — Xem bài nộp công khai và bài nộp tốt nhất

**Mục tiêu:** Tra cứu kết quả luyện tập. **Tác nhân:** A-KH, A-NH.

**Kích hoạt:** Mở danh sách bài nộp. **Tiền điều kiện:** Bài/kết quả được công bố.

**Đầu vào/ràng buộc:** Bài, người nộp, verdict, ngôn ngữ, trang; chế độ tất cả/tốt nhất.

**Đầu ra:** Danh sách điểm, verdict, thời gian, bộ nhớ; không mặc nhiên kèm code.

1. Người xem chọn phạm vi và bộ lọc.
2. Hệ thống lấy dữ liệu công khai; chế độ tốt nhất chọn một lượt/người theo điểm giảm, thời gian tăng.
3. Hệ thống hiển thị danh sách; mở code chỉ khi đủ quyền BR-19.

**Thay thế/ngoại lệ:** Bước 2: không có bài thì trả danh sách rỗng; bước 3: code riêng thì từ chối đọc code nhưng không che dữ liệu đã công bố.

**Hậu điều kiện:** Không thay đổi kết quả. **Quy tắc:** BR-01, BR-19; giao diện [V02], [V03], khóa sắp xếp tham chiếu [V05].

**Tiêu chí nghiệm thu (NT-LT-12):** Lọc đúng dữ liệu; danh sách tốt nhất không lặp người; xem danh sách không vượt quyền đọc code.

#### UC-LT-13 — Xem và tải đề PDF

**Mục tiêu:** Sử dụng đề ở dạng tài liệu. **Tác nhân:** A-KH, A-NH.

**Kích hoạt:** Chọn Xem/Tải PDF. **Tiền điều kiện:** Có quyền xem đề.

**Đầu vào/ràng buộc:** Mã bài hoặc bộ đề cuộc thi; bản đề được phép.

**Đầu ra:** PDF đúng phiên bản và phạm vi.

1. Người dùng chọn bài/bộ đề và yêu cầu PDF.
2. Hệ thống kiểm tra quyền, lấy hoặc tạo PDF từ bản đề tương ứng.
3. Hệ thống mở/tải tệp.

**Thay thế/ngoại lệ:** Bước 2: chưa có PDF và không tạo được thì thông báo; chưa mở đề thì từ chối.

**Hậu điều kiện:** Không thay quyền công bố đề. **Quy tắc:** BR-01, BR-17; nút PDF [V02], bộ đề PDF trong công cụ cuộc thi [V14].

**Tiêu chí nghiệm thu (NT-LT-13):** Không tải được đề chưa mở; PDF đúng bài/bộ đề được chọn.

#### UC-LT-14 — So sánh mã nguồn các lần nộp

**Mục tiêu:** Xem thay đổi khi sửa bài. **Tác nhân:** A-NH; người có quyền đọc hai mã nguồn.

**Kích hoạt:** Chọn So sánh. **Tiền điều kiện:** Được xem cả hai bài nộp.

**Đầu vào/ràng buộc:** Hai mã bài nộp.

**Đầu ra:** Khác biệt giữa hai bản code cùng nhãn lần nộp.

1. Người học chọn hai lần nộp.
2. Hệ thống kiểm tra quyền trên từng bản và đọc code bất biến.
3. Hệ thống đánh dấu phần thêm/xóa/thay đổi.

**Thay thế/ngoại lệ:** Bước 2: một bản không được xem thì từ chối so sánh; hai bản giống nhau thì thông báo không khác biệt.

**Hậu điều kiện:** Không sửa code đã nộp. **Quy tắc:** BR-01, BR-03, BR-19; diff: [V14].

**Tiêu chí nghiệm thu (NT-LT-14):** Không lộ code qua diff; so sánh hai bản giống nhau cho kết quả không thay đổi.

#### UC-LT-15 — Đề xuất bài tập và nhãn chủ đề

**Mục tiêu:** Đóng góp nội dung luyện tập. **Tác nhân:** A-NH được cấp quyền đóng góp.

**Kích hoạt:** Gửi đề xuất. **Tiền điều kiện:** Đăng nhập, có quyền tương ứng.

**Đầu vào/ràng buộc:** Đề/bài liên quan, nguồn và căn cứ sử dụng; nhãn và lý do đề xuất.

**Đầu ra:** Đề xuất Chờ duyệt và mã theo dõi.

1. Người học tạo đề xuất hoặc sửa bản Cần bổ sung của chính mình, gửi lại hàng chờ.
2. Hệ thống kiểm tra dữ liệu, quyền và nguồn, lưu chờ duyệt.
3. Người học xem trạng thái/lý do trong danh sách đề xuất của mình; người duyệt xử lý qua UC-QT-18, không cần module ticket.

**Thay thế/ngoại lệ:** Bước 2: thiếu nguồn hoặc nhãn trùng thì yêu cầu sửa; chưa được duyệt không thay bài công khai.

**Hậu điều kiện:** Đề xuất được lưu riêng với nội dung đã công bố. **Quy tắc:** BR-01, BR-16, BR-17; đóng góp/nhãn: [V14].

**Tiêu chí nghiệm thu (NT-LT-15):** Người học không tự công bố bài; nhãn chỉ có hiệu lực sau duyệt.

### 4.3. Thi đấu lập trình

#### UC-CT-01 — Tìm và xem cuộc thi

**Mục tiêu:** Tìm cuộc thi phù hợp. **Tác nhân:** A-KH, A-NH.

**Kích hoạt:** Mở danh sách cuộc thi. **Tiền điều kiện:** Cuộc thi được công bố hoặc người xem có quyền riêng.

**Đầu vào/ràng buộc:** Từ khóa, trạng thái, thời gian, nhãn/thể thức, trang hoặc lịch thi; mã cuộc thi.

**Đầu ra:** Danh sách/thông tin, lịch, điều lệ và điều kiện đăng ký.

1. Người dùng nhập điều kiện và chọn cuộc thi.
2. Hệ thống lọc theo quyền xem và trạng thái thực tế.
3. Hệ thống hiển thị thông tin; chỉ mở đề khi đủ điều kiện.

**Thay thế/ngoại lệ:** Bước 2: không có kết quả → rỗng; cuộc thi riêng/nháp → từ chối người không có quyền; bước 3: đã hủy → hiện lý do, không cho đăng ký.

**Hậu điều kiện:** Chưa tạo đăng ký. **Quy tắc:** BR-01, BR-09, BR-10; danh sách và lịch tham chiếu [V17]. Hiển thị cuộc thi có/không tính Rating.

**Tiêu chí nghiệm thu (NT-CT-01):** Lọc đúng trạng thái; thấy lịch/điều lệ trước khi đăng ký; không lộ đề chưa mở.

#### UC-CT-02 — Đăng ký tham gia cuộc thi

**Mục tiêu:** Ghi danh cá nhân/đội. **Tác nhân:** A-NH, A-DT.

**Kích hoạt:** Đăng ký. **Tiền điều kiện:** Đăng nhập, trong hạn đăng ký.

**Đầu vào/ràng buộc:** Cuộc thi, loại tham gia, đội nếu thi đội; đáp ứng điều lệ C-03.

**Đầu ra:** Đăng ký và trạng thái chấp nhận/chờ duyệt nếu có.

1. Người học/đội trưởng chọn đối tượng tham gia, xác nhận điều lệ.
2. Hệ thống kiểm tra hạn, tư cách, thành viên và đăng ký trùng.
3. Hệ thống lưu đăng ký, hiển thị trạng thái và cách vào thi.

**Thay thế/ngoại lệ:** Bước 2: chưa đủ đội/trùng/hết hạn → từ chối có lý do; bước 3: cần duyệt theo điều lệ → chỉ ghi chờ, chưa cấp quyền thi; gửi lặp → trả đăng ký đã có.

**Hậu điều kiện:** Một đăng ký hợp lệ hoặc không đổi. **Quy tắc:** BR-01, BR-09–BR-11; C-03.

**Tiêu chí nghiệm thu (NT-CT-02):** Chỉ người được quyền mới đăng ký đội; yêu cầu lặp không ghi hai lần; chờ duyệt không được coi là đã có quyền thi.

#### UC-CT-03 — Tạo và quản lý đội

**Mục tiêu:** Lập đội, quản lý thành viên. **Tác nhân:** A-NH/A-DT.

**Kích hoạt:** Tạo/Quản lý đội. **Tiền điều kiện:** Đăng nhập; quản lý đội yêu cầu là đội trưởng.

**Đầu vào/ràng buộc:** Tên đội, thành viên đích, thao tác sửa/mời/thu hồi/loại; giới hạn theo C-03.

**Đầu ra:** Đội, danh sách thành viên/lời mời.

1. Người học tạo đội hoặc đội trưởng chọn thao tác quản lý.
2. Hệ thống kiểm tra quyền, dữ liệu, giới hạn và ràng buộc đang thi.
3. Hệ thống lưu đội/lời mời/thay đổi, thông báo kết quả.

**Thay thế/ngoại lệ:** Bước 2: mời người đã trong đội hoặc lời mời trùng → không thêm; sửa danh sách đã chốt dự thi → từ chối; bước 3: lỗi lưu → giữ dữ liệu trước đó.

**Hậu điều kiện:** Đội/lời mời cập nhật, không tự thêm thành viên khi chưa chấp nhận. **Quy tắc:** BR-01, BR-02, BR-11.

**Tiêu chí nghiệm thu (NT-CT-03):** Người tạo là đội trưởng; lời mời chưa phản hồi không tính là thành viên; sửa đội không sửa đội hình lịch sử.

#### UC-CT-04 — Phản hồi lời mời và rời đội

**Mục tiêu:** Quản lý tư cách thành viên của mình. **Tác nhân:** A-NH/A-TV.

**Kích hoạt:** Mở lời mời/chọn Rời đội. **Tiền điều kiện:** Lời mời gửi đúng người hoặc đang là thành viên.

**Đầu vào/ràng buộc:** Lời mời/đội, chấp nhận/từ chối/rời; không vi phạm khóa đội hình.

**Đầu ra:** Trạng thái thành viên/lời mời.

1. Người học chọn thao tác, xác nhận khi rời đội.
2. Hệ thống kiểm tra lời mời còn hiệu lực, giới hạn và thời điểm.
3. Hệ thống cập nhật, hiển thị đội hình sau thao tác.

**Thay thế/ngoại lệ:** Bước 2: lời mời thu hồi/đội đầy → không chấp nhận; đội hình đang khóa → từ chối rời trong phạm vi bị khóa; thao tác lặp → trả trạng thái hiện tại.

**Hậu điều kiện:** Tư cách thành viên đúng phản hồi, lịch sử thi giữ nguyên. **Quy tắc:** BR-01, BR-11; C-03 về rời đội/chuyển đội trưởng.

**Tiêu chí nghiệm thu (NT-CT-04):** Không nhận lời mời người khác; chấp nhận hai lần chỉ có một thành viên; không phá đội hình đã chốt.

#### UC-CT-05 — Tham gia thi cá nhân hoặc theo đội

**Mục tiêu:** Giải bộ đề trong thời gian thi. **Tác nhân:** A-NH, A-DT/A-TV.

**Kích hoạt:** Vào thi. **Tiền điều kiện:** Đăng ký được chấp nhận, cuộc thi đang diễn ra.

**Đầu vào/ràng buộc:** Mã cuộc thi, người/đội tham gia, bài và mã nguồn khi nộp.

**Đầu ra:** Không gian thi, thời gian còn lại, bài nộp theo ngữ cảnh.

1. Người tham gia vào cuộc thi; hệ thống kiểm tra tư cách và mở bộ đề.
2. Người tham gia đọc đề, soạn/chạy thử/nộp theo UC-LT-02–UC-LT-07.
3. Hệ thống gắn bài nộp đúng cá nhân/đội, hiển thị tiến trình thi và ngừng nhận bài tính điểm khi hết hạn.

**Thay thế/ngoại lệ:** Bước 1: chưa bắt đầu/chưa được duyệt → từ chối; bước 2: mất mạng → có thể vào lại, mã nguồn chưa gửi không tính là đã nhận; bước 3: nhận đúng thời điểm kết thúc → ngoài khoảng hợp lệ, từ chối tính điểm.

**Hậu điều kiện:** Các bài được nhận nằm đúng cuộc thi/chủ thể. **Quy tắc:** BR-03, BR-09–BR-11.

**Tiêu chí nghiệm thu (NT-CT-05):** Đồng hồ trình duyệt không thay giờ nhận; bài thành viên tính cho đội đã đăng ký; hết giờ không nhận thêm bài tính điểm.

#### UC-CT-06 — Tính điểm và thứ hạng cuộc thi

**Mục tiêu:** Tổng hợp kết quả theo điều lệ. **Tác nhân phụ:** A-JD cung cấp verdict; A-BS/A-QT yêu cầu tính lại có quyền.

**Kích hoạt:** Có kết quả mới/chấm lại. **Tiền điều kiện:** Đã chọn thể thức tại mục 3.4 và công bố tham số.

**Đầu vào/ràng buộc:** Tập bài nộp hợp lệ, kết quả hiện hành và phiên bản luật.

**Đầu ra:** Điểm, thời gian phạt, thứ hạng, căn cứ tính.

1. Hệ thống chọn các bài hợp lệ cho từng người/đội.
2. Hệ thống tính điểm, phạt và các khóa phá hòa đúng thể thức; phân biệt điểm tốt nhất mỗi bài với điểm tốt nhất từng batch.
3. Hệ thống lưu phiên bản kết quả, cập nhật bảng xếp hạng.

**Thay thế/ngoại lệ:** Bước 1: bài đang chấm/IE → đánh dấu chưa có kết quả cuối, không tính thành sai; bước 2: chưa chọn thể thức hoặc cấu hình sai → chưa công bố điểm; bước 3: chấm lại → thay tổng hợp cũ, không cộng dồn.

**Hậu điều kiện:** Điểm tái lập được từ dữ liệu/luật. **Quy tắc:** BR-05, BR-08–BR-10, BR-18, BR-21; mục 3.4 và nguồn từng thể thức.

**Tiêu chí nghiệm thu (NT-CT-06):** ICPC loại CE/IE khỏi phạt và xét mốc đạt điểm cuối; IOI chỉ mở khi ánh xạ raw/batch/điểm contest đã được kiểm chứng. AB/SC xử lý theo C-03, thiếu policy thì không chốt. VNOJ có ca LSO bật/tắt; tính lại không cộng dồn.

#### UC-CT-07 — Xem bảng xếp hạng trực tiếp

**Mục tiêu:** Theo dõi diễn biến. **Tác nhân:** A-KH, A-NH theo quyền công bố.

**Kích hoạt:** Mở Bảng xếp hạng. **Tiền điều kiện:** Được phép xem cuộc thi/bảng điểm.

**Đầu vào/ràng buộc:** Cuộc thi, bộ lọc người/đội/trang.

**Đầu ra:** Hạng, điểm, phạt, số lần nộp/trạng thái từng bài, mốc giải đầu tiên nếu công bố và thời điểm cập nhật.

1. Người xem mở bảng điểm.
2. Hệ thống lấy phiên bản kết quả được phép công bố.
3. Hệ thống hiển thị và cập nhật khi có thay đổi.

**Thay thế/ngoại lệ:** Bước 2: khóa bảng điểm nếu điều lệ áp dụng → chỉ trả dữ liệu được công bố; bước 3: mất kết nối → giữ bản cũ kèm dấu thời điểm, báo chưa cập nhật.

**Hậu điều kiện:** Không sửa điểm. **Quy tắc:** BR-01, BR-10, BR-21; đóng băng theo [V11], [V13]; tự cập nhật/đánh dấu giải đầu tham chiếu [V14].

**Tiêu chí nghiệm thu (NT-CT-07):** Thứ hạng khớp UC-CT-06; mất kết nối có chỉ báo; kết quả sau giờ đóng băng không lộ qua màn hình hoặc bản xuất của người không có quyền.

#### UC-CT-08 — Tham gia Virtual Contest

**Mục tiêu:** Thi lại theo thời gian riêng. **Tác nhân:** A-NH; đội nếu C-04 cho phép.

**Kích hoạt:** Bắt đầu thi ảo. **Tiền điều kiện:** Cuộc thi đã kết thúc và cho phép thi lại.

**Đầu vào/ràng buộc:** Cuộc thi, đối tượng tham gia, xác nhận bắt đầu; chính sách C-04.

**Đầu ra:** Phiên thi ảo, đồng hồ, bài nộp và bảng điểm riêng.

1. Người học yêu cầu bắt đầu.
2. Hệ thống kiểm tra điều kiện, tạo phiên với giờ máy chủ và thời lượng.
3. Người học giải/nộp; hệ thống chấm vào phiên và chốt khi hết giờ.

**Thay thế/ngoại lệ:** Bước 2: đang có phiên không được phép trùng → trả phiên hiện tại; bước 3: mất mạng → vào lại cùng giờ kết thúc, không khởi động lại đồng hồ; bài sau hạn → không tính điểm.

**Hậu điều kiện:** Có kết quả thi ảo độc lập. **Quy tắc:** BR-09, BR-12; C-04; hạn nộp dùng phiên ảo theo mục 3.4, không dùng ngày kết thúc cuộc thi gốc.

**Tiêu chí nghiệm thu (NT-CT-08):** Tải lại không tăng thời gian; nộp thi ảo không đổi bảng điểm hoặc Rating chính thức.

#### UC-CT-09 — Xem kết quả và lịch sử thi

**Mục tiêu:** Tra thành tích thi đấu. **Tác nhân:** A-NH, A-DT/A-TV; khách khi công khai.

**Kích hoạt:** Mở lịch sử/cuộc thi đã thi. **Tiền điều kiện:** Có quyền xem.

**Đầu vào/ràng buộc:** Người/đội, khoảng thời gian, cuộc thi, loại chính thức/ảo.

**Đầu ra:** Lịch sử, kết quả, trạng thái chốt và chi tiết được phép.

1. Người dùng chọn phạm vi và bộ lọc.
2. Hệ thống lấy kết quả gắn đúng đội hình và phiên thi.
3. Hệ thống hiển thị điểm, hạng, trạng thái cuối/tạm và liên kết bài nộp được phép.

**Thay thế/ngoại lệ:** Bước 2: chưa thi → rỗng; chưa chốt → ghi tạm thời; kết quả được sửa → chỉ rõ phiên bản/thời điểm thay đổi.

**Hậu điều kiện:** Lịch sử không đổi. **Quy tắc:** BR-01, BR-08, BR-11, BR-12.

**Tiêu chí nghiệm thu (NT-CT-09):** Tách thi ảo/chính thức; đổi thành viên đội hiện tại không sửa đội hình đã thi; không mở mã nguồn không có quyền truy cập từ lịch sử.

#### UC-CT-10 — Xem thông báo và đính chính cuộc thi

**Mục tiêu:** Theo dõi hướng dẫn của ban tổ chức. **Tác nhân:** A-NH, A-DT/A-TV; khách khi công khai.

**Kích hoạt:** Mở cuộc thi hoặc có thông báo. **Tiền điều kiện:** Được truy cập phạm vi thông báo.

**Đầu vào/ràng buộc:** Cuộc thi, thông báo hoặc bài được đính chính.

**Đầu ra:** Nội dung, thời điểm, phạm vi và chỉ báo đã chỉnh sửa.

1. Người tham gia mở thông báo.
2. Hệ thống lọc theo cuộc thi và quyền công bố.
3. Hệ thống hiển thị nội dung/đính chính hiện hành.

**Thay thế/ngoại lệ:** Bước 2: thông báo riêng không thuộc người xem thì không trả; mất kết nối thì báo chưa cập nhật.

**Hậu điều kiện:** Không thay điểm hoặc nội dung đã đọc thành kết quả giải bài. **Quy tắc:** BR-01, BR-10; công bố thông báo/clarification được ghi nhận tại [V14].

**Tiêu chí nghiệm thu (NT-CT-10):** Thông báo đúng cuộc thi; không lộ thông báo riêng; đính chính có mốc thời gian.

### 4.4. Trực quan hóa thuật toán và quá trình chạy mã nguồn

#### UC-TQ-01 — Xem mô phỏng có sẵn

**Mục tiêu:** Hiểu thuật toán/cấu trúc dữ liệu. **Tác nhân:** A-NH.

**Kích hoạt:** Chọn mô phỏng. **Tiền điều kiện:** Mô phỏng đã công bố.

**Đầu vào/ràng buộc:** Thuật toán, dữ liệu mẫu/tùy chỉnh thỏa kiểu và kích thước C-08.

**Đầu ra:** Mô phỏng, giả mã và chuỗi bước.

1. Người học chọn mô phỏng, nhập dữ liệu.
2. Hệ thống kiểm tra điều kiện của thuật toán, tạo chuỗi bước.
3. Hệ thống hiển thị, cho điều khiển theo UC-TQ-05.

**Thay thế/ngoại lệ:** Bước 2: dữ liệu sai/rỗng không hợp lệ/quá lớn → yêu cầu sửa, không tạo kết quả sai; mô phỏng lỗi → thông báo không khả dụng.

**Hậu điều kiện:** Phiên mô phỏng sẵn sàng, không tính là giải bài. **Quy tắc:** BR-02, BR-05; C-08.

**Tiêu chí nghiệm thu (NT-TQ-01):** Kết quả cuối đúng trên dữ liệu kiểm chuẩn; dữ liệu không thỏa tiền đề thuật toán bị từ chối rõ ràng.

#### UC-TQ-02 — Trực quan hóa mã nguồn người dùng

**Mục tiêu:** Tạo bản ghi thực thi mã nguồn tự viết. **Tác nhân chính:** A-NH; **phụ:** A-JD.

**Kích hoạt:** Trực quan hóa. **Tiền điều kiện:** Đăng nhập, ngôn ngữ nằm trong phạm vi hỗ trợ.

**Đầu vào/ràng buộc:** Mã nguồn, ngôn ngữ/phiên bản, đầu vào; thư viện, kiểu dữ liệu và giới hạn theo C-08.

**Đầu ra:** Mã phiên, bản ghi thực thi và trạng thái tạo.

1. Người học gửi mã nguồn/đầu vào.
2. Hệ thống kiểm tra phạm vi, giao thực thi cách ly và ghi bản ghi thực thi.
3. Hệ thống gắn bản ghi thực thi với phiên bản mã nguồn/đầu vào, mở trình xem khi có dữ liệu hợp lệ.

**Thay thế/ngoại lệ:** Bước 2: sai cú pháp/không hỗ trợ → nêu vị trí/lý do; vòng lặp vô hạn/vượt giới hạn ghi → dừng, đánh dấu Không đầy đủ nếu còn bản ghi thực thi dùng được; lỗi hạ tầng → Lỗi, không gán lỗi chương trình.

**Hậu điều kiện:** Phiên bản ghi thực thi đầy đủ/một phần hoặc lỗi có lý do; không tạo AC. **Quy tắc:** BR-05–BR-07, BR-13; hợp đồng trace mục 3.8. C-08 chưa chốt ngôn ngữ/bộ hỗ trợ/trần thì từ chối tạo phiên thực thi, không tự chọn Python.

**Tiêu chí nghiệm thu (NT-TQ-02):** Bản ghi thực thi đúng mã nguồn/đầu vào; mã nguồn quá hạn bị dừng; cấu trúc chưa hỗ trợ không được minh họa như chạy đúng.

#### UC-TQ-03 — Chạy và xem từng dòng

**Mục tiêu:** Theo dõi thứ tự thực thi. **Tác nhân:** A-NH.

**Kích hoạt:** Next/chọn bước. **Tiền điều kiện:** Có bản ghi thực thi được phép xem.

**Đầu vào/ràng buộc:** Mã phiên, chỉ số bước trong bản ghi thực thi.

**Đầu ra:** Dòng hiện tại, sự kiện thực thi, đầu ra tích lũy tại bước.

1. Người học chọn bước tiếp hoặc bước cần xem.
2. Hệ thống xác định vị trí trong bản ghi thực thi của đúng phiên bản mã nguồn.
3. Hệ thống tô sáng dòng, cập nhật sự kiện/đầu ra tương ứng.

**Thay thế/ngoại lệ:** Bước 2: vượt đầu/cuối → giữ biên và thông báo; mã nguồn đã sửa → yêu cầu tạo bản ghi thực thi mới, không dùng bản ghi thực thi cũ cho mã nguồn mới; bản ghi thực thi bị cắt → chỉ xem đến điểm có dữ liệu.

**Hậu điều kiện:** Con trỏ xem thay đổi, bản ghi thực thi không đổi. **Quy tắc:** BR-13; C-08 về thời điểm ghi trạng thái trước/sau dòng.

**Tiêu chí nghiệm thu (NT-TQ-03):** Bước vòng lặp/đệ quy theo đúng thứ tự thực thi; xem bước không tự tạo lượt chạy mới.

#### UC-TQ-04 — Theo dõi biến, bộ nhớ và luồng thực thi

**Mục tiêu:** Quan sát trạng thái dữ liệu. **Tác nhân:** A-NH.

**Kích hoạt:** Mở khung trạng thái/chuyển bước. **Tiền điều kiện:** Bản ghi thực thi có dữ liệu được hỗ trợ.

**Đầu vào/ràng buộc:** Phiên, bước, phạm vi/hàm/biến được chọn.

**Đầu ra:** Giá trị biến, cấu trúc dữ liệu, tham chiếu/bộ nhớ trong phạm vi và ngăn xếp lời gọi.

1. Người học chọn bước và phạm vi quan sát.
2. Hệ thống lấy trạng thái đã ghi, phân biệt biến theo phạm vi.
3. Hệ thống hiển thị giá trị, quan hệ tham chiếu và lời gọi; ghi rõ loại không hỗ trợ hoặc bị rút gọn.

**Thay thế/ngoại lệ:** Bước 2: biến chưa tồn tại/đã ra khỏi phạm vi → thể hiện trạng thái đó; dữ liệu quá lớn → chỉ báo rút gọn, ghi rõ phạm vi dữ liệu hiển thị; thiếu bản chụp trạng thái → báo thiếu.

**Hậu điều kiện:** Không thay đổi thực thi. **Quy tắc:** BR-13; C-08 về bộ nhớ logic/vật lý, kiểu dữ liệu và tham chiếu.

**Tiêu chí nghiệm thu (NT-TQ-04):** Theo bộ hỗ trợ C-08: biến cùng tên khác scope và frame đệ quy không bị nhập một; alias dùng cùng object ID, cycle không gây tuần tự hóa vô hạn; dữ liệu cắt có nhãn. Không gán bộ nhớ vật lý khi chưa hỗ trợ.

#### UC-TQ-05 — Điều khiển Play, Pause, Next, Previous

**Mục tiêu:** Điều khiển tốc độ/vị trí xem. **Tác nhân:** A-NH.

**Kích hoạt:** Nhấn điều khiển. **Tiền điều kiện:** Có bản ghi thực thi/mô phỏng hợp lệ.

**Đầu vào/ràng buộc:** Lệnh, tốc độ trong khoảng được công bố.

**Đầu ra:** Trạng thái phát, bước hiện tại và các khung đồng bộ.

1. Người học chọn lệnh/tốc độ.
2. Hệ thống cập nhật trạng thái phát hoặc di chuyển một bước.
3. Hệ thống đồng bộ dòng, biến, ngăn xếp lời gọi, đầu ra; dừng tại cuối hoặc breakpoint.

**Thay thế/ngoại lệ:** Bước 2: Previous tại đầu/Next tại cuối → không vượt biên; Pause khi đã dừng → giữ trạng thái; bản ghi thực thi một phần → không phát vượt điểm bị cắt.

**Hậu điều kiện:** Vị trí phát thay đổi, không thực thi ngược mã nguồn. **Quy tắc:** BR-13.

**Tiêu chí nghiệm thu (NT-TQ-05):** Pause dừng bước; Previous rồi Next cho cùng snapshot, không chạy code mới; Play dừng cuối/điểm cắt/breakpoint. Các nút và chọn bước dùng cùng con trỏ, thao tác bàn phím giữ focus.

#### UC-TQ-06 — Quản lý breakpoint

**Mục tiêu:** Dừng tại dòng cần quan sát. **Tác nhân:** A-NH.

**Kích hoạt:** Đặt/bỏ breakpoint. **Tiền điều kiện:** Phiên bản ghi thực thi/mã nguồn còn khớp.

**Đầu vào/ràng buộc:** Dòng thực thi hợp lệ, thao tác đặt/bỏ.

**Đầu ra:** Tập breakpoint và trạng thái dừng.

1. Người học đặt breakpoint trên dòng và chọn Play.
2. Hệ thống kiểm tra dòng, ghi breakpoint cho phiên.
3. Khi phát tới sự kiện của dòng, hệ thống tạm dừng; tiếp tục sẽ vượt sự kiện hiện tại để không kẹt cùng điểm.

**Thay thế/ngoại lệ:** Bước 2: dòng trống/không thực thi → thông báo không hợp lệ; dòng không đi qua → không có lần dừng; sửa mã nguồn → yêu cầu xác lập breakpoint trên phiên mới.

**Hậu điều kiện:** Breakpoint của phiên được cập nhật, bản ghi thực thi giữ nguyên. **Quy tắc:** BR-13; C-08 về sự kiện dòng.

**Tiêu chí nghiệm thu (NT-TQ-06):** Breakpoint trong vòng lặp dừng ở các lần đi qua tiếp theo; tiếp tục không kẹt tại cùng sự kiện; bỏ breakpoint thì không còn dừng ở đó.

### 4.5. Lộ trình học tập cá nhân

#### UC-LH-01 — Đánh giá năng lực ban đầu

**Mục tiêu:** Thu thập căn cứ lập lộ trình. **Tác nhân:** A-NH; A-JD chấm bài.

**Kích hoạt:** Bắt đầu đánh giá. **Tiền điều kiện:** Có bộ đánh giá được công bố.

**Đầu vào/ràng buộc:** Bộ đánh giá/phiên bản, bài làm; thời hạn/lượt làm theo C-07.

**Đầu ra:** Phiên đánh giá và kết quả theo chủ đề.

1. Người học bắt đầu; hệ thống tạo phiên và giao bộ bài.
2. Người học làm/nộp bài; hệ thống chấm và lưu theo phiên.
3. Khi kết thúc và đủ kết quả, hệ thống tổng hợp theo tiêu chí đã công bố.

**Thay thế/ngoại lệ:** Bước 1: không có bộ hợp lệ → không bắt đầu; bước 2: gián đoạn → vào lại nếu phiên còn hiệu lực; bước 3: chưa chấm xong/thiếu dữ liệu → ghi chưa đủ, không kết luận sai về năng lực.

**Hậu điều kiện:** Kết quả gắn người học/bộ đánh giá hoặc phiên còn chưa hoàn tất. **Quy tắc:** BR-03–BR-08, BR-14; C-07.

**Tiêu chí nghiệm thu (NT-LH-01):** Nộp lại không tạo thêm bài đánh giá; thiếu verdict không bị tính như trả lời sai; lưu được phiên bản tiêu chí đã dùng.

#### UC-LH-02 — Xây dựng và quản lý lộ trình

**Mục tiêu:** Có kế hoạch học phù hợp. **Tác nhân:** A-NH.

**Kích hoạt:** Tạo/Xem lộ trình. **Tiền điều kiện:** Có nội dung và quan hệ tiên quyết hợp lệ.

**Đầu vào/ràng buộc:** Mục tiêu học/chủ đề, kết quả đánh giá nếu có; mô hình theo C-07.

**Đầu ra:** Lộ trình có thứ tự, nội dung, bài và mục tiêu.

1. Người học chọn mục tiêu, yêu cầu tạo lộ trình.
2. Hệ thống lấy căn cứ năng lực và xác định các chủ đề/bài theo quy tắc được duyệt.
3. Hệ thống hiển thị lộ trình/lý do; người học xác nhận sử dụng.

**Thay thế/ngoại lệ:** Bước 2: chưa đánh giá → yêu cầu đánh giá hoặc dùng lộ trình mặc định nếu chính sách cho phép; thiếu nội dung/tiên quyết có vòng → báo không tạo được; bước 3: hủy → giữ lộ trình đang dùng.

**Hậu điều kiện:** Lộ trình được xác nhận có phiên bản, không mất tiến độ cũ. **Quy tắc:** BR-14, BR-17; C-07.

**Tiêu chí nghiệm thu (NT-LH-02):** Thứ tự không vi phạm tiên quyết; lý do không viện dẫn dữ liệu không có; hủy xác nhận không thay lộ trình.

#### UC-LH-03 — Học theo chủ đề

**Mục tiêu:** Học lý thuyết và luyện bài trong kế hoạch. **Tác nhân:** A-NH.

**Kích hoạt:** Mở một chủ đề. **Tiền điều kiện:** Chủ đề công bố, đáp ứng điều kiện mở theo C-07.

**Đầu vào/ràng buộc:** Lộ trình, chủ đề, nội dung/bài được chọn.

**Đầu ra:** Tài liệu, bộ bài, trạng thái học.

1. Người học mở chủ đề.
2. Hệ thống kiểm tra quyền/tiên quyết, hiển thị nội dung và bài.
3. Người học học và giải bài qua nhóm UC-LT; hệ thống cập nhật hoạt động/tiến độ theo tiêu chí.

**Thay thế/ngoại lệ:** Bước 2: chủ đề khóa → nêu tiên quyết còn thiếu; nội dung lưu trữ → thông báo/thay thế theo phiên bản, không mất lịch sử; bước 3: chỉ mở trang → không tự ghi nhận thành thạo.

**Hậu điều kiện:** Hoạt động và kết quả hợp lệ được liên kết lộ trình. **Quy tắc:** BR-05, BR-14, BR-17; C-07.

**Tiêu chí nghiệm thu (NT-LH-03):** Làm bài cập nhật đúng chủ đề; xem lý thuyết không tự tạo AC; chủ đề khóa không mở được qua URL trực tiếp.

#### UC-LH-04 — Xem tiến độ và mức độ thành thạo

**Mục tiêu:** Biết kết quả học theo chủ đề. **Tác nhân:** A-NH.

**Kích hoạt:** Mở Tiến độ. **Tiền điều kiện:** Có lộ trình hoặc dữ liệu đánh giá.

**Đầu vào/ràng buộc:** Người học hiện tại, lộ trình/chủ đề, phiên bản tiêu chí.

**Đầu ra:** Tiến độ, mức thành thạo, dữ liệu căn cứ và phần còn thiếu.

1. Người học chọn chủ đề/lộ trình.
2. Hệ thống tổng hợp bài phân biệt và các chỉ số được mô hình yêu cầu.
3. Hệ thống hiển thị kết quả kèm phiên bản tiêu chí, thế hệ và thời điểm; mô hình chưa được duyệt thì chỉ hiển thị lịch sử có thật cùng trạng thái chưa cấu hình.

**Thay thế/ngoại lệ:** Bước 2: bộ bài rỗng/thiếu dữ liệu → Chưa đủ dữ liệu, không chia cho 0; bước 3: có chấm lại → tính lại, đánh dấu thay đổi nếu có.

**Hậu điều kiện:** Người học xem được căn cứ; không tự thay tiêu chí. **Quy tắc:** BR-05, BR-08, BR-14; C-07.

**Tiêu chí nghiệm thu (NT-LH-04):** AC lặp không tăng tiến độ; bộ rỗng/mô hình thiếu không hiện 100% hay năng lực 0. Chấm lại làm sai AC phải tính lại kết quả dù người học từ chối đổi kế hoạch; cùng dữ liệu/phiên bản cho cùng đánh giá.

#### UC-LH-05 — Phân tích mạnh/yếu và đề xuất bài

**Mục tiêu:** Chọn nội dung cần luyện tiếp. **Tác nhân:** A-NH.

**Kích hoạt:** Mở Đề xuất. **Tiền điều kiện:** Có ngân hàng bài và mô hình được cấu hình.

**Đầu vào/ràng buộc:** Năng lực theo chủ đề, lịch sử, bài khả dụng và quy tắc phiên bản C-07.

**Đầu ra:** Phân tích và bài đề xuất có lý do.

1. Người học yêu cầu đề xuất.
2. Hệ thống xác định chủ đề cần bổ sung và chọn bài theo mô hình đã duyệt.
3. Hệ thống hiển thị bài, độ khó và căn cứ lựa chọn, cho mở bài luyện.

**Thay thế/ngoại lệ:** Bước 2: thiếu dữ liệu → yêu cầu đánh giá/hiển thị lộ trình mặc định có nhãn; hết bài phù hợp → thông báo, không lặp bài đã AC như bài mới; bài mất quyền truy cập → loại khỏi kết quả.

**Hậu điều kiện:** Có gợi ý truy nguyên được, chưa thay lộ trình. **Quy tắc:** BR-01, BR-14; C-07.

**Tiêu chí nghiệm thu (NT-LH-05):** Đề xuất không chứa bài bị khóa; lý do khớp dữ liệu thực tế; thiếu dữ liệu không bị gắn nhãn “yếu” vô căn cứ.

#### UC-LH-06 — Điều chỉnh lộ trình theo kết quả

**Mục tiêu:** Cập nhật kế hoạch khi năng lực thay đổi. **Tác nhân:** A-NH; hệ thống xử lý sự kiện học.

**Kích hoạt:** Có kết quả mới hoặc chọn Cập nhật lộ trình. **Tiền điều kiện:** Có lộ trình hiện hành.

**Đầu vào/ràng buộc:** Lộ trình cũ, kết quả mới, mô hình/tiêu chí phiên bản C-07.

**Đầu ra:** Phương án thay đổi và lộ trình phiên bản mới nếu áp dụng.

1. Hệ thống tính lại sự thật tiến độ/năng lực theo phiên bản đã duyệt, rồi tính phương án đổi kế hoạch; hai loại thay đổi được hiển thị riêng.
2. Hệ thống hiển thị phần thêm/bớt/đổi thứ tự và lý do.
3. Người học xác nhận thay kế hoạch; hệ thống lưu bản kế hoạch mới, bảo toàn lịch sử kết quả và kiểm tra lại tiên quyết theo sự thật hiện hành.

**Thay thế/ngoại lệ:** Bước 1: không cần đổi → giữ bản hiện tại; bước 3: từ chối → chỉ giữ kế hoạch, không giữ tiến độ sai; có kết quả mới trong lúc xác nhận → tính lại phương án, yêu cầu xem lại trước khi áp dụng.

**Hậu điều kiện:** Chỉ một bản lộ trình hiện hành, lịch sử còn nguyên. **Quy tắc:** BR-08, BR-14, BR-17; C-07.

**Tiêu chí nghiệm thu (NT-LH-06):** Từ chối không sửa kế hoạch nhưng AC→WA vẫn sửa tiến độ/điều kiện mở khóa; bản cũ còn lịch sử. Áp dụng không xóa kết quả thật; phương án dựa dữ liệu cũ không ghi đè bản mới.

### 4.6. Xếp hạng và thành tích

#### UC-XH-01 — Xem bảng xếp hạng người dùng và đội

**Mục tiêu:** So sánh thành tích theo tiêu chí công bố. **Tác nhân:** A-KH, A-NH.

**Kích hoạt:** Mở Xếp hạng. **Tiền điều kiện:** Bảng được công khai hoặc có quyền xem.

**Đầu vào/ràng buộc:** Chọn bảng Rating cá nhân, PP, số bài đã giải hoặc kết quả đội trong cuộc thi; bộ lọc và trang. Mỗi bảng ghi rõ tiêu chí, không cộng chung các loại điểm.

**Đầu ra:** Thứ hạng và giá trị dùng xếp hạng.

1. Người xem chọn bảng và tiêu chí.
2. Hệ thống lấy dữ liệu theo cùng phạm vi/thời điểm, xử lý hòa theo cấu hình.
3. Hệ thống hiển thị danh sách, tiêu chí và thời điểm cập nhật.

**Thay thế/ngoại lệ:** Bước 2: chưa có Rating thì ghi chưa được xếp hạng; không có kết quả thì danh sách rỗng. Đội không có Rating riêng, xem hạng theo cuộc thi.

**Hậu điều kiện:** Không sửa thành tích. **Quy tắc:** BR-01, BR-15, BR-20; bảng người dùng tham chiếu [V18], PP/Rating tại mục 3.5.

**Tiêu chí nghiệm thu (NT-XH-01):** Thứ tự đúng tiêu chí; cùng Rating thì đồng hạng trong bảng Rating, cùng PP/số bài thì đồng hạng trên bảng tương ứng; tên chỉ dùng để ổn định thứ tự hiển thị. Bảng đội không dùng tổng Rating cá nhân.

#### UC-XH-02 — Tính, cập nhật và phân loại Rating

**Mục tiêu:** Cập nhật điểm thi đấu có căn cứ. **Tác nhân:** A-BS/A-QT có quyền chốt; hệ thống xử lý cập nhật.

**Kích hoạt:** Chốt hoặc chốt lại kết quả. **Tiền điều kiện:** Cuộc thi được đánh dấu tính Rating, kết quả đã chốt và có dữ liệu lịch sử cần thiết.

**Đầu vào/ràng buộc:** Thứ hạng với khóa điểm/thời gian/phá hòa, mean trước thi, số lần tính Rating, lịch sử performance và điều kiện đủ tư cách theo mục 3.5.

**Đầu ra:** Rating trước/sau, biến động, phân loại và lịch sử.

1. Hệ thống kiểm tra trạng thái chốt và điều kiện tính.
2. Hệ thống tính theo mô hình, kiểm tra tính đầy đủ và lưu một đợt cập nhật.
3. Hệ thống công bố Rating/phân loại, ghi dữ liệu căn cứ.

**Thay thế/ngoại lệ:** Bước 1: thi ảo/không tính Rating → bỏ qua có lý do; bước 2: thiếu dữ liệu/mô hình → chưa cập nhật; tính lại quá khứ → tính lại chuỗi phụ thuộc theo thứ tự thời gian, không chỉ sửa một mốc rời rạc.

**Hậu điều kiện:** Mỗi người/cuộc thi chỉ có một kết quả Rating hiện hành. **Quy tắc:** BR-08, BR-12, BR-15, BR-16; thuật toán và ngưỡng phân loại cố định theo [V10]. C-06 chỉ xác định chính sách từng cuộc thi.

**Tiêu chí nghiệm thu (NT-XH-02):** Đầu vào chuẩn cho cùng kết quả với hàm tham chiếu [V10], gồm người mới, đồng hạng, dưới hai người và danh sách loại trừ; xử lý lặp không cộng hai lần; sửa kỳ cũ tính lại chuỗi sau đó.

#### UC-XH-03 — Xem lịch sử và biểu đồ Rating

**Mục tiêu:** Theo dõi thay đổi điểm. **Tác nhân:** A-NH; A-KH khi công khai.

**Kích hoạt:** Mở Rating. **Tiền điều kiện:** Có quyền xem hồ sơ.

**Đầu vào/ràng buộc:** Mã người dùng cá nhân, khoảng thời gian và thế hệ kết quả có quyền xem; không nhận đội làm đối tượng Rating.

**Đầu ra:** Mốc trước/sau, biến động, cuộc thi và biểu đồ cùng dữ liệu.

1. Người xem chọn hồ sơ/khoảng thời gian.
2. Hệ thống lấy lịch sử Rating hiện hành, kèm chỉ báo hiệu chỉnh.
3. Hệ thống hiển thị bảng và biểu đồ thống nhất.

**Thay thế/ngoại lệ:** Bước 2: chưa có Rating → ghi Chưa có dữ liệu, không coi là 0; bước 3: mốc đang tính lại → đánh dấu chưa hoàn tất, không trộn mốc cũ/mới như chuỗi đã chốt.

**Hậu điều kiện:** Không sửa Rating. **Quy tắc:** BR-01, BR-08, BR-15.

**Tiêu chí nghiệm thu (NT-XH-03):** Bảng/biểu đồ cùng mốc và giá trị; không có cuộc thi tính Rating thì hiển thị trạng thái chưa có lịch sử.

#### UC-XH-04 — Xem thống kê luyện tập

**Mục tiêu:** Biết hiệu quả luyện bài. **Tác nhân:** A-NH; khách chỉ xem phần công khai.

**Kích hoạt:** Mở Thống kê. **Tiền điều kiện:** Có quyền xem phạm vi.

**Đầu vào/ràng buộc:** Người dùng, chủ đề, độ khó, thời gian, ngữ cảnh.

**Đầu ra:** Số bài phân biệt đã AC, bài mới đạt điểm phần, số lượt nộp, tỷ lệ AC và phân bố theo chủ đề/độ khó.

1. Người xem chọn bộ lọc.
2. Hệ thống đếm bài phân biệt và lượt có verdict AC, PAC, WA, TLE, MLE, OLE, IR, RTE hoặc CE; loại chạy thử, IE, AB, SC và lượt chưa hoàn tất khỏi mẫu số tỷ lệ AC.
3. Hệ thống hiển thị số liệu kèm mẫu số và phạm vi.

**Thay thế/ngoại lệ:** Bước 2: mẫu số 0 → tỷ lệ Chưa có dữ liệu; chấm lại → dùng verdict hiện hành; bài nhiều nhãn chủ đề → có thể hiện ở nhiều chủ đề nhưng tổng số bài phân biệt không cộng trùng.

**Hậu điều kiện:** Không đổi bài nộp. **Quy tắc:** BR-05, BR-08, BR-18; tỷ lệ AC = lượt AC / lượt có verdict trong tập quy định × 100%. Đây là định nghĩa thống kê của đề tài; không khẳng định trùng mọi bộ đếm VNOJ.

**Tiêu chí nghiệm thu (NT-XH-04):** 1 AC, 1 WA, 1 IE cho tỷ lệ 50%; AC lặp không tăng số bài phân biệt; mẫu rỗng không gây chia 0.

#### UC-XH-05 — Xem Activity Heatmap

**Mục tiêu:** Xem phân bố hoạt động theo ngày. **Tác nhân:** A-NH; khách theo công bố.

**Kích hoạt:** Mở Hoạt động. **Tiền điều kiện:** Có quyền xem.

**Đầu vào/ràng buộc:** Người dùng, khoảng ngày, loại hoạt động theo C-11.

**Đầu ra:** Lưới ngày, số lượng và chú giải mức màu.

1. Người xem chọn khoảng ngày.
2. Hệ thống gom sự kiện theo múi giờ và loại hoạt động đã công bố.
3. Hệ thống hiển thị ô ngày; chọn ô xem số lượng/chi tiết được phép.

**Thay thế/ngoại lệ:** Bước 2: ngày không có hoạt động → 0; chưa có dữ liệu → lưới trống có giải thích; sự kiện truyền lặp → không đếm hai lần.

**Hậu điều kiện:** Không tạo hoạt động mới. **Quy tắc:** BR-01, BR-05; C-11.

**Tiêu chí nghiệm thu (NT-XH-05):** Sự kiện sát nửa đêm thuộc đúng ngày theo múi giờ; tổng ô khớp loại hoạt động công bố; không lộ chi tiết bài riêng.

#### UC-XH-06 — Theo dõi Streak

**Mục tiêu:** Theo dõi chuỗi ngày luyện tập. **Tác nhân:** A-NH.

**Kích hoạt:** Mở thành tích hoặc có sự kiện đủ điều kiện. **Tiền điều kiện:** Quy tắc ngày hợp lệ theo C-11 đã được cấu hình.

**Đầu vào/ràng buộc:** Lịch sử sự kiện, múi giờ, ngày hiện tại.

**Đầu ra:** Chuỗi hiện tại, dài nhất, các ngày được tính.

1. Hệ thống xác định ngày thỏa điều kiện luyện tập.
2. Hệ thống tính chuỗi liên tiếp, phân biệt hôm nay chưa kết thúc với ngày đã bỏ lỡ.
3. Người học mở thành tích; hệ thống hiển thị chỉ số và điều kiện duy trì.

**Thay thế/ngoại lệ:** Bước 1: hoạt động chưa đủ điều kiện → không tính; chấm lại làm đổi ngày đạt → tính lại; bước 2: chưa có ngày đạt → 0; cách bảo toàn chuỗi khi hôm nay chưa có hoạt động theo C-11.

**Hậu điều kiện:** Chỉ số truy nguyên được từ lịch sử. **Quy tắc:** BR-05, BR-08; C-11.

**Tiêu chí nghiệm thu (NT-XH-06):** Nhiều hoạt động một ngày chỉ tạo một ngày chuỗi; ngày thiếu đã kết thúc ngắt chuỗi; xử lý đúng ranh giới ngày.

#### UC-XH-07 — Xem điểm luyện tập và cơ cấu điểm

**Mục tiêu:** Giải thích PP trên hồ sơ. **Tác nhân:** A-NH; khách theo công bố.

**Kích hoạt:** Mở Thống kê điểm luyện tập. **Tiền điều kiện:** Có quyền xem hồ sơ.

**Đầu vào/ràng buộc:** Người dùng và phạm vi bài công khai.

**Đầu ra:** PP, phần điểm trọng số, phần thưởng AC, tối đa 300 bài đóng góp.

1. Người xem mở cơ cấu điểm.
2. Hệ thống lấy điểm tốt nhất mỗi bài, sắp giảm và tính theo mục 3.5.
3. Hệ thống hiển thị điểm gốc, trọng số và đóng góp từng bài.

**Thay thế/ngoại lệ:** Bước 2: chưa có bài thì PP bằng 0; điểm bị chấm lại thì tính lại từ kết quả hiện hành.

**Hậu điều kiện:** Không làm đổi điểm của bài nộp. **Quy tắc:** BR-05, BR-08, BR-20; công thức [V08], chọn bài [V09].

**Tiêu chí nghiệm thu (NT-XH-07):** Không cộng hai lần cùng bài; ví dụ một bài đạt 100 điểm và AC cho PP 100,05; không tính bài riêng vào PP công khai.

### 4.7. Quản trị hệ thống

#### UC-QT-01 — Quản lý tài khoản

**Mục tiêu:** Tra cứu và kiểm soát trạng thái tài khoản. **Tác nhân:** A-QT.

**Kích hoạt:** Mở Quản lý người dùng. **Tiền điều kiện:** Có quyền quản lý tài khoản.

**Đầu vào/ràng buộc:** Bộ lọc, tài khoản đích, khóa/mở khóa, lý do bắt buộc khi đổi trạng thái.

**Đầu ra:** Danh sách/trạng thái và nhật ký.

1. Quản trị tìm và chọn tài khoản.
2. Hệ thống hiển thị dữ liệu được phép; quản trị chọn thao tác, nhập lý do, xác nhận.
3. Hệ thống kiểm tra quyền, cập nhật và vô hiệu hóa phiên nếu khóa.

**Thay thế/ngoại lệ:** Bước 3: không có quyền → từ chối; thao tác có thể khóa quản trị cuối cùng → từ chối, kể cả hai yêu cầu đồng thời; lỗi lưu → không đổi trạng thái.

**Hậu điều kiện:** Trạng thái và quyền truy cập có hiệu lực nhất quán, lịch sử bài nộp còn nguyên. **Quy tắc:** BR-01, BR-02, BR-16.

**Tiêu chí nghiệm thu (NT-QT-01):** Khóa làm phiên cũ mất quyền; mở khóa không xóa lịch sử; nhật ký có lý do và người thực hiện.

#### UC-QT-02 — Phân quyền người dùng

**Mục tiêu:** Cấp/thu hồi quyền theo phạm vi. **Tác nhân:** A-QT có quyền phân quyền.

**Kích hoạt:** Chỉnh Vai trò/quyền. **Tiền điều kiện:** Tài khoản đích tồn tại.

**Đầu vào/ràng buộc:** Người dùng, quyền/vai trò, tài nguyên/phạm vi, lý do; không tự cấp vượt quyền được ủy nhiệm.

**Đầu ra:** Tập quyền hiệu lực và nhật ký.

1. Quản trị chọn tài khoản và quyền cần đổi.
2. Hệ thống kiểm tra khả năng cấp quyền và ràng buộc quản trị cuối cùng.
3. Quản trị xác nhận; hệ thống lưu, áp dụng ngay cho truy cập tiếp theo.

**Thay thế/ngoại lệ:** Bước 2: cấp vượt thẩm quyền/thu hồi quản trị cuối → từ chối; bước 3: xung đột thay đổi → tải lại trước khi xác nhận, không ghi đè âm thầm.

**Hậu điều kiện:** Quyền mới có hiệu lực hoặc giữ nguyên khi lỗi. **Quy tắc:** BR-01, BR-02, BR-16.

**Tiêu chí nghiệm thu (NT-QT-02):** Bỏ quyền đọc test/code khiến yêu cầu tiếp theo trên trang/diff/export bị từ chối dù giao diện cũ còn mở. Không tự nâng quyền hoặc thu hồi đồng thời mất quản trị cuối; cấp tài khoản quản trị đầu tiên theo thủ tục vận hành mục 5.

#### UC-QT-03 — Quản lý bài tập và nguồn dữ liệu

**Mục tiêu:** Tạo/cập nhật/công bố/lưu trữ đề hợp lệ. **Tác nhân:** A-BS/A-QT theo phân công.

**Kích hoạt:** Quản lý bài. **Tiền điều kiện:** Có quyền biên soạn/công bố tương ứng.

**Đầu vào/ràng buộc:** Đề, vào/ra, ví dụ, nhãn chủ đề, độ khó, giới hạn, nguồn/tác giả, giấy phép/căn cứ sử dụng; bộ ca kiểm thử theo UC-QT-05.

**Đầu ra:** Phiên bản bài và trạng thái.

1. Người biên soạn tạo/sửa nháp và thông tin mô tả nguồn.
2. Hệ thống kiểm tra trường bắt buộc, liên kết ca kiểm thử và cấu hình.
3. Người có quyền duyệt/công bố xác nhận; hệ thống công bố hoặc lưu trữ và ghi phiên bản.

**Thay thế/ngoại lệ:** Bước 2: thiếu ca kiểm thử/căn cứ sử dụng → không công bố; bước 3: bài đã có bài nộp → không xóa mất lịch sử; thay đổi phục vụ cuộc thi đang thi → qua quy trình sửa sai BR-10.

**Hậu điều kiện:** Bài có phiên bản hợp lệ; bài cũ vẫn truy nguyên được. **Quy tắc:** BR-01, BR-10, BR-16, BR-17; C-12 về nguồn thực tế.

**Tiêu chí nghiệm thu (NT-QT-03):** Nháp không lộ cho khách; không công bố khi thiếu dữ liệu bắt buộc; lưu trữ không làm mất bản đề đã dùng để chấm.

#### UC-QT-04 — Quản lý chủ đề, danh mục và độ khó

**Mục tiêu:** Tổ chức ngân hàng bài nhất quán. **Tác nhân:** A-BS/A-QT có quyền.

**Kích hoạt:** Quản lý danh mục. **Tiền điều kiện:** Được cấp quyền tài nguyên.

**Đầu vào/ràng buộc:** Tên, mã, mức độ khó/thứ tự và quan hệ phân loại; không trùng mã.

**Đầu ra:** Danh mục cập nhật.

1. Người quản lý chọn tạo/sửa/lưu trữ danh mục.
2. Hệ thống kiểm tra trùng, quan hệ và bài đang tham chiếu.
3. Hệ thống lưu và cập nhật lựa chọn tìm kiếm/biên soạn.

**Thay thế/ngoại lệ:** Bước 2: mã trùng/quan hệ sai → từ chối; xóa mục có tham chiếu → yêu cầu chuyển tham chiếu hoặc lưu trữ, không xóa mất liên kết.

**Hậu điều kiện:** Phân loại hợp lệ, lịch sử đánh giá giữ phiên bản liên quan. **Quy tắc:** BR-02, BR-14, BR-16, BR-17.

**Tiêu chí nghiệm thu (NT-QT-04):** Không có mã trùng; bài vẫn tra cứu được khi danh mục lưu trữ; sửa độ khó không âm thầm thay tiêu chí đánh giá lịch sử.

#### UC-QT-05 — Quản lý ca kiểm thử và cấu hình chấm bài

**Mục tiêu:** Chuẩn bị bộ chấm đúng và có thể tái lập. **Tác nhân:** A-BS/A-QT có quyền ca kiểm thử; **phụ:** A-JD.

**Kích hoạt:** Mở bộ ca kiểm thử của bài. **Tiền điều kiện:** Bài đã tồn tại.

**Đầu vào/ràng buộc:** Test mẫu/ẩn, nhóm test và trọng số, đáp án, checker dựng sẵn/tùy chỉnh, điểm tối đa, cho phép điểm phần, giới hạn theo ngôn ngữ, chương trình tham chiếu và sai có chủ đích.

**Đầu ra:** Bộ test/checker/cấu hình phiên bản, mức công bố dữ liệu/kết quả/feedback và kết quả kiểm chứng.

1. Người quản lý nhập/sửa ca kiểm thử, phân loại mẫu/ẩn và cấu hình.
2. Hệ thống kiểm tra cấu trúc, chạy kiểm chứng lời giải tham chiếu và chương trình kiểm chuẩn.
3. Người có quyền xác nhận; hệ thống kích hoạt phiên bản hợp lệ cho các lần chấm mới.

**Thay thế/ngoại lệ:** Bước 2: lời giải đúng không qua/ca kiểm thử sai định dạng → không kích hoạt; chương trình kiểm chuẩn chưa đủ → ghi thiếu kiểm chứng; bước 3: có bài cũ → không tự ghi đè kết quả, chấm lại qua UC-QT-09.

**Hậu điều kiện:** Bộ ca kiểm thử được kiểm tra và giữ phiên bản. **Quy tắc:** BR-06–BR-08, BR-16–BR-19, BR-22; checker [V04], tổng hợp [V06], quyền/giới hạn [V07].

**Tiêu chí nghiệm thu (NT-QT-05):** Bộ sai/nhóm rỗng/thang chưa diễn giải/checker treo không kích hoạt. Test đúng/sai/đáp án khác nhau có oracle; test batch lệch thang và scale raw/contest chỉ qua khi C-05 có ánh xạ đã kiểm chứng. Quyền và manifest theo mục 3.6, BR-19.

#### UC-QT-06 — Quản lý cuộc thi và luật chấm

**Mục tiêu:** Thiết lập/vận hành vòng đời cuộc thi. **Tác nhân:** A-BS/A-QT có phân công.

**Kích hoạt:** Tạo/sửa/sao chép/mở/chốt/hủy cuộc thi. **Tiền điều kiện:** Có quyền thao tác tương ứng.

**Đầu vào/ràng buộc:** Lịch, đăng ký, bộ đề, thể thức/tham số tại mục 3.4, giới hạn lượt nộp, đóng băng bảng điểm, mức công bố, điều kiện tính Rating và điều lệ.

**Đầu ra:** Cuộc thi/trạng thái và phiên bản điều lệ.

1. Người tổ chức tạo cuộc thi mới hoặc sao chép cấu hình/bộ đề, chỉnh thời gian và kiểm tra trước công bố.
2. Hệ thống kiểm tra lịch, bài/ca kiểm thử, luật và điều kiện tính Rating.
3. Người tổ chức xác nhận; hệ thống chuyển trạng thái, mở/đóng quyền theo lịch; khi chốt thì kích hoạt UC-XH-02 nếu đủ điều kiện.

**Thay thế/ngoại lệ:** Bước 2: thiếu luật, quyền, test, ánh xạ thang điểm hoặc policy cần dùng → không mở. Bước 3: còn kết quả chưa giải quyết → chưa chốt; hủy có lý do. Kỳ đã rated chưa có policy C-06 thì lưu yêu cầu chờ xử lý; sửa/hủy có policy phải tính lại chuỗi phụ thuộc trước công bố.

**Hậu điều kiện:** Trạng thái và quyền thi nhất quán. **Quy tắc:** BR-08–BR-12, BR-15–BR-19, BR-21; quyền tổ chức tại C-03. Sao chép không sao chép thí sinh, bài nộp hoặc Rating; tham chiếu công cụ cuộc thi [V14].

**Tiêu chí nghiệm thu (NT-QT-06):** Không mở cuộc thi thiếu ca kiểm thử/luật; không chốt khi còn kết quả chưa rõ; chốt lặp không cập nhật Rating hai lần.

#### UC-QT-07 — Quản lý thí sinh và đội dự thi

**Mục tiêu:** Kiểm soát tư cách và đội hình. **Tác nhân:** A-BS/A-QT được phân công.

**Kích hoạt:** Mở Danh sách đăng ký. **Tiền điều kiện:** Cuộc thi tồn tại.

**Đầu vào/ràng buộc:** Đăng ký, duyệt/từ chối/loại, lý do, đội hình; theo điều lệ C-03.

**Đầu ra:** Trạng thái đăng ký và bản chụp trạng thái đội hình dự thi.

1. Người tổ chức lọc/xem hồ sơ đăng ký.
2. Người tổ chức chọn xử lý, nhập lý do; hệ thống kiểm tra quy tắc.
3. Hệ thống cập nhật quyền tham gia, ghi nhật ký/thông báo; khóa đội hình khi bắt đầu.

**Thay thế/ngoại lệ:** Bước 2: thay đội hình đã khóa → từ chối chỉnh trực tiếp; cần xử lý vi phạm → quy trình có lý do và tính lại kết quả; bước 3: bản đăng ký đã đổi → yêu cầu xem lại.

**Hậu điều kiện:** Tư cách thi và lịch sử nhất quán. **Quy tắc:** BR-01, BR-08–BR-11, BR-16.

**Tiêu chí nghiệm thu (NT-QT-07):** Từ chối đăng ký không còn quyền nộp thi; mọi loại thí sinh có lý do; đội hình cũ không mất khi sửa đội hiện tại.

#### UC-QT-08 — Giám sát Judge Server và hàng đợi

**Mục tiêu:** Phát hiện/khắc phục gián đoạn chấm. **Tác nhân:** A-VH/A-QT được cấp quyền.

**Kích hoạt:** Mở giám sát hoặc có cảnh báo. **Tiền điều kiện:** Có máy chấm đã đăng ký vận hành.

**Đầu vào/ràng buộc:** Máy chấm/hàng đợi, bộ lọc, yêu cầu tạm ngừng nhận việc/khôi phục.

**Đầu ra:** Sức khỏe, tải, công việc kẹt và kết quả thao tác.

1. Người vận hành xem trạng thái, thời điểm báo sống, tải và lỗi.
2. Người vận hành chọn tạm ngừng giao việc hoặc xử lý công việc treo có lý do.
3. Hệ thống ngừng giao mới/khôi phục có kiểm soát, giữ liên kết bài nộp và nhật ký.

**Thay thế/ngoại lệ:** Bước 1: mất liên lạc → hiển thị Không xác định/Mất kết nối, không báo khỏe; bước 3: tiến trình chấm cũ trả kết quả sau phục hồi → chỉ lượt hợp lệ được nhận; máy chấm lỗi không làm mất bài.

**Hậu điều kiện:** Trạng thái vận hành được ghi, công việc không bị nhân kết quả. **Quy tắc:** BR-03, BR-04, BR-08, BR-16; C-10 về ngưỡng cảnh báo/phục hồi.

**Tiêu chí nghiệm thu (NT-QT-08):** Tạm ngừng không giao việc mới; mất tiến trình chấm giữ được bài; kết quả muộn không ghi đè lượt mới.

#### UC-QT-09 — Tra cứu và chấm lại bài nộp

**Mục tiêu:** Sửa kết quả khi bộ chấm/hạ tầng có vấn đề. **Tác nhân:** A-VH/A-QT có quyền; A-BS nếu được cấp riêng.

**Kích hoạt:** Chấm lại. **Tiền điều kiện:** Có bài nộp và phiên bản cấu hình mục tiêu.

**Đầu vào/ràng buộc:** Danh sách bài, bộ ca kiểm thử/cấu hình đích, lý do, xác nhận phạm vi tác động.

**Đầu ra:** Đợt/lượt chấm lại và kết quả tổng hợp mới.

1. Người có quyền tra cứu, chọn bài và xem phạm vi ảnh hưởng.
2. Người đó xác nhận lý do/cấu hình; hệ thống tạo đợt chấm lại giữ lịch sử cũ.
3. Hệ thống chấm/tái tính vào thế hệ riêng gồm PP, thống kê, contest, chuỗi Rating và tiến độ. Chỉ chuyển phiên bản công khai khi đủ và nhất quán; lỗi hoặc kết quả cũ trả muộn không ghi đè bản hợp lệ.

**Thay thế/ngoại lệ:** Bước 2: cấu hình không hợp lệ → từ chối; bước 3: chấm lại lỗi hạ tầng → giữ kết quả hợp lệ trước đó làm hiện hành, báo đợt chưa hoàn tất; kết quả đợt cũ đến muộn → không ghi đè.

**Hậu điều kiện:** Kết quả mới truy nguyên được, dữ liệu liên quan nhất quán hoặc có trạng thái đang tái tính. **Quy tắc:** BR-04, BR-08, BR-15, BR-16, BR-18, BR-20. Đợt lỗi theo mục 3.6.

**Tiêu chí nghiệm thu (NT-QT-09):** Tra được người/lý do/manifest/thế hệ; kết quả muộn không ghi đè; AC→WA tính lại cả tiến độ và PP. Đợt lỗi giữ bộ số liệu hợp lệ cũ, không trộn Rating mới với điểm thi cũ.

#### UC-QT-10 — Quản lý nội dung học, gợi ý và lời giải

**Mục tiêu:** Cung cấp nội dung học hợp lệ. **Tác nhân:** A-BS/A-QT theo phân công.

**Kích hoạt:** Biên soạn nội dung. **Tiền điều kiện:** Có bài/chủ đề liên quan và quyền tương ứng.

**Đầu vào/ràng buộc:** Nội dung, bài/chủ đề hoặc mô phỏng, nguồn/tác giả, phiên bản/bộ hỗ trợ và điều kiện công bố; mô phỏng có bộ kiểm chuẩn theo C-08.

**Đầu ra:** Phiên bản nội dung và quyền hiển thị.

1. Người biên soạn tạo/sửa bản nháp.
2. Hệ thống kiểm tra liên kết, dữ liệu và điều kiện công bố; mô phỏng phải qua bộ kiểm chuẩn, mọi mã thực thi theo mục 3.6.
3. Người có quyền duyệt/công bố/lưu trữ; hệ thống áp dụng và ghi phiên bản.

**Thay thế/ngoại lệ:** Bước 2: thiếu nguồn/liên kết sai → không công bố; bước 3: hạn chế cuộc thi còn hiệu lực → không hiển thị cho thí sinh dù nội dung đã công bố chung; sửa đồng thời → yêu cầu tải lại.

**Hậu điều kiện:** Nội dung đúng phạm vi, lịch sử học vẫn truy nguyên được. **Quy tắc:** BR-01, BR-10, BR-16, BR-17.

**Tiêu chí nghiệm thu (NT-QT-10):** Nháp không lộ; lời giải không vượt khóa cuộc thi; phiên bản mới không làm mất nội dung lịch sử được lưu.

#### UC-QT-11 — Kiểm duyệt thảo luận

**Mục tiêu:** Xử lý nội dung không phù hợp. **Tác nhân:** A-BS/A-QT có quyền kiểm duyệt.

**Kích hoạt:** Mở hàng chờ duyệt hoặc chọn bài viết trong phạm vi quản lý. **Tiền điều kiện:** Thuộc phạm vi quản lý.

**Đầu vào/ràng buộc:** Bài viết, duyệt/ẩn/khôi phục, lý do bắt buộc khi ẩn.

**Đầu ra:** Trạng thái kiểm duyệt và nhật ký.

1. Người kiểm duyệt đọc nội dung và ngữ cảnh.
2. Người đó chọn thao tác/lý do; hệ thống kiểm tra quyền và trạng thái.
3. Hệ thống cập nhật hiển thị, giữ nội dung phục vụ tra cứu có quyền.

**Thay thế/ngoại lệ:** Bước 2: đã xử lý bởi người khác → trả trạng thái hiện tại; ngoài phạm vi → từ chối; bước 3: lỗi lưu → không đổi trạng thái.

**Hậu điều kiện:** Trạng thái hiển thị đổi, không mất dấu kiểm duyệt. **Quy tắc:** BR-01, BR-02, BR-16; C-09 về chính sách duyệt.

**Tiêu chí nghiệm thu (NT-QT-11):** Nội dung ẩn không lộ qua trang chi tiết công khai; khôi phục có nhật ký; người không có quyền không duyệt được.

#### UC-QT-12 — Quản lý đánh giá, tiêu chí và lộ trình

**Mục tiêu:** Cấu hình nền tảng cá nhân hóa có kiểm chứng. **Tác nhân:** A-BS/A-QT được phân công.

**Kích hoạt:** Quản lý học tập. **Tiền điều kiện:** Có ngân hàng bài/nội dung.

**Đầu vào/ràng buộc:** Bộ đánh giá, bài/độ khó, chủ đề/tiên quyết, công thức/ngưỡng, quy tắc đề xuất; theo C-07.

**Đầu ra:** Phiên bản cấu hình học được kiểm tra.

1. Người quản lý tạo/sửa tiêu chí, bộ bài và lộ trình mẫu.
2. Hệ thống kiểm tra tiên quyết không có vòng, bộ bài không rỗng và khả năng đạt các điều kiện.
3. Người có quyền xác nhận công bố; hệ thống giữ phiên bản cho các phiên học/đánh giá.

**Thay thế/ngoại lệ:** Bước 2: thiếu bài/vòng tiên quyết/ngưỡng không thể đạt → không kích hoạt; bước 3: đổi tiêu chí đang dùng → tạo phiên bản mới, không âm thầm diễn giải lại lịch sử; tính lại phải ghi rõ căn cứ.

**Hậu điều kiện:** Bộ cấu hình hợp lệ và có phiên bản. **Quy tắc:** BR-14, BR-16, BR-17; C-07.

**Tiêu chí nghiệm thu (NT-QT-12):** Vòng tiên quyết bị phát hiện; bộ 3 bài không được gán điều kiện phải giải 5 bài; bản đánh giá cũ còn truy ra tiêu chí cũ.

#### UC-QT-13 — Báo cáo, nhật ký và giám sát hệ thống

**Mục tiêu:** Theo dõi sử dụng, hiệu năng và sự cố. **Tác nhân:** A-QT/A-VH; A-BS chỉ báo cáo được phân công.

**Kích hoạt:** Mở báo cáo/nhật ký. **Tiền điều kiện:** Có quyền theo loại dữ liệu.

**Đầu vào/ràng buộc:** Thời gian, người dùng/cuộc thi/Judge, loại sự kiện, trang.

**Đầu ra:** Thống kê, lỗi, thời gian chờ/thực thi, thông lượng, hoạt động và nhật ký được phép.

1. Người quản lý chọn phạm vi/bộ lọc.
2. Hệ thống lấy dữ liệu theo quyền và tính chỉ số với định nghĩa thống nhất.
3. Hệ thống hiển thị chỉ số, đơn vị, khoảng đo và mức thiếu dữ liệu.

**Thay thế/ngoại lệ:** Bước 2: lọc sai → yêu cầu sửa; thiếu dữ liệu đo → ghi chưa có, không hiện 0 như đã đo; nhật ký ngoài quyền → từ chối; tải lỗi → báo mã tra cứu.

**Hậu điều kiện:** Không sửa dữ liệu gốc. **Quy tắc:** BR-01, BR-16; C-10 về mục tiêu hiệu năng/thời gian lưu.

**Tiêu chí nghiệm thu (NT-QT-13):** Thời gian chờ tách thời gian chạy; thông lượng có khoảng đo; nhật ký không chứa token/mật khẩu; bộ lọc không vượt quyền.

#### UC-QT-14 — Quản lý cấu hình Online Judge

**Mục tiêu:** Cấu hình môi trường thực thi được kiểm chứng. **Tác nhân:** A-VH/A-QT có quyền cấu hình.

**Kích hoạt:** Sửa cấu hình Judge. **Tiền điều kiện:** Có môi trường kiểm tra trước kích hoạt.

**Đầu vào/ràng buộc:** Ngôn ngữ/phiên bản, biên dịch/chạy, loại tệp nộp, chế độ stdin/stdout hoặc tệp, giới hạn mặc định và ghi đè theo bài/ngôn ngữ, tần suất gửi; giá trị theo C-02/C-10.

**Đầu ra:** Cấu hình có phiên bản và kết quả kiểm tra.

1. Người vận hành sửa cấu hình nháp.
2. Hệ thống kiểm tra hợp lệ và chạy các chương trình kiểm chuẩn/cách ly.
3. Người có quyền xác nhận kích hoạt; hệ thống công bố runtime đã kiểm tra, lưu manifest artifact/flags/giới hạn và nhật ký. Không kích hoạt khi còn thiếu trần an toàn.

**Thay thế/ngoại lệ:** Bước 2: giới hạn sai/môi trường lỗi/kiểm tra cách ly không đạt → không kích hoạt; bước 3: tắt ngôn ngữ → không nhận yêu cầu mới, bài đã nhận chỉ chạy artifact đã gắn còn an toàn, nếu không thì báo sự cố và giữ bản nộp; hoàn tác → dùng phiên bản hợp lệ trước đó.

**Hậu điều kiện:** Yêu cầu mới dùng cấu hình đã kiểm tra; lịch sử giữ đúng môi trường cũ. **Quy tắc:** BR-03, BR-06, BR-16, BR-22; danh sách môi trường [V15], cấu hình theo ngôn ngữ [V07]. Cấu hình triển khai còn C-02/C-10.

**Tiêu chí nghiệm thu (NT-QT-14):** Cấu hình không đạt kiểm tra không được bật; bài chờ không tự đổi môi trường thực thi; chương trình không truy cập mạng hoặc dữ liệu ngoài sandbox.

#### UC-QT-15 — Nhập gói bài tập

**Mục tiêu:** Giảm thao tác nhập đề và test. **Tác nhân:** A-BS/A-QT được phân công.

**Kích hoạt:** Nhập gói Polygon. **Tiền điều kiện:** Có quyền tạo bài.

**Đầu vào/ràng buộc:** Gói đề/test/checker và thông tin nguồn; giới hạn tệp theo C-02/C-12.

**Đầu ra:** Bản nháp bài và báo cáo kiểm tra.

1. Người biên soạn tải gói và chọn bài đích.
2. Hệ thống kiểm tra cấu trúc, giải nén cách ly, cho xem đề/test/nhóm/checker dự kiến.
3. Người biên soạn xác nhận nhập vào nháp, kiểm chứng bằng UC-QT-05 trước công bố.

**Thay thế/ngoại lệ:** Bước 2: đường dẫn vượt thư mục, tệp quá giới hạn, gói sai/thiếu nguồn thì từ chối; bước 3: lỗi nhập không ghi bài dở dang.

**Hậu điều kiện:** Có nháp hợp lệ, chưa tự công bố. **Quy tắc:** BR-02, BR-06, BR-16, BR-17; hỗ trợ nhập Polygon ghi nhận tại [V14]; kiểm tra gói là yêu cầu của đề tài.

**Tiêu chí nghiệm thu (NT-QT-15):** Gói sai không sửa dữ liệu đang dùng; gói hợp lệ giữ đúng nhóm test; không tự chạy chương trình từ gói ngoài sandbox.

#### UC-QT-16 — Xuất kết quả và bài nộp cuộc thi

**Mục tiêu:** Phục vụ tổng hợp và lưu trữ kỳ thi. **Tác nhân:** A-BS/A-QT có quyền xuất.

**Kích hoạt:** Chọn Xuất. **Tiền điều kiện:** Có quyền trên cuộc thi và loại dữ liệu.

**Đầu vào/ràng buộc:** Cuộc thi, phiên bản kết quả, CSV bảng điểm hoặc gói bài nộp.

**Đầu ra:** Tệp kết xuất và thông tin phạm vi.

1. Người tổ chức chọn loại dữ liệu.
2. Hệ thống kiểm tra quyền, trạng thái đóng băng và lọc dữ liệu được phép.
3. Hệ thống tạo tệp, ghi thời điểm/phiên bản và nhật ký.

**Thay thế/ngoại lệ:** Bước 2: thiếu quyền đọc code thì không xuất code; dữ liệu đang tái tính thì yêu cầu đợi hoặc ghi rõ bản tạm.

**Hậu điều kiện:** Tạo bản xuất, không sửa kết quả. **Quy tắc:** BR-01, BR-16, BR-19, BR-21; chức năng xuất bảng điểm/bài nộp ghi nhận tại [V14].

**Tiêu chí nghiệm thu (NT-QT-16):** Bản xuất khớp thế hệ bảng điểm và quyền hiện tại; không lộ điểm đang khóa/code riêng/PII ngoài quyền. Trường văn bản có tiền tố công thức (=,+,-,@ và ký tự điều khiển) không được diễn giải thành công thức khi mở CSV; số liệu số giữ đúng giá trị.

#### UC-QT-17 — Quản lý thông báo và đính chính cuộc thi

**Mục tiêu:** Công bố thông tin từ ban tổ chức. **Tác nhân:** A-BS/A-QT được phân công.

**Kích hoạt:** Tạo/Sửa thông báo. **Tiền điều kiện:** Có quyền tổ chức cuộc thi.

**Đầu vào/ràng buộc:** Tiêu đề, nội dung, bài liên quan, phạm vi người nhận.

**Đầu ra:** Thông báo có phiên bản/thời điểm.

1. Người tổ chức soạn và chọn phạm vi.
2. Hệ thống kiểm tra nội dung, quyền và xác nhận công bố.
3. Hệ thống phát hành cho đúng đối tượng; chỉnh sửa giữ lịch sử.

**Thay thế/ngoại lệ:** Bước 2: phạm vi không hợp lệ thì từ chối; sửa đề ảnh hưởng kết quả phải đi qua quy trình BR-10, không chỉ sửa thông báo.

**Hậu điều kiện:** Nội dung được công bố có thể truy nguyên. **Quy tắc:** BR-01, BR-10, BR-16; chức năng thông báo tham chiếu [V14].

**Tiêu chí nghiệm thu (NT-QT-17):** Người ngoài phạm vi không nhận nội dung; đính chính có người thực hiện và thời điểm.

#### UC-QT-18 — Duyệt đề xuất bài và nhãn

**Mục tiêu:** Kiểm soát đóng góp trước công bố. **Tác nhân:** A-BS/A-QT có quyền duyệt.

**Kích hoạt:** Mở hàng chờ đề xuất. **Tiền điều kiện:** Có đề xuất thuộc phạm vi phụ trách.

**Đầu vào/ràng buộc:** Đề xuất, duyệt/từ chối/yêu cầu sửa và lý do.

**Đầu ra:** Trạng thái xử lý, bản nháp bài hoặc nhãn được chấp nhận.

1. Người duyệt kiểm tra nội dung và nguồn.
2. Hệ thống yêu cầu kiểm chứng bài/test nếu là bài mới.
3. Người duyệt quyết định; hệ thống lưu trạng thái/lý do để người gửi đọc tại UC-LT-15, áp dụng nội dung đủ điều kiện. Bản Chấp nhận/Từ chối không cho sửa trực tiếp; muốn sửa nội dung đã công bố phải qua phiên bản mới.

**Thay thế/ngoại lệ:** Bước 2: chưa đủ nguồn/test thì trả yêu cầu bổ sung; bước 3: đã có người xử lý thì tải lại, không duyệt trùng.

**Hậu điều kiện:** Đề xuất có kết luận, bài mới vẫn qua bước công bố. **Quy tắc:** BR-01, BR-16, BR-17; đóng góp: [V14].

**Tiêu chí nghiệm thu (NT-QT-18):** Không công bố bài chưa kiểm chứng; đề xuất từ chối không sửa nội dung công khai; giữ lý do xử lý.

#### UC-QT-19 — Xem trạng thái máy chấm và môi trường hỗ trợ

**Mục tiêu:** Tra cứu khả năng phục vụ của hệ thống. **Tác nhân:** A-KH, A-NH; A-VH xem thêm chi tiết nội bộ.

**Kích hoạt:** Mở Trạng thái hệ thống. **Tiền điều kiện:** Có dữ liệu giám sát được công bố.

**Đầu vào/ràng buộc:** Bộ lọc máy chấm/ngôn ngữ.

**Đầu ra:** Trạng thái, uptime, độ trễ, tải và runtime/phiên bản được công bố.

1. Người xem mở trang trạng thái.
2. Hệ thống lấy bản công khai của dữ liệu giám sát.
3. Hệ thống hiển thị thời điểm cập nhật; vận hành chi tiết qua UC-QT-08.

**Thay thế/ngoại lệ:** Bước 2: dữ liệu cũ/mất liên lạc thì hiển thị không xác định, không khẳng định máy còn hoạt động.

**Hậu điều kiện:** Không thay cấu hình hoặc trạng thái vận hành. **Quy tắc:** BR-01, BR-07; trang công khai [V15].

**Tiêu chí nghiệm thu (NT-QT-19):** Khách không nhận khóa kết nối/đường dẫn nội bộ; dữ liệu cũ có cảnh báo; thao tác quản trị vẫn yêu cầu quyền.

## 5. Yêu cầu phi chức năng và dữ liệu

Các yêu cầu dưới đây là điều kiện cần kiểm thử khi triển khai, không phải kết quả đã đo. Thông số phụ thuộc C chưa được duyệt không có giá trị mặc định ngầm.

| Mã | Yêu cầu và tiêu chí kiểm tra |
| --- | --- |
| NFR-01 | Băm mật khẩu phù hợp, bảo vệ kết nối/phiên và xác thực worker; không ghi mật khẩu/token vào log. Kiểm tra phiên cũ sau đổi mật khẩu/khóa, token hết hạn/dùng đồng thời và truy cập trái phép theo C-09. |
| NFR-02 | Mọi đường chạy tuân hồ sơ mục 3.6, gồm compiler/checker/generator/trace/import. Thiếu hoặc không áp được giới hạn phải từ chối. Chạy đủ test mạng/tệp/CPU/RAM/process/output/disk/time/cleanup cho từng công đoạn. |
| NFR-03 | Không mất bài đã xác nhận tiếp nhận. Thử mất phản hồi trước/sau lưu, hàng đợi lỗi, hết lease, hết retry, kết quả trùng/đảo thứ tự, hai đợt chấm lại. Bài và bộ kết quả công khai không bị nhân đôi hoặc trộn thế hệ. |
| NFR-04 | Kiểm tra BR-19 thống nhất ở trang, dữ liệu trả về, PDF, diff, danh sách, feedback và export. Thử thu hồi quyền, public→private, code solved và contest freeze. Không trả test còn ẩn/PII ngoài quyền; dữ liệu từng được công bố không thể bảo đảm thu hồi ngoài hệ thống. |
| NFR-05 | Loading/empty/error/success và dữ liệu cũ có nhãn; thao tác lỗi không xóa bản soạn. Tải lại/mở nhiều tab phải xác định bản soạn được giữ hoặc cảnh báo trước mất dữ liệu. Không báo nhận bài thành công khi chưa có xác nhận bền vững. |
| NFR-06 | Đo thời gian tiếp nhận, queue, compile, chạy test/checker, trace và trả kết quả riêng; throughput là bài hoàn tất/phút, tỷ lệ IE/retry/timeout có mẫu số công bố. p95 dùng thứ hạng ceil(0,95×n) trên mẫu hợp lệ theo protocol C-10. Báo máy/runtime/worker, bộ tải, thời gian đo/warmup, số mẫu và hàng đợi cuối; không gọi số dự kiến là số đạt. |
| NFR-07 | Tách xử lý web khỏi thời gian chạy code; thêm worker không đổi contract lượt chấm/manifest. Công việc trace/chạy thử/chấm phải có cơ chế giới hạn và phân phối tải được xác định tại C-10 để không làm đói hàng đợi khác. Không bắt buộc kiến trúc phân tán cụ thể. |
| NFR-08 | Sao lưu/phục hồi đồng bộ dữ liệu, quyền, manifest và artifact code/test/checker/runtime. Quyền truy cập bản sao, bảo vệ khi lưu/truyền, retention, RPO/RTO chờ C-09/C-10. Thử restore và đối chiếu checksum/manifest/kết quả; log/export không chứa secret, CSV không kích hoạt công thức từ văn bản người dùng. |
| NFR-09 | Có phương án triển khai không bắt buộc dịch vụ trả phí; vẫn ghi máy, lưu trữ, backup và chi phí vận hành thực tế. Không coi miễn phí giấy phép là miễn phí hạ tầng. |
| NFR-10 | Các thao tác chính dùng được bằng bàn phím, focus rõ, trường có nhãn và trạng thái không chỉ dựa màu. Có chú giải verdict và dữ liệu bị cắt cho người mới. Thử nhiệm vụ đọc–chạy–nộp–hiểu kết quả với cả hai nhóm người học; báo phương pháp/số mẫu/kết quả thật, không khẳng định UX tốt từ đặc tả. |

### 5.1. Ràng buộc dữ liệu và chính sách

| Nhóm dữ liệu | Nội dung bắt buộc trước triển khai liên quan |
| --- | --- |
| Tài khoản/hồ sơ | C-09 khai báo trường bắt buộc, kiểu/độ dài/định dạng, chuẩn hóa định danh và so trùng, trường công khai/riêng; ảnh/tệp có giới hạn/kiểu nội dung, không thực thi nội dung tải lên. Không tự chọn email, số điện thoại hoặc quy tắc phân biệt hoa/thường khi chưa chốt. |
| Xác thực/khôi phục | C-09 chọn chính sách mật khẩu, kênh và hạn mã, giới hạn thử, trạng thái xác minh. Mã gắn tài khoản/mục đích, chỉ dùng một lần; cập nhật mật khẩu và tiêu thụ mã phải cùng thành công. Chưa cấu hình kênh/hạn thì không mở khôi phục. |
| Bài/test/lời giải | Manifest dữ liệu có mã, nguồn/tác giả, căn cứ sử dụng, phiên bản/checksum, chủ đề, độ khó, điểm/giới hạn, ví dụ, oracle đúng/sai và người kiểm chứng. Không sao chép dữ liệu VNOJ chỉ vì tham chiếu nghiệp vụ của họ. |
| Học tập | Bộ học/đánh giá và phiên bản tiêu chí có mục đích, độ khó/tiên quyết, người duyệt, nguồn hợp lệ và cách tách dữ liệu hiệu chỉnh khỏi dữ liệu đánh giá. Quy mô thực tế còn C-12, không bịa số bài/người. |
| Chính sách triển khai | Mỗi tham số có tên, đơn vị, miền giá trị, phạm vi áp dụng và phiên bản. Lease/thời hạn dương, retry hữu hạn không âm; trần tài nguyên hữu hạn và áp được. Test biên dựa giá trị đã duyệt, không dựa câu “hợp lệ” chưa có định nghĩa. |

### 5.2. Thủ tục quản trị ban đầu

Người vận hành có thẩm quyền khởi tạo tài khoản quản trị đầu tiên bằng thủ tục triển khai được ghi log, không qua UI tự cấp quyền. Khóa/thu hồi quyền phải bảo đảm tại thời điểm ghi nhận vẫn còn ít nhất một quản trị hoạt động, kể cả thao tác đồng thời. Phục hồi quyền khẩn cấp cần danh tính người thực hiện và lịch sử; không tạo cửa đăng nhập bỏ qua xác thực.

### 5.3. Nghiệm thu dùng chung

Các NT của từng UC bao gồm các trường hợp liên quan trong BR/NFR: quyền và phạm vi; input biên theo schema đã duyệt; success/empty/error/loading; thao tác lặp và xung đột; phiên bản và dữ liệu phụ thuộc. Quy tắc chung được kiểm thử một bộ fixture dùng lại, không tạo 70 bản sao test giống nhau. UC phụ thuộc mục C chưa đóng chỉ được nghiệm thu phần không phụ thuộc; không đánh dấu hoàn thành toàn UC.

## 6. Nội dung chưa xác định

“Chưa xác định” là thiếu quyết định hoặc bằng chứng, không được chuyển thành yêu cầu đã duyệt. Phần tham số cấu hình có thể để chọn theo bài/cuộc thi; phần mô hình/phạm vi phải được chốt trước thiết kế chi tiết module. Người làm và giảng viên xác nhận thay đổi phạm vi hoặc mô hình; người vận hành/biên soạn xác nhận cấu hình thuộc trách nhiệm.

| Mã | Chưa xác định và lý do | Ảnh hưởng/điều kiện mở | Phương án giải quyết, bằng chứng cần có |
| --- | --- | --- | --- |
| C-01 | Đơn vị khảo sát, nhiệm vụ ưu tiên, số người và người nghiệm thu; chưa có khảo sát được cung cấp | Chưa chứng minh nhu cầu/lợi ích cho hai nhóm | Khảo sát lớp học và nhóm ICPC; ghi pain point, lý do cần tích hợp và người duyệt. Không tự đổi nhóm đối tượng. |
| C-02 | Runtime/phiên bản, định dạng/giới hạn nguồn/tệp/đầu vào/tần suất; chưa có inventory môi trường | Thiếu hồ sơ hữu hạn thì không mở biên dịch/chạy | Chọn runtime sau khảo sát và spike; người vận hành duyệt trần từng công đoạn, công bố bảng cấu hình đã kiểm tra. |
| C-03 | Quy mô/rời/chuyển trưởng đội, duyệt đăng ký, lượt nộp, freeze, AB/SC; chưa có điều lệ cụ thể | Không mở chế độ hoặc chốt kết quả có tình huống chưa có policy | Soạn điều lệ cho ba thể thức đã giữ, có ca hủy, giờ biên và snapshot đội; người tổ chức xác nhận. Không tự cắt còn ICPC. |
| C-04 | Thi ảo cá nhân/đội, tham gia lại, số phiên/thời lượng; chưa có lựa chọn | Chưa bật các chế độ chưa được định nghĩa; hạn nộp luôn theo phiên | So sánh phương án một/nhiều phiên, điều kiện đã xem lời giải; người làm chốt và cung cấp fixture giờ phiên. |
| C-05 | Contract thang batch, dependency, test không nhóm và ánh xạ điểm IOI; thiếu dữ liệu kiểm chứng | Không kích hoạt bộ test/contest thiếu diễn giải; công thức mục 3.3 không tự xử lý thang không tương thích | Cấu hình thang tương thích source hoặc đề xuất ánh xạ tường minh để duyệt; kiểm chứng ca raw 10/contest 100, nhóm lệch thang/rỗng. |
| C-06 | Đủ tư cách tính Rating và policy hủy kỳ đã rated; chưa có điều lệ chính thức/golden vectors | Không hoàn tất chốt/hủy tính Rating nếu thiếu policy; thứ tự kỹ thuật và công bố theo mục 3.5/3.6 | Người tổ chức duyệt đủ tư cách/hủy; so với source cố định ở người mới/hòa/trùng giờ/tính lại. Không Rating đội. |
| C-07 | Chưa chọn mô hình đầu vào/mastery/mạnh-yếu/đề xuất/đổi kế hoạch | P0 module cá nhân hóa; không thay bằng nhãn hoặc fallback tự chọn | Hai hướng: quy tắc minh bạch có baseline hoặc mô hình thích ứng có dữ liệu. Giảng viên duyệt thuật toán, tham số, input/output chuẩn và đánh giá độc lập. |
| C-08 | Chưa chọn ngôn ngữ, thư viện/kiểu dữ liệu, bộ nhớ, sự kiện và trần trace | P0 module tạo trace; hợp đồng mục 3.8 chưa phải quyết định chỉ dùng Python | Python/bộ nhớ logic là phương án thử, không bắt buộc. Spike, bảng hỗ trợ, schema/version và oracle trước/sau dòng cần xác nhận. |
| C-09 | Thiếu schema tài khoản, policy mật khẩu/khôi phục/PII/moderation | Chưa nghiệm thu validation/khôi phục/công bố phụ thuộc policy | Điền bảng trường/miền giá trị theo mục 5.1; thử biên/Unicode/đồng thời/hạn mã, duyệt trường công khai và kênh thật. |
| C-10 | Chưa có máy/worker/tải, lease/retry, retention/RPO/RTO và ngưỡng cảnh báo | P0 vận hành thực thi khi thiếu trần; chưa cam kết hiệu năng/phục hồi | Inventory và protocol đo: warmup, cửa sổ, số mẫu, tải gửi bài/trace, p95 từng giai đoạn, throughput/tỷ lệ lỗi; restore thực tế. |
| C-11 | Chưa chọn loại sự kiện, múi giờ/ngày Heatmap/Streak, hôm nay/AC muộn/rejudge | Không công bố chuỗi hoặc ngưỡng màu như đã chốt | Lưu UTC; so sánh ngày nhận bài/ngày AC và đề xuất múi giờ hiển thị. Người làm xác nhận bảng ca nửa đêm, hôm nay và sửa quá khứ. |
| C-12 | Chưa có manifest nguồn/giấy phép/quy mô bài-test-lời giải/bộ đánh giá | Chưa kết luận dữ liệu đủ, hợp lệ hay mô hình có hiệu quả | Tự biên soạn hoặc có quyền sử dụng; ghi số lượng/phân bố thật và kết quả oracle; người biên soạn/giảng viên kiểm chứng. |

### 6.1. Phương án chưa được phê duyệt

Ngưỡng 80% của bộ ít nhất năm bài với hai bài trung bình, Python/bộ nhớ logic, Heatmap đếm lượt nộp, Streak theo ngày có AC ở Asia/Ho_Chi_Minh đều chỉ là phương án cần đánh giá. Tương tự, 50 người đồng thời, p95 tra cứu 2 giây, p95 chấm bộ nhẹ 10 giây và 20 bài/phút chỉ là mục tiêu thử nghiệm dự kiến, chưa có kết quả đo.

MVP/MoSCoW và chọn một điểm nhấn trong báo cáo rà soát chưa được xác nhận. Giữ toàn bộ phạm vi hiện hành; chỉ phân biệt module đủ điều kiện và module chờ quyết định, không tự hoãn hoặc xóa chức năng.

## 7. Đối chiếu danh sách gốc với use case

Bảng dưới giữ ánh xạ 46 chức năng gốc tới 59 use case ban đầu. Mục 7.1 bổ sung 11 use case, nâng tổng số lên 70. Các chức năng riêng của đề tài vẫn nằm trong phạm vi.

| Nhóm | Chức năng gốc | Use case tương ứng |
| --- | --- | --- |
| 1 | Đăng ký tài khoản | UC-TK-01 |
| 1 | Đăng nhập, đăng xuất | UC-TK-02, UC-TK-03 |
| 1 | Khôi phục mật khẩu | UC-TK-04 |
| 1 | Quản lý hồ sơ cá nhân | UC-TK-05, UC-TK-06 |
| 1 | Xem hồ sơ người dùng khác | UC-TK-07 |
| 2 | Tìm kiếm, lọc, sắp xếp bài theo chủ đề, độ khó, tỷ lệ AC, trạng thái | UC-LT-01 |
| 2 | Xem nội dung đề bài | UC-LT-02 |
| 2 | Viết mã nguồn trực tuyến | UC-LT-03 |
| 2 | Chạy thử với ca kiểm thử mẫu hoặc tự tạo | UC-LT-04 |
| 2 | Nộp bài và chấm tự động | UC-LT-05, UC-LT-06 |
| 2 | Xem kết quả và lịch sử nộp | UC-LT-07, UC-LT-08 |
| 2 | Quản lý danh sách bài cá nhân | UC-LT-09 |
| 2 | Gợi ý, lời giải và thảo luận | UC-LT-10, UC-LT-11 |
| 3 | Tìm kiếm và xem thông tin cuộc thi | UC-CT-01 |
| 3 | Đăng ký tham gia | UC-CT-02 |
| 3 | Tạo và quản lý đội thi | UC-CT-03, UC-CT-04 |
| 3 | Thi cá nhân hoặc theo đội ICPC | UC-CT-05 |
| 3 | Chấm điểm và xếp hạng theo thể thức | UC-CT-06 |
| 3 | Bảng xếp hạng trực tiếp | UC-CT-07 |
| 3 | Virtual Contest | UC-CT-08 |
| 3 | Kết quả và lịch sử thi đấu | UC-CT-09 |
| 4 | Trực quan hóa thuật toán/cấu trúc dữ liệu có sẵn | UC-TQ-01 |
| 4 | Trực quan hóa mã nguồn người dùng | UC-TQ-02 |
| 4 | Chạy theo từng dòng | UC-TQ-03 |
| 4 | Theo dõi biến, bộ nhớ và luồng thực thi | UC-TQ-03, UC-TQ-04 |
| 4 | Play, Pause, Next, Previous, Breakpoint | UC-TQ-05, UC-TQ-06 |
| 5 | Đánh giá năng lực ban đầu | UC-LH-01 |
| 5 | Xây dựng và quản lý lộ trình | UC-LH-02 |
| 5 | Học theo chủ đề thuật toán | UC-LH-03 |
| 5 | Tiến độ và mức độ thành thạo | UC-LH-04 |
| 5 | Điểm mạnh/yếu và đề xuất bài | UC-LH-05 |
| 5 | Điều chỉnh lộ trình theo kết quả | UC-LH-06 |
| 6 | Xếp hạng người dùng và đội | UC-XH-01 |
| 6 | Tính, cập nhật, phân loại Rating | UC-XH-02 |
| 6 | Lịch sử và biểu đồ Rating | UC-XH-03 |
| 6 | Thống kê theo chủ đề, độ khó, tỷ lệ AC | UC-XH-04 |
| 6 | Activity Heatmap, Streak | UC-XH-05, UC-XH-06 |
| 7 | Quản lý tài khoản và phân quyền | UC-QT-01, UC-QT-02 |
| 7 | Bài tập, danh mục và độ khó | UC-QT-03, UC-QT-04 |
| 7 | Ca kiểm thử và cấu hình chấm bài | UC-QT-05 |
| 7 | Cuộc thi, thí sinh và đội thi | UC-QT-06, UC-QT-07 |
| 7 | Judge Server và bài nộp | UC-QT-08, UC-QT-09 |
| 7 | Nội dung học, lời giải, thảo luận | UC-QT-10, UC-QT-11 |
| 7 | Tiêu chí năng lực và lộ trình | UC-QT-12 |
| 7 | Thống kê, báo cáo và giám sát | UC-QT-13 |
| 7 | Cấu hình Online Judge | UC-QT-14 |

### 7.1. Đối chiếu với VNOJ

| Chức năng tham chiếu | Bằng chứng | Use case/quy tắc |
| --- | --- | --- |
| Lọc theo nhóm/nhãn/điểm, có lời giải, bài ngẫu nhiên | Giao diện [V16] | UC-LT-01 |
| Điểm tối đa/điểm phần, giới hạn và ngôn ngữ theo bài | Giao diện [V02]; mã nguồn [V07] | UC-LT-02, UC-QT-05 |
| Danh sách bài nộp, bài nộp tốt nhất | Giao diện [V02], [V03] | UC-LT-12 |
| Xem/tải đề PDF | Giao diện [V02] | UC-LT-13 |
| Mã trạng thái, verdict và batch/điểm phần | FAQ [V01]; mã nguồn [V05], [V06] | UC-LT-06, UC-LT-07; BR-04, BR-18 |
| Checker dựng sẵn/tùy chỉnh | Tài liệu [V04] | UC-QT-05 |
| Quyền xem code, dữ liệu/kết quả test, feedback | Mã nguồn [V05], [V07] | BR-19; UC-LT-07, UC-LT-08, UC-QT-05 |
| Nộp từ tệp, giới hạn ngôn ngữ và kiểu vào/ra | Nhật ký chức năng [V14]; mã nguồn [V07]; runtime công khai [V15] | UC-LT-05, UC-QT-14 |
| Lịch, nhãn và cuộc thi có Rating | Giao diện [V17] | UC-CT-01 |
| Thể thức, phạt và đóng băng bảng điểm | Mã nguồn [V11]–[V13] | UC-CT-06, UC-CT-07; mục 3.4 |
| Thi lại và bật/tắt thi ảo | Nhật ký chức năng [V14] | UC-CT-08 |
| Thông báo/đính chính trong cuộc thi | Nhật ký chức năng [V14] | UC-CT-10, UC-QT-17 |
| Xếp hạng, PP và cơ cấu điểm | Giao diện [V18], tài liệu [V08], mã nguồn [V09] | UC-XH-01, UC-XH-07 |
| Rating cá nhân và phân loại | Mã nguồn [V10] | UC-XH-02, UC-XH-03; mục 3.5 |
| Nhập gói Polygon | Nhật ký chức năng [V14] | UC-QT-15 |
| Xuất bảng điểm/bài nộp | Nhật ký chức năng [V14] | UC-QT-16 |
| So sánh code các lần nộp | Nhật ký chức năng [V14] | UC-LT-14 |
| Đóng góp bài/nhãn chủ đề | Nhật ký chức năng [V14] | UC-LT-15, UC-QT-18 |
| Trạng thái máy chấm và runtime | Giao diện [V15] | UC-QT-08, UC-QT-19 |

Nhật ký chỉ xác nhận chức năng từng được công bố; không xác nhận toàn bộ luồng hiện tại. Các trang cần đăng nhập và thao tác quản trị chưa được kiểm thử trực tiếp. Quy trình mới trong tài liệu là yêu cầu của đề tài, không phải mô tả suy đoán nội bộ VNOJ.

Trực quan hóa, lộ trình cá nhân, quản lý đội, danh sách bài riêng, chạy thử với đầu vào tùy ý và Streak được giữ theo yêu cầu đề tài; không gắn nhãn “đã xác minh trên VNOJ” khi chưa đủ bằng chứng.

## 8. Kiểm định và nghiệm thu

Mỗi UC kiểm tra luồng chính, nhánh lỗi và NT cùng mã; áp dụng fixture BR/NFR dùng chung ở mục 5.3. Dữ liệu mẫu phải có input, output/điểm/trạng thái kỳ vọng và phiên bản quy tắc. Những ca còn phụ thuộc C được ghi “Chờ quyết định”, không ghi đạt.

| Nhóm kiểm tra | Tình huống bắt buộc và kết quả cần quan sát |
| --- | --- |
| Tiếp nhận/lượt chấm | Truyền lại cùng mã/payload trả cùng bản nộp; khác payload báo xung đột; mất hàng đợi sau lưu không mất bài. Worker hết lease trả muộn bị bỏ, retry không nhân điểm. |
| Thực thi an toàn | Compile/checker/chương trình/trace/import đều thử từ chối mạng/tệp, trần RAM/CPU/thời gian/process/output/disk và thu hồi con; thiếu hồ sơ thì không chạy. |
| Quyền | Owner, solved, đăng nhập công khai, kế thừa, tác giả/giảng viên ngoài phân công và tài khoản khóa; cùng quyết định trên trang/dữ liệu/diff/export. Test công bố khác test còn ẩn; thu hồi có hiệu lực yêu cầu tiếp theo. |
| Test/checker | AC/PAC/WA/TLE/MLE/OLE/IR/RTE/CE/IE/SC/AB, nhiều cờ lỗi, nhóm rỗng/lệch thang, checker treo/sai điểm và nhiều đáp án hợp lệ. Lỗi bộ chấm không thành WA. |
| Thang điểm | Test raw tổng 10/contest tối đa 100, có/không batch, hai cờ partial và nhóm phụ thuộc phải có oracle C-05; thiếu ánh xạ bị chặn, không tự suy điểm. |
| Thi thật/ảo | Trước/đúng/sau hạn theo ngữ cảnh; thi ảo sau hết contest gốc nhưng trong hạn phiên vẫn đúng ngữ cảnh. Đồng hồ máy khách không đổi giờ nhận. |
| Contest | ICPC ví dụ 2 bài/120 phút; hòa tổng phạt khác mốc cuối; VNOJ LSO bật/tắt; IOI ghép [40,0]/[0,60]. AB/SC và giờ mở freeze cần policy, không rò điểm qua đường khác. |
| Rating | So với hàm nguồn cố định ở người mới/hòa/dưới hai người, hai kỳ cùng giờ kết thúc, loại thí sinh và hủy/chấm lại quá khứ; snapshot/phân loại đúng, không nhận đội. |
| PP/thống kê | PP một bài 100 điểm/1 AC = 100,05; không cộng trùng; đổi public/private tính lại cả S/N nhưng không lộ bài riêng. Tỷ lệ 1 AC, 1 WA, 1 IE = 50%, mẫu 0 không chia 0. |
| Học tập | C-07 có bộ input/output chuẩn; không mô hình thì chưa cấu hình, không tự kết luận yếu/thành thạo. AC→WA sửa tiến độ dù từ chối kế hoạch mới; kiểm tra lại tiên quyết. |
| Trace | C-08 có oracle trước/sau sự kiện, scope/frame/alias/cycle/exception và trần cắt. Previous/Next phục hồi đúng snapshot; breakpoint replay không biến thành debugger live. |
| Tài khoản/nội dung | Schema C-09: dữ liệu biên/Unicode/trùng, mã khôi phục hết hạn/dùng đồng thời, phiên cũ; đề xuất cần bổ sung gửi lại đúng chủ; mô phỏng công bố sau kiểm chuẩn. |
| Vận hành | Hai thao tác thu hồi quản trị không mất quản trị cuối; CSV không kích hoạt công thức văn bản; restore giữ code/test/checker/runtime/quyền, phiên bản và kết quả. |
| Hoạt động/UX/tải | C-11 có fixture hôm nay/nửa đêm/AC muộn/rejudge; thử bàn phím và nhiệm vụ hai nhóm; benchmark C-10 có máy, tải, cửa sổ và mẫu thực tế. |

Hành trình liên nhóm: đăng ký → đọc/soạn/chạy/nộp → kết quả/lịch sử → thống kê; đội → đăng ký/thi → kết quả đội; cá nhân đủ điều kiện → Rating. Học theo lộ trình và tạo trace chỉ mở khi C-07/C-08 đủ điều kiện.

Tái kiểm định tài liệu gồm bốn vòng: bao phủ 9 tiêu chí và góp ý; kiểm tra đủ 70 UC/BR/NT/NFR/C; kiểm tra chéo quyền–trạng thái–điểm–version; phản biện bằng các tình huống bảng trên. Kết quả đợt chỉnh sửa được ghi trong CHANGELOG_DAC_TA.md, không thay thế kiểm thử sản phẩm.

## 9. Đánh giá lại theo 9 tiêu chí

Căn cứ: [tiêu chí gốc](2026-12-15-vinh-hung-tieu-chi.md) và [báo cáo rà soát](Bao_cao_ra_soat_Danh_sach_chuc_nang.md). Đánh giá ở cấp tài liệu, không dựa riêng vào bảng này hoặc số UC.

| Tiêu chí | Hiện trạng sau chuẩn hóa | Điều kiện còn thiếu |
| --- | --- | --- |
| 1. Tính thực tế | Đáp ứng một phần: hai nhóm và giá trị dự kiến đã rõ | C-01: đơn vị, nhu cầu khảo sát và lý do chọn hệ thống thay nền tảng có sẵn |
| 2. Tính mới | Đáp ứng một phần: giữ trực quan hóa và cá nhân hóa, chưa tự chọn một hướng | So sánh Python Tutor/VisuAlgo/Study Plan và đánh giá lợi ích; phạm vi/độ sâu chưa xác nhận |
| 3. Tính khoa học | Đáp ứng một phần: Rating/PP có nguồn; test/batch/trace có hợp đồng và điều kiện áp dụng | C-05/06 có bộ chuẩn; C-07/08 chọn mô hình/bộ hỗ trợ, căn cứ và thực nghiệm; chưa gọi ngưỡng dự kiến là khoa học đã kiểm chứng |
| 4. Tính khả thi | Chưa đủ bằng chứng: đã chỉ rõ gate và module chờ quyết định | Nhân lực/thời hạn/máy, spike và baseline phát hành; chưa áp MVP đề xuất như đã duyệt |
| 5. Tính hoàn thiện | Đáp ứng một phần: sửa quyền code, Rating đội, giờ thi ảo, trạng thái và tính lại | Chưa đủ chốt toàn hệ khi C-01–C-12 còn phần mở; phải kiểm thử contract/NT trên dữ liệu thật |
| 6. Dữ liệu và đo | Đáp ứng một phần: có manifest và protocol phân tách chỉ tiêu | C-12: bài/test/lời giải có quyền sử dụng; C-10: máy/bộ tải/kết quả đo; không có số liệu thực nghiệm được tạo trong tài liệu |
| 7. Chất lượng kỹ thuật | Đáp ứng một phần: quy định fail-closed, mọi đường thực thi, quyền và manifest/lượt chấm | C-02/C-10 chốt trần; test đối kháng, phục hồi và công bố nhất quán thực tế; chưa đóng P0 vận hành |
| 8. Trải nghiệm người dùng | Đáp ứng một phần: trạng thái, giải thích, giữ bản soạn, bàn phím và nhãn đã thành yêu cầu | Thiết kế/giao diện và thử nhiệm vụ với hai nhóm; không coi yêu cầu là UX đã đạt |
| 9. Khả năng mở rộng | Đáp ứng một phần: contract/runtime/model/version tách rõ, không ép công nghệ | Thiết kế chi tiết và thử thêm runtime/worker/bộ hỗ trợ; không suy ra mở rộng tốt từ phân nhóm |

Hai yêu cầu chặn đã được cụ thể hóa hơn nhưng chưa được coi là đóng hoàn toàn. C-07/C-08 tiếp tục chặn thiết kế chi tiết hai phần tương ứng; C-02/C-10 thiếu cấu hình an toàn thì không được mở chạy code. Có thể thiết kế sơ bộ và triển khai phần độc lập sau khi chốt policy cần thiết. Không kết luận đạt 100% hoặc quy đổi điểm khi bộ tiêu chí không có trọng số.

## 10. Tài liệu tham chiếu

Ngày khảo sát: 15/12/2026. Các nguồn mã dùng cùng commit `3b4577391edb63ed3626e55459751b293203ea5a`.

| Mã | Nguồn | Loại bằng chứng |
| --- | --- | --- |
| [V01] | FAQ về mã kết quả | Tài liệu VNOJ |
| [V02] | Trang bài “A cộng B” | Giao diện công khai |
| [V03] | Danh sách bài nộp | Giao diện công khai |
| [V04] | Hướng dẫn custom checker | Tài liệu VNOJ |
| [V05] | Submission: trạng thái, kết quả, quyền và điểm | Mã nguồn |
| [V06] | Judge handler: test, batch, điểm, verdict | Mã nguồn |
| [V07] | Problem: cấu hình quyền và giới hạn | Mã nguồn |
| [V08] | Công thức điểm luyện tập | Tài liệu VNOJ |
| [V09] | Cơ cấu điểm luyện tập | Mã nguồn |
| [V10] | Thuật toán và phân loại Rating | Mã nguồn |
| [V11] | Thể thức ICPC | Mã nguồn |
| [V12] | Thể thức IOI | Mã nguồn |
| [V13] | Thể thức VNOJ | Mã nguồn |
| [V14] | Nhật ký phát triển | Lịch sử công bố chức năng |
| [V15] | Trạng thái máy chấm | Giao diện công khai |
| [V16] | Danh sách bài tập | Giao diện công khai |
| [V17] | Danh sách/lịch cuộc thi | Giao diện công khai |
| [V18] | Bảng người dùng | Giao diện công khai |

[V01]: https://oj.vnoi.info/faq/
[V02]: https://oj.vnoi.info/problem/post
[V03]: https://oj.vnoi.info/submissions/
[V04]: https://oj.vnoi.info/custom_checkers/
[V05]: https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/models/submission.py
[V06]: https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/bridge/judge_handler.py
[V07]: https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/models/problem.py
[V08]: https://oj.vnoi.info/post/2-point-system
[V09]: https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/performance_points.py
[V10]: https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/ratings.py
[V11]: https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/contest_format/icpc.py
[V12]: https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/contest_format/ioi.py
[V13]: https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/contest_format/vnoj.py
[V14]: https://oj.vnoi.info/devlog/
[V15]: https://oj.vnoi.info/status/
[V16]: https://oj.vnoi.info/problems/
[V17]: https://oj.vnoi.info/contests/
[V18]: https://oj.vnoi.info/users/
