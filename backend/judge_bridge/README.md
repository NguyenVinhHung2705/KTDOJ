# Judge Bridge

Bản thử lắng nghe kết nối TCP từ VNOI Judge Server trên loopback. [Hướng dẫn chạy và kết quả A + B](../../docs/judge-server.md) nằm trong tài liệu dự án.

- [protocol.py](protocol.py) đọc đủ khung TCP, kiểm tra độ dài, giải nén zlib, đọc JSON UTF-8 và xác thực máy chấm phiên bản 1.
- [attempt.py](attempt.py) kiểm tra mã lượt, trạng thái, thứ tự test và điểm. [grading.py](../apps/submissions/grading.py) tổng hợp test độc lập và nhóm. [scoring.py](../apps/contests/scoring.py) tính điểm theo từng thể thức.

[Lệnh bridge](../apps/submissions/management/commands/bridge.py) nhận việc từ PostgreSQL và giao cho [worker](../../infrastructure/judge/worker.py) qua Unix socket.

Từ thư mục gốc, chạy `uv run --directory backend --locked python -m unittest tests.test_judge_bridge -v` để kiểm tra giao thức mà không cần khởi động máy chấm.
