# Kiến trúc KTDOJ

Ngày thống nhất 23/12/2026

KTDOJ dùng một kho Git cho giao diện, backend, cấu hình triển khai và tài liệu. Backend là một ứng dụng Django gồm các mô-đun nghiệp vụ (Modular Monolith), dùng chung PostgreSQL. Judge Bridge chạy thành tiến trình riêng. Máy chấm dùng bản fork của [VNOI Judge Server](https://github.com/VNOI-Admin/judge-server) và giao tiếp qua TCP nội bộ trong container `judge`. `bridge` truyền dữ liệu đến container này qua Unix socket.

## Cấu trúc bản demo

| Thư mục | Nội dung |
|---|---|
| `frontend/src` | Màn hình React trong `features`, định tuyến tại `main.tsx`, kết nối API trong `api` |
| `backend` | Cấu hình Django, mô-đun nghiệp vụ, giao thức Judge Bridge và kiểm thử |
| `judge-server` | Git submodule chứa bản fork máy chấm |
| `infrastructure` | Dockerfile, Nginx và tiến trình nhận bài trong container máy chấm |
| `scripts` | Khởi tạo biến môi trường và tài khoản quản trị đầu tiên |

## Phân chia nghiệp vụ

Bảy phân hệ trong [đặc tả chức năng](../Danh_sach_chuc_nang.md) được tổ chức thành 10 Django app. Mỗi app quản lý dữ liệu và quy tắc của mình. Giao diện quản trị sử dụng các quy tắc đó khi xử lý yêu cầu của người có quyền.

| Phân hệ | Ca sử dụng | Thư mục trong `backend/apps/` | Trách nhiệm |
|---|---:|---|---|
| Tài khoản | 7 | `accounts` | Hồ sơ, xác thực, phiên và quyền truy cập |
| Luyện tập | 15 | `problems`, `submissions`, `discussions` | Đề và bộ kiểm thử, bài nộp và lượt chấm, thảo luận |
| Thi đấu | 10 | `contests`, `teams` | Điều lệ, phiên thi, điểm thi, đội và đội hình đã chốt |
| Trực quan hóa | 6 | `visualization` | Mô phỏng, quản lý phiên và bản ghi thực thi |
| Lộ trình cá nhân | 6 | `learning` | Đánh giá, tiên quyết, tiến độ, mức thành thạo và đề xuất |
| Thành tích | 7 | `rankings` | Rating cá nhân, điểm luyện tập, thống kê và lịch sử |
| Quản trị | 19 | `administration` | Quản lý theo phân quyền, điều phối chấm lại, giám sát và nhật ký |

## Luồng xử lý

```mermaid
flowchart LR
    Browser["Trình duyệt"] --> Nginx
    Nginx -->|Giao diện| UI["React + TypeScript"]
    Nginx -->|REST API| API["Django REST Framework"]
    API <--> DB[(PostgreSQL)]
    DB <-->|Hàng đợi và kết quả| Bridge["Judge Bridge"]
    Bridge <-->|Unix socket| Worker["Worker"]
    DB <-->|Hàng đợi nhập đề| Importer["Importer"]
    Importer <-->|Socket riêng| Review["Máy chấm kiểm chứng"]
    Importer --> Data["Kho test"]
    Data -->|Chỉ đọc| Review
    Data -->|Chỉ đọc| Worker
    Worker <-->|TCP loopback| Judge["VNOI Judge Server"]
    Judge --> Sandbox["Môi trường chấm cách ly"]
    API <-->|Yêu cầu và bản ghi| Trace["Python, C++17 và C Mini trong Django"]
```

**Nộp và chấm bài**

1. Backend kiểm tra quyền, ngữ cảnh và hạn nộp. Backend lưu bài, tạo lượt chấm và trả mã tra cứu để người dùng theo dõi kết quả.
2. Judge Bridge xác thực máy chấm và giao việc. Máy chấm biên dịch, thực thi và kiểm tra đầu ra trong môi trường cách ly.
3. Backend đối chiếu lượt chấm, phiên bản cấu hình và quyền xử lý trước khi nhận kết quả. Khi chấm lại, hệ thống giữ kết quả cũ cho đến khi các số liệu phụ thuộc đã được tính lại nhất quán.

**Trực quan hóa và học tập**

Mô-đun `visualization` diễn giải [một phần cú pháp Python, C++17 và C](../backend/apps/visualization/README.md) trong Django, ghi lại từng bước và các ô mảng được truy cập. Giao diện dùng bản ghi để phát lại, lùi bước và dừng tại breakpoint. Mô-đun `learning` dùng kết quả chấm hiện hành để tính tiến độ. Người học quyết định có áp dụng kế hoạch mới hay không.

## Ranh giới triển khai

Submodule `judge-server/` ghim [commit 23759617](https://github.com/NguyenVinhHung2705/judge-server/commit/2375961747a412db42e63dc13a8010ba4df68e29) của bản fork KTDOJ. Xem [luồng chấm bài và giao thức](judge-server.md). Mỗi bài nộp gắn với một phiên bản bộ kiểm thử. Mỗi lần chạy có mã riêng, mã phiên xử lý và hạn trả kết quả. Xem thêm [cấu hình demo](demo.md).

Theo [PRD](../PRD-KTDOJ.md) và đặc tả, các nội dung còn chờ xác nhận gồm môi trường chạy, giới hạn tài nguyên và phương án phục hồi (C-02, C-10), mô hình cá nhân hóa (C-07), ngôn ngữ, kiểu dữ liệu và cách ghi lại từng bước thực thi (C-08).
