# Báo cáo rà soát đặc tả chức năng hệ thống luyện tập thuật toán

Ngày kiểm định: 15/12/2026. Phạm vi: bản đặc tả hiện có trong workspace; không sửa đặc tả, file tiêu chí hoặc mã nguồn sản phẩm.

## Phần 1. Tóm tắt đánh giá

**Kết luận chính:** đủ để bắt đầu thiết kế sơ bộ và tách module; chưa đủ làm baseline triển khai/nghiệm thu toàn hệ thống. Các phần đọc đề, tài khoản, lịch sử có thể triển khai sau khi chốt chính sách dữ liệu. Không mở chạy code không tin cậy trước khi đóng I-03; không triển khai sâu trace/cá nhân hóa trước I-01/I-02.

Đã đọc từ đầu đến cuối đặc tả, file tiêu chí và danh sách gốc. Bản hiện tại có 70 UC, 70 NT, 22 BR, 9 NFR, 12 mục C, 18 nguồn V và ánh xạ 46 chức năng gốc. Không đánh giá chất lượng bằng các con số này. Kiểm tra cấu trúc không phát hiện mã trùng, tham chiếu thiếu hoặc UC thiếu trường; phân tích ngữ nghĩa vẫn phát hiện mâu thuẫn.

**Điểm mạnh:** luồng học–nộp–chấm–thi–theo dõi tiến bộ đã có; phân biệt verdict/điểm, PP/Rating; có lịch sử chấm lại, quyền code/test và source cố định commit.

**Điểm yếu:** mô hình học và hợp đồng trace chưa được lựa chọn; chính sách dữ liệu/giới hạn còn mở; việc phát hành nhất quán khi chấm lại, hủy thi và phục hồi chưa đủ rõ. Quyền code và Rating đội còn mâu thuẫn.

**Rủi ro lớn nhất:** cùng thực hiện một Online Judge an toàn, trực quan hóa tổng quát và cá nhân hóa sâu, trong khi chưa có thời gian/nhân lực/máy thực tế. Các ước lượng phía dưới là đề xuất theo điều kiện, không phải lịch đã được xác nhận.

### Phương pháp và giới hạn

| Vòng | Công việc thực hiện | Kết quả |
| --- | --- | --- |
| 1 — Coverage | Đọc đủ 9 tiêu chí, yêu cầu chặn, nên sửa, gợi ý, ba ưu tiên; đối chiếu 46 mục gốc | Phần 2–3 và bảng ánh xạ |
| 2 — Requirements | Đọc toàn bộ 70 UC, 22 BR, 70 NT, 9 NFR và C-01–12; kiểm tra đầu vào/luồng/ngoại lệ/quyền | Bảng từng UC; vấn đề I-01–I-26 |
| 3 — Cross-check | Kiểm tra mã tự động và đối chiếu nguồn chấm, điểm, quyền, Rating, thể thức | Phần 4–6; không đồng nhất source công khai với website đang chạy |
| 4 — Critical | Kiểm tra lại kết luận bằng phản ví dụ về quyền code, thi ảo, điểm batch, tính lại Rating và trace replay | Phần 5, 10–11; phân biệt lỗi chắc chắn với quyết định chưa đủ thông tin |

Đã đọc mã VNOI-Admin/OJ tại commit `3b4577391edb63ed3626e55459751b293203ea5a`: submission, judge_handler, problem, performance_points, profile, ratings, icpc, ioi, vnoj. Chỉ đọc mã; không vận hành thử bản VNOJ và không có tài khoản quản trị của họ. Không có khảo sát, bộ test thực tế, sản phẩm chạy được hay benchmark trong các đầu vào được cung cấp. Không suy ra chúng không tồn tại ở nơi khác.

Khóa đối tượng kiểm định: SHA256 đặc tả `B9B97B1A01FADD1EC0C69375C36383D508E97AD263AAD24FE4C34AE1A4B24CD5`; tiêu chí `4997423FA20F1A3F90363F7D742EC414DE7D97A792148398E9E6900EF2E86085`. Số dòng bên dưới thuộc đúng bản này.

## Phần 2. Ma trận đối chiếu 9 tiêu chí

| Tiêu chí | Yêu cầu gốc | Minh chứng trong đặc tả | Mức đáp ứng | Nội dung còn thiếu | Đề xuất |
| --- | --- | --- | --- | --- | --- |
| Thực tế | Đối tượng cụ thể, lý do không chỉ dùng nền tảng có sẵn | C-01 [ĐT:1565](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1565); giới thiệu [ĐT:4](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:4) | Đáp ứng một phần | Chỉ nêu hai nhóm ở C-01; không có đơn vị, phỏng vấn, pain point | Khảo sát cả hai nhóm, lấy nhiệm vụ học/thi cụ thể và lý do cần tích hợp |
| Mới | Chọn đóng góp sâu, chứng minh khác biệt | UC-TQ/LH [ĐT:775](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:775), [ĐT:897](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:897) | Đáp ứng một phần | Chưa so sánh công cụ và chưa đo lợi ích | Hai phương án tại phần 7; không gọi các nút bước/đề xuất bài là mới |
| Khoa học | Rating, năng lực và thành thạo có mô hình | Mục 3.3–3.5 [ĐT:88](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:88); C-07 [ĐT:1571](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1571) | Đáp ứng một phần | Thuật toán học chưa chốt; không có bộ đầu vào/đầu ra chuẩn | Dẫn bài nghiên cứu và source có version, định nghĩa baseline học |
| Khả thi | Kiểm soát ba khối khó trong đồ án | C-02/08/10 [ĐT:1566](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1566); 70 UC [ĐT:1587](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1587) | Chưa đủ bằng chứng đánh giá | Nhân lực, thời hạn, năng lực, máy, dự toán | Chốt MVP và chạy spike trước cam kết sâu hai điểm nhấn |
| Hoàn thiện | Vai trò, luật, trạng thái, lỗi rõ | Mục 2–4 [ĐT:9](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:9); 70 UC đủ nhãn | Có mâu thuẫn | Quyền code, Rating đội, giờ thi ảo; validation và trạng thái chưa kín | I-04–I-14, I-22; không coi đủ template là đủ đặc tả |
| Dữ liệu/đo | Nguồn đề/test và chỉ tiêu đo | Mục 5 [ĐT:1557](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1557), C-12; mục tiêu [ĐT:1583](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1583) | Đáp ứng một phần | Chưa có manifest dữ liệu hợp lệ hay số liệu thực nghiệm | I-15/I-16; tách mục tiêu dự kiến, được duyệt và kết quả đã đo |
| Kỹ thuật | Sandbox, giới hạn, bảo vệ test/code | BR-06/07 [ĐT:43](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:43), NFR-01–08 [ĐT:1547](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1547) | Đáp ứng một phần | Hồ sơ thực thi đầy đủ, phục hồi/version, privacy | I-03/04/20/21; test mọi đường chạy, không chỉ nộp bài |
| UX | Luồng học thuận tiện và phản hồi | UC-LT-03/07, TQ-05; NFR-05 [ĐT:1551](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1551) | Đáp ứng một phần | Accessibility, thử nhiệm vụ và kết quả với người dùng | I-19, bảng hành trình phần 7; chưa kết luận UX tốt |
| Mở rộng | Thêm ngôn ngữ/thể thức/bài | BR-22 [ĐT:59](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:59), NFR-07 [ĐT:1553](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1553) | Đáp ứng một phần | Hợp đồng version, giới hạn đồng thời, khả năng thay mô hình | Tách cấu hình nghiệp vụ khỏi thuật toán; thử thêm một runtime/worker |

## Phần 3. Ma trận đối chiếu từng góp ý

Mức “đầy đủ” dưới đây chỉ áp dụng đúng tiểu yêu cầu được ghi; không có nghĩa toàn tiêu chí đã đạt. Mỗi hàng nêu phần còn thiếu, rủi ro, cách sửa và điều kiện đóng.

| Góp ý gốc | Vị trí đã xử lý | Mức xử lý | Còn thiếu/rủi ro | Sửa và điều kiện đóng |
| --- | --- | --- | --- | --- |
| Tóm tắt: chuyển tên chức năng thành đặc tả ([TC:9](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:9)) | Mục 4 | Một phần | Có luồng nhưng C-07/08 còn rỗng về thuật toán | Đóng I-01/02/14; có test input/output xác định |
| Tóm tắt: điểm nhấn + khoa học + chấm ([TC:10](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:10)) | Mục 3, TQ/LH | Một phần | Chưa chọn mức sâu và bằng chứng | Xác nhận phương án ở phần 7, đóng nhóm P0 |
| Chặn: vai trò và quyền ([TC:37](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:37)) | Mục 2, BR-01/19 | Có mâu thuẫn | I-05/I-13 | Một bảng quyền nhất quán cho UI, dữ liệu trả về, diff, export |
| Chặn: cách chấm ([TC:37](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:37)) | Mục 3.3, LT-06 | Một phần | I-08/09; dữ liệu test chưa ràng buộc | Có contract test/batch/checker và bộ ví dụ biên |
| Chặn: điểm contest ([TC:37](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:37)) | Mục 3.4, CT-06 | Một phần | I-07/11; tham số C-03 | Điều lệ và bảng tính điểm có AB/SC/thi ảo |
| Chặn: Rating ([TC:37](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:37)) | Mục 3.5, XH-02 | Một phần | I-06/10 | Chốt đầu vào/order/version, bộ giá trị chuẩn, không Rating đội |
| Chặn: trạng thái bài nộp ([TC:37](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:37)) | BR-04, mục 3.1 | Một phần | Thiếu retry/rejudge lifecycle | I-04: bảng transition và kết quả muộn |
| Chặn: phi chức năng ([TC:37](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:37)) | NFR-01–09 | Một phần | Đo/khôi phục/giới hạn chưa thành điều kiện nghiệm thu | Đóng I-03/16/20/21 |
| Chặn: sandbox, thời gian, bộ nhớ, không mạng ([TC:38](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:38)) | BR-06, NFR-02 | Một phần, chưa đóng chặn | Chưa đủ hồ sơ thực thi mọi đường | I-03; kiểm chứng fail-closed trước mở chạy code |
| Nên sửa: chọn một điểm nhấn, cân nhắc Python ([TC:42](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:42)) | C-08, mục 6.1 | Chưa quyết định | Người làm yêu cầu giữ cả hai nhóm; không có ưu tiên độ sâu | Giữ cả nhóm, một nhóm đóng góp chính; xác nhận với giảng viên |
| Nên sửa: Rating và thành thạo đo được ([TC:43](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:43)) | Mục 3.5; ngưỡng 80% | Một phần | Rating có source; 80% chưa có căn cứ | Phần 6; không gắn ngưỡng với “năng lực” khi chưa hiệu chỉnh |
| Nên sửa: nguồn đề/test, bản quyền ([TC:44](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:44)) | Mục 5; C-12 | Mới quy định yêu cầu | Không có dữ liệu thực, I-15 | Manifest nguồn/giấy phép và kiểm chứng từng bài |
| Nên sửa: thời gian chấm, throughput, đồng thời ([TC:45](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:45)) | C-10; 50/20/p95 | Một phần | Chỉ mục tiêu, chưa chốt workload | I-16: protocol đo và người duyệt ngưỡng |
| Nên sửa: người dùng chính ([TC:46](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:46)) | C-01 | Một phần | Chưa có lớp/đội/đơn vị và khảo sát | I-24/I-15: biên bản khảo sát và nhiệm vụ ưu tiên |
| Gợi ý: AC/WA/TLE/MLE/RE/CE và ý nghĩa ([TC:50](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:50)) | Mục 3.1 | Đáp ứng đầy đủ ở cấp đặc tả cho danh mục | Dùng RTE thay RE, có mã mở rộng; chưa phải bằng chứng chấm đúng | Giữ mã và thêm test từng verdict khi triển khai |
| Gợi ý: ICPC và ví dụ số ([TC:51](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:51)) | Mục 3.4, ví dụ 2 bài/120 phút | Đáp ứng đầy đủ cho ví dụ cơ bản; biên còn thiếu | AB/SC và batch/thi ảo chưa kín | I-07/11; bổ sung ví dụ biên mà không đổi mẫu đúng |
| Gợi ý: hạ ưu tiên Virtual Contest ([TC:52](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:52)) | CT-08 | Chưa thể hiện ưu tiên | Chưa MoSCoW | Đề xuất Could Have, cần xác nhận baseline |
| Ưu tiên 1: một đóng góp chính ([TC:56](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:56)) | TQ/LH, C-07/08 | Chưa quyết định | Rủi ro hai hướng đều nông | Chọn A hoặc B tại phần 7; không xóa yêu cầu gốc |
| Ưu tiên 2: mô hình khoa học ([TC:57](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:57)) | Source Rating, dự kiến mastery | Một phần | C-07 chặn cá nhân hóa | Chốt baseline và thực nghiệm độc lập |
| Ưu tiên 3: kỹ thuật + dữ liệu + đối tượng + đo ([TC:58](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:58)) | BR/NFR/C | Một phần | Có checklist, chưa đủ số liệu/cấu hình thực | Đóng I-03/15/16/24 và nộp các minh chứng tương ứng |

Các nhận xét về điểm mạnh tại [TC:31](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:31)–[TC:33](/E:/Do_an_tot_nghiep/2026-12-15-vinh-hung-tieu-chi.md:33) được giữ ở mức giả thuyết giá trị: luồng học/thi đã bao phủ; động lực học và lợi ích tích hợp chưa được đo trong đồ án. Chín nhận xét trong bảng tiêu chí gốc đã được đối chiếu riêng ở phần 2.

## Phần 4. Kết quả kiểm định từng Use Case

### 4.1. Kiểm tra tự động

Kết quả chạy trên bản kiểm định: **70 UC, 70 NT, 22 BR, 9 NFR, 12 C, 18 V; 46 dòng ánh xạ gốc**. Không có UC trùng, tham chiếu UC/V không tồn tại, thiếu trường bắt buộc hoặc UC không xuất hiện trong bảng ánh xạ. Đã kiểm tra tương ứng UC→NT, định nghĩa BR/NFR/C và các nguồn liên quan. Nguồn gốc có 46 gạch đầu dòng; kiểm tra ngữ nghĩa ánh xạ không phát hiện bỏ nhóm chức năng.

Phép đếm dùng biểu thức `^#### (UC-[A-Z]{2}-\d{2})`, NT cùng hậu tố, định nghĩa `^\| (BR|NFR|C)-\d{2} \|` và `^\[V\d{2}\]:`. Tham chiếu dạng dải phải xét cả hai đầu và các mã ở giữa. Đếm nhãn không chứng minh ràng buộc dữ liệu hay hành vi đúng.

### 4.2. Bảng rà soát đủ 70 UC

Mỗi UC đã kiểm tra mục tiêu, tác nhân chính/phụ khi cần, kích hoạt, tiền điều kiện, input/ràng buộc, output, luồng thành công/thay thế/lỗi, hậu điều kiện, BR, NT và phụ thuộc. **Cả 70 đều đủ nhãn hình thức**; cột dưới nêu phần nội dung cần sửa, không lặp lại cấu trúc đã đạt.

Mức: **Đủ luồng hẹp** = không thấy mâu thuẫn riêng trong luồng này, vẫn phụ thuộc chính sách dùng chung; **Một phần** = cần chốt dữ liệu/hành vi; **Mâu thuẫn** = có hai yêu cầu xung đột. MoSCoW là đề xuất cho MVP phương án A, không tự sửa phạm vi được duyệt.

| UC và vị trí | Kết quả nội dung/ngoại lệ/NT | Phụ thuộc và khả năng kiểm thử độc lập | MoSCoW |
| --- | --- | --- | --- |
| UC-TK-01 — Đăng ký tài khoản ([dòng 130](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:130)) | Một phần: validation/trùng định danh và xác minh còn C-09; I-14. | C-09; kiểm thử dữ liệu biên sau chốt. | Must |
| UC-TK-02 — Đăng nhập ([dòng 150](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:150)) | Một phần: rate-limit, tài khoản chưa xác minh và phiên hết hạn; I-14. | TK-01, C-09; mock xác thực được. | Must |
| UC-TK-03 — Đăng xuất ([dòng 170](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:170)) | Đủ luồng hẹp: có phiên hết hạn/lỗi mạng và hậu điều kiện vô hiệu hóa. | Phiên xác thực; kiểm thử độc lập với TK-02. | Must |
| UC-TK-04 — Khôi phục mật khẩu ([dòng 190](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:190)) | Một phần: token atomic, hạn dùng/kênh gửi chưa chốt; I-14. | TK-01, A-TB, C-09. | Should |
| UC-TK-05 — Cập nhật hồ sơ ([dòng 211](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:211)) | Một phần: chưa có miền trường/ảnh và policy PII; I-14/20. | C-09; NT cần ảnh hợp lệ/quá cỡ cụ thể. | Must |
| UC-TK-06 — Đổi mật khẩu ([dòng 231](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:231)) | Một phần: đổi mật khẩu/thu hồi mọi phiên có ý nghĩa; chưa có bộ policy. | TK-02, C-09; kiểm thử đổi mật khẩu và phiên song song. | Must |
| UC-TK-07 — Xem hồ sơ người dùng ([dòng 251](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:251)) | Một phần: chưa chốt trường công khai/ẩn; I-14/20. | TK-05, XH; không cần module thi để test quyền. | Could |
| UC-LT-01 — Tìm kiếm, lọc và sắp xếp bài ([dòng 273](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:273)) | Một phần: nhiều bộ lọc nhưng thiếu miền/giá trị mặc định, sort và random. | QT-03/04, XH-04; C-02/09; I-14. | Must |
| UC-LT-02 — Xem đề bài ([dòng 293](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:293)) | Đủ luồng hẹp: kiểm tra công bố, ví dụ, giới hạn, trước giờ thi. | QT-03/05; fixture phiên bản đề. | Must |
| UC-LT-03 — Viết mã nguồn trực tuyến ([dòng 313](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:313)) | Một phần: giữ bản soạn khi lỗi có NT; chưa rõ reload/nhiều tab. | C-02, LT-04/05; I-19. | Must |
| UC-LT-04 — Chạy thử mã nguồn ([dòng 333](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:333)) | Một phần: chạy test tùy ý không gắn AC đúng; môi trường/giới hạn chưa chốt. | A-JD, C-02/10; I-03/04. | Must |
| UC-LT-05 — Nộp bài ([dòng 353](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:353)) | Một phần: file nộp nhưng luồng chỉ xác nhận code; idempotency chưa định nghĩa. | LT-06, CT-05/08; I-04/21. | Must |
| UC-LT-06 — Chấm tự động ([dòng 373](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:373)) | Một phần: xử lý hệ thống nội bộ hơn là UC người dùng; thiếu contract test/retry. | QT-05/14; I-03/04/08/09. | Must |
| UC-LT-07 — Xem kết quả chấm ([dòng 393](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:393)) | Một phần: đủ kết quả test/nhóm; policy ẩn và dữ liệu cũ cần fixture cụ thể. | LT-06, BR-19; I-13/21. | Must |
| UC-LT-08 — Xem lịch sử nộp và mã nguồn ([dòng 413](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:413)) | Mâu thuẫn: từ chối code người khác nhưng NT cho đọc theo BR-19. | LT-07/12/14; I-05. | Must |
| UC-LT-09 — Quản lý danh sách bài cá nhân ([dòng 433](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:433)) | Đủ luồng hẹp: có chống trùng, xác nhận xóa và giữ bài gốc. | TK-02, LT-02; giới hạn danh sách cần bổ sung. | Could |
| UC-LT-10 — Xem gợi ý và lời giải ([dòng 453](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:453)) | Đủ luồng hẹp: không tạo AC, tôn trọng khóa contest; policy công bố còn mở. | QT-10, CT-05; C-03. | Should |
| UC-LT-11 — Thảo luận bài tập ([dòng 473](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:473)) | Một phần: trạng thái duyệt và chính sách nội dung chưa chốt. | QT-11; C-09; I-19/22/25. | Could |
| UC-LT-12 — Xem bài nộp công khai và bài nộp tốt nhất ([dòng 493](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:493)) | Một phần: khóa điểm/thời gian có nhưng tie cuối và CE/IE trong best còn mở. | LT-06/08; I-05/11/13. | Should |
| UC-LT-13 — Xem và tải đề PDF ([dòng 513](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:513)) | Đủ luồng hẹp: quyền/phiên bản rõ; cần quyết định dùng PDF có sẵn hay tạo. | QT-03; C-02 cho kích thước, I-17. | Could |
| UC-LT-14 — So sánh mã nguồn các lần nộp ([dòng 533](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:533)) | Đủ luồng hẹp: kiểm tra cả hai code, không sửa lịch sử. | LT-08, BR-19; escape diff theo I-19. | Could |
| UC-LT-15 — Đề xuất bài tập và nhãn chủ đề ([dòng 553](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:553)) | Một phần: gộp đóng góp bài và tag, chưa có đường sửa đề xuất. | QT-18, C-12; I-17/22/25. | Won't |
| UC-CT-01 — Tìm và xem cuộc thi ([dòng 575](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:575)) | Đủ luồng hẹp: lịch/trạng thái/điều lệ rõ; bộ lọc cần miền giá trị. | QT-06, C-03. | Must |
| UC-CT-02 — Đăng ký tham gia cuộc thi ([dòng 595](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:595)) | Một phần: nhiều chính sách duyệt/đội/chống trùng còn C-03. | CT-03/04, QT-07; I-22. | Must |
| UC-CT-03 — Tạo và quản lý đội ([dòng 615](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:615)) | Một phần: UC lớn gồm nhiều CRUD/mời; chưa có chuyển đội trưởng/xóa đội. | C-03; I-17/22. | Should |
| UC-CT-04 — Phản hồi lời mời và rời đội ([dòng 635](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:635)) | Một phần: trạng thái mời có; quyền rời/chuyển trưởng còn mở. | CT-03, C-03; I-22. | Should |
| UC-CT-05 — Tham gia thi cá nhân hoặc theo đội ([dòng 655](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:655)) | Một phần: journey bao hàm LT; thiếu chính sách gửi trùng bài đội. | LT-02–07, CT-02, C-03; I-04/07. | Must |
| UC-CT-06 — Tính điểm và thứ hạng cuộc thi ([dòng 675](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:675)) | Một phần: service tự động, cách scale batch/phạt biên chưa kín. | LT-06, QT-06; I-08/09/11. | Must |
| UC-CT-07 — Xem bảng xếp hạng trực tiếp ([dòng 695](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:695)) | Một phần: đóng băng có NT nhưng cần fixture và giờ mở bảng điểm. | CT-06, BR-21; I-10/13. | Must |
| UC-CT-08 — Tham gia Virtual Contest ([dòng 715](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:715)) | Mâu thuẫn quy tắc chung: giờ thi gốc và phiên riêng chưa ưu tiên rõ. | CT-05, BR-09/12; I-07. | Could |
| UC-CT-09 — Xem kết quả và lịch sử thi ([dòng 735](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:735)) | Đủ luồng hẹp: lịch sử đội/ảo/chính thức tách rõ. | CT-06/08, snapshot đội; I-10 khi hủy. | Must |
| UC-CT-10 — Xem thông báo và đính chính cuộc thi ([dòng 755](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:755)) | Đủ luồng hẹp: thông báo theo phạm vi, có thời điểm; kênh nhận chưa chốt. | QT-17; I-25. | Should |
| UC-TQ-01 — Xem mô phỏng có sẵn ([dòng 777](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:777)) | Một phần: chưa có danh mục thuật toán/kiểu input và tác nhân công bố. | C-08, TQ-05; I-01/18. | Could |
| UC-TQ-02 — Trực quan hóa mã nguồn người dùng ([dòng 797](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:797)) | Một phần, chặn module: chưa có contract trace, phạm vi/thư viện/trần. | A-JD, C-08; I-01/03. | Must |
| UC-TQ-03 — Chạy và xem từng dòng ([dòng 817](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:817)) | Một phần: chọn bước hợp lý nhưng snapshot trước/sau dòng chưa quyết định. | TQ-02, C-08; I-01. | Must |
| UC-TQ-04 — Theo dõi biến, bộ nhớ và luồng thực thi ([dòng 837](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:837)) | Một phần: alias/cycle/object identity và bộ nhớ logic chưa định nghĩa. | TQ-02/03, C-08; I-01. | Must |
| UC-TQ-05 — Điều khiển Play, Pause, Next, Previous ([dòng 857](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:857)) | Đủ hành vi replay cơ bản; tốc độ/focus và đồng bộ snapshot cần test. | TQ-02/03; I-01/18/19. | Must |
| UC-TQ-06 — Quản lý breakpoint ([dòng 877](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:877)) | Một phần: breakpoint replay rõ, không phải debugger live; vị trí dừng chưa chốt. | TQ-03/05, C-08; I-01/18. | Should |
| UC-LH-01 — Đánh giá năng lực ban đầu ([dòng 899](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:899)) | Một phần, chặn mô hình: bộ đề, thời hạn, retake/chấm điểm chưa có. | LT-06, QT-12; I-02/15. | Could |
| UC-LH-02 — Xây dựng và quản lý lộ trình ([dòng 919](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:919)) | Một phần: thuật toán tạo kế hoạch và fallback chưa xác định. | LH-01, QT-12, C-07; I-02. | Should |
| UC-LH-03 — Học theo chủ đề ([dòng 939](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:939)) | Một phần: mở khóa tiên quyết và nội dung học còn C-07. | QT-10/12, LT; I-02/12. | Should |
| UC-LH-04 — Xem tiến độ và mức độ thành thạo ([dòng 959](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:959)) | Một phần: có chống AC trùng/0 mẫu; công thức và tiêu chí chưa chốt. | LH-01/03, LT-06; I-02/12. | Should |
| UC-LH-05 — Phân tích mạnh/yếu và đề xuất bài ([dòng 979](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:979)) | Một phần: chưa thuật toán chọn/xếp bài, tie-break/cold-start. | LH-04, QT-12, C-07; I-02. | Won't |
| UC-LH-06 — Điều chỉnh lộ trình theo kết quả ([dòng 999](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:999)) | Một phần: dễ lẫn sửa tiến độ bắt buộc với thay kế hoạch chờ duyệt. | LH-04/05, QT-09; I-02/12. | Won't |
| UC-XH-01 — Xem bảng xếp hạng người dùng và đội ([dòng 1021](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1021)) | Một phần: tiêu chí bảng đã tách; phạm vi bài công khai/khóa chưa kín. | CT-06, XH-02/04/07; I-13/20. | Should |
| UC-XH-02 — Tính, cập nhật và phân loại Rating ([dòng 1041](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1041)) | Một phần: source có version, thiếu golden vectors và thứ tự kỳ trùng giờ. | CT-06, QT-06/09, C-06; I-10. | Could |
| UC-XH-03 — Xem lịch sử và biểu đồ Rating ([dòng 1061](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1061)) | Mâu thuẫn: nhận đội trong khi BR-15 không có Rating đội. | XH-02, BR-15; I-06. | Could |
| UC-XH-04 — Xem thống kê luyện tập ([dòng 1081](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1081)) | Đủ công thức tỷ lệ riêng; còn định nghĩa khoảng ngày và sửa tag/ẩn bài. | LT-06, QT-09; I-12/23. | Must |
| UC-XH-05 — Xem Activity Heatmap ([dòng 1101](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1101)) | Một phần: loại sự kiện/múi giờ/ngày còn mở; chưa có ngưỡng màu. | C-11, LT-05/06; I-23. | Could |
| UC-XH-06 — Theo dõi Streak ([dòng 1121](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1121)) | Một phần: hôm nay, ngày AC và chấm lại chưa chốt. | XH-05, C-11; I-23. | Could |
| UC-XH-07 — Xem điểm luyện tập và cơ cấu điểm ([dòng 1141](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1141)) | Một phần: công thức và mẫu đúng; chưa chốt tập N và đổi public/private. | LT-06, QT-03/09; I-13/20. | Could |
| UC-QT-01 — Quản lý tài khoản ([dòng 1163](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1163)) | Một phần: khóa tài khoản có NT; quản trị cuối và bài đang chạy cần policy. | TK-02; I-26. | Must |
| UC-QT-02 — Phân quyền người dùng ([dòng 1183](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1183)) | Một phần: phạm vi quyền thiếu chi tiết; bootstrap/concurrency chưa có. | BR-01/19; I-13/26. | Must |
| UC-QT-03 — Quản lý bài tập và nguồn dữ liệu ([dòng 1203](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1203)) | Một phần: có nguồn/phiên bản, thiếu manifest dữ liệu và schema. | QT-04/05, C-12; I-15/21. | Must |
| UC-QT-04 — Quản lý chủ đề, danh mục và độ khó ([dòng 1223](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1223)) | Một phần: chưa có thang độ khó/tag nhiều chủ đề nhất quán với mastery. | LH-04, C-07; I-02/12. | Must |
| UC-QT-05 — Quản lý ca kiểm thử và cấu hình chấm bài ([dòng 1243](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1243)) | Một phần: contract test/batch/checker và môi trường kiểm chứng chưa đầy đủ. | LT-06, C-05; I-03/08/09/21. | Must |
| UC-QT-06 — Quản lý cuộc thi và luật chấm ([dòng 1263](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1263)) | Một phần: UC lớn nhiều chuyển trạng thái; hủy sau rated chưa rõ. | CT-06, XH-02; I-10/22. | Must |
| UC-QT-07 — Quản lý thí sinh và đội dự thi ([dòng 1283](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1283)) | Một phần: duyệt/loại/snapshot có; điều kiện chuyển trạng thái còn C-03. | CT-02–05; I-10/22. | Must |
| UC-QT-08 — Giám sát Judge Server và hàng đợi ([dòng 1303](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1303)) | Một phần: chưa ngưỡng heartbeat/retry/lease hay quyền retry rõ. | LT-06, C-10; I-04. | Must |
| UC-QT-09 — Tra cứu và chấm lại bài nộp ([dòng 1323](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1323)) | Một phần: đúng ý giữ kết quả cũ khi lỗi; chưa atomic publish và snapshot đích. | LT/XH/LH; I-04/10/12/21. | Must |
| UC-QT-10 — Quản lý nội dung học, gợi ý và lời giải ([dòng 1343](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1343)) | Một phần: gợi ý/lý thuyết có quản trị; mô phỏng chưa được gán rõ. | LT-10, LH-03, TQ-01; I-18. | Must |
| UC-QT-11 — Kiểm duyệt thảo luận ([dòng 1363](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1363)) | Một phần: kích hoạt báo cáo không có UC gửi; moderation state thiếu. | LT-11; I-22/25. | Could |
| UC-QT-12 — Quản lý đánh giá, tiêu chí và lộ trình ([dòng 1383](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1383)) | Một phần, chặn mô hình: kiểm tra ngưỡng/tiên quyết nhưng chưa schema mô hình. | LH-01–06, C-07; I-02/15. | Should |
| UC-QT-13 — Báo cáo, nhật ký và giám sát hệ thống ([dòng 1403](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1403)) | Một phần: tập báo cáo rộng, thiếu định nghĩa metric/retention. | C-10, NFR-06/08; I-16/20. | Must |
| UC-QT-14 — Quản lý cấu hình Online Judge ([dòng 1423](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1423)) | Một phần: đúng ý version cũ, thiếu artifact/flags và fail-closed. | C-02/10; I-03/21. | Must |
| UC-QT-15 — Nhập gói bài tập ([dòng 1443](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1443)) | Một phần: xử lý path traversal đã có; symlink/bom ZIP/dung lượng giải nén còn thiếu. | QT-03/05, C-02/12; I-03/17. | Won't |
| UC-QT-16 — Xuất kết quả và bài nộp cuộc thi ([dòng 1463](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1463)) | Một phần: quyền/phiên bản có; thiếu schema/CSV injection/ẩn PII. | CT-07, BR-19/21; I-20. | Could |
| UC-QT-17 — Quản lý thông báo và đính chính cuộc thi ([dòng 1483](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1483)) | Đủ luồng hẹp: thông báo có quyền/history; chưa xử lý thu hồi hoặc sai người nhận. | CT-10, QT-06; I-25. | Should |
| UC-QT-18 — Duyệt đề xuất bài và nhãn ([dòng 1503](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1503)) | Một phần: quy trình duyệt có, luồng tác giả sửa bổ sung chưa định nghĩa. | LT-15, QT-03/05; I-22/25. | Won't |
| UC-QT-19 — Xem trạng thái máy chấm và môi trường hỗ trợ ([dòng 1523](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1523)) | Đủ luồng hẹp: công khai khác vận hành; ngưỡng dữ liệu cũ còn C-10. | QT-08, C-10; I-16. | Could |

MoSCoW: Must: 36; Should: 13; Could: 16; Won't: 5. Won't là **chưa đưa vào MVP đề xuất**, không xóa khỏi đặc tả và cần người làm/giảng viên xác nhận.

### 4.3. Rà đủ BR, NT và NFR

| Quy tắc | Đánh giá/điều kiện còn thiếu |
| --- | --- |
| BR-01 | Phân quyền có nguyên tắc; thiếu ma trận tài nguyên chi tiết và auth Judge, I-13/03. |
| BR-02 | Không ghi một phần phù hợp; chưa định nghĩa rollback khi đã phát thông báo/tạo job, I-04. |
| BR-03 | Bản nộp bất biến phù hợp; thiếu manifest checker/runtime, I-21. |
| BR-04 | Mã trạng thái khớp source; thiếu retry/rejudge transition riêng, I-04. |
| BR-05 | Chạy thử không tính điểm và AC không trùng đúng; cần scope public/private và ngày. |
| BR-06 | Chưa đóng yêu cầu an toàn vận hành, I-03. |
| BR-07 | Tách bảo vệ test hợp lý; ưu tiên quyền với BR-19 chưa rõ, I-13. |
| BR-08 | Đúng bất biến cần có; chưa đủ cơ chế công bố/tái tính, I-04/10/12. |
| BR-09 | Giờ contest chưa ngoại lệ rõ cho phiên ảo, I-07. |
| BR-10 | Điều lệ/phạt/công bố có; AB/SC/hủy sau rated chưa rõ, I-10/11. |
| BR-11 | Snapshot đội đúng; chuyển đội trưởng/đồng thời chưa chốt, I-22. |
| BR-12 | Phiên ảo độc lập đúng; cần ưu tiên BR-09 và trường hợp rejudge. |
| BR-13 | Previous là replay được làm rõ; thiếu hợp đồng sự kiện, I-01. |
| BR-14 | Version mastery đúng hướng; mô hình thiếu, I-02/12. |
| BR-15 | Rating cá nhân rõ nhưng UC-XH-03/hành trình còn đội, I-06. |
| BR-16 | Nhật ký tránh token đúng; retention, quyền đọc và tính toàn vẹn còn thiếu, I-20. |
| BR-17 | Giữ lịch sử hợp lý; version phụ thuộc và đổi mức công bố chưa chốt, I-21. |
| BR-18 | Đã tách điểm/verdict; thiếu invariant batch/schema, I-08/09. |
| BR-19 | Mâu thuẫn UC-LT-08 và ma trận tài nguyên; I-05/13. |
| BR-20 | PP khác Rating đúng; N, bài ẩn/công khai và rejudge cần đóng. |
| BR-21 | Freeze không dừng chấm đúng; cần định nghĩa mở, xuất và sửa điểm quá khứ. |
| BR-22 | Giới hạn theo ngôn ngữ đúng; định dạng file/runtime artifact chưa chốt, I-03/21. |

NT được rà đủ theo từng UC ở bảng trên; tất cả có hậu tố tương ứng. Các NT “đúng dữ liệu kiểm chuẩn”, “theo mô hình”, “trong phạm vi hỗ trợ” vẫn chưa có oracle khi C-07/C-08 mở. Không có việc 70 NT xuất hiện đồng nghĩa 70 chức năng nghiệm thu được.

| NFR | Đánh giá |
| --- | --- |
| NFR-01 | Có bảo vệ mật khẩu/phiên; cần policy kiểm tra, upload và quyền Judge (I-03/14/20). |
| NFR-02 | Có kiểm tra cách ly; chưa đủ compiler/checker/import và trần định lượng (I-03). |
| NFR-03 | Có điều kiện không mất bài/trùng; thiếu kịch bản nhận bền vững, retry và lượt chấm (I-04). |
| NFR-04 | Có chống lộ dữ liệu; cần bảng quyền chuẩn và dữ liệu đã từng công bố (I-05/13/20). |
| NFR-05 | Có trạng thái và giữ code; thiếu reload/offline/a11y (I-19). |
| NFR-06 | Mới yêu cầu đo được, chưa tiêu chuẩn hiệu năng (I-16). |
| NFR-07 | Có mở rộng worker; chưa định nghĩa đồng thời/công bằng giữa trace và chấm (I-04/17). |
| NFR-08 | Cần RPO/RTO/retention, quyền backup và phục hồi đủ artifact (I-20/21). |
| NFR-09 | Không bắt buộc dịch vụ trả phí là ràng buộc hợp lý; không đồng nghĩa máy chủ/duy trì không tốn chi phí. |

## Phần 5. Danh sách vấn đề phát hiện

Tổng cộng 26 vấn đề: 3 P0, 17 P1, 6 P2, 0 P3. P0 chỉ chặn phần được nêu, không mặc định cấm thiết kế mọi module. P3 không bắt buộc có nếu không phát hiện cải tiến cần ghi riêng.

### I-01 — P0: C-08; UC-TQ-01–06

- **Vị trí:** [Danh_sach_chuc_nang.md:1572](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1572). **Hiện tại:** Phạm vi trace còn chờ ngôn ngữ, bộ nhớ và giới hạn.
- **Vấn đề và căn cứ:** Không có hợp đồng sự kiện trước/sau dòng, kiểu dữ liệu, quan hệ tham chiếu, thư viện hay giới hạn số bước/byte. UC-TQ-03 phụ thuộc thời điểm snapshot, UC-TQ-04 phụ thuộc bộ nhớ logic/vật lý; chưa có oracle để kiểm thử.
- **Hậu quả:** Chặn thiết kế và nghiệm thu module điểm nhấn; dễ cam kết vượt khả năng.
- **Đề xuất:** Chốt một phạm vi Python/bộ nhớ logic, danh sách cấu trúc hỗ trợ, kiểu sự kiện và trần trace. Đây là đề xuất, cần chủ nhiệm xác nhận.
- **Xác nhận khắc phục:** Có bảng hỗ trợ, hợp đồng trace, ví dụ nhánh/vòng lặp/đệ quy/alias và test dừng khi vượt trần.

### I-02 — P0: C-07; UC-LH-01–06, UC-QT-12

- **Vị trí:** [Danh_sach_chuc_nang.md:1571](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1571). **Hiện tại:** Đánh giá và đề xuất dùng mô hình sẽ được cấu hình.
- **Vấn đề và căn cứ:** Không có mô hình/quy tắc đã duyệt để suy ra năng lực, chọn bài hay đổi lộ trình. Các bước 930, 970, 990 chỉ chuyển quyết định sang mô hình chưa tồn tại; 80% là phương án.
- **Hậu quả:** Chặn module cá nhân hóa, không chặn mọi phần mềm khác.
- **Đề xuất:** Chọn baseline quy tắc minh bạch hoặc mô hình có dữ liệu; mô tả bài đánh giá, trọng số, tiên quyết, cold-start và tie-break.
- **Xác nhận khắc phục:** Cùng bộ đầu vào cho kết quả kỳ vọng xác định, có giải thích và bộ kiểm thử.

### I-03 — P0: BR-06; NFR-02; UC-LT-04/06, UC-TQ-02, UC-QT-05/14/15

- **Vị trí:** [Danh_sach_chuc_nang.md:43](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:43). **Hiện tại:** Có yêu cầu cách ly và các loại giới hạn.
- **Vấn đề và căn cứ:** Thiếu hồ sơ an toàn tối thiểu cho compiler, checker, generator/tham chiếu và tracer; thiếu giá trị/nguồn cấu hình, phạm vi đọc test và phương án fail-closed. NFR chỉ nói thử mã vượt tài nguyên, chưa nêu compiler/checker bị treo hoặc đường import sinh thực thi.
- **Hậu quả:** Chưa đủ cho phép chạy code không tin cậy một cách an toàn.
- **Đề xuất:** Đặc tả quyền tệp/mạng từng vai trò thực thi, giới hạn thời gian thực kể cả biên dịch/checker, dọn tiến trình con và từ chối khi thiếu cấu hình; không ép công nghệ.
- **Xác nhận khắc phục:** Mỗi đường thực thi có test deny-network, deny-file, fork/output/disk/time limit và cleanup; cấu hình được duyệt trước mở nộp.

### I-04 — P1: UC-LT-05/06, UC-QT-08/09; BR-03/08

- **Vị trí:** [Danh_sach_chuc_nang.md:367](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:367). **Hiện tại:** Truyền lặp không trùng; kết quả cũ không ghi đè.
- **Vấn đề và căn cứ:** Chưa định nghĩa thế nào là cùng yêu cầu, một lượt chấm hợp lệ, hết hạn hay retry cuối cùng. Điều kiện đúng lượt ở 385 không có dữ liệu khóa tương quan/tiêu chuẩn kết thúc.
- **Hậu quả:** Gửi lại có thể mất bài hoặc nhân đôi; worker cũ có thể sửa điểm mới.
- **Đề xuất:** Chốt danh tính yêu cầu/lượt chấm, thời hạn, số lần thử, xử lý kết quả muộn và quyền retry ở mức hành vi.
- **Xác nhận khắc phục:** Có bảng kết quả cho nhận trước/sau lưu, hết hạn worker, hai kết quả đảo thứ tự và retry hết lượt.

### I-05 — P1: UC-LT-08; BR-19; NT-LT-08

- **Vị trí:** [Danh_sach_chuc_nang.md:427](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:427). **Hiện tại:** Mã người khác thì từ chối dù biết định danh.
- **Vấn đề và căn cứ:** Mâu thuẫn quyền xem code người khác theo cấu hình và NT cùng use case. BR-19 dòng 56 và UC-LT-12 dòng 505 cho phép khi đủ quyền.
- **Hậu quả:** Hai nhóm triển khai có thể viết hai cơ chế phân quyền trái nhau.
- **Đề xuất:** Đổi điều kiện từ người khác thành không đủ quyền; dùng cùng bảng quyết định BR-19.
- **Xác nhận khắc phục:** Owner/solved/always/private và hạn chế contest cho kết quả thống nhất ở trang code, lịch sử, diff, export.

### I-06 — P1: UC-XH-03; BR-15; UC-XH-01; mục 8

- **Vị trí:** [Danh_sach_chuc_nang.md:1067](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1067). **Hiện tại:** Đầu vào lịch sử Rating gồm người dùng/đội nếu hỗ trợ.
- **Vấn đề và căn cứ:** Đội không có Rating nhưng vẫn được đặt làm đối tượng biểu đồ; hành trình đội→Rating ở 1670 cũng gây hiểu sai. BR-15 dòng 52 và UC-XH-01 dòng 1035 loại Rating đội.
- **Hậu quả:** Phát sinh schema/biểu đồ không thuộc phạm vi.
- **Đề xuất:** Chỉ dùng cá nhân; hành trình đội kết thúc tại kết quả thi, Rating chỉ trong nhánh thi cá nhân đủ điều kiện.
- **Xác nhận khắc phục:** Không có dữ liệu Rating đội trong input/UI/test, lịch sử đội vẫn xem được.

### I-07 — P1: BR-09/12; UC-CT-08

- **Vị trí:** [Danh_sach_chuc_nang.md:46](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:46). **Hiện tại:** Chỉ nhận bài trong khoảng bắt đầu/kết thúc cuộc thi.
- **Vấn đề và căn cứ:** Chưa xác định rõ quyền ưu tiên giờ phiên ảo khi cuộc thi gốc đã kết thúc. UC-CT-08 cho thi sau kết thúc, mục 3.4 dòng 112 dùng giờ riêng.
- **Hậu quả:** Dùng BR-09 chung có thể từ chối toàn bộ bài thi ảo.
- **Đề xuất:** Đặt quy tắc thời gian theo ngữ cảnh: thật theo contest, ảo theo phiên; nhận bền vững và giờ biên thống nhất.
- **Xác nhận khắc phục:** Cùng bài nộp sau contest gốc nhưng trước hạn phiên ảo được chấm vào phiên, không vào bảng chính.

### I-08 — P1: Mục 3.3; UC-QT-05; C-05

- **Vị trí:** [Danh_sach_chuc_nang.md:92](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:92). **Hiện tại:** Batch lấy min điểm đạt và max điểm tối đa.
- **Vấn đề và căn cứ:** Không ràng buộc thang điểm mỗi test trong batch, trọng số nhóm, test không nhóm, nhóm rỗng/phụ thuộc. Mã V06 làm đúng min/max nhưng không chứng minh mọi bộ test do đề tài nhập đều phù hợp.
- **Hậu quả:** Ví dụ hai test có thang 1 và 40 có thể làm điểm nhóm sai kỳ vọng tác giả.
- **Đề xuất:** Chốt hợp đồng test/batch đồng thang hoặc chuẩn hóa rõ; validator chặn nhóm sai, NaN, điểm âm/vượt tối đa.
- **Xác nhận khắc phục:** Bộ test bất đồng thang bị từ chối hoặc cho điểm đúng công thức đã duyệt.

### I-09 — P1: Mục 3.4 IOI; UC-CT-06; C-05

- **Vị trí:** [Danh_sach_chuc_nang.md:107](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:107). **Hiện tại:** IOI cộng điểm tốt nhất mỗi batch.
- **Vấn đề và căn cứ:** Chưa ràng buộc điểm thô batch với điểm tối đa bài/contest và không chỉ rõ xử lý test không batch. V12 dùng điểm test/batch trực tiếp, V05 lại có chuẩn hóa điểm bài contest; không thể mặc định hai thang bằng nhau.
- **Hậu quả:** Cùng bài có điểm contest vượt/thiếu điểm tối đa nếu scale khác.
- **Đề xuất:** Quy định thang điểm batch tương thích hoặc ánh xạ sang điểm contest; nêu điều kiện áp dụng và kiểm tra trước mở thi.
- **Xác nhận khắc phục:** Test raw total 10 nhưng bài contest 100, có và không batch, cho tổng đã định trước.

### I-10 — P1: Rating; UC-XH-02; UC-QT-06/09

- **Vị trí:** [Danh_sach_chuc_nang.md:120](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:120). **Hiện tại:** Tính lại các kỳ phụ thuộc theo thời gian.
- **Vấn đề và căn cứ:** Chưa chốt thứ tự khi hai kỳ cùng giờ kết thúc, kỳ bị hủy sau đã tính, kết quả tạm/công khai hoặc cập nhật đồng thời. V10 sắp lịch sử theo end_time; bản đặc tả chỉ nhắc lưu phiên bản, chưa xác định thứ tự toàn phần.
- **Hậu quả:** Rating không tái lập, người dùng thấy chuỗi cũ/mới lẫn nhau.
- **Đề xuất:** Quy định thứ tự kỳ, chính sách hủy/loại, công bố một phiên bản tính lại; thêm bảng phân loại và bộ giá trị chuẩn.
- **Xác nhận khắc phục:** Tái chạy cùng sự kiện cho cùng chuỗi; hủy kỳ cũ và hai kỳ trùng giờ có kết quả xác định.

### I-11 — P1: ICPC/VNOJ; AB/SC; UC-CT-06

- **Vị trí:** [Danh_sach_chuc_nang.md:106](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:106). **Hiện tại:** Chỉ loại CE, IE và lượt chưa có verdict khỏi phạt.
- **Vấn đề và căn cứ:** AB/SC chưa có chính sách điểm/phạt rõ; người đọc có thể hiểu mọi lần trước AC là lỗi người học. V11/V13 loại CE/IE nhưng mã nguồn không tự xác định lý do AB; NT không có ca hủy bởi vận hành.
- **Hậu quả:** Sự cố/hủy chấm có thể làm tăng phạt bất công.
- **Đề xuất:** Phân biệt hủy do hệ thống/người dùng, test bị bỏ qua và verdict tổng; chỉ rõ tập lần nộp được phạt.
- **Xác nhận khắc phục:** Ca AB trước AC, chỉ SC và chấm lại đổi verdict cho phạt đã định.

### I-12 — P1: BR-08; UC-QT-09; UC-LH-06

- **Vị trí:** [Danh_sach_chuc_nang.md:45](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:45). **Hiện tại:** Chấm lại cập nhật tiến độ; đổi lộ trình chờ người học xác nhận.
- **Vấn đề và căn cứ:** Không tách sự thật học tập phải tính lại với phương án lộ trình được quyền từ chối. UC-LH-06 giữ kế hoạch cũ khi từ chối nhưng không mô tả trạng thái chủ đề đã mất AC/tiên quyết.
- **Hậu quả:** Lộ trình có thể tiếp tục ghi hoàn thành hoặc mở khóa từ kết quả sai.
- **Đề xuất:** Tính lại tiến độ bắt buộc; xác nhận chỉ áp dụng đổi kế hoạch, quy định giữ lịch sử và điều kiện mở khóa.
- **Xác nhận khắc phục:** AC→WA cập nhật mastery dù từ chối đổi kế hoạch; lịch sử không bị xóa.

### I-13 — P1: Ma trận quyền; BR-19; UC-QT-05

- **Vị trí:** [Danh_sach_chuc_nang.md:31](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:31). **Hiện tại:** Người học không xem test ẩn/cấu hình.
- **Vấn đề và căn cứ:** BR-19 có thể công bố dữ liệu test nhưng ma trận chưa tách test còn ẩn và test đã công bố. Ma trận gộp dữ liệu/nháp/cấu hình thành một hàng; khái niệm tác giả/người có quyền chưa được ánh xạ đủ.
- **Hậu quả:** Lộ test hoặc chặn nhầm dữ liệu được phép; dễ hiểu sai quyền author.
- **Đề xuất:** Tách tài nguyên và mức quyền, xác định ưu tiên contest/dữ liệu/code và thử thu hồi quyền.
- **Xác nhận khắc phục:** Ma trận có trường hợp test công bố ngoài thi, trong thi bị cấm, giảng viên ngoài phân công.

### I-14 — P1: C-09; UC-TK-01–07; UC-LT-11

- **Vị trí:** [Danh_sach_chuc_nang.md:1573](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1573). **Hiện tại:** Định dạng/mật khẩu/trường công khai còn chờ C-09.
- **Vấn đề và căn cứ:** Chưa có trường bắt buộc, độ dài, chuẩn hóa trùng, hạn reset, giới hạn thử và chính sách công khai. Các NT yêu cầu hợp lệ nhưng không có miền giá trị để tạo dữ liệu biên.
- **Hậu quả:** Không nghiệm thu được validation; có nguy cơ tài khoản trùng/khôi phục yếu.
- **Đề xuất:** Chốt từ điển dữ liệu và bảng chính sách; không phải chọn framework.
- **Xác nhận khắc phục:** Có ca giới hạn dưới/trên, Unicode, mã hết hạn/dùng song song và thu hồi phiên.

### I-15 — P1: C-12; mục 5; UC-QT-03/05

- **Vị trí:** [Danh_sach_chuc_nang.md:1576](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1576). **Hiện tại:** Cần danh mục bài/test hợp lệ.
- **Vấn đề và căn cứ:** Chưa có bài/test/lời giải thực tế, giấy phép, số lượng/phân bố hoặc bộ đánh giá độc lập. Workspace chỉ cung cấp tài liệu; C-12 còn mở, không có manifest dữ liệu trong đầu vào.
- **Hậu quả:** Không dựng được bộ chấm/đánh giá có ý nghĩa; rủi ro bản quyền.
- **Đề xuất:** Lập manifest nguồn/giấy phép và bộ nhỏ tự biên soạn, mỗi bài có lời giải đúng/sai; tách bài học/đánh giá.
- **Xác nhận khắc phục:** Từng bài có căn cứ sử dụng và kết quả kiểm chứng; số lượng thực tế được ghi, không dùng số giả.

### I-16 — P1: C-10; NFR-06; UC-QT-13

- **Vị trí:** [Danh_sach_chuc_nang.md:1583](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1583). **Hiện tại:** 50 người, p95 2s/10s, 20 bài/phút là mục tiêu dự kiến.
- **Vấn đề và căn cứ:** Thiếu bộ tải, độ dài phép đo, cấu hình, tỷ lệ lỗi, phân tách queue/compile/run, khối lượng trace và ngưỡng nghiệm thu. NFR-06 chỉ yêu cầu đo được; p95 bộ nhẹ không phản ánh giới hạn bài bất kỳ.
- **Hậu quả:** Benchmark không tái lập hoặc cam kết không khả thi.
- **Đề xuất:** Định nghĩa workload, warmup, cửa sổ đo, concurrency/rate, retry và p95 từng giai đoạn.
- **Xác nhận khắc phục:** Báo cáo ghi máy/runtime/worker/testpack, phân vị, throughput và tỷ lệ IE/timeouts đúng định nghĩa.

### I-17 — P1: Phạm vi 70 UC; UC-LT-15, UC-QT-15/18; UC-TQ/LH

- **Vị trí:** [Danh_sach_chuc_nang.md:1587](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1587). **Hiện tại:** Giữ 46 chức năng và thêm 11 UC.
- **Vấn đề và căn cứ:** Chưa có ưu tiên/nguồn lực; hai điểm nhấn cộng OJ, nhiều thể thức và công cụ biên soạn cùng nằm trong phạm vi. Tách thao tác tăng số UC không phải luôn tăng tính năng; tuy vậy import/đóng góp/diff là bổ sung thật.
- **Hậu quả:** Tốn thời gian sao chép nền tảng, không hoàn thành đóng góp chính.
- **Đề xuất:** Chọn phạm vi phát hành, giữ backlog đủ nhưng gắn MoSCoW; không tự xóa hai nhóm đã được người làm yêu cầu giữ.
- **Xác nhận khắc phục:** Có baseline MVP và lịch theo năng lực thực, đầu ra mỗi mốc và tiêu chí cắt phạm vi.

### I-18 — P2: UC-TQ-01/03/04/05/06; UC-QT-10/12

- **Vị trí:** [Danh_sach_chuc_nang.md:775](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:775). **Hiện tại:** Có mô phỏng công bố và nhiều UC thao tác phát.
- **Vấn đề và căn cứ:** Thiếu chức năng tác giả quản lý danh mục mô phỏng/nội dung hỗ trợ; các nút phát có thể chỉ là bước của một UC. Quản lý nội dung học không nói rõ mô phỏng, schema và version.
- **Hậu quả:** Đội thiết kế thêm quản trị không được nghiệm thu hoặc lặp nhiều màn hình.
- **Đề xuất:** Quy định mô phỏng cài sẵn có version; gom điều khiển thành UC cha/subflow nếu phù hợp, giữ mã truy vết.
- **Xác nhận khắc phục:** Có người chịu trách nhiệm thêm/sửa mô phỏng; các nút dùng chung một máy trạng thái.

### I-19 — P2: NFR-01/05; hành trình toàn hệ thống

- **Vị trí:** [Danh_sach_chuc_nang.md:1547](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1547). **Hiện tại:** Chủ yếu có loading/rỗng/lỗi/thành công.
- **Vấn đề và căn cứ:** Chưa yêu cầu bàn phím, tương phản, đọc màn hình, code editor dễ dùng, nhãn thuật ngữ cho người mới. Không có NFR khả năng tiếp cận hoặc quy trình usability test.
- **Hậu quả:** Công cụ khó dùng cho người mới hoặc người cần hỗ trợ tiếp cận.
- **Đề xuất:** Bổ sung hành vi tối thiểu về bàn phím/focus/nhãn, giữ bản soạn; kiểm thử nhiệm vụ với hai nhóm.
- **Xác nhận khắc phục:** Có checklist accessibility và kết quả thử nhiệm vụ, chưa gọi UX tốt trước khi đo.

### I-20 — P1: NFR-08; UC-QT-16; bảo mật dữ liệu

- **Vị trí:** [Danh_sach_chuc_nang.md:1554](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1554). **Hiện tại:** Có sao lưu/phục hồi, xuất CSV/code.
- **Vấn đề và căn cứ:** Thiếu thời gian lưu, phạm vi PII, quyền bản sao lưu, khôi phục đồng bộ code/test/checker, chặn công thức CSV. Token/log đã nêu nhưng chưa xử lý sao lưu và tệp xuất như kênh dữ liệu.
- **Hậu quả:** Khôi phục thiếu artifact hoặc lộ PII; bảng tính thực thi nội dung không mong muốn.
- **Đề xuất:** Chốt RPO/RTO/retention, quyền và mã hóa phù hợp; làm an toàn ô CSV bắt đầu bằng ký tự công thức.
- **Xác nhận khắc phục:** Khôi phục đủ bộ phiên bản và quyền; CSV chứa =,+,-,@ không bị diễn giải sai theo chính sách.

### I-21 — P1: BR-03/17/22; UC-QT-05/14

- **Vị trí:** [Danh_sach_chuc_nang.md:40](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:40). **Hiện tại:** Lưu phiên bản đề/test và ngôn ngữ/phiên bản.
- **Vấn đề và căn cứ:** Chưa yêu cầu định danh bất biến cho checker, compiler flags, runtime artifact, grader/trace serializer. Tên phiên bản hoặc code bất biến không bảo đảm binary/cấu hình cũ vẫn sẵn có.
- **Hậu quả:** Không tái lập chấm, không đáp ứng bài chờ dùng môi trường cũ.
- **Đề xuất:** Mô tả manifest cấu hình/artifact bất biến, vòng đời giữ và hành vi khi phiên bản mất; tách chấm lại bằng môi trường mới.
- **Xác nhận khắc phục:** Bản nộp cũ tra đủ manifest; tắt runtime không làm thay artifact đã gắn.

### I-22 — P2: Trạng thái tài khoản/nội dung/đội/đánh giá

- **Vị trí:** [Danh_sach_chuc_nang.md:82](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:82). **Hiện tại:** Có một số sơ đồ trạng thái tuyến tính.
- **Vấn đề và căn cứ:** Thiếu trạng thái đăng ký chờ duyệt, đề xuất cần sửa, bài viết chờ duyệt; hết hạn đánh giá và chuyển đội trưởng chưa quyết định. UC-CT-02, UC-LT-15, UC-QT-11/18 có trạng thái ngoài mục 3.2.
- **Hậu quả:** Transition bị mỗi module diễn giải một kiểu.
- **Đề xuất:** Lập bảng sự kiện/trạng thái/điều kiện/side effect; có nhánh hủy, hết hạn và thao tác lặp.
- **Xác nhận khắc phục:** Mọi trạng thái phát ra từ UC có định nghĩa và đường kết thúc/phục hồi.

### I-23 — P1: C-11; UC-XH-05/06

- **Vị trí:** [Danh_sach_chuc_nang.md:1107](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1107). **Hiện tại:** Sự kiện/ngày tính hoạt động chưa xác định.
- **Vấn đề và căn cứ:** Chưa chốt UTC lưu trữ, múi giờ hiển thị, ngày nhận hay ngày có AC và hôm nay chưa hoạt động. Dòng 1582 ghi phương án, không phải quyết định; chấm lại có thể đổi chuỗi.
- **Hậu quả:** Hai giao diện cho streak khác nhau; người học bị mất chuỗi không giải thích được.
- **Đề xuất:** Chọn ngày theo thời điểm nhận bài cho sự kiện đủ điều kiện sau khi chấm; đây chỉ là đề xuất cần duyệt.
- **Xác nhận khắc phục:** Có bảng lịch sử nửa đêm, chấm sau ngày, AC→WA và hôm nay chưa đủ điều kiện.

### I-24 — P2: Mục 1; mục 9; tham chiếu nguồn

- **Vị trí:** [Danh_sach_chuc_nang.md:4](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:4). **Hiện tại:** Giới thiệu hiện chỉ còn thuật ngữ; mục 9 nói đã xác định đối tượng.
- **Vấn đề và căn cứ:** Thiếu phát biểu mục tiêu, ranh giới in/out, căn cứ ngày khảo sát ở phần đầu; một số source chỉ là devlog. Đối tượng còn ở C-01; không được coi tự đánh giá là bằng chứng khảo sát.
- **Hậu quả:** Người nhận hiểu phạm vi là bản sao toàn VNOJ hoặc tưởng có kết quả khảo sát.
- **Đề xuất:** Khôi phục phạm vi ngắn cho hai nhóm, danh sách ngoài phạm vi và mức bằng chứng; giữ link nguồn ổn định.
- **Xác nhận khắc phục:** Phần đầu đủ mục đích/phạm vi; không có khẳng định đã khảo sát khi chưa có biên bản.

### I-25 — P2: UC-QT-11; UC-LT-11; UC-QT-18

- **Vị trí:** [Danh_sach_chuc_nang.md:1367](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1367). **Hiện tại:** Tác nhân xử lý báo cáo và thông báo cho người gửi.
- **Vấn đề và căn cứ:** Không có luồng báo cáo bài viết/chỉnh sửa đóng góp của người gửi hoặc kênh đọc kết quả thông báo được chốt. Không nên tự suy ra cần xây ticket/blog ngoài phạm vi.
- **Hậu quả:** Tạo module không cần thiết hoặc luồng bị cụt.
- **Đề xuất:** Bỏ kích hoạt báo cáo nếu không có nghiệp vụ; dùng danh sách chờ + trang trạng thái đề xuất, không thêm ticket.
- **Xác nhận khắc phục:** Mỗi kích hoạt có nguồn, người gửi xem được yêu cầu sửa và kết quả duyệt.

### I-26 — P2: UC-QT-01/02; BR-01/16

- **Vị trí:** [Danh_sach_chuc_nang.md:1183](/E:/Do_an_tot_nghiep/Danh_sach_chuc_nang.md:1183). **Hiện tại:** Không khóa/thu hồi quản trị cuối cùng.
- **Vấn đề và căn cứ:** Chưa xác định tài khoản vận hành khởi tạo và kiểm tra đồng thời hai thao tác thu hồi. Quyền quản trị là tiền điều kiện, chưa có đường bootstrap hoặc recovery được mô tả.
- **Hậu quả:** Khóa quyền quản trị khi triển khai mới hoặc thao tác song song.
- **Đề xuất:** Mô tả cấp quản trị ban đầu như thủ tục vận hành, duy trì bất biến còn ít nhất một quản trị hợp lệ.
- **Xác nhận khắc phục:** Khởi tạo được không qua UI tự nâng quyền; hai thao tác song song không mất quản trị cuối.

## Phần 6. Kiểm định thuật toán và cơ sở khoa học

### 6.1. Kết quả đối chiếu nguồn

Đã kiểm chứng được các điểm sau; không tuyên bố source cố định giống hệt dịch vụ VNOJ đang triển khai:

| Nội dung | Kết quả kiểm chứng | Giới hạn kết luận |
| --- | --- | --- |
| Verdict/trạng thái | V05 có QU/P/G/D, CE/IE/AB; verdict có AC/PAC/WA/TLE/MLE/OLE/IR/RTE/CE/IE/SC/AB | FAQ V01 không thay thế source về toàn bộ mã mở rộng |
| Điểm test/batch | V06 thực sự cộng test rời, min điểm đạt/max điểm tối đa mỗi batch và chuẩn hóa điểm bài; thứ tự tổng hợp và thứ tự cờ lỗi là hai việc khác nhau | Không bảo đảm bộ test nhập vào đã đúng contract; I-08 |
| Điểm contest | V05 chuẩn hóa điểm theo điểm bài contest, chế độ partial phụ thuộc cả bài và bài contest | Bản đặc tả chưa giải thích đủ điều kiện hai cờ partial và scale IOI; I-09 |
| Quyền code/test | V05/V07 có các chế độ source/test/result/feedback riêng | Không được lấy “người khác” làm điều kiện cấm tuyệt đối; I-05 |
| ICPC/VNOJ | V11/V13 có phạt mặc định 20/5, bỏ CE/IE, lấy mốc đầu đạt điểm tốt nhất và phá hòa thêm | AB/SC và điều lệ của đề tài cần quyết định; không gọi luật này là chuẩn duy nhất mọi ICPC |
| IOI | V12 lấy max theo batch qua nhiều lượt, mặc định không xét thời gian | Cần ràng buộc batch/thang điểm; không mở rộng mô tả sang dữ liệu không đáp ứng tiền đề |
| Rating | V10 có mean ban đầu 1500, mốc 1200 cho lọc newcomer, solve/tanh/variance/history và ngưỡng phân loại | Không phải Elo K cố định; source cần bộ chuẩn kiểm chứng và giải thích mô hình |
| PP | Công thức V08 tương thích hướng weighted best-score trong V09 | V09 là phần breakdown, không đủ xác nhận hệ số đang chạy; profile.calculate_points sử dụng settings và tập bài công khai |

Nguồn bổ sung đã đọc: [Profile.calculate_points](https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/models/profile.py#L393) đếm AC phân biệt trong tập bài công khai và dùng các tham số settings. Vì vậy không suy diễn cấu hình production từ hằng số trong bài giới thiệu.

Về cơ sở lý thuyết, [Ebtekar và Liu, Elo-MMR](https://arxiv.org/abs/2101.00400) nghiên cứu mô hình Rating cho cuộc thi nhiều người. Source V10 có ghi chú liên hệ Elo-MMR; chưa thực hiện chứng minh từng phương trình của bản triển khai tương đương toàn bộ thuật toán trong bài báo. Đây là công việc còn phải bổ sung nếu dùng Rating như một phần đóng góp khoa học.

### 6.2. Rà từng thuật toán/mô hình

Mỗi hàng xét cơ sở/nguồn, input/output, cách xử lý, điều kiện/biên/hạn chế, cách kiểm chứng và độ sẵn sàng. “Đã chọn” khác “đề xuất”; mọi phương án bổ sung dưới đây chưa phải yêu cầu được duyệt.

| Mô hình và trạng thái | Cơ sở/nguồn; input → output | Quy trình/công thức hiện có | Biên, điều kiện và hạn chế | Kiểm chứng và độ sẵn sàng |
| --- | --- | --- | --- | --- |
| Rating — đã chọn source | V10; hạng, mean, times, history → performance/mean/Rating/hạng | Hàm solve và variance theo source cố định | Người mới, đồng hạng, dưới 2 người, loại trừ, trùng end_time; không phải thước đo năng lực từng chủ đề | So sánh input/output với hàm source, kiểm tra thứ tự lịch sử; gần đủ thuật toán, thiếu hợp đồng tích hợp I-10 |
| PP — đã chọn công thức | V08/V09; best score mỗi bài công khai, N → PP/breakdown | Tổng tối đa 300 bài, trọng số 0.98514^i + 0.05N | Không có bài, trên 300 bài, điểm hòa, đổi public/private, rejudge; điểm bài là gán bởi người ra đề, không phải độ khó đã hiệu chỉnh | Tính tay và property test chống cộng trùng; thiếu chính sách tập N/đổi quyền |
| Verdict — đã chọn source | V05/V06; sự kiện lỗi/test → mã tổng hợp | Bảng ưu tiên tại mục 3.3 | CE/IE/AB kết thúc riêng; tất cả SC/no-test không được tạo AC giả; lý do hủy và lỗi checker cần chốt | Chương trình kiểm chuẩn từng lỗi, đa lỗi; chưa nghiệm thu nếu runtime chưa xác định |
| Điểm từng test — đã chọn cơ chế | V04/V06; input/output/checker → điểm test | Checker và chuẩn hóa theo cấu hình | Checker trả âm/quá trần/NaN/treo; nhiều output hợp lệ, output-only; cần quy định precision | Golden data gồm lời giải đúng/sai, checker sai; còn C-05 và I-03 |
| Tổng hợp batch — đã chọn cơ chế | V06; điểm/max mỗi test → điểm nhóm và bài | min đạt/max tối đa theo nhóm, cộng nhóm/rời | Cùng thang mỗi nhóm, nhóm rỗng, phụ thuộc, batch=0/null, dừng sớm; I-08 | Bảng ví dụ hợp lệ/bất hợp lệ; chưa đủ validator contract |
| ICPC — đã chọn định dạng | V11; bài nhận, verdict, điểm, thời gian → solved/phạt/hạng | Mỗi bài 1/0, phạt 20 mặc định, khóa phá hòa | Rounding phút, cùng timestamp, CE/IE/AB, rejudge, freeze; không ép luật mọi kỳ thi | Ví dụ 120 phút đúng; thêm hòa và các tập lỗi; một phần |
| IOI — đã chọn định dạng | V12; điểm batch qua các lượt → tổng | Lấy tốt nhất từng batch | Scale bài/contest, không batch, partial flags và batch dependencies; I-09 | So sánh [40,0]+[0,60] và ca raw 10→100; một phần |
| VNOJ — đã chọn định dạng | V13; max score bài/mốc thời gian → tổng/phạt/hạng | Penalty mặc định 5; LSO tùy chọn; khóa cuối | Phút phạt với giây thực thi, AB/SC, partial và freeze; phải công bố tham số | Dataset LSO bật/tắt, cùng điểm khác mốc, rejudge; một phần |
| Đánh giá ban đầu — chưa chọn | C-07; bộ bài/attempt → năng lực theo chủ đề | Chưa có công thức chấm/chuẩn hóa hoặc blueprint | Thời hạn, retake, biết đáp án trước, partial score, bài chưa có verdict | Đối chiếu giảng viên và bộ đánh giá độc lập; chưa đủ triển khai |
| Thành thạo — đề xuất | Mục 6.1; AC/bộ bài → tiến độ/nhãn | Ngưỡng dự kiến 80%, ít nhất 5 bài, 2 bài trung bình | Dễ/khó khác nhau, lặp bài, hint/copy, tag nhiều chủ đề, năng lực giảm; không có căn cứ ngưỡng | Hiệu chỉnh với đánh giá ngoài hệ thống; chưa đủ kết luận “thành thạo” |
| Mạnh/yếu — chưa chọn | C-07; năng lực chủ đề → điểm mạnh/yếu | Chưa có chuẩn so sánh và mức tin cậy | Không đủ dữ liệu không bằng yếu; khác lượng bài mỗi chủ đề | Expert labels/assessment holdout; chưa đủ triển khai |
| Đề xuất bài — chưa chọn | LH-05; history/mastery/catalog → danh sách có lý do | Chưa có hàm lọc, xếp, tie-break | Cold-start, không còn bài, bài khóa, đã AC, thay độ khó, thiếu tag | So với lộ trình cố định; đo độ phù hợp và kết quả học, không chỉ lượt click |
| Xây/đổi lộ trình — chưa chọn | LH-02/06, QT-12; mục tiêu/DAG/mastery → kế hoạch version | Có kiểm tra không vòng, chưa có quy tắc chọn thứ tự | DAG không liên thông, user từ chối, rejudge mất tiên quyết; I-12 | Dữ liệu tổng hợp và trình tự thay đổi, oracle về ưu tiên; chưa đủ |
| Heatmap — đề xuất | C-11; sự kiện/timestamp → số ngày/mức màu | Chưa chọn loại sự kiện/ngày, chưa ngưỡng màu | Nửa đêm, timezone, trùng sự kiện, hidden data | Fixture thời gian; dễ làm khi chốt policy, chưa đủ hiện tại |
| Streak — đề xuất | C-11; ngày đủ điều kiện → hiện tại/dài nhất | Đếm ngày liên tiếp, chưa chốt hôm nay/AC muộn | Hôm nay chưa kết thúc, rejudge, hoạt động riêng | Fixture lịch ngày và sửa quá khứ; chưa đủ hiện tại |
| Thu/biểu diễn trace — chưa chọn kỹ thuật | BR-13/C-08; code/input/runtime → events/snapshots | Replay là lựa chọn hành vi; chưa có schema/instrumentation | Aliasing, cycle, recursion, exception, stdout, mutation, trước/sau dòng, truncation | Trace kiểm chuẩn đối chiếu interpreter trên tập được hỗ trợ; P0 module |
| Playback/breakpoint — đã chọn replay | TQ-03/05/06; trace/breakpoints → con trỏ và view | Next/Previous, Pause, dừng theo sự kiện, không chạy ngược code | Tiếp tục từ đúng breakpoint, nhiều frame cùng dòng, breakpoints sau sửa code | So sánh snapshot trước–sau Next/Previous, không thay đổi trace; phụ thuộc I-01 |

Ví dụ kiểm tra số học trong đợt rà soát (không phải benchmark hoặc kiểm thử hệ thống sản phẩm): PP một bài 100 điểm/1 AC = 100,05; hai bài 100 và 50 điểm/2 AC = 149,357; ICPC 30 + 2×20 + 50 = 120; IOI max từng nhóm của [40,0]/[0,60] = 100. Batch dùng min/max chỉ hợp lý khi tác giả thống nhất thang điểm; hai test 1/1 và 40/40 cho 1/40 theo công thức thô, không thể tự suy ra tác giả muốn vậy.

### 6.3. So sánh điểm mới

| Đối tượng so sánh | Điều đã kiểm chứng | Ý nghĩa với đề tài |
| --- | --- | --- |
| [Python Tutor](https://pythontutor.com/) | Có trực quan hóa thực thi từng bước và minh họa bộ nhớ | Step/Previous/biến/stack tự nó không phải tính mới |
| [VisuAlgo](https://visualgo.net/en) | Có minh họa thuật toán/cấu trúc dữ liệu và mục training | Danh mục mô phỏng sẵn không phải đóng góp mới tự thân |
| [LeetCode Study Plan](https://leetcode.com/studyplan/) | Có chức năng Study Plan công khai | Có lộ trình không chứng minh cá nhân hóa mới; chưa xác minh thuật toán thích ứng bên trong |
| VNOJ | Có luyện/chấm/thi/xếp hạng; code công khai có cơ chế điểm | Không xem các chức năng này là đóng góp mới; tích hợp vào công cụ dạy học là hướng khác biệt cần đo |

Chưa có khảo sát đủ toàn bộ công cụ cạnh tranh và phiên bản để khẳng định mới toàn thị trường. Có thể bảo vệ một đóng góp về phương pháp tích hợp/giải thích/hỗ trợ học nếu có thiết kế rõ và đánh giá thực nghiệm, không phải nhờ số lượng tính năng.

## Phần 7. Đề xuất phạm vi MVP

Đây là đề xuất kiểm soát phạm vi, không thay đổi 70 UC đang có. Chưa biết nhân lực, thời hạn, kinh nghiệm hay máy triển khai; không đưa số tuần/chi phí giả. “MVP” không có nghĩa cam kết làm đồng thời mọi chức năng được đánh Must trước khi đóng các P0.

### 7.1. Đánh giá từng phân hệ

| Phân hệ | Độ khó/khối lượng/kiến thức | Phụ thuộc, hạ tầng và kiểm thử | Giá trị/rủi ro |
| --- | --- | --- | --- |
| Tài khoản | Trung bình; phiên, validation, quyền | Kênh khôi phục và chính sách; dễ có test tự động | Cần cho cá nhân hóa, tránh tự làm hệ xác thực phức tạp |
| Luyện tập | Trung bình ở web; rất cao ở Judge | Catalog, worker, filesystem, compiler; test chương trình độc hại và lỗi | Luồng nền bắt buộc; sandbox là spike đầu tiên |
| Contest | Cao khi nhiều thể thức/đội/freeze | Judge, giờ máy chủ, snapshot đội, tính lại; fixture điểm/hòa | Giá trị cho ICPC; mở một thể thức trước, không ba thể thức cùng lúc |
| Trực quan hóa | Cao đến rất cao theo phạm vi ngôn ngữ/bộ nhớ | Runtime có instrument, trace store/serializer, UI replay; oracle từng bước | Điểm nhấn tiềm năng; thu hẹp có thể kiểm chứng |
| Lộ trình | Trung bình nếu cố định, rất cao nếu thích ứng có kiểm chứng | Tag/độ khó/bộ đánh giá/dữ liệu; cần đánh giá với giảng viên | Đóng góp khoa học cần thực nghiệm; không có dữ liệu thì dùng baseline minh bạch |
| Thành tích | Thống kê trung bình; Rating/PP/rejudge cao hơn | Canonical result và sự kiện, bảng lịch sử; replay dữ liệu quá khứ | Tạo động lực, nhưng đa loại điểm dễ gây rối |
| Quản trị | Lớn do nhiều luồng cấu hình/import/export | Bao phủ toàn hệ; quyền nội bộ, artifact và audit | Cần CRUD/test/basic monitor; công cụ cộng đồng/import có thể hoãn |

Chi phí gồm máy chủ/máy chấm, lưu code/test/trace, backup và kênh thông báo. Có thể dùng máy sẵn có và công cụ nguồn mở nhưng không mặc định vận hành miễn phí. Cần đo tải và giữ giới hạn để lượng hóa chi phí.

### 7.2. Hai hướng đóng góp

| Phương án | Nội dung sâu | Ưu điểm | Nhược điểm/độ khó | Cách bảo vệ |
| --- | --- | --- | --- | --- |
| A — khuyến nghị có điều kiện | Trace Python có phạm vi, biến/alias/stack, replay gắn bài và gợi ý quan sát; lộ trình chỉ baseline cố định có giải thích | Dễ tạo minh chứng trực quan và oracle trên chương trình kiểm chuẩn; không cần lịch sử học lớn | Vẫn khó về instrument/sandbox/giới hạn; không mới hơn Python Tutor nếu chỉ sao chức năng | Chứng minh tính đúng trace và tác động lên nhiệm vụ hiểu code bằng đánh giá trước/sau hoặc đối chứng phù hợp |
| B — khi có giảng viên và dữ liệu | Đánh giá theo chủ đề + đề xuất thích ứng minh bạch so với lộ trình cố định; trực quan hóa giữ phạm vi cơ bản | Có câu hỏi nghiên cứu và chỉ số học tập rõ | Cần dữ liệu, blueprint, hiệu chỉnh và tránh leakage; rủi ro không có mẫu | So sánh với baseline, báo hiệu quả học, bất định và giới hạn; tách độ đúng đề xuất khỏi hứng thú người dùng |

Khuyến nghị A vì đầu vào hiện tại chưa có dữ liệu người học. Không suy ra A chắc chắn hoàn thành khi chưa có spike. Nếu C-01/C-12 cho thấy dữ liệu và hỗ trợ giảng viên đủ tốt, cân nhắc B. Giữ cả hai nhóm trong backlog; tập trung độ sâu một nhóm cần người làm/giảng viên xác nhận.

### 7.3. MoSCoW và thứ tự thực hiện

Bảng đủ 70 UC ở phần 4 đã gán từng chức năng: **36 Must, 13 Should, 16 Could, 5 Won't for now** cho phương án A.

- **Must:** tài khoản/hồ sơ cơ bản, đọc–soạn–chạy–nộp–kết quả–lịch sử; test/checker và Judge an toàn; contest ICPC cá nhân; trace cốt lõi; quản trị bài/test/quyền và thống kê tối thiểu.
- **Should:** đội thi, lời giải, thông báo; breakpoint; lộ trình cố định và tiến độ. Chỉ đưa lộ trình vào bản chạy sau khi có quy tắc rõ, không dán nhãn “thích ứng” cho thứ tự cố định.
- **Could:** thi ảo, PDF, diff, thảo luận, Rating, PP, Heatmap/Streak và trang trạng thái công khai.
- **Won't for now:** LT-15/QT-18 đóng góp–duyệt; QT-15 nhập Polygon; LH-05/LH-06 cá nhân hóa/điều chỉnh sâu. Đề xuất hoãn, không xóa khỏi tài liệu hiện hành.

Lưu ý: một UC có nhiều nhánh. Với CT-06 và QT-06, MVP chỉ ICPC cá nhân; IOI/VNOJ là giai đoạn sau dù dùng cùng mã. LT-05/QT-14 chỉ runtime cần cho nhóm học được khảo sát; Scratch/Output Only, nhiều compiler version và checker đa ngôn ngữ chưa bắt buộc ở MVP. Các phần này phải ghi trong baseline phát hành, không đánh dấu cả UC đa nhánh “hoàn thành” khi mới làm một nhánh.

Thứ tự: spike an toàn/trace → luồng chấm hoàn chỉnh → trace có kiểm chuẩn → ICPC cơ bản → baseline lộ trình và thử người dùng. Không mở nhiều dịch vụ phân tán chỉ vì có nhiều UC; một ứng dụng web với ranh giới xử lý chấm rõ và worker độc lập là phương án thiết kế đủ để xem xét, chưa phải quyết định công nghệ.

### 7.4. Hành trình và trải nghiệm theo tác nhân

| Tác nhân | Hành trình kiểm tra | Điểm cần tinh gọn/đo |
| --- | --- | --- |
| Khách | Tìm bài → xem đề/hồ sơ/kết quả công khai → đăng ký | Không lộ test/code; hướng dẫn vì sao cần đăng nhập; empty/error rõ |
| Người mới | Chọn chủ đề → đọc đề → viết/chạy/nộp → hiểu lỗi → trace → làm lại | Giải nghĩa verdict, phân biệt chạy thử/AC/điểm phần; giữ code, thao tác bàn phím |
| Người luyện ICPC | Đăng ký → thi → theo dõi bảng điểm → xem kết quả | Giờ thống nhất, trạng thái nhận bài rõ, freeze dễ hiểu; không để Rating gây hiểu nhầm |
| Trưởng/thành viên đội | Mời → nhận → đăng ký → khóa đội hình → cùng nộp | Hiển thị bài của ai/đội nào; chống thao tác đồng thời, giải thích hạn chế rời đội |
| Giảng viên | Biên soạn → kiểm chứng → công bố → xem học tập | Tách nháp/công bố, chẩn đoán test sai, không phải đi qua import/đóng góp không cần thiết |
| Quản trị | Cấp quyền → xử lý nội dung/thi → chốt/tính lại | Hiển thị phạm vi ảnh hưởng, xác nhận thao tác quan trọng và truy nguyên lịch sử |
| Vận hành Judge | Xem health → ngừng giao → phục hồi/rejudge | Không trộn với trang công khai; hành động có lý do và kết quả rõ |

Chưa thể kết luận tiện dụng hay ít bước từ đặc tả. Cần giao nhiệm vụ thật, quan sát tỉ lệ hoàn thành/lỗi/thời gian và phỏng vấn ngắn; số mẫu thực tế phải được báo cáo, không suy đoán.

## Phần 8. Những quyết định còn thiếu

Không biết lý do thực tế người làm chưa chốt. Cột “hiện trạng” chỉ mô tả phần tài liệu còn mở, không gán nguyên nhân như thiếu năng lực hay thiếu thời gian.

| Mục | Hiện trạng và mức ảnh hưởng | UC phụ thuộc | Phương án và khuyến nghị | Dữ liệu/xác nhận cần có |
| --- | --- | --- | --- | --- |
| C-01 | Có hai nhóm, chưa đơn vị/khảo sát; ảnh hưởng giá trị thực tế | Toàn hệ, nhất là LH/TQ/CT | Chọn lớp học và nhóm ICPC cụ thể để khảo sát, có thể vẫn phục vụ cả hai | Người làm + giảng viên; biên bản nhu cầu, người nghiệm thu |
| C-02 | Runtime/limits/file chưa chốt; chặn chạy an toàn | LT-03/04/05/06; QT-14/15 | Một tập runtime nhỏ đã kiểm tra; đề xuất Python cho trace, thêm ngôn ngữ ICPC sau khảo sát | Kết quả spike/runtime inventory; người làm và người vận hành |
| C-03 | Luật đã có nhưng cấu hình đội/đăng ký/giới hạn/freeze chưa có | CT-01–07; LT-10/11; QT-06/07 | ICPC cá nhân làm baseline; đội/freeze thêm có fixture | Điều lệ mẫu, ranh giới thật/ảo; chủ nhiệm/giảng viên xác nhận |
| C-04 | Thi ảo riêng hay đội, số phiên/thời lượng chưa chốt | CT-08/09 | Hoãn Could; nếu làm, cá nhân một phiên hoạt động/contest và giờ phiên riêng là phương án cần duyệt | Quyết định phạm vi, bộ test thời gian; người làm |
| C-05 | Cơ chế chấm đã chọn; contract dữ liệu còn thiếu | LT-06/07; CT-06; QT-05/15 | Định nghĩa thang batch/test và flags partial; validator trước publish | Bộ bài kiểm chuẩn, người biên soạn/giảng viên duyệt |
| C-06 | Rating cá nhân đã chọn, policy từng kỳ còn mở | XH-02/03; QT-06/09 | Hoãn Rating khỏi MVP; nếu làm, giữ source có pin và tập đủ điều kiện công bố | Golden vectors, chronology, quy tắc hủy; người tổ chức xác nhận |
| C-07 | Chưa mô hình, không chỉ tham số; chặn cá nhân hóa | LH-01–06; QT-04/12 | Baseline lộ trình rule-based trước; thích ứng sau khi có dữ liệu | Bộ đánh giá/tag/tiên quyết và đánh giá độc lập; giảng viên xác nhận |
| C-08 | Chưa trace scope/schema; chặn điểm nhấn A | TQ-01–06 | Python, bộ nhớ logic, replay hữu hạn là phương án; không cam kết arbitrary code/libraries | Spike, trace oracle, bảng hỗ trợ; người làm/giảng viên xác nhận |
| C-09 | Data/policy auth/PII/moderation chưa chốt | TK-01–07; LT-11; QT-01/02/11 | Dùng policy nhất quán, trường tối thiểu, không thêm ticket/blog | Từ điển dữ liệu, kênh reset thật, checklist quyền; người làm duyệt |
| C-10 | Không biết máy/tải/lưu trữ/khôi phục | LT-04/06; QT-08/13/14/19; NFR-02/06/08 | Đo cấu hình nhỏ sẵn có; tách queue/compile/run/trace, không cam kết theo máy VNOJ | Cấu hình thật, kế hoạch đo/backup; người vận hành và người nghiệm thu |
| C-11 | Chưa quy ngày/event, chặn Heatmap/Streak chính xác | XH-05/06 | Hoãn Could; đề xuất event canonical + timezone cố định, ngày nhận bài khi đủ điều kiện | Fixture sát ngày/rejudge; người làm xác nhận định nghĩa |
| C-12 | Chưa nguồn và quy mô dữ liệu thực tế | QT-03/05/15; LT-15; LH/TQ kiểm chứng | Bộ nhỏ tự biên soạn hoặc được cho phép; tách học/đánh giá | Manifest license/author/test oracle, giảng viên/người biên soạn kiểm chứng |

### Các quyết định mới cần ghi riêng

- **D-01:** thứ tự quyền nguồn/test/contest và dữ liệu đã công bố rồi bị thu hồi (I-05/I-13).
- **D-02:** danh tính yêu cầu/lượt chấm, retry hết hạn và công bố kết quả hiện hành (I-04).
- **D-03:** bộ version runtime/compiler/checker/test/serializer phải tái lập được (I-21).
- **D-04:** thứ tự toàn phần các kỳ Rating, hủy kỳ đã chốt và phiên bản tái tính (I-10).
- **D-05:** tiến độ là sự thật tính lại, kế hoạch là lựa chọn được xác nhận (I-12).
- **D-06:** phạm vi release/MVP và phần trong từng UC đa thể thức chưa triển khai (I-17).

Những quyết định này phải có người làm hoặc giảng viên duyệt nếu thay hành vi/phạm vi; báo cáo không tự biến chúng thành yêu cầu chính thức.

## Phần 9. Kế hoạch khắc phục

| Giai đoạn | Việc cần làm | Phụ thuộc/người chốt | Điều kiện hoàn tất |
| --- | --- | --- | --- |
| 1. Trước code không tin cậy | Đóng I-03, chốt C-02/C-10 cho thực thi; spike trace và điểm rủi ro | Người làm/vận hành; không cần chờ mọi chức năng Could | Có hồ sơ thực thi và test đối kháng cho compile/run/checker/trace/import nếu bật |
| 2. Trước thiết kế chi tiết | Đóng I-01/02 nếu module được chọn; sửa I-05/06/07/08/09/10/12/13/14; xác nhận MVP | Người làm + giảng viên; dùng D-01–06 | Có contract dữ liệu, quyền, thời gian, tính điểm, version và golden cases; chưa chọn thì hoãn module |
| 3. Trong triển khai | I-04/11/18/20/21/22/25/26; quản trị tối thiểu, backup, observability | Dựa trên contract đã chốt | Kiểm thử tích hợp các sự kiện lỗi, không lộ code/test, không mất/trùng kết quả |
| 4. Thực nghiệm | I-15/16/19/23: dữ liệu hợp lệ, học tập, usability, load và recovery | Máy/bộ bài/người tham gia thật | Báo cáo nêu cấu hình/phương pháp/mẫu/thời gian/kết quả và giới hạn, không chỉ screenshot thành công |
| 5. Sau MVP | Thi ảo, PP/Rating nâng cao, cộng đồng, Polygon, cá nhân hóa sâu hoặc nhiều runtime | Giá trị so với thời gian còn lại; cần cập nhật baseline | Chỉ bổ sung sau khi luồng Must và đóng góp chính có bằng chứng |

**Protocol đo tối thiểu đề xuất:** ghi cấu hình CPU/RAM/OS/runtime/worker, phiên bản bài, seed/bộ tải và cửa sổ đo; tách thời gian nhận bền vững, queue, compile, test, checker và trả kết quả. Chạy mức tải tăng dần có và không trace; ghi p50/p95, throughput, IE/retry/hết hạn và hàng đợi cuối kỳ. Báo số mẫu thực tế. Không dùng Little's law hoặc phép suy từ “50 người” thành throughput nếu chưa biết hành vi gửi bài của họ.

Độ đúng Judge phải thử chương trình AC/WA/CE/RTE/IR/TLE/MLE/OLE và lỗi checker/IE/AB/SC, điểm phần, nhóm test, precision, nhiều đáp án và source privacy. Các ca không tái tạo được ổn định phải ghi điều kiện và lý do, không tự ghi đạt.

## Phần 10. Câu hỏi phản biện đồ án

| Câu hỏi | Mục đích phản biện | Cần chuẩn bị | Minh chứng |
| --- | --- | --- | --- |
| Ai sẽ dùng và vì sao không chỉ dùng VNOJ? | Kiểm tra tính thực tế | Nhiệm vụ học/thi thật và lợi ích tích hợp | Khảo sát C-01, mô tả persona không hư cấu |
| Step/stack/Previous khác Python Tutor ở đâu? | Không nhầm phổ biến với mới | Điểm khác biệt về gắn bài/gợi ý/đánh giá hiểu code | Bảng so sánh có nguồn và thử nghiệm |
| Giải 80% bài có chắc thành thạo không? | Kiểm tra tính hợp lệ phép đo | Giới hạn ngưỡng, difficulty/tags, copy/hint, holdout | Blueprint và đối chiếu giảng viên |
| Lần nộp WA vẫn có điểm có mâu thuẫn không? | Hiểu verdict và điểm | Phân biệt điểm bài, verdict và hoàn thành chủ đề | Bộ test partial/batch và kết quả kỳ vọng |
| Vì sao batch dùng min điểm? | Hiểu chứ không sao chép source | Tiền đề cùng thang, dependency và schema | Ca 1/1 với 40/40 và validator |
| IOI ghép điểm các lượt thế nào khi scale khác? | Phát hiện sai điểm contest | Normalization/flags partial và giới hạn bài | Ví dụ raw total 10/contest 100, có/không batch |
| Vì sao code người khác lúc xem được lúc không? | Kiểm tra quyền nhất quán | Bảng quyết định BR-19 và sửa LT-08 | Test page/API/diff/export cho cùng tài khoản |
| Nếu worker cũ trả kết quả sau lần chấm lại? | Kiểm tra tính đúng khi lỗi | Danh tính lượt/version, chấp nhận kết quả và retry | Fault injection đảo thứ tự; audit log |
| Hủy kỳ thi đã rated ảnh hưởng kỳ sau ra sao? | Kiểm tra lịch sử phụ thuộc | Chronology và version publication | Replay chuỗi Rating và kết quả chuẩn |
| Breakpoint có dừng chương trình thật hay chỉ dừng replay? | Xác định đúng phạm vi trace | Mô hình record/playback, snapshot trước/sau dòng | Trace oracle và video/kiểm thử minh họa |
| Mã checker/compiler có thể thoát sandbox không? | Kiểm tra mọi đường chạy | Trust boundary và giới hạn từng công đoạn | Test đối kháng trên môi trường thật, giới hạn của kiểm chứng |
| Máy nào đạt 20 bài/phút, tải nào p95 dưới 10s? | Chống số liệu không tái lập | Workload/runtime/hardware/queue/trace | Log tải, mã/bộ tải, thống kê và tỷ lệ lỗi |
| 70 UC có hoàn thành trong thời hạn không? | Kiểm soát phạm vi | Must/Should/Could/Won't, phần UC đa nhánh và năng lực thực | Kế hoạch mốc, spike và baseline được duyệt |
| Dữ liệu/bài/test được phép dùng chưa? | Kiểm tra nguồn và tái lập | Tác giả/giấy phép/phạm vi sử dụng | Manifest và xác nhận hợp lệ |
| Khôi phục backup có chấm lại cùng kết quả không? | Kiểm tra vận hành/tái lập | Manifest compiler/checker/test/version và quyền | Biên bản restore + đối chiếu checksum/kết quả |

## Phần 11. Kết luận cuối cùng

- **Thiết kế:** có thể bắt đầu kiến trúc sơ bộ, giao diện đọc đề và luồng cơ bản; chưa đủ chốt thiết kế chi tiết toàn hệ. C-07/C-08 còn là lựa chọn mô hình, không đơn thuần là tham số cấu hình.
- **Lập trình:** có thể làm phần độc lập với các quyết định mở sau khi chốt chính sách tối thiểu. Chưa đủ để coi 70 UC là backlog nghiệm thu sẵn sàng; không chạy code không tin cậy trước I-03.
- **Yếu nhất:** tính khoa học của cá nhân hóa, tính khả thi khi giữ hai hướng sâu, dữ liệu thật/đo lường; phần an toàn mới là yêu cầu khái quát chứ chưa đủ hồ sơ vận hành.
- **Ưu tiên:** ba P0 theo đúng module, sau đó quyền code/Rating đội/giờ ảo và contract test/batch/version/rejudge.
- **Điểm nhấn đề xuất:** A — trace Python có giới hạn gắn với bài học; giữ lộ trình ở baseline minh bạch. Nếu có dữ liệu/giảng viên phù hợp, B là lựa chọn khác. Cần xác nhận với người làm/giảng viên, chưa tự đổi phạm vi.
- **Trước bảo vệ:** có khảo sát thật, dữ liệu hợp lệ, test oracle trace/chấm/Rating, thử người dùng và benchmark/recovery có cấu hình. Không dùng số UC hay bảng tự đánh giá để thay minh chứng.
- **Chưa thể kết luận:** thời gian hoàn thành, chi phí và sức tải; hiệu quả mô hình học; tính mới toàn thị trường; hành vi trang quản trị VNOJ và tính tương đương source–production. Thiếu dữ liệu hoặc quyền kiểm thử tương ứng.
- **Không chấm phần trăm:** bộ tiêu chí không có trọng số. Việc một tiểu yêu cầu đã đáp ứng ở cấp đặc tả không chứng minh tính năng đã triển khai hoặc cả tiêu chí đã đạt.

### Hồ sơ nguồn và khả năng tái kiểm tra

Đã mở V01–V04, V08, V14–V18 trên web và đọc source V05–V07, V09–V13 tại commit được dẫn. Các nguồn dạng devlog chỉ chứng minh lịch sử chức năng; chưa kiểm thử UI cần đăng nhập/quản trị. Nguồn đối chiếu điểm mới là các trang chính thức Python Tutor, VisuAlgo, LeetCode Study Plan; chưa đủ để khẳng định mọi thuật toán cá nhân hóa của các nền tảng đó. Nội dung DMOJ nội bộ không được gọi là đã kiểm chứng độc lập; đợt này ưu tiên fork VNOI cụ thể.

Không sửa `Danh_sach_chuc_nang.md`, file tiêu chí hoặc danh sách gốc. Việc kiểm định chỉ tạo báo cáo này. Các kết luận áp dụng cho checksum ở phần 1; nếu bản đặc tả thay đổi cần chạy kiểm tra và cập nhật số dòng.

#### Liên kết nguồn V01–V18

- [V01](https://oj.vnoi.info/faq/)
- [V02](https://oj.vnoi.info/problem/post)
- [V03](https://oj.vnoi.info/submissions/)
- [V04](https://oj.vnoi.info/custom_checkers/)
- [V05](https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/models/submission.py)
- [V06](https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/bridge/judge_handler.py)
- [V07](https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/models/problem.py)
- [V08](https://oj.vnoi.info/post/2-point-system)
- [V09](https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/performance_points.py)
- [V10](https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/ratings.py)
- [V11](https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/contest_format/icpc.py)
- [V12](https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/contest_format/ioi.py)
- [V13](https://github.com/VNOI-Admin/OJ/blob/3b4577391edb63ed3626e55459751b293203ea5a/judge/contest_format/vnoj.py)
- [V14](https://oj.vnoi.info/devlog/)
- [V15](https://oj.vnoi.info/status/)
- [V16](https://oj.vnoi.info/problems/)
- [V17](https://oj.vnoi.info/contests/)
- [V18](https://oj.vnoi.info/users/)
