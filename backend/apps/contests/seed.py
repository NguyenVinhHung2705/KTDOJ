"""Demo fixtures. Re-running the seed must never restart a live clock or replace registrations."""
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from apps.problems.models import Problem

from .models import Announcement, Contest
from .scoring import validate_problems


@transaction.atomic
def seed_contests():
    now = timezone.now().replace(second=0, microsecond=0)
    problems = list(Problem.objects.filter(status="public").order_by("pk"))
    if not problems:
        return
    grouped = sorted(problems, key=lambda p: not any(t.get("batch") for t in p.tests))
    examples = [
        ("Đường đua thuật toán", "ICPC", now - timedelta(hours=1), now + timedelta(hours=23),
         problems[:4], "Thi cá nhân. Mỗi bài giải đúng được một điểm. Bạn có thể đăng ký khi vòng thi đang diễn ra."),
        ("Thử thách từng phần", "IOI", now - timedelta(days=3), now - timedelta(days=3) + timedelta(hours=2),
         grouped[:3], "Luyện kỹ năng tối ưu từng nhóm test. Thi ảo cá nhân trong hai giờ với thang 100 điểm mỗi bài."),
        ("Đồng đội lập trình", "VNOJ", now + timedelta(days=3), now + timedelta(days=3, hours=3),
         problems[-4:], "Đội trưởng đăng ký đội 2–3 người. Đội hình chốt lúc bắt đầu, mỗi thành viên được nộp cho đội."),
    ]
    for title, kind, start, end, selected, rules in examples:
        if Contest.objects.filter(title=title, owner__isnull=True).exists():
            continue
        validate_problems(selected)
        contest = Contest(
            title=title, format=kind, rules=rules, published=True, team_mode=kind == "VNOJ",
            start=start, end=end, freeze=end - timedelta(minutes=30) if kind != "IOI" else None,
            finalized=kind == "IOI", finalized_at=end if kind == "IOI" else None,
            problem_points=100 if kind == "IOI" else None,
        )
        contest.full_clean()
        contest.save()
        contest.problems.set(selected)
        Announcement.objects.create(
            contest=contest, title="Hướng dẫn dự thi",
            text="Vòng thi thử nghiệm dùng các bài luyện tập công khai. Mở bài từ trang này để ghi nhận "
                 "đúng phiên thi. Đồng hồ dựa trên thời gian máy chủ.",
        )
