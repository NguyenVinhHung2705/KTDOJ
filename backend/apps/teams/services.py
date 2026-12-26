from django.utils import timezone

from apps.contests.models import Contest, Entry
from common.api import fail

from .models import Team

MIN_PLAYERS = 2
MAX_PLAYERS = 3


def locked_team(team_id):
    if type(team_id) is not int or not 0 < team_id < 2**63:
        fail("Mã đội không hợp lệ.")
    team = Team.objects.select_for_update().filter(pk=team_id).first()
    if not team:
        fail("Không tìm thấy đội.", 404)
    return team


def validate_roster(contest, team, members):
    if not MIN_PLAYERS <= len(members) <= MAX_PLAYERS or team.owner_id not in members:
        fail(f"Đội dự thi cần {MIN_PLAYERS}–{MAX_PLAYERS} người, bao gồm đội trưởng.")
    if team.members.filter(is_active=False).exists():
        fail("Đội có thành viên không hoạt động.")
    # All registration and roster writes take the team lock before this contest lock.
    if contest.entries.filter(virtual=False, rejected=False, participants__in=members).exclude(team=team).exists():
        fail("Một thành viên đã đăng ký với đội khác trong kỳ thi này.", 409)


def synchronize_roster(team, transfer=False):
    """Reflect changes in upcoming registrations. From the start onward the copy is immutable."""
    registrations = Entry.objects.filter(team=team, virtual=False, rejected=False)
    contests = Contest.objects.select_for_update().filter(
        pk__in=registrations.values("contest_id"), cancellation_reason="", end__gt=timezone.now(),
    ).order_by("pk")
    for contest in contests:
        entry = registrations.filter(contest=contest).first()
        now = timezone.now()
        if not entry or now >= contest.end:
            continue
        if now >= contest.start or transfer or (entry.accepted and not contest.auto_accept):
            fail(f"Đội đang bị khóa theo đăng ký tại {contest.title}.", 409)
        members = list(team.members.values_list("pk", flat=True))
        validate_roster(contest, team, members)
        entry.participants.set(members)
        entry.name = team.name
        entry.save(update_fields=["name"])
