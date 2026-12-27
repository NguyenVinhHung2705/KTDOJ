# Rà soát điểm, hình thức thi và danh mục

Ngày kiểm tra 27/12/2026. Phạm vi gồm điểm luyện tập, bảng thi chính thức, phòng riêng, thi ảo và cách chọn đề.

## Điểm của từng bài

- Bài chấm theo subtask dùng các test ẩn. Mỗi nhóm có một trọng số. Chỉ cần sai một test trong nhóm thì nhóm đó được 0 điểm. Tổng trọng số các nhóm bằng điểm tối đa của bài.
- Bài cho điểm thành phần tính theo trọng số từng test hoặc nhóm. Các test cùng nhóm dùng điểm thấp nhất, mỗi test độc lập là một nhóm riêng.
- Bài yêu cầu đúng toàn bộ cần một lần nộp đạt AC và đủ điểm. Chạy thử không tính điểm.
- Điểm quy đổi làm tròn đến ba chữ số thập phân. Khi chưa đủ điểm gốc, điểm hiển thị tối đa thấp hơn điểm tuyệt đối 0,001. Ví dụ 99,99/100 trên thang 1 được 0,999 và chưa giành lượt giải đúng đầu tiên.

## Thể thức và xếp hạng

| Thể thức | Cách lấy điểm | Khi bằng điểm |
| --- | --- | --- |
| ICPC | Mỗi bài giải đúng được 1 điểm. | Xét tổng phút tròn đến lúc giải từng bài cộng phạt, rồi mốc giải cuối. Mặc định phạt 20 phút mỗi lượt sai trước khi giải được bài. |
| VNOJ | Lấy lần nộp có điểm cao nhất từng bài. | Xét tổng thời gian hoặc mốc cuối nếu bật LSO, cộng phạt rồi xét mốc cuối. Mặc định phạt 5 phút mỗi lượt hợp lệ trước khi đạt điểm tốt nhất của bài có điểm. |
| IOI | Với bài cho điểm thành phần, lấy điểm cao nhất của từng nhóm qua các lần nộp rồi cộng lại. | Đồng hạng, trừ khi ban tổ chức bật xét tổng thời gian. Không cộng phút phạt. |

Nếu đề hoặc kỳ thi tắt điểm thành phần, hai lần nộp lần lượt đúng hai nửa bộ test vẫn được 0. Bật điểm thành phần ở cả hai nơi thì hai lượt đó có thể đạt trọn điểm IOI. VNOJ giữ điểm của một lượt tốt nhất.

- Lỗi biên dịch không bị phạt thời gian. Lượt chấm đang chờ, lỗi hệ thống hoặc thiếu kết quả cần xử lý trước khi chốt thi.
- Trong giờ đóng băng, bảng công khai giữ kết quả đã công bố trước mốc khóa. Kết quả chấm lại đúng mốc hoặc sau mốc chỉ xuất hiện khi mở bảng. Thi ảo phát lại bảng gốc theo thời gian đã trôi qua và xếp người thi ảo trên bảng mô phỏng riêng.
- Phòng riêng theo lời mời có mục riêng trong lịch sử, không tính Rating. Kết quả thi đội và thi ảo không cộng vào Rating cá nhân.
- Điểm luyện tập PP chỉ tính các lần luyện tập đã chấm trên bài công khai. Lấy kết quả tốt nhất mỗi bài, sắp giảm dần, dùng tối đa 300 bài với trọng số 0,98514 mũ vị trí tính từ 0. Cộng thêm 0,05 cho mỗi bài đã AC khác nhau.

## Tìm bài và cuộc thi

Trong **Bài tập**, lọc theo chủ đề, độ khó và **Bộ lọc → Cách chấm điểm**. Số bên cạnh chủ đề là số bài công khai của chủ đề đó trong kho. Tìm kiếm ở kho bài và hộp chọn đề phòng riêng đều nhận tên chủ đề không dấu.

Trong **Cuộc thi**, dùng **Thể thức** để chọn quy tắc tính điểm. Dùng **Hình thức thi** để lọc cá nhân, đội hoặc các kỳ đã mở thi ảo. **Lịch sử thi → Phòng riêng** tách các phòng theo lời mời khỏi thi chính thức.

## Kiểm tra lại

Các ca về điểm, đóng băng, lịch sử và dữ liệu kho bài nằm trong [test_contests.py](../../backend/tests/test_contests.py), [test_private_contests.py](../../backend/tests/test_private_contests.py) và [test_browser_api.py](../../backend/tests/test_browser_api.py). Các kiểm thử trình duyệt dùng dữ liệu mô phỏng cho thao tác tham gia và tạo phòng.

```powershell
node frontend/test-catalog.mjs
node frontend/test-navigation.mjs
node frontend/test-private.mjs
node frontend/test-virtual.mjs
```

Đợt rà soát không ghi lại điểm đã lưu, chấm lại hàng loạt hay xây dựng lại lịch sử Rating. Bảng tính động dùng quy tắc mới khi tải lại.
