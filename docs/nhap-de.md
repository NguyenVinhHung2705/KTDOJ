# Nhập đề từ URL và gói Polygon

Đăng nhập bằng tài khoản quản trị có quyền `problems.add_problem`. Mở [Quản trị → Nhập đề và sinh test](http://127.0.0.1:8080/#/imports). Mỗi biên soạn viên chỉ xem được hàng đợi của mình. Quản trị viên cấp cao có thể xem toàn bộ.

## Ghi nguồn bài tập

Khi nhập từ URL, KTDOJ giữ liên kết gốc kể cả khi đổi tên, đổi mã bài hoặc biên tập bằng AI. Dưới tên bài, học viên có thể bấm vào tên nguồn và mã bài để mở đề gốc trong thẻ mới. Bản PDF có cả địa chỉ để người đọc bản in tra cứu.

Với gói Polygon hoặc bài tạo thủ công, dán riêng URL đầy đủ của bài gốc vào ô **Nguồn**. Nếu tài liệu chỉ có bản in, ghi tên tài liệu, tác giả và số trang vào ô này.

## Nhập và công khai tự động

**Thiết lập một lần.** Quản trị viên cấp cao cấu hình [API tương thích Chat Completions](#bản-dịch-và-test-tự-sinh), tạo ít nhất một chủ đề và mở [Cấu hình nguồn](http://127.0.0.1:8080/admin/administration/autosource/). Chọn nguồn, nhập các mã gốc cách nhau bằng khoảng trắng (ví dụ `vsteps qbmax`) và bật quyền thu thập, gửi AI và công khai. Chỉ dùng `*` nếu được phép với toàn bộ nguồn. Mặc định danh sách quyền trống. Tắt quyền sẽ chặn các bước kiểm chứng và công khai tiếp theo.

Trong [Nhập đề và sinh test](http://127.0.0.1:8080/#/imports), chọn cách lấy bài phù hợp.

| Nguồn bài | Thao tác |
|---|---|
| Danh sách VNOJ | Chọn **Quét VNOJ**, đặt số trang và số bài tối đa, rồi nhấn **Nhập đề tự động**. Mặc định chỉ lấy bài có dấu xanh. |
| URL bài cụ thể | Chọn **Dán URL bài**, nhập tối đa 50 URL của VNOJ, Codeforces, CSES, Library Checker hoặc ICPC Nhật Bản và nhấn **Nhập đề tự động**. URL trùng hoặc ngoài quyền được bỏ qua. |
| Bài đã lấy về | Lọc **Chờ duyệt**, đánh dấu tối đa 50 bài rồi nhấn **Xử lý tự động bài đã chọn**. Bài đã sửa tay, tạo nháp hoặc công khai được giữ nguyên. |

Có thể rời trang và quay lại **Đợt gần đây** để xem tiến độ hoặc dừng đợt. Mỗi lần chạy tự động dùng tối đa **4 yêu cầu AI mỗi bài**, gồm tối đa một lần tự sửa. Ví dụ, 10 bài có thể dùng tới 40 yêu cầu tính phí. Yêu cầu đã gửi vẫn có thể bị tính phí nếu hủy. Lỗi hạn mức hoặc gián đoạn khi chưa rõ kết quả sẽ chuyển bài sang chờ duyệt. Chủ động chạy lại sẽ mở một lượt mới.

### Điều kiện công khai

1. Kiểm tra nguồn, giới hạn, mô tả, dữ liệu vào ra, ví dụ và trùng lặp. Nếu thiếu giới hạn, có hình cần đối chiếu, cách chấm đặc biệt hoặc bảng điểm không xác định được, bài cần duyệt. Chẳng hạn, API Library Checker có thể thiếu giới hạn bộ nhớ.
2. Biên tập đề, viết hướng dẫn tiếng Việt và mã chuẩn. Nếu thiếu test chính thức, dùng hai lời giải riêng, không đưa mã thứ nhất vào yêu cầu viết lời giải thứ hai. Giữ các ví dụ, test chính thức và bộ test KTDOJ có sẵn.
3. Chạy bộ sinh, bộ kiểm tra đầu vào và lời giải trong máy kiểm chứng cách ly. Mục tiêu là 36 test ẩn, tối đa 60 lượt sinh. Cần tối thiểu 20 test ẩn khác nhau, phủ các trường hợp nhỏ nhất, biên, thông thường, đặc biệt, dễ sai, lớn nhất và tràn số nếu có. Ngoại lệ cho miền một số nguyên nhỏ khi kiểm tra được toàn bộ giá trị. Mỗi subtask độc lập phải có test thỏa điều kiện và đúng điểm gốc.
4. Các lời giải đúng phải đạt AC trên toàn bộ test. Một lời giải sai có chủ đích phải bị phát hiện trên test ẩn. Hệ thống kiểm tra lại quyền và trùng lặp trước khi công khai. Học viên xem đề, ví dụ và hướng dẫn theo quyền hiện hành. Mã chuẩn, bộ sinh và test ẩn nằm trong khu vực quản trị.

Kết quả này giúp phát hiện sai lệch, vẫn có thể bỏ sót lỗi chung của hai lời giải hoặc ràng buộc mà AI hiểu sai. Xem lý do tại từng bài **Chờ duyệt**. Lỗi tải trang có thể cần **Thử lại**. Có thể dùng quy trình thủ công bên dưới để sửa bài hoặc thay bộ test.

## Nhập gói Polygon

Nếu đã có tệp ZIP, vào [Tổng quan quản trị](http://127.0.0.1:8080/#/manage) và chọn **Gói Polygon**. Cần có ít nhất một chủ đề. Xem [cách cấp quyền biên soạn](quan-tri.md#phân-quyền).

1. Chuẩn bị `problem.xml` tại thư mục gốc ZIP và từ 1 đến 100 cặp tệp liên tiếp như `tests/01`, `tests/01.a`, `tests/02`, `tests/02.a`. Tệp `.a` chứa đáp án. Chỉ hỗ trợ một bộ test, các nhóm độc lập và trọng số nguyên từ 1 đến 1000. Mọi test cùng nhóm phải có cùng trọng số.
2. Chọn tệp, nhập mã bài chưa dùng, chủ đề và nguồn. Chọn **Kiểm tra gói** để xem tiêu đề, số lượng, nhóm, trọng số và ví dụ. Bước này chưa tạo đề. Sửa thông tin hoặc đổi tệp sẽ yêu cầu kiểm tra lại.
3. Chọn **Xác nhận nhập nháp**. Trình duyệt gửi lại ZIP để máy chủ lưu dữ liệu. Khi thấy mã bản nháp, mở **Hoàn thiện đề bài** nếu có quyền. Bổ sung nội dung đề, dữ liệu vào, kết quả ra, thời gian, bộ nhớ và ví dụ. Kiểm tra lại cách chấm và đáp án trước khi chuyển sang **Công khai**.

Giới hạn ZIP và tổng kích thước giải nén đều là 272 MiB, tối đa 500 mục. Riêng bộ test có giới hạn 16 MiB mỗi tệp và 256 MiB toàn bộ. Không dùng ZIP mã hóa hoặc gói chứa nhiều testset. [Trình đọc Polygon](../backend/apps/administration/polygon.py) không chạy generator hay checker đi kèm. Nhóm trong ZIP không tự bật chế độ chấm theo subtask.

## Thu thập VNOJ tự động

Quản trị viên cấp cao chọn trang bắt đầu, số trang (1–20) và giới hạn bài mới (1–250). Để tự duyệt trước khi đăng, mở **Thu thập để duyệt thủ công** và nhấn **Chỉ thu thập**. Mặc định lấy tối đa 10 bài có dấu xanh trên một trang. Bỏ chọn bộ lọc để lấy cả bài chưa có lời giải. Mỗi đợt chạy một lần trong nền, dừng khi đủ bài, hết số trang hoặc hết danh sách. Các URL đã nhập được bỏ qua, kể cả bản đã hủy. Để lấy lại bài đã hủy, mở bản nhập và nhấn **Thử lại**.

Mục **Đợt gần đây** hiển thị 20 đợt mới nhất. Chọn đợt để lọc hàng đợi. **Dừng đợt** hủy các tác vụ đang chờ và bỏ qua kết quả trả về muộn. Các bài đã duyệt hoặc đã tải xong vẫn được giữ. Nếu nguồn báo lỗi, xem số trang đã quét và bắt đầu đợt mới từ trang bị lỗi.

## Nhập thủ công

1. Dán tối đa 50 URL HTTPS. Nếu là trang danh sách hoặc cuộc thi, mở kết quả và chọn các bài muốn nhập. Mỗi URL được xử lý riêng.
2. Vào từng bài, chọn **Đối chiếu** để xem bản gốc cạnh bản tiếng Việt. Kiểm tra công thức, ví dụ, nguồn, quyền sử dụng, chủ đề và giới hạn. Đề có hình ảnh cần đối chiếu trên trang gốc.
3. Kiểm tra nguồn từng test. Có thể bổ sung cặp vào/ra dạng JSON hoặc gói Polygon. Chọn ngôn ngữ của lời giải chuẩn. Có thể thêm lời giải thứ hai ở ngôn ngữ còn lại và mã sai ở ngôn ngữ chính.
4. Chọn **Lưu và chấm thử**. Các lời giải đúng phải đạt AC, mã sai nếu có phải bị phát hiện. Lưu thay đổi sẽ xóa kết quả cũ.
5. Xác nhận quyền sử dụng và chất lượng nội dung rồi chọn **Duyệt và tạo bản nháp** hoặc, với tài khoản quản trị cấp cao, **Công khai trên KTDOJ**. Bài công khai xuất hiện ngay trong kho. Nếu đã chọn thuật toán, bài cũng xuất hiện trong phần luyện tập tương ứng.

## Chọn bài VNOJ có lời giải

Trong trang quản trị, mở **Nhập bài VNOJ** rồi **Chọn bài từ VNOJ**. Mỗi trang chỉ lấy những dòng có dấu xanh liên kết đúng tới lời giải công khai của bài. Dùng **Tải lại danh sách** để cập nhật trang đã nhập. Chọn một bài để vào thẳng bản nhập, hoặc chọn tối đa 50 bài để đưa vào hàng đợi.

Bật **Chỉ hiện bài có sẵn bộ sinh test KTDOJ** để lọc các mã có thể tự sinh và chấm. Ngoài 10 mã VNOJ trong bảng thử nghiệm bên dưới, hệ thống đã hỗ trợ thêm `vr_counting_table`, `vr_counting_paths` và `vr_counting_rec3`. Dấu xanh cho biết có hướng dẫn giải. KTDOJ không lấy test ẩn hoặc tự chạy mã trên trang nguồn.

Với bài chưa có bộ sinh, quản trị viên cấp cao có thể chọn chủ đề, kiểm tra ví dụ, nhập lời giải chuẩn và viết mã Python 3 ở phần **Kiểm chứng**. Mã sinh in 1–20 đầu vào, mỗi cặp đầu vào cách nhau bằng một dòng chỉ chứa `---`. Tổng đầu vào và từng đáp án phải dưới 16 KiB. Chọn **Sinh test và chấm thử** để máy chấm riêng chạy mã sinh, tính đáp án từ lời giải chuẩn và chấm lại. Khi sinh thành công, bộ mới thay các test tự sinh cũ và giữ ví dụ, test thủ công và test chính thức. Dùng lời giải độc lập để đối chiếu vì mã sinh đáp án có thể tự đạt AC dù giải sai.

## Nguồn và giới hạn

| Nguồn | URL minh họa | Phạm vi |
|---|---|---|
| VNOJ | https://oj.vnoi.info/problem/vsteps | Bài, cuộc thi, trang danh sách |
| Codeforces | https://codeforces.com/problemset/problem/4/A | Bài, danh sách, URL cuộc thi khi nguồn cho phép |
| CSES | https://cses.fi/problemset/task/1068/ | Bài và danh sách |
| Library Checker | https://judge.yosupo.jp/problem/aplusb | Nội dung và ví dụ từ API công khai |
| ICPC Nhật Bản | https://fileserv.icpc.jp/domestic2024/contest/all_ja.html#section_A | Đề HTML trong kho thi nội địa. Có bộ đọc ZIP công khai cho năm 2023 và 2024. |

Công cụ chỉ truy cập các đường dẫn được hỗ trợ, kiểm tra robots.txt, không đăng nhập vào OJ và không chạy mã tải về. Khi nguồn từ chối hoặc đổi cấu trúc, hãy xem lỗi của từng bài. Có thể thử lại hoặc cung cấp HTML tĩnh được phép sử dụng cho các nguồn HTML. URL trùng sẽ dẫn đến mục đã có nếu người dùng có quyền. Nội dung hoặc mã bài trùng sẽ chặn tạo nháp.

Bốn nhãn nguồn test gồm **Ví dụ gốc**, **Chính thức**, **Tự sinh** và **Thủ công**. Chỉ bộ test được công khai và tải được mới có thể mang nhãn chính thức từ nguồn. Test bổ sung qua trang duyệt được ghi là thủ công. Mỗi bài cần một ví dụ và ít nhất một đầu vào chấm khác ví dụ. Máy chấm dùng so sánh chuẩn. Bài tương tác, sai số thực, đáp án không duy nhất và checker riêng cần được kiểm tra thủ công. Bộ nhận diện tự động có thể bỏ sót.

- Tối đa 100 test, 16 MiB mỗi tệp vào hoặc ra và 256 MiB dữ liệu test mỗi bài. Gói Polygon tối đa 272 MiB. Vượt ngưỡng sẽ báo lỗi. Ô chạy thử của học viên vẫn giới hạn 16 KiB.
- KTDOJ hỗ trợ 0,1–10 giây và 32–1.024 MiB mỗi test, tùy [cấu hình máy chấm](judge-server.md#giới-hạn-tài-nguyên). Chế độ tự động giữ thời gian lẻ và đưa bài vượt trần sang chờ duyệt.
- `importer` lấy tác vụ từ PostgreSQL. `review-judge` chấm qua socket riêng, tắt mạng, không ghi lịch sử nộp hay điểm học viên. Khi hủy, kết quả trả về muộn bị loại. Lượt chấm đang chạy có thể vẫn chiếm máy đến khi kết thúc.
- Sao lưu cả PostgreSQL và volume `testdata`. Phần lớn dữ liệu test được lưu theo mã SHA-256. Khi xóa hoặc hủy lượt nhập, các tệp còn có thể được phiên bản khác sử dụng. Chưa có cơ chế tự dọn tệp không còn tham chiếu.

## Model sinh văn bản và lượt gọi

1. Trong [Nhập đề và sinh test](http://127.0.0.1:8080/#/imports), dùng tài khoản superuser mở **Model sinh văn bản (Text-out)** và chọn **Đồng bộ Gemini**. Importer thực hiện khi rảnh. Chờ ít nhất một phút giữa hai lần đồng bộ. Nếu có lỗi, danh mục cũ vẫn hiển thị cùng thời điểm cập nhật thành công.
2. Tìm theo ID hoặc lọc **Có gói miễn phí**. Chọn **Chọn** cạnh model, kiểm tra ID rồi **Lưu cấu hình AI**. Nhãn [giá](https://ai.google.dev/gemini-api/docs/pricing) và [chuyển hướng](https://ai.google.dev/gemini-api/docs/deprecations) là thông tin tham khảo ngày 27/12/2026. Bộ lọc chỉ gồm những model đã đối chiếu có gói miễn phí. Dự án thanh toán có thể phát sinh phí. Các tên cũ và bí danh có thể dùng chung hạn mức.
3. Mở [AI Studio](https://aistudio.google.com/rate-limit) và chọn đúng dự án. Bấm **RPD** ở dòng model, nhập giới hạn ngày và số lượt trong ngày chưa được KTDOJ đếm. Ví dụ Google báo đã dùng 5 lượt, KTDOJ đã đếm 2 lượt cùng ngày và cùng ID thì nhập 3 lượt bổ sung. Nếu RPD là 20, hệ thống ước tính còn 15. Để trống RPD nếu chưa rõ. Ước tính chỉ để tham khảo, không chặn yêu cầu.

### Đọc số lượt và trạng thái

- Bộ đếm chung của KTDOJ giới hạn toàn bộ lượt gửi AI, đặt lại lúc 00:00 Việt Nam. Bộ đếm từng ID bắt đầu từ khi triển khai tính năng, tính cả lần gọi lỗi và thử lại. Số lượt bổ sung và bộ đếm từng ID về 0 lúc 00:00 giờ Thái Bình Dương. RPD đã nhập được giữ lại.
- [Google tính hạn mức theo dự án](https://ai.google.dev/gemini-api/docs/rate-limits). [Khóa Gemini không đọc được quota còn lại](https://discuss.ai.google.dev/t/official-way-to-check-own-usage-limits-gemini-subscription-ai-studio-api-key-for-a-read-only-widget/206986). Hoạt động bên ngoài KTDOJ, việc thay đổi dự án, bí danh, lỗi mạng và giới hạn theo phút đều có thể làm số ước tính khác với thực tế. Khi đổi dự án, đồng bộ lại và kiểm tra RPD.
- **Chưa thử** nghĩa là chưa có kết quả ghi nhận trên KTDOJ. **Đã trả JSON** chỉ xác nhận model trả về đối tượng JSON ở lần gọi gần nhất. Mã chuẩn và bộ test vẫn phải được kiểm tra riêng. Lỗi 429 có thể do giới hạn yêu cầu hoặc token theo phút. Nếu Google gửi `Retry-After` dạng số giây, importer chờ hết khoảng này mới cho phép gọi lại model. Không tự chuyển sang model khác.
- Importer đọc [danh mục model](https://ai.google.dev/api/models) khi URL là `https://generativelanguage.googleapis.com/v1beta/openai/chat/completions`. Đồng bộ không gửi đề, không gọi sinh văn bản và không tiêu lượt KTDOJ. Hệ thống chọn model hỗ trợ `generateContent` và đầu ra văn bản. Khi API thiếu loại đầu ra, hệ thống chỉ nhận các dòng Gemini và Gemma sinh văn bản đã biết. Danh sách chịu giới hạn của `IMPORT_AI_ALLOWED_MODELS`. Với nhà cung cấp khác, tiếp tục nhập ID thủ công.

## Đổi model AI và giới hạn lượt gọi

KTDOJ nhận diện tên hiển thị Gemini trong ô nhập và cấu hình mặc định. Ví dụ, `Gemini 4 Hydrogen` được chuyển thành ID [`gemini-4-hydrogen`](https://ai.google.dev/gemini-api/docs/models/gemini-4-hydrogen). Kiểm tra ID hiển thị trên trang trước khi xếp hàng.

Trong [Nhập đề và sinh test](http://127.0.0.1:8080/#/imports), quản trị viên cấp cao mở **Đổi model**. Chọn model đã dùng hoặc **Nhập ID model khác…**, nhập đúng ID theo tài liệu nhà cung cấp rồi chọn **Lưu cấu hình AI**. Chọn **Mặc định từ .env** để dùng lại `IMPORT_AI_MODEL`. KTDOJ lưu lựa chọn chung trong PostgreSQL, không cần khởi động lại. Thao tác lưu không gửi yêu cầu tới dịch vụ AI.

- Các lượt nhập mới dùng model vừa lưu. Đợt quét, bài đã xếp hàng và các bước sửa tự động tiếp tục dùng model đã chọn lúc bắt đầu. Gửi lại từ màn hình duyệt tạo lượt mới.
- **Giới hạn lượt gọi mỗi ngày** tính cho toàn bộ công cụ nhập đề, kể cả gửi thủ công và thử lại. Để trống để giữ mặc định không giới hạn, nhập `0` để tạm dừng. Các lần gọi đã bắt đầu vẫn có thể hoàn tất. Đổi model không đặt lại bộ đếm.
- Hạn mức tính theo ngày Việt Nam, từ 00:00. Mỗi lần chuẩn bị gửi HTTP được tính một lượt, kể cả khi gặp lỗi mạng. Bài bị chặn ở bước AI cần gửi lại sau khi có hạn mức. Vẫn có thể duyệt thủ công và dùng JSON.
- Khi chỉ còn **1 lượt**, mở bài chờ duyệt rồi nhấn **Gửi đề cho AI**. KTDOJ gộp lời giải, mã chuẩn nếu thiếu và test ẩn nếu cần trong một yêu cầu. Nếu đã dùng hết lượt, bạn có thể mở **Trao đổi với AI qua JSON** để sao chép yêu cầu và tự nhập kết quả mà không gọi API qua KTDOJ.
- **Nhập đề tự động** cần tối thiểu 2 lượt khi đã có test chính thức hoặc đủ hai mã giải có sẵn, thường cần 3 lượt và có thể cần thêm 1 lượt tự sửa. Hệ thống kiểm tra số lượt còn lại trước khi bắt đầu xử lý AI từng bài. Nếu thiếu lượt, bài cần duyệt thủ công.
- Hạn mức này không giới hạn số token, số tiền hay việc dùng cùng khóa ở ứng dụng khác. Kiểm tra [gói thanh toán](https://ai.google.dev/gemini-api/docs/billing) và [giá từng model Gemini](https://ai.google.dev/gemini-api/docs/pricing) trước khi dùng. KTDOJ kiểm tra định dạng ID và phạm vi máy chủ cho phép. Tên model hợp lệ vẫn có thể không dùng được với gói của bạn.
- Khi cần giới hạn các model được phép trên máy chủ, đặt `IMPORT_AI_ALLOWED_MODELS` trong `.env` bằng các ID cách nhau bởi dấu phẩy rồi cập nhật `backend` và `importer`. Để trống để cho phép nhập ID mới. Danh sách này được kiểm tra trước từng lần gọi, kể cả tác vụ cũ.

## Bản dịch và test tự sinh

Các mô-đun trong [administration](../backend/apps/administration/) có sẵn bộ sinh xác định cho 30 mã bên dưới và 3 bài VNOJ nêu trên. Các bài CSES và Codeforces trong nhóm này có nội dung tiếng Việt biên soạn sẵn. Những bài khác cần được bổ sung thủ công khi không có dữ liệu thích hợp.

Để dùng API lần đầu, đặt `IMPORT_AI_URL` (đường dẫn HTTPS đầy đủ tương thích Chat Completions), `IMPORT_AI_KEY` và model mặc định `IMPORT_AI_MODEL` trong `.env`, rồi chạy `docker compose up -d backend importer`. Chỉ importer nhận khóa. Có thể [đổi model trên web](#đổi-model-ai-và-giới-hạn-lượt-gọi). Dịch vụ nhận tiêu đề, đề gốc, định dạng vào/ra và tùy bước có thể nhận ví dụ công khai, giới hạn, tên chủ đề và thuật toán. Chỉ bật khi có quyền gửi nội dung và chấp nhận chi phí của nhà cung cấp.

Khi duyệt thủ công, nếu còn ít nhất hai lượt hoặc không giới hạn, importer yêu cầu dịch và viết lời giải trước. Nếu bài chưa có test ẩn, importer lưu tạm lời giải đã qua kiểm tra định dạng và chỉ gửi đề gốc ở bước sinh test. Nếu chỉ còn một lượt và chưa có lời giải, cả hai bước được gộp vào cùng yêu cầu. Mỗi lần đọc phản hồi có thể chờ tới 600 giây. Mỗi lượt gọi, kể cả lần thử lại, có thể phát sinh phí và được tính vào bộ đếm KTDOJ.

### Khi AI trả HTTP 503

HTTP 503 cho biết dịch vụ tạm thời không sẵn sàng. Theo [hướng dẫn của Gemini](https://ai.google.dev/gemini-api/docs/troubleshooting#retry-strategy), nên tăng thời gian chờ giữa các lần thử. KTDOJ đặt lịch theo số yêu cầu đã gửi cho bài, lần lượt khoảng 20, 60 và 180 giây, cộng tối đa 5 giây ngẫu nhiên. Nếu máy chủ yêu cầu đợi lâu hơn qua `Retry-After`, KTDOJ giữ mốc đó. Importer có thể xử lý bài khác trong lúc chờ. Các việc cùng model tuân theo thời gian chờ chung.

- Xem giờ thử lại trên trang nhập đề hoặc chọn **Hủy tác vụ**. Mỗi lần xử lý có tối đa 4 yêu cầu. Nếu thiếu lượt, bài quay về **Chờ duyệt**. Chế độ tự động vẫn yêu cầu đủ các bước kiểm chứng trước khi đăng.
- Trong luồng thủ công, nếu đã lưu tạm lời giải, bấm **Sinh tiếp test** để dùng lại. Có thể đổi model trước khi bấm. Chỉ khi bộ test hợp lệ, KTDOJ mới áp dụng cả lời giải và test vào bản duyệt. Lưu nội dung thủ công hoặc thay bộ test sẽ xóa kết quả tạm. Những lần thất bại từ trước khi có tính năng này không có dữ liệu tạm để dùng lại.
- Lỗi HTTP 429 cần kiểm tra giới hạn theo phút và ngày. Với lỗi mạng hoặc các lỗi 408, 500, 502, 504 không có chỉ dẫn chờ, luồng thủ công thử lại một lần sau 3 giây nếu còn lượt.
- VNOJ `vnoicup26_r2_a` (Cắt số) đã có hai lời giải, mã sai đối chứng và bộ sinh cục bộ. Khi nhập thủ công từ URL có đủ đề và ví dụ, KTDOJ chuyển thẳng sang kiểm chứng, không cần gọi Gemini.

Có thể bật AI ngay khi tạo đợt, chọn **Gửi bài chưa xử lý cho AI** sau khi đợt kết thúc, hoặc mở một bài chờ duyệt và chọn **Gửi đề cho AI**. Khi gửi cả đợt, hệ thống bỏ qua bài đã sửa, đã xử lý AI, đã có kết quả chấm hoặc cần bộ chấm đặc biệt. Nếu chưa có khóa, mở **Trao đổi với AI qua JSON**, sao chép yêu cầu, gửi cho AI bạn chọn rồi dán JSON trả về và nhấn **Áp dụng vào bản duyệt**.

AI đề xuất hướng dẫn giải tiếng Việt, mã chuẩn Python và cặp input/output khi còn thiếu. Mã chuẩn và test ẩn có sẵn được giữ lại. Hướng dẫn giải có thể chỉnh sửa và sẽ hiển thị cho học viên đăng nhập khi bài được công khai. Mã chuẩn chỉ nằm trong trang duyệt. Kiểm tra lại chủ đề, ví dụ, ràng buộc và đáp án trước khi bấm **Lưu và chấm thử**. Việc mã chuẩn đạt AC trên các test cùng nguồn chưa đủ để kết luận đáp án đúng.

## Chấm theo subtask

Trong **Bộ test**, chọn **Điểm theo subtask**. Nhập tên, điểm và số thứ tự test của từng nhóm theo danh sách sau khi lưu. Chẳng hạn với ví dụ #1 và 5 test ẩn, có thể giao test `2-3` cho nhóm 40 điểm và `4-6` cho nhóm 60 điểm. Mỗi test ẩn thuộc đúng một nhóm. Tổng điểm nhóm phải bằng điểm bài. Khi sinh lại test bằng mã Python, hãy phân nhóm sau khi sinh.

Máy chấm duyệt kiểm tra cả ví dụ. Khi học viên nộp bài, ví dụ không tính điểm và mỗi nhóm chỉ nhận điểm khi đúng toàn bộ test trong nhóm. Nếu sai test #5 và đúng những test còn lại, kết quả là PAC 40/100. Bảng thi IOI giữ điểm tốt nhất từng nhóm qua các lượt nộp. ICPC vẫn yêu cầu đúng toàn bộ. Các nhóm độc lập, chưa hỗ trợ phụ thuộc giữa nhóm.

Ba bộ sinh VNOJ tự khai báo điểm subtask gồm `vr_counting_table` (25/20/20/35), `vr_counting_paths` (20/30/50) và `vr_counting_rec3` (25/25/50). Với bài khác, AI có thể đề xuất nhóm nếu đề nêu thang điểm. Đối chiếu các giới hạn từng nhóm với đề gốc. Bài đã công khai có thể sửa trong quản trị Django bằng cách bật điểm thành phần và **Chấm theo subtask**, đặt `batch` và `weight` trên mỗi test ẩn, dùng cùng trọng số cho cả nhóm. Các lượt nộp cũ giữ bộ test của phiên bản đã nộp.

## Lô kiểm tra cục bộ ngày 25/12/2026

| Nguồn | Mã bài | Ví dụ | Tự sinh | AC Python / C++17 |
|---|---|---:|---:|---:|
| VNOJ | vsteps, qbmax, nklineup, nktick, bonus, nkseq, qbschool, v8org, qbstr, qbgame | 11 | 227 | 10 / 10 |
| CSES | 1068, 1083, 1069, 1094, 1617, 1618, 1621, 1643, 1634, 1635 | 10 | 222 | 10 / 10 |
| Codeforces | 4A, 71A, 231A, 158A, 50A, 282A, 263A, 112A, 339A, 281A | 20 | 224 | 10 / 10 |
| **Tổng** | **30 bài** | **41** | **673** | **30 / 30** |

Cả 30 đề được tải theo URL, chưa tạo bản nháp và chưa xuất bản. Không có test chấm chính thức trong lô này. Không gọi dịch vụ AI. Bộ kiểm tra giới hạn lặp lại dữ liệu của bài 1069 thành 100 test, cả hai lời giải đạt AC và mã in sai bị WA ở 100/100 test. Bộ đọc dữ liệu chấm ICPC mới được thử với ZIP mô phỏng.

Kiểm tra lại bằng `docker compose exec -T backend python manage.py test tests.test_crawl tests.test_imports tests.test_sources tests.test_case_storage`. Kiểm thử tự động dùng nguồn và dịch vụ AI giả lập. Dữ liệu thử nghiệm tải trực tiếp nằm trong Docker trên máy demo, không đồng bộ qua Git.
