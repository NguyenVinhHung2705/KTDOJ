# PRD — Hệ thống luyện tập thuật toán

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

- Tên / độ tuổi / nghề nghiệp: Chưa có persona khảo sát. Đối tượng chính là người mới học thuật toán, sinh viên học cấu trúc dữ liệu và giải thuật, sinh viên và đội luyện ICPC.
- Họ đang làm gì hàng ngày: Công việc dự kiến gồm học theo chủ đề, viết và sửa chương trình, luyện bài và tham gia thi; cần xác minh qua khảo sát.
- Nỗi đau cụ thể: Khó hiểu nguyên nhân sai, diễn biến thực thi, phần kiến thức còn thiếu và bài nên luyện tiếp.
- Họ dùng tool nào hiện tại: Chưa có dữ liệu khảo sát. Giảng viên/người biên soạn, quản trị viên và người vận hành Judge là các nhóm hỗ trợ nội dung và vận hành.

---

## ③ Features & User Stories

> Mỗi feature gồm: Tên · Story · Done khi

---

### 🟢 MUST (bắt buộc có trong MVP)

Chưa chốt phạm vi MVP hoặc phân loại ưu tiên. Bảy feature dưới đây giữ nguyên phạm vi trong đặc tả, chưa xác nhận việc phân vào MUST/SHOULD/NICE TO HAVE.

#### Feature 1: Tài khoản và người dùng

**Story:** Là người học, tôi muốn đăng ký, đăng nhập và quản lý hồ sơ để lưu kết quả luyện tập.

**Done khi:**

- ✅ Có đăng ký, đăng nhập, đăng xuất, khôi phục và đổi mật khẩu; dữ liệu sai/trùng hoặc tài khoản khóa được từ chối theo chính sách đã duyệt.
- ✅ Người học sửa hồ sơ của mình, xem phần công khai của người khác; dữ liệu riêng và quyền không bị sửa hoặc đọc trái phép.
- ✅ Mã khôi phục có hạn, chỉ dùng một lần; đổi mật khẩu/khóa tài khoản vô hiệu phiên cũ. Các trường dữ liệu, kênh và chính sách xác thực chờ C-09.
- ❌ Không có tự cấp quyền quản trị hoặc truy cập hồ sơ riêng của người khác.

---

#### Feature 2: Luyện tập và giải bài

**Story:** Là người học, tôi muốn tìm bài, thử chương trình và nhận kết quả chấm để sửa lời giải và luyện tiếp.

**Done khi:**

- ✅ Tìm, lọc, sắp xếp và chọn bài ngẫu nhiên; xem đề, ví dụ, nguồn, điểm, giới hạn theo ngôn ngữ, kiểu vào/ra và xem/tải PDF.
- ✅ Soạn mã trực tuyến, chọn runtime, chạy test mẫu hoặc đầu vào tự tạo; lỗi gửi giữ bản soạn. Chạy thử không tính điểm hoặc AC.
- ✅ Nộp code hoặc tệp theo runtime, nhận mã sau khi lưu bền vững; bản đã nhận bất biến. Gửi lại cùng mã yêu cầu và nội dung trả cùng bài nộp; khác nội dung báo xung đột.
- ✅ Kết quả tách trạng thái xử lý, verdict, điểm đạt/tối đa và tài nguyên. Test/batch/checker, điểm phần và lỗi hệ thống tuân quy tắc chấm; thiếu cấu hình an toàn thì không chạy.
- ✅ Có lịch sử, code theo quyền, bài nộp công khai/tốt nhất, so sánh code, danh sách cá nhân, gợi ý/lời giải và thảo luận. Người được cấp quyền gửi đề xuất bài/nhãn, sửa bản cần bổ sung và xem kết quả duyệt.
- ❌ Không coi điểm phần là AC, lộ test còn ẩn cho người không có quyền hoặc tự công bố đề xuất chưa duyệt.

---

#### Feature 3: Thi đấu lập trình

**Story:** Là thí sinh hoặc thành viên đội, tôi muốn tham gia cuộc thi theo điều lệ rõ ràng để đánh giá kết quả thi đấu.

**Done khi:**

- ✅ Có tìm kiếm, lịch thi, điều lệ, đăng ký cá nhân/đội, tạo đội, mời/phản hồi/rời đội theo chính sách; chỉ đăng ký được chấp nhận mới có quyền thi.
- ✅ Thi cá nhân hoặc đội theo snapshot đội hình đã chốt. Hạn nộp xét giờ nhận máy chủ trong khoảng từ lúc bắt đầu đến trước lúc kết thúc; bài nhận trước hạn vẫn được chấm sau hết giờ.
- ✅ Tính điểm/phạt/phá hòa theo ICPC, IOI hoặc VNOJ đã cấu hình; có bảng trực tiếp, freeze/unfreeze và lịch sử kết quả. Mọi đường xem/tải/xuất cùng tuân mức công bố.
- ✅ Thi ảo có phiên, thời gian và bảng điểm riêng; vào lại không tăng thời gian. Có thông báo/đính chính; chốt/hủy và xử lý AB/SC hoặc kỳ đã rated chỉ thực hiện khi đủ chính sách.
- ❌ Thi ảo không thay bảng điểm hoặc Rating chính thức; thay đội hiện tại không sửa đội hình lịch sử.

---

#### Feature 4: Trực quan hóa thuật toán và mã nguồn

**Story:** Là người học, tôi muốn quan sát từng bước thực thi để hiểu luồng chạy và sự thay đổi dữ liệu.

**Done khi:**

- ✅ Xem mô phỏng thuật toán/cấu trúc dữ liệu có sẵn và tạo trace từ code/đầu vào trong bộ hỗ trợ đã duyệt.
- ✅ Dòng thực thi, biến theo phạm vi, ngăn xếp lời gọi và mô hình bộ nhớ khớp sự kiện/snapshot; trạng thái trước/sau, tham chiếu và dữ liệu bị rút gọn có cách thể hiện rõ.
- ✅ Play, Pause, Next, Previous và breakpoint dùng cùng vị trí phát lại. Previous không chạy code mới; tiếp tục qua breakpoint hiện tại vẫn dừng ở lần đi qua tiếp theo trong vòng lặp.
- ✅ Sửa code/đầu vào tạo phiên mới; lỗi cú pháp/thực thi, cấu trúc chưa hỗ trợ và trace bị cắt được báo đúng trạng thái. Chỉ mở tạo trace sau khi C-08 chốt phạm vi, ngữ nghĩa và giới hạn.
- ❌ Không biến thành live debugger hoặc tự xác nhận ngôn ngữ/mô hình bộ nhớ chưa được duyệt.

---

#### Feature 5: Lộ trình học tập cá nhân

**Story:** Là người học, tôi muốn biết năng lực hiện tại và nội dung nên học tiếp để cải thiện kết quả có định hướng.

**Done khi:**

- ✅ Có đánh giá đầu vào, xây dựng/quản lý lộ trình, học theo chủ đề và kiểm tra quan hệ tiên quyết.
- ✅ Xem tiến độ, mức thành thạo, điểm mạnh/yếu và bài đề xuất có lý do; kết quả gắn phiên bản mô hình, bộ đánh giá và tiêu chí.
- ✅ Thiếu mô hình/dữ liệu được báo là chưa cấu hình/chưa đủ dữ liệu, không tự gán yếu hoặc thành thạo. C-07/C-12 phải có quyết định và bộ kiểm chứng trước nghiệm thu phần phụ thuộc.
- ✅ Phương án đổi kế hoạch cần người học xác nhận và giữ lịch sử. Chấm lại làm AC thành WA vẫn phải sửa tiến độ/tiên quyết dù người học từ chối kế hoạch mới; phương án dựa dữ liệu cũ phải được xem lại.
- ❌ Không dùng PP/Rating làm năng lực chủ đề mặc định, tự chọn mô hình hoặc áp ngưỡng 80% chưa được duyệt.

---

#### Feature 6: Xếp hạng và thành tích

**Story:** Là người học, tôi muốn xem thành tích luyện tập và thi đấu để theo dõi tiến bộ.

**Done khi:**

- ✅ Có bảng cá nhân theo Rating, PP, số bài đã giải và bảng đội theo kết quả cuộc thi; hiển thị rõ tiêu chí và thời điểm cập nhật.
- ✅ Rating cá nhân được tính/cập nhật/phân loại theo thuật toán tham chiếu trong đặc tả; bảng lịch sử và biểu đồ cùng dữ liệu. Chưa có Rating hiển thị đúng trạng thái.
- ✅ Có thống kê theo chủ đề/độ khó, tỷ lệ AC, cơ cấu PP, Heatmap và Streak. Bài AC nhiều lần không tăng số bài phân biệt; PP chỉ tính phạm vi bài công khai; mẫu số tỷ lệ AC theo đặc tả.
- ✅ Chấm lại/đổi công bố tính lại dữ liệu phụ thuộc và chuỗi Rating khi liên quan. Heatmap/Streak chỉ công bố sau khi C-11 chốt sự kiện, ngày và múi giờ.
- ❌ Không có Rating đội hoặc cộng Rating thành viên thành Rating đội.

---

#### Feature 7: Biên soạn và quản trị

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

| Layer | Tech | Lý do chọn |
|---|---|---|
| Frontend | React, TypeScript, Vite | Xây dựng trình soạn mã, bảng điểm trực tiếp và giao diện phát lại từng bước chạy. |
| Backend | Python, Django REST Framework | Xử lý bài nộp, cuộc thi và tiến độ học. Kết nối với VNOI Judge Server qua Judge Bridge. |
| Database | PostgreSQL | Lưu bài nộp, các lượt chấm và lịch sử thi đấu để có thể tính lại kết quả khi chấm lại. |
| Auth | Django Authentication, cookie phiên | Quản lý đăng nhập, phân quyền và thu hồi phiên khi người dùng đổi mật khẩu hoặc bị khóa tài khoản. |
| Hosting | Ubuntu Server, Docker Compose, Nginx | Triển khai ứng dụng web và máy chấm thành các dịch vụ riêng trên Linux. |

---

## ⑤ Integration Points

### Judge và môi trường thực thi nội bộ

1. Bài nộp đã lưu được giao cho worker xác thực, kèm mã lượt và manifest phiên bản.
2. Worker biên dịch/chạy/checker trong sandbox có giới hạn, trả trạng thái và kết quả.
3. Hệ thống chỉ nhận kết quả đúng lượt/quyền xử lý; retry hữu hạn, lỗi giữ bài và kết quả hợp lệ trước, công bố dữ liệu phụ thuộc nhất quán.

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

❌ Không xử lý: Tự công bố gói vừa nhập hoặc xuất dữ liệu ngoài quyền. VNOJ là nguồn tham chiếu, không mặc định là API tích hợp.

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
| Mất mạng giữa chừng | Giữ bản soạn hoặc cảnh báo trước mất; bài đã xác nhận vẫn tra được, gửi lại cùng yêu cầu không tạo trùng |
| File upload quá lớn | Từ chối theo giới hạn đã duyệt, không ghi tệp dở hoặc chạy nội dung tải lên |
| Session hết hạn | Yêu cầu đăng nhập lại; không xóa bài đã nhận hoặc bản soạn đang có |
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

- **Tuần 1:** Chưa xác định mốc bắt đầu và chỉ số được xác nhận.
- **Tháng 1:** Chưa có ngưỡng mục tiêu hoặc kế hoạch đo được duyệt.
- **Tháng 3:** Chưa có thời gian theo dõi và kết quả thực nghiệm.

Các chỉ số cần thống nhất gồm hoàn thành luồng luyện bài, độ đúng chấm/điểm/Rating/PP/trace, hiệu quả lộ trình và p95/thông lượng/phục hồi. Đánh giá UX theo C-01/NFR-10; không dùng số dự kiến như kết quả đã đo.

---

## ⑨ Constraints & Assumptions

**Giới hạn:**

- Budget: Chưa được cung cấp.
- Timeline: Chưa có thời hạn phát hành và lịch thực nghiệm được xác nhận.
- Team size: Chưa được cung cấp.
- Tech constraints: Chưa chọn stack, runtime, mô hình học hoặc phạm vi trace. C-02/C-10 chặn thực thi thiếu hồ sơ an toàn; C-07/C-08 chặn phần mô hình/trace phụ thuộc. Các chính sách và dữ liệu còn mở theo [Danh_sach_chuc_nang.md](Danh_sach_chuc_nang.md).

**Assumptions (giả định):**

- Hai nhóm học giải thuật và luyện ICPC có nhu cầu với quy trình tích hợp; cần khảo sát C-01 để xác minh.
- Có thể chuẩn bị ngân hàng bài/test/lời giải và dữ liệu đánh giá có quyền sử dụng; C-12 chưa có bằng chứng thực tế.
- Các phần chưa xác định tiếp tục chờ quyết định; bản PRD theo [PRD-template.md](PRD-template.md) không tự phê duyệt MVP, công nghệ hoặc chỉ tiêu.

---

## Changelog

| Ngày | Thay đổi | Người cập nhật |
|---|---|---|
| 21/12/2026 | Tạo bản dự thảo PRD | Chưa ghi nhận trong bản đầu |
| 21/12/2026 | v1.1 — Rà soát và bổ sung truy vết | Codex |
| 23/12/2026 | v1.2 — Viết gọn lại theo đúng mục và trường của PRD-template.md, giữ bảy nhóm chức năng | Codex |
