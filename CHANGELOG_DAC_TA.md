# Changelog đặc tả chức năng

## 27/12/2026 — Đối chiếu bản demo

Bổ sung liên kết từ PRD và phần giới thiệu đặc tả đến [kịch bản nghiệm thu](docs/demo.md), [hướng dẫn quản trị](docs/quan-tri.md) và các tài liệu triển khai. Giữ nguyên 70 mã UC, quy tắc nghiệp vụ và các nội dung đang chờ xác nhận. Số liệu kiểm thử được ghi theo từng ngày trong tài liệu demo.

## 15/12/2026 — Rà soát ban đầu

Ngày: 15/12/2026. Phạm vi chỉnh sửa: `Danh_sach_chuc_nang.md`; tạo changelog này. Không lập trình hệ thống, không sửa file tiêu chí hoặc báo cáo rà soát gốc.

## 1. Căn cứ và phạm vi được giữ

Đã đọc lại đủ đặc tả, tiêu chí và báo cáo; hai bản đặc tả/báo cáo đầu vào trùng nội dung đã được kiểm định trước. Báo cáo gốc là hồ sơ lịch sử, dùng SHA256 bản cũ `B9B97B1A01FADD1EC0C69375C36383D508E97AD263AAD24FE4C34AE1A4B24CD5`; số dòng trong báo cáo không tự đổi sang bản sửa. Các liên kết dưới đây trỏ đúng bản đặc tả sau chỉnh sửa.

Giữ đủ 70 UC, 70 NT và 46 mục gốc. Giữ cả trực quan hóa và lộ trình cá nhân; phục vụ hai nhóm mới học giải thuật và luyện ICPC. Tham chiếu VNOJ trong luyện/chấm/thi/xếp hạng/quản trị, chỉ ba thể thức ICPC, IOI, VNOJ. Không đưa lại các thể thức đã loại; không thêm Organizations, blog hoặc ticket.

Không tự áp MVP/MoSCoW, chọn một điểm nhấn, giới hạn Python, công thức năng lực, ngưỡng 80%, thông số hạ tầng hay policy nghiệp vụ còn mở. Thứ tự kỹ thuật để tái lập Rating dùng giờ kết thúc UTC rồi ID kỳ bất biến; đây là chuẩn hóa tích hợp, không tuyên bố là luật production VNOJ hoặc thay đổi đối tượng được tính Rating.

## 2. Thay đổi theo vấn đề

“Đã sửa ở cấp đặc tả” chỉ xác nhận quy tắc/luồng đã hết xung đột được nêu, không có nghĩa đã xây dựng hoặc kiểm thử tính năng. “Một phần” và “Chưa đóng” tiếp tục giữ điều kiện chặn tương ứng.

| Vấn đề | Mức | Thay đổi và lý do | Vị trí mới | Trạng thái | Còn tồn đọng |
| --- | --- | --- | --- | --- | --- |
| I-01 | P0 | Bổ sung hợp đồng trace/schema/frame/alias/truncation, oracle và gate tạo trace. | [3.8.](Danh_sach_chuc_nang.md#38-hợp-đồng-trace-và-mô-hình-học-tập) | Một phần | C-08 chưa chọn ngôn ngữ, bộ hỗ trợ, snapshot, mức bộ nhớ và trần; chưa đóng P0 module. |
| I-02 | P0 | Bổ sung contract mô hình, input/output/version, oracle và trạng thái chưa cấu hình; không biến 80% thành quy tắc. | [3.8.](Danh_sach_chuc_nang.md#38-hợp-đồng-trace-và-mô-hình-học-tập) | Một phần | C-07 chưa chọn mô hình/bộ đánh giá; chưa đóng P0 cá nhân hóa. |
| I-03 | P0 | Hồ sơ fail-closed cho compiler/code/checker/generator/trace/import; quyền tệp/mạng, trần và cleanup, test đối kháng. | [3.6.](Danh_sach_chuc_nang.md#36-hợp-đồng-thực-thi-và-tính-lại-kết-quả) | Một phần | C-02/C-10 còn thiếu giá trị/máy và kết quả kiểm thử; chưa đủ mở chạy không tin cậy. |
| I-04 | P1 | Định danh request/payload, lượt/manifest, lease/retry hữu hạn, kết quả muộn và công bố thế hệ. | [3.6.](Danh_sach_chuc_nang.md#36-hợp-đồng-thực-thi-và-tính-lại-kết-quả) | Một phần | C-10 chốt thời hạn, số retry/retention; cần fault-injection trên triển khai. |
| I-05 | P1 | UC-LT-08 từ chối khi thiếu quyền, không phải vì code người khác; thống nhất với NT và BR-19. | [UC-LT-08](Danh_sach_chuc_nang.md#uc-lt-08--xem-lịch-sử-nộp-và-mã-nguồn) | Đã sửa ở cấp đặc tả | Chưa có kiểm thử quyền trên sản phẩm. |
| I-06 | P1 | XH-03 chỉ nhận cá nhân; hành trình đội không cập nhật Rating đội. | [UC-XH-03](Danh_sach_chuc_nang.md#uc-xh-03--xem-lịch-sử-và-biểu-đồ-rating) | Đã sửa ở cấp đặc tả | Rating thực tế vẫn cần policy/golden vectors C-06. |
| I-07 | P1 | BR-09 phân nhánh luyện tập/thi thật/thi ảo; hạn theo ngữ cảnh, giờ nhận máy chủ. | [BR-09](Danh_sach_chuc_nang.md#3-quy-tắc-nghiệp-vụ-dùng-chung) | Đã sửa ở cấp đặc tả | C-04 vẫn cần chốt chế độ thi ảo; không tự hoãn chức năng. |
| I-08 | P1 | Ràng buộc test/batch hữu hạn, nhóm không rỗng, điểm trong thang, từ chối thang chưa diễn giải; NT có ca lệch thang. | [3.3.](Danh_sach_chuc_nang.md#33-chấm-test-và-tính-điểm-bài-nộp) | Một phần | C-05 còn thang/dependency/validator cụ thể, chưa tự chọn chuẩn hóa. |
| I-09 | P1 | Tách chuẩn hóa điểm bài contest với ghép batch IOI; thiếu ánh xạ raw/contest thì không mở IOI. | [3.4.](Danh_sach_chuc_nang.md#34-điểm-và-thứ-hạng-cuộc-thi) | Một phần | C-05 cần ánh xạ và oracle test không batch/raw 10→100; không tự giả thang bằng nhau. |
| I-10 | P1 | Chọn thứ tự kỹ thuật (end_time UTC, contest ID), snapshot và công bố toàn chuỗi; thêm bảng hạng, ca trùng giờ/hủy. | [3.5.](Danh_sach_chuc_nang.md#35-rating-và-điểm-luyện-tập) | Một phần | Policy hủy kỳ đã rated và bộ kết quả chuẩn C-06 chưa có; chặn hoàn tất hủy khi thiếu policy. |
| I-11 | P1 | AB lưu nguyên nhân, SC không thành test AC; AB/SC cần policy phạt riêng, thiếu thì không chốt contest liên quan. | [3.4.](Danh_sach_chuc_nang.md#34-điểm-và-thứ-hạng-cuộc-thi) | Một phần | C-03 còn quyết định lý do hủy/tập lần phạt; không tự đổi luật thành mặc định mới. |
| I-12 | P1 | Tính lại tiến độ/năng lực bắt buộc; xác nhận/từ chối chỉ tác động kế hoạch; kiểm tra lại tiên quyết. | [UC-LH-06](Danh_sach_chuc_nang.md#uc-lh-06--điều-chỉnh-lộ-trình-theo-kết-quả) | Đã sửa ở cấp đặc tả | C-07 cần mô hình mới có số liệu để nghiệm thu. |
| I-13 | P1 | Ma trận tách code, test công bố/ẩn, kết quả và feedback; quy tắc ưu tiên/quyền thu hồi dùng chung. | [2.](Danh_sach_chuc_nang.md#2-tác-nhân-và-ma-trận-quyền) | Đã sửa ở cấp đặc tả | Các mức công bố thực tế vẫn cấu hình theo bài/contest; chưa kiểm thử. |
| I-14 | P1 | Có hợp đồng schema/policy/validation và ca token dùng đồng thời; không tự chọn độ dài/mật khẩu/kênh. | [5.1.](Danh_sach_chuc_nang.md#51-ràng-buộc-dữ-liệu-và-chính-sách) | Một phần | C-09 còn giá trị trường/chuẩn hóa/xác minh/hạn mã để tạo test biên cụ thể. |
| I-15 | P1 | Quy định manifest nguồn/tác giả/giấy phép/oracle, dữ liệu học/đánh giá tách mục đích. | [5.1.](Danh_sach_chuc_nang.md#51-ràng-buộc-dữ-liệu-và-chính-sách) | Chưa đóng | Chưa có ngân hàng dữ liệu/quyền sử dụng/quy mô thực tế C-12; không tạo dữ liệu giả. |
| I-16 | P1 | Định nghĩa protocol, p95 nearest-rank, throughput, mẫu số lỗi, các pha chờ/biên dịch/chạy/trace. | [NFR-06](Danh_sach_chuc_nang.md#5-yêu-cầu-phi-chức-năng-và-dữ-liệu) | Một phần | C-10 chưa có máy/tải/cửa sổ và số liệu; các mốc 50/2s/10s/20 vẫn là dự kiến. |
| I-17 | P1 | Phân biệt phạm vi giữ đủ 70 UC với chế độ chờ điều kiện; không áp MoSCoW/MVP của báo cáo như đã duyệt. | [1.](Danh_sach_chuc_nang.md#1-giới-thiệu) | Chưa đóng | Chưa có xác nhận phạm vi phát hành, thời gian/nhân lực và độ sâu hai điểm mới. |
| I-18 | P2 | Mô phỏng gắn QT-10 và bộ hỗ trợ có version; các nút phát dùng chung con trỏ; giữ mọi mã UC. | [3.8.](Danh_sach_chuc_nang.md#38-hợp-đồng-trace-và-mô-hình-học-tập) | Đã sửa ở cấp đặc tả | C-08 còn phạm vi và bộ kiểm chuẩn; không tự gom/xóa UC. |
| I-19 | P2 | Bổ sung NFR-10 về bàn phím/focus/nhãn/không chỉ màu và nhiệm vụ hai nhóm; giữ bản soạn qua lỗi/cảnh báo. | [NFR-10](Danh_sach_chuc_nang.md#5-yêu-cầu-phi-chức-năng-và-dữ-liệu) | Một phần | Chưa thiết kế/đo usability hoặc chọn tiêu chuẩn tương phản định lượng. |
| I-20 | P1 | Backup đồng bộ artifact/quyền, kiểm tra restore; CSV văn bản không kích hoạt công thức; giới hạn PII và công bố. | [NFR-08](Danh_sach_chuc_nang.md#5-yêu-cầu-phi-chức-năng-và-dữ-liệu) | Một phần | C-09/C-10 còn retention, RPO/RTO, quyền/policy bảo vệ cụ thể; chưa restore thật. |
| I-21 | P1 | Manifest bất biến runtime/compiler/flags/checker/test/grader/serializer; thiếu artifact không đổi runtime âm thầm. | [3.6.](Danh_sach_chuc_nang.md#36-hợp-đồng-thực-thi-và-tính-lại-kết-quả) | Một phần | C-10 còn vòng đời lưu artifact và bằng chứng tái lập trên môi trường thực. |
| I-22 | P2 | Bổ sung trạng thái đăng ký, đề xuất, bình luận, đánh giá, đợt chấm; thao tác lặp và điều kiện chuyển. | [3.2.](Danh_sach_chuc_nang.md#32-trạng-thái-và-chuyển-trạng-thái) | Một phần | C-03/C-07/C-09 còn policy rời/chuyển trưởng, retake/hết hạn và xác minh. |
| I-23 | P1 | UTC là mốc lưu; policy event/ngày/múi giờ hiển thị/Streak chưa được lựa chọn, có gate công bố. | [3.7.](Danh_sach_chuc_nang.md#37-dữ-liệu-học-tập-thời-gian-và-tính-nhất-quán) | Chưa đóng | C-11 cần xác nhận ngày nhận/ngày chấm, hôm nay/AC muộn; không tự áp đề xuất của báo cáo. |
| I-24 | P2 | Khôi phục mục đích, hai nhóm, in/out, mức bằng chứng và các lựa chọn chưa phê duyệt. | [1.](Danh_sach_chuc_nang.md#1-giới-thiệu) | Đã sửa ở cấp đặc tả | C-01 vẫn thiếu khảo sát thật; không gọi việc nêu đối tượng là khảo sát. |
| I-25 | P2 | Bỏ kích hoạt báo cáo không có UC nguồn; LT-15 có sửa bản Cần bổ sung và trang trạng thái/lý do; QT-18 ghi kết quả tại đó. | [UC-LT-15](Danh_sach_chuc_nang.md#uc-lt-15--đề-xuất-bài-tập-và-nhãn-chủ-đề) | Đã sửa ở cấp đặc tả | Không thêm ticket/blog hoặc một hệ thống thông báo mới. |
| I-26 | P2 | Thủ tục quản trị đầu tiên, không UI tự nâng quyền; bất biến quản trị cuối kiểm tra cả thao tác song song. | [5.2.](Danh_sach_chuc_nang.md#52-thủ-tục-quản-trị-ban-đầu) | Đã sửa ở cấp đặc tả | Cần quy trình vận hành triển khai và test đồng thời thật. |

Tổng hợp: **9 vấn đề đã sửa ở cấp đặc tả; 14 xử lý một phần; 3 chưa đóng**. Cả ba P0 vẫn chưa đóng đầy đủ vì thiếu quyết định/giá trị cấu hình hoặc bằng chứng. Không có đề xuất P3 được áp dụng.

## 3. Chuẩn hóa và tinh gọn

- Giữ mã và tên 70 UC; không thêm/xóa/tự hoãn UC. Chỉ viết ngắn nhãn thành Đầu vào/ràng buộc, Đầu ra, Thay thế/ngoại lệ; vẫn đủ nội dung kiểm định.
- Đưa manifest, request/lượt chấm, an toàn, tính lại và hợp đồng mô hình vào mục 3.6–3.8 để các UC dùng chung. Không sao chép hồ sơ kỹ thuật vào từng UC.
- Sửa nội dung ở LT-05/06/07/08/15; CT-06/08 và QT-06; XH-03; LH-04/06; TQ-02/04/05; QT-01/02/05/09/10/11/14/16/18. Các UC còn lại được rà lại và chịu cùng BR/NFR, không gán thay đổi hành vi chỉ vì đổi nhãn.
- Tách ma trận quyền theo tài nguyên; mở rộng NFR-01–09 và thêm NFR-10 để xử lý P2 về khả năng tiếp cận. Bổ sung trạng thái đã xuất hiện trong UC, không tạo module mới.
- Thay mục 9 bằng đánh giá theo bản đã sửa, không giữ kết luận dựa vào bản cũ. Mục 8 dùng fixture chung có kết quả cần quan sát; các fixture phụ thuộc C không bị ghi là đã chạy/đạt.
- Tài liệu dài hơn do thêm hợp đồng dùng chung và điều kiện còn thiếu của P0/P1; không tăng số UC hoặc lặp lại toàn bộ báo cáo trong đặc tả.

## 4. Tái kiểm định bốn vòng

| Vòng | Phạm vi đã kiểm tra lại | Kết quả ở cấp tài liệu |
| --- | --- | --- |
| Coverage | 9 tiêu chí; yêu cầu chặn, nên sửa, gợi ý và ba ưu tiên; 46 mục gốc | Vẫn đủ phạm vi; góp ý chọn một điểm nhấn chưa được xác nhận nên không áp |
| Requirements | Toàn bộ 70 UC/NT, 22 BR, 10 NFR, C-01–12, input/luồng/lỗi/hậu điều kiện | Đủ trường; phần phụ thuộc C có điều kiện chặn/nhãn chưa cấu hình, không coi sẵn sàng triển khai toàn hệ |
| Cross-check | Ma trận quyền–BR-19–LT-08–diff/export; Rating cá nhân; giờ thật/ảo; batch/IOI; manifest/rejudge/tiến độ | Các mâu thuẫn cụ thể đã sửa; policy chưa chốt được gom về C, không tự suy giá trị |
| Critical | Truyền lại khác payload, kết quả muộn, hủy kỳ đã rated, AC→WA khi từ chối kế hoạch, thang 10/100, cấu hình thiếu | Có kết quả kỳ vọng hoặc gate chờ quyết định; chưa có bằng chứng thực thi/benchmark, không khẳng định hết mọi lỗi tiềm ẩn |

### 4.1. Kết quả kiểm tra tự động

Kiểm tra trực tiếp bản Markdown sau sửa: 70 UC và 70 NT tương ứng; 22 BR, 10 NFR, 12 C, 18 V; 46 dòng ánh xạ gốc. Không trùng mã, không thiếu trường hoặc bước chính, không tham chiếu UC/BR/NFR/C/V không tồn tại; không UC bị bỏ khỏi ánh xạ; bảng Markdown có số cột nhất quán.

Đối chiếu tập ID/tên UC trước–sau và các nguồn V01–V18: không đổi phạm vi hoặc đưa lại thể thức đã loại. Kiểm tra ngữ nghĩa bằng các tình huống bên dưới; đây là kiểm tra tài liệu và số học, không phải chạy sản phẩm:

| Tình huống | Kết quả sau chuẩn hóa |
| --- | --- |
| Người khác có quyền đọc code | LT-08 xét BR-19, không cấm chỉ vì khác chủ; chưa có quyền thì từ chối trên cả diff/export |
| Biểu đồ Rating nhận đội | Đầu vào chỉ cá nhân; hành trình đội kết thúc ở kết quả đội |
| Thi ảo sau hạn contest gốc | BR-09 và CT-08 dùng hạn phiên ảo; không ghi vào bảng chính |
| Cùng request/cùng payload; cùng request/khác payload | Trả mã đã nhận; hoặc xung đột không thêm bản |
| Worker hết lease gửi kết quả muộn | Không ghi đè lượt hợp lệ; retry hữu hạn có cấu hình, không nhân điểm |
| AC→WA, người học từ chối kế hoạch mới | Tiến độ/năng lực vẫn phải tính lại, kế hoạch có thể giữ; kiểm tra lại tiên quyết |
| Batch lệch thang/raw IOI 10→100 chưa có ánh xạ | Không kích hoạt/chốt như cấu hình hợp lệ; chờ C-05, không tự sinh điểm |
| AB/SC chưa có policy phạt | Giữ nguyên nhân/trạng thái và chặn chốt tình huống liên quan; chờ C-03 |
| Thiếu schema/thuật toán học hoặc phạm vi trace | Không tự đánh giá 0/yếu/thành thạo, không tự chọn Python; chưa cấu hình/thực thi bị chặn |
| ICPC 30 + 2×20 + 50; IOI max([40,0],[0,60]) | Mẫu số học lần lượt 120 phút và 100 điểm, không coi là test triển khai |
| PP 100 điểm/1 AC; 100 và 50 điểm/2 AC | 100,05 và 149,357 theo công thức; không cộng trùng bài |

Không tạo khảo sát, golden vectors Rating, trace thực tế hoặc benchmark giả. Bộ kiểm chuẩn thực thi còn phải xây từ dữ liệu hợp lệ khi C tương ứng được đóng.

### 4.2. Đối chiếu lại 9 tiêu chí

| Tiêu chí | Kết quả sau chỉnh sửa | Phần chưa thể xác nhận |
| --- | --- | --- |
| Thực tế | Một phần: đối tượng và giá trị dự kiến đã được khôi phục | C-01: khảo sát, đơn vị và nhu cầu thật |
| Mới | Một phần: giữ cả hai nhóm, không tuyên bố tính mới tự thân | So sánh và hiệu quả; chọn độ sâu chưa được xác nhận |
| Khoa học | Một phần: nguồn Rating/PP và contract chấm có căn cứ; mô hình chưa chốt được đánh dấu | C-05/06/07/08, oracle và thực nghiệm |
| Khả thi | Chưa đủ bằng chứng; có gate, không tự áp MVP | Nhân lực/thời hạn/máy/spike và baseline được duyệt |
| Hoàn thiện | Một phần: hết xung đột cụ thể về code/đội/giờ/tiến độ; đủ định danh/truy vết | Mọi giá trị/policy còn mở và kiểm thử trên dữ liệu thật |
| Dữ liệu/đo | Một phần: manifest/protocol rõ hơn | C-12 dữ liệu hợp lệ; C-10 số đo thật |
| Kỹ thuật | Một phần: fail-closed, tất cả đường chạy, version/lease/backup thành yêu cầu | Trần đã duyệt và test đối kháng/restore thực tế; chưa đóng P0 |
| UX | Một phần: có NFR-10 và nhiệm vụ hai nhóm | Giao diện, accessibility và usability thực tế |
| Mở rộng | Một phần: contract/version/module rõ hơn | Thiết kế, thử thêm runtime/worker/bộ hỗ trợ |

Hai yêu cầu chặn gốc tiếp tục được theo dõi: đặc tả chi tiết đã có nhưng mô hình/validation còn C; an toàn code đã thành hợp đồng nhưng chưa có cấu hình và kiểm thử. Gợi ý verdict/ICPC có danh mục và ví dụ; gợi ý hạ ưu tiên Virtual Contest và chọn một điểm nhấn vẫn chờ xác nhận. Không chấm phần trăm.

## 5. Nội dung cần quyết định tiếp

Giữ đủ C-01–C-12 trong mục 6 của đặc tả. Ưu tiên C-07/C-08 cho hai phần mới; C-02/C-10 cho thực thi; C-05 cho test/IOI; C-03/C-06 cho contest/hủy rated; C-09 cho dữ liệu/auth; C-01/C-12 cho khảo sát và dữ liệu; C-11 cho Heatmap/Streak.

Mỗi mục đã ghi lý do thiếu, phần bị chặn, phương án và bằng chứng/người xác nhận. Không dùng nguyên tắc fail-closed để tuyên bố tính năng bị loại khỏi phạm vi hoặc P0 đã đóng. Khi có quyết định, cập nhật schema/policy/version và fixture tương ứng rồi kiểm định lại.

## 6. Bảo toàn đầu vào và giới hạn kết luận

- File tiêu chí giữ SHA256 `4997423FA20F1A3F90363F7D742EC414DE7D97A792148398E9E6900EF2E86085`.
- Báo cáo gốc giữ SHA256 `4E7ABFAAFCDDF9BA0AE6BCF5AACCF3F992513C3EE0E3E78C7E4C313D344EB74A`.
- Đặc tả sau sửa: SHA256 `D647198937BA3D9D26ED6D8CF2AEA359FCBB236FC5AB3C482FDC3EDFDF6E400F`.
- Không có mã nguồn sản phẩm, dữ liệu khảo sát hoặc kết quả vận hành được tạo. Kết luận hiện tại chỉ là chất lượng/độ nhất quán của tài liệu; chưa xác nhận đạt 100% hoặc đủ nghiệm thu toàn hệ.
