from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.administration.models import Audit
from apps.submissions.models import Submission
from apps.teams.services import locked_team, validate_roster
from common.api import fail

from .models import Contest, Entry
from .scoring import standings, validate_problems


def scoreboard(contest):
    """Public official standings for rankings. Virtual sessions are always excluded."""
    return standings(contest)["rows"]


def contest_by_id(contest_id, *, lock=False, viewer=None):
    if type(contest_id) is not int or not 0 < contest_id < 2**63:
        fail("Mã cuộc thi không hợp lệ.", 404)
    contests = Contest.objects.filter(published=True)
    if lock:
        contests = contests.select_for_update()
    contest = contests.filter(pk=contest_id).first()
    if contest and contest.owner_id:
        if not viewer or not viewer.is_authenticated or (
                viewer.pk != contest.owner_id and not contest.entries.filter(user=viewer, accepted=True).exists()):
            fail("Không tìm thấy cuộc thi.", 404)
    if not contest:
        fail("Không tìm thấy cuộc thi.", 404)
    return contest


def register_entry(user, contest_id, team_id=None, *, virtual=False):
    # The API transaction contains both roster validation and the unique entry write.
    team = locked_team(team_id) if team_id is not None else None
    if team and team.owner_id != user.pk:
        fail("Chỉ đội trưởng được đăng ký đội.", 403)
    contest = contest_by_id(contest_id, lock=True)
    now = timezone.now()
    if contest.cancellation_reason:
        fail("Kỳ thi đã bị hủy.", 409)
    if bool(team) != (contest.team_mode and not virtual):
        fail("Hình thức đăng ký không phù hợp.")
    entries = contest.entries.filter(virtual=virtual)
    existing = entries.filter(team=team).first() if team else entries.filter(user=user).first()
    if existing:
        if team and not existing.participants.filter(pk=user.pk).exists():
            fail("Bạn không thuộc đội hình đăng ký này.", 403)
        return existing
    if virtual:
        if not contest.allow_virtual or now < contest.end:
            fail("Kỳ thi chưa mở thi ảo.", 409)
    elif now >= contest.closes:
        fail("Đã hết hạn đăng ký.", 409)
    members = [user.pk]
    if team:
        members = list(team.members.values_list("pk", flat=True))
        validate_roster(contest, team, members)
    validate_problems(list(contest.problems.all()))
    return create_entry(contest, user, members, team=team, virtual=virtual, now=now)


def create_entry(contest, user, members, *, team=None, virtual=False, now=None):
    entry = contest.entries.create(
        user=user, team=team, name=team.name if team else user.username,
        accepted=virtual or contest.auto_accept, virtual=virtual, started=now if virtual else contest.start,
    )
    entry.participants.set(members)
    return entry


def authorize_entry(user, entry_id: int, problem, now, *, preview=False):
    """Called within the submit transaction. The entry lock serializes submission limits."""
    if not user.is_authenticated or not user.is_active or type(entry_id) is not int or not 0 < entry_id < 2**63:
        fail("Không có quyền nộp bài thi.", 403)
    entry = Entry.objects.select_related("contest").select_for_update(of=("self",)).filter(
        pk=entry_id, accepted=True, contest__published=True, contest__cancellation_reason="",
    ).first()
    if not entry or (entry.team_id is None and entry.user_id != user.pk):
        fail("Đăng ký không hợp lệ hoặc chưa được chấp nhận.", 403)
    if entry.team_id and not entry.participants.filter(pk=user.pk).exists():
        fail("Bạn không thuộc đội hình dự thi.", 403)
    if not entry.begins <= now < entry.deadline:
        fail("Ngoài thời gian nhận bài thi.", 409)
    if not entry.contest.problems.filter(pk=problem.pk, status="public").exists():
        fail("Bài không thuộc bộ đề đang mở.", 403)
    limit = entry.contest.submission_limit
    if not preview and limit and Submission.objects.filter(entry=entry, problem=problem, preview=False).count() >= limit:
        fail("Đã hết lượt nộp cho bài này.", 409)
    return entry


@transaction.atomic
def finalize_contest(contest_id, actor):
    contest = Contest.objects.select_for_update().get(pk=contest_id)
    now = timezone.now()
    if contest.finalized:
        return False
    if not contest.published or contest.cancellation_reason or now < contest.end:
        raise ValidationError("Chỉ chốt kỳ thi công khai đã kết thúc và chưa bị hủy.")
    official = contest.entries.select_for_update().filter(virtual=False)
    if any(not entry.accepted and not entry.rejected for entry in official):
        raise ValidationError("Còn đăng ký chưa được xử lý.")
    if standings(contest, now)["pending"]:
        raise ValidationError("Còn lượt chấm đang xử lý, lỗi, bị hủy hoặc test bị bỏ qua.")
    contest.finalized = True
    contest.finalized_at = now
    contest.save(update_fields=("finalized", "finalized_at"))
    Audit.objects.create(actor=actor, action="contest.finalize", target=f"contest:{contest.pk}")
    return True
