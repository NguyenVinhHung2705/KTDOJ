# Skill dùng chung của KTDOJ

Thư mục này chứa 19 skill đã cài từ [Anthropic Skills](https://github.com/anthropics/skills), kèm tài nguyên và các tệp giấy phép đi cùng bản đã tải. Codex có thể đọc chúng từ bản checkout của dự án theo [quy ước thư mục skill](https://developers.openai.com/codex/skills/).

## Dùng trên Codex Cloud

Mở tác vụ mới với nhánh chứa thư mục này. Có thể gọi trong yêu cầu bằng tên skill, chẳng hạn `$frontend-design` để chỉnh giao diện hoặc `$webapp-testing` để kiểm tra bằng trình duyệt. Hai skill này cũng được nhắc trong [hướng dẫn frontend](../../frontend/AGENTS.md).

Các skill có `allow_implicit_invocation: false` trong `agents/openai.yaml` cần được gọi đích danh. Năm skill có tiền tố `anthropic-` để phân biệt với các skill cùng chức năng cài sẵn trong Codex.

| Nhóm | Tên gọi |
| --- | --- |
| Giao diện và kiểm thử | `frontend-design`, `webapp-testing`, `web-artifacts-builder`, `theme-factory` |
| Thiết kế | `algorithmic-art`, `canvas-design`, `brand-guidelines`, `slack-gif-creator` |
| Tài liệu | `doc-coauthoring`, `anthropic-docx`, `anthropic-pdf`, `anthropic-pptx`, `anthropic-xlsx` |
| Tích hợp và tạo skill | `claude-api`, `mcp-builder`, `anthropic-skill-creator` |
| Hướng dẫn và giao tiếp | `academy-guide`, `discernment-nudge`, `internal-comms` |

Mỗi thư mục con có `SKILL.md` riêng. Các script dùng đường dẫn tương đối cần chạy từ thư mục skill tương ứng. Một số thao tác cần công cụ bổ sung như Playwright, trình duyệt, Node.js hoặc LibreOffice trong môi trường chạy. Chỉ cấu hình khóa dịch vụ trong phần bí mật của môi trường khi cần.
