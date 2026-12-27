"""Vietnamese labels used only in the management interface."""
from django.contrib import admin


LABELS = {
    "id": "ID", "name": "Tên", "code": "Mã bài", "title": "Tiêu đề", "topic": "Chủ đề",
    "difficulty": "Độ khó", "points": "Điểm", "status": "Trạng thái", "version": "Phiên bản",
    "updated": "Cập nhật", "author": "Tác giả", "statement": "Đề bài", "input_format": "Dữ liệu vào",
    "output_format": "Kết quả ra", "source": "Nguồn", "hint": "Gợi ý", "solution": "Lời giải",
    "tests": "Bộ test (JSON)", "partial": "Cho điểm thành phần", "seconds": "Thời gian (giây)",
    "memory": "Bộ nhớ (MiB)", "description": "Mô tả", "prerequisite": "Chủ đề tiên quyết",
    "problem": "Bài tập", "created": "Ngày tạo", "subject": "Tiêu đề", "body": "Nội dung",
    "state": "Trạng thái", "feedback": "Phản hồi", "text": "Nội dung", "hidden": "Ẩn",
    "user": "Tài khoản", "language": "Ngôn ngữ", "preview": "Chạy thử", "current_id": "Lượt chấm",
    "submission_id": "Bài nộp", "submission": "Bài nộp", "started": "Bắt đầu", "finished": "Kết thúc",
    "worker": "Tiến trình", "expires": "Hết hạn", "retries": "Số lần thử lại", "verdict": "Kết quả",
    "last_seen": "Kết nối gần nhất", "enabled": "Đang bật", "actor": "Người thực hiện",
    "action": "Thao tác", "target": "Đối tượng", "contest": "Cuộc thi", "format": "Thể thức",
    "start": "Bắt đầu", "end": "Kết thúc", "rules": "Thể lệ", "freeze": "Đóng băng bảng điểm",
    "registration_close": "Hạn đăng ký", "team_mode": "Thi theo đội", "published": "Công bố",
    "problems": "Bài thi", "auto_accept": "Tự động duyệt đăng ký", "rated": "Tính rating",
    "allow_virtual": "Cho phép thi ảo", "submission_limit": "Giới hạn lượt nộp",
    "penalty_minutes": "Phút phạt", "problem_points": "Điểm mỗi bài", "ioi_time": "Xét thời gian IOI",
    "finalized": "Đã chốt", "finalized_at": "Thời điểm chốt", "cancellation_reason": "Lý do hủy",
    "cancellation_request": "Yêu cầu hủy", "participants_only": "Chỉ thí sinh", "revisions": "Lịch sử sửa",
    "participants": "Thành viên", "accepted": "Đã duyệt", "rejected": "Đã loại", "virtual": "Thi ảo",
    "team": "Đội", "decision_reason": "Lý do xử lý", "owner": "Chủ đội", "members": "Thành viên",
    "invitations": "Lời mời", "algorithm": "Thuật toán", "published_at": "Ngày công bố",
    "model_version": "Phiên bản", "curriculum": "Chương trình", "rating_floor": "Rating tối thiểu",
    "rating_ceiling": "Rating tối đa", "excluded": "Loại khỏi rating", "disqualified": "Truất quyền thi",
    "rate_all": "Tính cho mọi thí sinh", "rate_disqualified": "Tính cả thí sinh bị truất quyền",
}


class ManagedAdmin(admin.ModelAdmin):
    list_per_page = 50

    def get_form(self, request, obj=None, **kwargs):
        kwargs.setdefault("labels", LABELS)
        return super().get_form(request, obj, **kwargs)
