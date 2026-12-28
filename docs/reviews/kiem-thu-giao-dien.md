# Kiểm thử giao diện KTDOJ

Đợt rà soát ngày 27/12/2026 tập trung vào các luồng trên web Docker cục bộ. Các phép thử trình duyệt dùng Playwright với Microsoft Edge ở chế độ headless. Kiểm thử ở kích thước điện thoại mô phỏng chiều rộng màn hình bằng trình duyệt trên máy tính.

## Phạm vi

| Luồng | Nội dung kiểm tra |
| --- | --- |
| Điều hướng | Mở 11 trang ở độ rộng 320, 390, 768, 1024 và 1366 px. Theo dõi lỗi JavaScript, phản hồi HTTP 5xx, nội dung tràn màn hình và thao tác menu bằng bàn phím. |
| Kho bài | Lọc bài chưa AC, chọn ngẫu nhiên, sắp xếp trên màn hình hẹp, giữ nguyên danh sách đã chọn khi xóa bộ lọc, nhập dấu gạch chéo vào tên danh sách, quay lại đúng trang và đổi người dùng. |
| Xếp hạng | Kiểm tra độ rộng bảng, hiển thị điểm PP, tìm và xóa tìm kiếm. Đối chiếu bảng người dùng, hồ sơ và các tình huống đồng hạng. |
| Bài tập và cuộc thi | Thử editor, snippet, chọn chuẩn C++, bản nháp, chạy thử, nộp bài, chuyển tab và bố cục. Kiểm tra thi riêng, thi ảo, bảng điểm và bộ lọc danh sách cuộc thi. |
| Chia sẻ | Giữ bản nháp khi tìm kiếm, đọc PDF, thu phóng, đổi trang, đọc văn bản và tải tệp bằng nút riêng. |
| Quản trị | Điều hướng, biểu mẫu, danh sách model, cấu hình hạn mức, quyền nhập đề và kiểm chứng tự động bằng AI mô phỏng. |
| Tài khoản | Kiểm tra đăng nhập bằng tài khoản demo, đăng xuất giữa nhiều tab, gia hạn khi mở trang và hết hạn khi đóng trình duyệt. |

## Chạy lại trên Windows

Dùng PowerShell ở thư mục gốc sau khi chuẩn bị môi trường theo [README](../../README.md). Kiểm tra đúng dự án Docker cục bộ và mở được [KTDOJ](http://127.0.0.1:8080/). Bộ thử trình duyệt dùng bản web đang phục vụ ở cổng 8080. Lệnh build frontend chỉ tạo thư mục `frontend/dist`.

```powershell
npm.cmd --prefix frontend run build
docker compose up -d --build --no-deps --wait web
node frontend/test-navigation.mjs --screenshots
node frontend/test-catalog.mjs
```

Tham số `--screenshots` lưu ảnh kiểm tra 390 px và 1366 px vào thư mục tạm của Windows với tiền tố `kt-ui-`. Các ảnh có thể chứa thông tin hồ sơ công khai trên máy cục bộ.

Chạy toàn bộ bộ thử giao diện theo thứ tự. Tệp `.env.demo` cần có tài khoản thử nghiệm hợp lệ cho `test-session.mjs`. Chế độ `--full` kiểm tra thêm mốc 296 và 303 giây, tab chạy nền và đăng xuất sau khi đổi tab.

```powershell
Get-ChildItem frontend/test-*.mjs | ForEach-Object {
  node $_.FullName
  if ($LASTEXITCODE -ne 0) { throw "Lỗi tại $($_.Name)" }
}
node frontend/test-session.mjs --full
```

Các phép thử máy chấm dùng cơ sở dữ liệu thử và socket của máy chấm đang hoạt động. Chạy lần lượt khi hàng đợi trống. Tránh chạy đồng thời với `test-manage.mjs` vì cùng tạo cơ sở dữ liệu thử Django.

```powershell
docker compose run --rm --no-deps -T backend python manage.py makemigrations --check --dry-run
docker compose run --rm --no-deps -T backend python manage.py test tests --noinput
docker compose run --rm --no-deps -T bridge python manage.py test tests.check_languages --noinput
docker compose run --rm --no-deps -T -e IMPORT_AI_KEY= importer python manage.py test tests.check_automatic --noinput
```

Các bộ thử dùng dữ liệu mô phỏng cho thao tác ghi của quản trị viên, gửi bài thi trên trình duyệt, email và sinh nội dung AI. Các phép thử này không xác nhận khả năng gửi email thật, quota Gemini, tải đồng thời cao hoặc khả năng tương thích Safari trên iPhone.
