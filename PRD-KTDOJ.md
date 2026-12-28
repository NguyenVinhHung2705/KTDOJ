# PRD — Hệ thống luyện tập thuật toán

> Đối chiếu bản demo ngày 27/12/2026 qua [kịch bản nghiệm thu](docs/demo.md), [quản trị và phân quyền](docs/quan-tri.md) và [nhập đề](docs/nhap-de.md). Các tiêu chí trong PRD mô tả mục tiêu sản phẩm. Phạm vi đã kiểm thử được ghi riêng theo ngày.

> Mô tả ngắn: Hệ thống web hỗ trợ sinh viên học giải thuật và người luyện ICPC luyện bài, thi lập trình, quan sát quá trình thực thi và học theo lộ trình cá nhân.

---

## ① Overview

- **App name:** KTDOJ
- **Tagline:** Luyện bài, hiểu cách chạy, theo dõi tiến bộ.
- **Problem:** Người mới cần hiểu lỗi và cách chương trình hoạt động; người luyện ICPC cần môi trường luyện, thi và theo dõi kết quả. Nhu cầu cụ thể còn chờ khảo sát.
- **Solution:** Kết hợp ngân hàng bài, trình soạn mã, bộ chấm, thi đấu, trực quan hóa và lộ trình học. Phần luyện/chấm/thi/xếp hạng/quản trị tham chiếu VNOJ; trực quan hóa và cá nhân hóa là hai hướng phát triển riêng.
- **Platform:** Web.

---

## ② Target User

**Persona chính:**

- Tên / độ tuổi / nghề nghiệp: Người mới học thuật toán, sinh viên học cấu trúc dữ liệu và giải thuật, sinh viên và đội tuyển luyện ICPC. Tên và độ tuổi cụ thể chờ khảo sát C-01.
- Họ đang làm gì hàng ngày: Công việc dự kiến gồm học theo chủ đề, viết và sửa chương trình, luyện bài và tham gia thi; cần xác minh qua khảo sát.
- Nỗi đau cụ thể: Khó hiểu nguyên nhân sai, diễn biến thực thi, phần kiến thức còn thiếu và bài nên luyện tiếp.
- Họ dùng tool nào hiện tại: Chưa có dữ liệu khảo sát.

KTDOJ có hai vai trò tài khoản là người dùng và quản trị viên. Người dùng luyện tập, thi và đọc tài liệu. Quản trị viên quản lý tài khoản, phân quyền và đăng hoặc xóa tài liệu. Việc biên soạn đề và vận hành máy chấm phụ thuộc vào quyền được giao.

---

## ③ Features & User Stories

> Bảy nhóm chức năng dưới đây thuộc phạm vi [đặc tả](Danh_sach_chuc_nang.md). Phạm vi MVP và mức ưu tiên của từng nhóm chưa được xác nhận.

---

### 🟢 MUST (bắt buộc có trong MVP)

### Feature 1: Tài khoản và người dùng

**Story:** Là người học, tôi muốn đăng ký, đăng nhập và quản lý hồ sơ để lưu kết quả luyện tập.

**Done khi:**

- ✅ Có đăng ký, đăng nhập, đăng xuất, khôi phục và đổi mật khẩu; dữ liệu sai/trùng hoặc tài khoản khóa được từ chối theo chính sách đã duyệt.
- ✅ Người học sửa hồ sơ của mình, xem phần công khai của người khác; dữ liệu riêng và quyền không bị sửa hoặc đọc trái phép.
- ✅ Mã khôi phục có hạn, chỉ dùng một lần; đổi mật khẩu/khóa tài khoản vô hiệu phiên cũ. Các trường dữ liệu, kênh và chính sách xác thực chờ C-09.
- ❌ Không có tự cấp quyền quản trị hoặc truy cập hồ sơ riêng của người khác.

---

### Feature 2: Luyện tập và giải bài

**Story:** Là người học, tôi muốn tìm bài, thử chương trình và nhận kết quả chấm để sửa lời giải và luyện tiếp.

**Done khi:**

- ✅ Tìm, lọc, sắp xếp và chọn bài ngẫu nhiên; xem đề, ví dụ, nguồn, điểm, giới hạn theo ngôn ngữ, kiểu vào/ra và xem/tải PDF.
- ✅ Soạn mã trực tuyến, chọn runtime, chạy test mẫu hoặc đầu vào tự tạo; lỗi gửi giữ bản soạn. Chạy thử không tính điểm hoặc AC.
- ✅ Nhận mã bài nộp sau khi hệ thống lưu thành công mã nguồn hoặc tệp gốc. Nội dung đã nhận không thay đổi khi người học sửa bản soạn.
- ✅ Với cùng người gửi, ngữ cảnh luyện tập hoặc dự thi và mã yêu cầu, gửi lại cùng nội dung trả về mã bài nộp cũ. Nếu nội dung khác, hệ thống báo xung đột và không tạo thêm bài. Lần nộp mới dùng mã yêu cầu mới.
- ✅ Kết quả tách trạng thái xử lý, verdict, điểm đạt/tối đa và tài nguyên. Test/batch/checker, điểm phần và lỗi hệ thống tuân quy tắc chấm; thiếu cấu hình an toàn thì không chạy.
- ✅ Có lịch sử, code theo quyền, bài nộp công khai/tốt nhất, so sánh code, danh sách cá nhân, gợi ý/lời giải và thảo luận. Người được cấp quyền gửi đề xuất bài/nhãn, sửa bản cần bổ sung và xem kết quả duyệt.
- ❌ Không coi điểm phần là AC, lộ test còn ẩn cho người không có quyền hoặc tự công bố đề xuất chưa duyệt.

---

### Feature 3: Thi đấu lập trình

**Story:** Là thí sinh hoặc thành viên đội, tôi muốn tham gia cuộc thi theo điều lệ rõ ràng để đánh giá kết quả thi đấu.

**Done khi:**

- ✅ Thí sinh tra cứu lịch, điều lệ, thông báo và đính chính. Cá nhân hoặc đội trưởng đăng ký theo điều lệ. Chỉ đăng ký đã được chấp nhận mới cấp quyền dự thi.
- ✅ Người học có thể tạo đội, mời, phản hồi lời mời và rời đội theo C-03. Đội hình dự thi được chốt khi bắt đầu thi. Chỉ thành viên có quyền trong đội hình đó mới được nộp cho đội.
- ✅ Máy chủ tính thời hạn từ lúc bắt đầu đến ngay trước lúc kết thúc. Bài nhận đúng giờ kết thúc không được tính điểm. Bài nhận trước hạn vẫn được chấm sau khi hết giờ.
- ✅ ICPC và VNOJ lấy điểm tốt nhất mỗi bài, áp dụng phạt và phá hòa theo điều lệ đã công bố. IOI cộng điểm tốt nhất của từng nhóm test qua các lần nộp. Chỉ mở thi IOI sau khi kiểm chứng cách quy đổi điểm nhóm và xử lý test không thuộc nhóm theo C-05.
- ✅ Bảng điểm trực tiếp và lịch sử thi tuân theo quyền công bố. Khi đóng băng bảng điểm, hệ thống vẫn chấm bài và giữ kín kết quả bị khóa trên mọi kênh cho đến khi mở lại. Chưa chốt kết quả nếu còn lượt hủy (AB) hoặc test bỏ qua (SC) cần xử lý theo C-03.
- ✅ Thi ảo dùng đồng hồ, bài nộp và bảng điểm riêng. Vào lại phiên không gia hạn thời gian. Điều kiện tham gia, số phiên và thời lượng chờ xác nhận tại C-04.
- ❌ Thi ảo không thay bảng điểm hoặc Rating chính thức; thay đội hiện tại không sửa đội hình lịch sử.

---

### Feature 4: Trực quan hóa thuật toán và mã nguồn

**Story:** Là người học, tôi muốn quan sát từng bước thực thi để hiểu luồng chạy và sự thay đổi dữ liệu.

**Done khi:**

- ✅ Xem mô phỏng thuật toán/cấu trúc dữ liệu có sẵn và tạo trace từ code/đầu vào trong bộ hỗ trợ đã duyệt.
- ✅ Dòng thực thi, biến theo phạm vi, ngăn xếp lời gọi và mô hình bộ nhớ khớp sự kiện/snapshot; trạng thái trước/sau, tham chiếu và dữ liệu bị rút gọn có cách thể hiện rõ.
- ✅ Play, Pause, Next, Previous và breakpoint dùng cùng vị trí phát lại. Previous không chạy code mới; tiếp tục qua breakpoint hiện tại vẫn dừng ở lần đi qua tiếp theo trong vòng lặp.
- ✅ Sửa code/đầu vào tạo phiên mới; lỗi cú pháp/thực thi, cấu trúc chưa hỗ trợ và trace bị cắt được báo đúng trạng thái. Chỉ mở tạo trace sau khi C-08 chốt phạm vi, ngữ nghĩa và giới hạn.
- ❌ Không biến thành live debugger hoặc tự xác nhận ngôn ngữ/mô hình bộ nhớ chưa được duyệt.

---

### Feature 5: Lộ trình học tập cá nhân

**Story:** Là người học, tôi muốn biết năng lực hiện tại và nội dung nên học tiếp để cải thiện kết quả có định hướng.

**Done khi:**

- ✅ Có đánh giá đầu vào, xây dựng/quản lý lộ trình, học theo chủ đề và kiểm tra quan hệ tiên quyết.
- ✅ Xem tiến độ, mức thành thạo, điểm mạnh/yếu và bài đề xuất có lý do; kết quả gắn phiên bản mô hình, bộ đánh giá và tiêu chí.
- ✅ Thiếu mô hình/dữ liệu được báo là chưa cấu hình/chưa đủ dữ liệu, không tự gán yếu hoặc thành thạo. C-07/C-12 phải có quyết định và bộ kiểm chứng trước nghiệm thu phần phụ thuộc.
- ✅ Phương án đổi kế hoạch cần người học xác nhận và giữ lịch sử. Chấm lại làm AC thành WA vẫn phải sửa tiến độ/tiên quyết dù người học từ chối kế hoạch mới; phương án dựa dữ liệu cũ phải được xem lại.
- ❌ Không dùng PP/Rating làm năng lực chủ đề mặc định, tự chọn mô hình hoặc áp ngưỡng 80% chưa được duyệt.

---

### Feature 6: Xếp hạng và thành tích

**Story:** Là người học, tôi muốn xem thành tích luyện tập và thi đấu để theo dõi tiến bộ.

**Done khi:**

- ✅ Có bảng cá nhân theo Rating, PP, số bài đã giải và bảng đội theo kết quả cuộc thi; hiển thị rõ tiêu chí và thời điểm cập nhật.
- ✅ Chỉ cập nhật Rating cho thí sinh cá nhân đủ điều kiện khi cuộc thi có tính Rating đã chốt kết quả. Nếu chưa có chính sách C-06, yêu cầu hủy kỳ đã tính Rating phải chờ xử lý.
- ✅ Tính và phân loại Rating theo mục 3.5 của đặc tả. Bảng lịch sử và biểu đồ hiển thị cùng giá trị theo từng kỳ. Hồ sơ chưa có lịch sử hiển thị “Chưa có Rating”.
- ✅ Có thống kê theo chủ đề/độ khó, tỷ lệ AC, cơ cấu PP, Heatmap và Streak. Bài AC nhiều lần không tăng số bài phân biệt; PP chỉ tính phạm vi bài công khai; mẫu số tỷ lệ AC theo đặc tả.
- ✅ Chấm lại/đổi công bố tính lại dữ liệu phụ thuộc và chuỗi Rating khi liên quan. Heatmap/Streak chỉ công bố sau khi C-11 chốt sự kiện, ngày và múi giờ.
- ❌ Không có Rating đội hoặc cộng Rating thành viên thành Rating đội.

---

### Feature 7: Biên soạn và quản trị

**Story:** Là người biên soạn, quản trị hoặc vận hành, tôi muốn quản lý nội dung và hệ thống theo quyền để duy trì dữ liệu và kết quả nhất quán.

**Done khi:**

- ✅ Quản lý tài khoản/quyền; khóa hoặc thu hồi quyền có hiệu lực, có nhật ký và không làm mất quản trị viên hoạt động cuối cùng. Tài khoản quản trị đầu tiên được cấp theo thủ tục triển khai.
- ✅ Quản lý bài/nguồn/giấy phép, chủ đề/danh mục/độ khó, test/batch/checker và cấu hình chấm; nhập Polygon vào nháp, kiểm chứng trước công bố. Nội dung đã dùng giữ phiên bản và lịch sử.
- ✅ Quản lý cuộc thi/luật/thí sinh/đội, thông báo/đính chính; quản lý nội dung học, mô phỏng, gợi ý/lời giải, kiểm duyệt thảo luận và duyệt đóng góp.
- ✅ Quản lý bộ đánh giá, tiêu chí và lộ trình; chặn vòng tiên quyết hoặc điều kiện không thể đạt. Thay tiêu chí tạo phiên bản mới, không âm thầm diễn giải lại lịch sử.
- ✅ Giám sát Judge/hàng đợi/runtime, cấu hình giới hạn và xử lý chấm lại. Worker hết quyền không ghi kết quả; chỉ công bố khi điểm, PP, contest, Rating, thống kê và tiến độ liên quan cùng thế hệ.
- ✅ Có báo cáo/nhật ký, trạng thái máy chấm công khai và xuất CSV/bài nộp theo quyền. Export không vượt freeze, lộ code/PII ngoài quyền hoặc kích hoạt công thức từ văn bản CSV.
- ❌ Không thêm Organizations, blog hoặc ticket hỗ trợ; biên soạn/vận hành không tự có mọi quyền quản trị.

---

### 🔵 SHOULD (nên có, không gấp)

Chưa có chức năng được xác nhận ở nhóm này.

---

### 🟠 NICE TO HAVE (sau này thêm)

Chưa có hạng mục được xác nhận.

---

## ④ Tech Stack

Các công nghệ dưới đây được chốt cho KTDOJ.

| Layer | Tech | Lý do chọn |
|---|---|---|
| Frontend | React, TypeScript, Vite | Xây dựng trình soạn mã, bảng điểm trực tiếp và giao diện phát lại từng bước chạy. |
| Backend | Python, Django REST Framework | Xử lý bài nộp, cuộc thi và tiến độ học. Kết nối với VNOI Judge Server qua Judge Bridge. |
| Database | PostgreSQL | Lưu bài nộp, các lượt chấm và lịch sử thi đấu để có thể tính lại kết quả khi chấm lại. |
| Auth | Django Authentication, cookie phiên | Quản lý đăng nhập, phân quyền và thu hồi phiên khi người dùng đổi mật khẩu hoặc bị khóa tài khoản. |
| Hosting | Ubuntu Server, Docker Compose, Nginx | Triển khai ứng dụng web và máy chấm thành các dịch vụ riêng trên Linux. |

---

## ⑤ Integration Points

### VNOI Judge Server và Judge Bridge

KTDOJ dự kiến fork [VNOI Judge Server](https://github.com/VNOI-Admin/judge-server) để triển khai máy chấm riêng. Judge Bridge kết nối máy chấm với backend của KTDOJ.

1. Sau khi lưu bài nộp, backend tạo lượt chấm. Judge Bridge xác thực máy chấm và chuyển yêu cầu kèm mã lượt và phiên bản bộ chấm.
2. Máy chấm biên dịch, chạy chương trình và kiểm tra đầu ra trong môi trường cách ly theo giới hạn C-02 và C-10. Judge Bridge chuyển trạng thái và kết quả về backend.
3. Backend chỉ nhận kết quả khớp lượt, phiên bản và máy chấm còn quyền xử lý. Khi mất kết nối, hệ thống giữ bài và tạo lượt thử lại theo giới hạn C-10. Khi chấm lại, chỉ thay kết quả cũ sau khi tính xong các số liệu liên quan.

❌ Không xử lý: Thực thi khi chưa có hồ sơ an toàn hoặc âm thầm thay runtime của bài đã nhận.

### Bộ tạo trace và trình phát

1. Kiểm tra code/đầu vào thuộc phạm vi C-08 đã duyệt rồi tạo trace trong môi trường cách ly.
2. Gắn sự kiện/snapshot với code, đầu vào, runtime và schema phiên bản.
3. Trình phát kiểm tra quyền/schema, đồng bộ các khung; trace lỗi/bị cắt chỉ hiển thị phần dữ liệu hợp lệ có nhãn.

❌ Không xử lý: Phát trace không tương thích như dữ liệu đúng hoặc điều khiển tiến trình thật bằng breakpoint.

### Dịch vụ thông báo khôi phục tài khoản

1. Tiếp nhận yêu cầu, trả thông báo chung và tạo mã có hạn cho tài khoản đủ điều kiện.
2. Gửi qua kênh được chọn tại C-09; nhà cung cấp chưa xác định.
3. Kiểm tra mã một lần, đổi mật khẩu và vô hiệu phiên cũ; lỗi gửi/lưu không được báo đổi thành công.

❌ Không xử lý: Mã sai/hết hạn/đã dùng; chưa mở khôi phục khi thiếu kênh hoặc hạn mã.

### Nhập Polygon và xuất tệp

1. Kiểm tra quyền, nguồn và cấu trúc gói; giải nén cách ly, chặn đường dẫn vượt thư mục và tệp quá trần.
2. Xem trước rồi nhập vào nháp; kiểm chứng test/checker trước công bố.
3. PDF/CSV/gói bài nộp được xuất đúng phiên bản, quyền và mức công bố; lỗi không trả tệp dở như hoàn tất.

❌ Không xử lý: Tự công bố gói vừa nhập hoặc xuất dữ liệu ngoài quyền.

---

## ⑥ Non-Functional Requirements

- **Performance:** Đo riêng thời gian tiếp nhận, chờ, biên dịch, test/checker và trace; báo p95, bài hoàn tất/phút và tỷ lệ lỗi. Máy, bộ tải, cửa sổ đo và ngưỡng chờ C-10.
- **Security:** Bảo vệ mật khẩu/phiên, phân quyền thống nhất và dữ liệu riêng/test còn ẩn. Mọi đường thực thi code phải cách ly, không mạng/secret, có trần CPU/thời gian thực/RAM/tiến trình/đầu ra/đĩa và thu hồi tài nguyên; thiếu cấu hình thì từ chối.
- **Responsive:** Chưa xác định tập thiết bị và kích thước bố cục; thao tác chính cần dùng được bằng bàn phím, có focus/nhãn rõ và không chỉ dựa màu.
- **Concurrency:** Chưa có số người đồng thời được duyệt; cần kiểm thử tải phối hợp chạy thử/chấm/trace theo C-10.
- **Uptime:** Chưa có SLA hoặc tỷ lệ uptime được duyệt; điều kiện giám sát, sao lưu/phục hồi và RPO/RTO chờ C-09/C-10.

---

## ⑦ Edge Cases & Error States

| Tình huống | Hành vi mong muốn |
|---|---|
| User nhập sai form | Báo lỗi theo trường, giữ dữ liệu không nhạy cảm; không ghi thành công một phần |
| Mất mạng khi chạy thử hoặc nộp bài | Giữ nguyên bản soạn. Nếu mất phản hồi, cho phép tra cứu lịch sử và gửi lại cùng yêu cầu mà không tạo bài trùng. Chỉ báo đã nhận sau khi máy chủ xác nhận lưu thành công. |
| Tải lại trang hoặc mở nhiều thẻ | Khôi phục bản soạn hoặc cảnh báo trước khi thao tác có thể làm mất nội dung. |
| File upload quá lớn | Từ chối theo giới hạn đã duyệt, không ghi tệp dở hoặc chạy nội dung tải lên |
| Phiên hết hạn | Sau 5 phút kể từ khi rời tab KTDOJ cuối cùng, yêu cầu đăng nhập lại. Nếu mất kết nối, tính từ tín hiệu cuối máy chủ nhận được. Giữ bài đã nhận và bản nháp đã lưu. |
| API bên thứ 3 lỗi | Nếu dùng dịch vụ gửi mã, ghi lỗi/trạng thái thực tế; không báo đã đổi mật khẩu hoặc lộ tài khoản |
| Judge mất kết nối hoặc trả kết quả muộn | Giữ bài, retry theo cấu hình hữu hạn; từ chối kết quả worker hết quyền/lượt cũ |
| Test/checker/cấu hình sai | Không kích hoạt bộ chấm chưa kiểm chứng; lỗi hệ thống là IE, không quy thành WA |
| Nhận bài đúng giờ kết thúc | Không tính điểm; thi thật dùng giờ contest, thi ảo dùng giờ phiên |
| Đội thay đổi hoặc xử lý lời mời đồng thời | Kiểm tra điều kiện tại lúc ghi; không vượt quy mô hoặc thay snapshot đội hình lịch sử |
| Freeze hoặc thu hồi quyền | Áp cùng quyết định trên trang, dữ liệu trả về, diff và export; dữ liệu cũ có nhãn |
| Chấm lại lỗi hoặc AC chuyển WA | Giữ bộ hợp lệ trước khi xử lý/lỗi; tính lại đủ dữ liệu phụ thuộc trước công bố; tiến độ không phụ thuộc việc đồng ý đổi kế hoạch |
| Trace quá giới hạn/chưa hỗ trợ | Dừng an toàn, báo lỗi/phần bị cắt; không tạo bước giả hoặc phát vượt dữ liệu |
| Thiếu mô hình/dữ liệu học | Hiện chưa cấu hình/chưa đủ dữ liệu; không tự gán yếu hoặc đề xuất thiếu căn cứ |
| Chưa có dữ liệu thống kê | Hiển thị trạng thái trống, không chia cho 0 hoặc coi chưa có Rating là Rating 0 |
| Thiếu artifact hoặc phục hồi dữ liệu | Giữ bài, báo sự cố; không thay môi trường âm thầm. Phục hồi phải đối chiếu quyền, manifest và artifact đồng bộ |

---

## ⑧ Success Metrics

Các mốc dưới đây là đề xuất cho đợt thử nghiệm. Ngày bắt đầu, số người tham gia và ngưỡng mục tiêu chưa được xác nhận.

- **Tuần 1:** Đo tỷ lệ người hoàn thành các bước tìm bài, đọc đề, chạy thử, nộp bài và giải thích kết quả trên tổng số người tham gia. Ghi thời gian và lỗi thao tác riêng cho từng nhóm người học theo C-01 và NFR-10.
- **Tháng 1:** Đối chiếu kết quả chấm, điểm thi, Rating và PP với bộ kiểm thử chuẩn. Báo số ca khớp trên tổng số ca đã chạy cho từng loại. Đo thời gian p95 từng công đoạn, số bài hoàn tất mỗi phút và số bài bị mất hoặc trùng sau phục hồi theo C-10.
- **Tháng 3:** So sánh các bước thực thi với bản ghi chuẩn theo C-08. Đo riêng mức thay đổi điểm giải thích chương trình khi dùng công cụ trực quan hóa và điểm đánh giá theo chủ đề khi học theo lộ trình. So sánh kết quả trước và sau với phương pháp học đối chứng trên bộ bài độc lập theo C-07 và C-12.

---

## ⑨ Constraints & Assumptions

**Giới hạn:**

- Budget: Nhà trường chi trả kinh phí thực hiện đồ án.
- Timeline: Bắt đầu ngày 19/12/2026, hạn nộp đồ án ngày 28/02/2027.
- Team size: 1 sinh viên thực hiện.
- Tech constraints: Dùng React, TypeScript và Vite cho frontend, Python và Django REST Framework cho backend, PostgreSQL cho dữ liệu và phiên đăng nhập Django qua cookie. Demo và nghiệm thu bằng Docker Compose trên máy hiện tại. Nginx tiếp nhận truy cập web, các dịch vụ chạy trong container Linux. Máy chấm dùng bản fork VNOI Judge Server, kết nối qua Judge Bridge và chạy cách ly theo C-02 và C-10. C-07 và C-08 về mô hình học cá nhân và phạm vi trực quan hóa tiếp tục dùng cấu hình thử nghiệm theo [đặc tả chức năng](Danh_sach_chuc_nang.md).

**Assumptions (giả định):**

- Hai nhóm học giải thuật và luyện ICPC có nhu cầu với quy trình tích hợp; cần khảo sát C-01 để xác minh.
- Có thể chuẩn bị ngân hàng bài/test/lời giải và dữ liệu đánh giá có quyền sử dụng; C-12 chưa có bằng chứng thực tế.

---

## Changelog

| Ngày | Thay đổi | Người cập nhật |
|---|---|---|
| 21/12/2026 | Tạo bản dự thảo PRD | Chưa ghi nhận trong bản đầu |
| 21/12/2026 | v1.1 — Rà soát và bổ sung truy vết | NguyenVinhHung2705 |
| 23/12/2026 | v1.2 — Viết gọn lại theo đúng mục và trường của PRD-template.md, giữ bảy nhóm chức năng | NguyenVinhHung2705 |
| 23/12/2026 | v1.3 — Cập nhật công nghệ dự kiến và kế hoạch fork VNOI Judge Server. Làm rõ phạm vi MVP, điều kiện nộp bài, luật thi và cách đo hiệu quả. | NguyenVinhHung2705 |
