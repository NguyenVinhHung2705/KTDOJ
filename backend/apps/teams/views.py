from django.contrib.auth.models import User
from django.db.models import Prefetch
from django.utils import timezone

from apps.administration.models import Audit
from apps.contests.models import Entry
from common.api import endpoint, fail, text

from .models import Team
from .services import MAX_PLAYERS, locked_team, synchronize_roster


def team_name(data, current=None):
    name = " ".join(text(data, "name", 64).split())
    if len(name) < 2 or any(ord(ch) < 32 for ch in name):
        fail("Tên đội cần từ 2 đến 64 ký tự.")
    if Team.objects.filter(name__iexact=name).exclude(pk=current).exists():
        fail("Tên đội đã được sử dụng.", 409)
    return name


def person(user):
    return {"id": user.pk, "username": user.username}


def audit(user, action, team, target=None):
    item = f"team:{team.pk}"
    if target:
        item += f"/user:{target.pk}"
    Audit.objects.create(actor=user, action=f"team.{action}", target=item)


@endpoint(["GET", "POST"])
def teams(request):
    user = request.user
    if request.method == "POST":
        team = Team.objects.create(name=team_name(request.data), owner=user)
        team.members.add(user)
        audit(user, "create", team)
        return {"id": team.pk}

    now = timezone.now()
    upcoming = Entry.objects.filter(
        rejected=False, virtual=False, contest__cancellation_reason="", contest__end__gt=now,
    ).select_related("contest").order_by("contest__start")
    items = []
    for team in user.teams.order_by("name").prefetch_related(
        "members", "invitations", Prefetch("entry_set", queryset=upcoming, to_attr="registrations")
    ):
        items.append({
            "id": team.pk, "name": team.name, "owner": team.owner_id,
            "members": [person(m) for m in team.members.all()],
            "invitations": [person(m) for m in team.invitations.all()] if team.owner_id == user.pk else [],
            "locked": any(e.contest.start <= now or (e.accepted and not e.contest.auto_accept)
                          for e in team.registrations),
            "contests": [{"id": e.contest_id, "title": e.contest.title} for e in team.registrations],
        })
    return {
        "teams": items,
        "invites": [{"id": t.pk, "name": t.name, "owner": t.owner.username}
                    for t in user.invitations.select_related("owner").order_by("name")],
        "limit": MAX_PLAYERS,
    }


@endpoint(["POST"])
def update_team(request, team_id):
    data, user = request.data, request.user
    team = locked_team(team_id)
    action = text(data, "action", 16)
    owner = team.owner_id == user.pk
    if action not in ("accept", "decline", "leave") and not owner:
        fail("Chỉ đội trưởng được thực hiện thao tác này.", 403)

    target = user
    if action in ("invite", "revoke", "remove", "transfer"):
        username = text(data, "username", 150)
        target = User.objects.filter(username=username).first()
        if not target or (action in ("invite", "transfer") and not target.is_active):
            fail("Không tìm thấy tài khoản phù hợp.", 404)
        if target.pk == team.owner_id:
            fail("Không thể chọn đội trưởng.")
    if action == "invite":
        if team.members.filter(pk=target.pk).exists():
            fail("Người này đã là thành viên.")
        if team.invitations.filter(pk=target.pk).exists():
            return {"id": team.pk}
        if team.members.count() >= MAX_PLAYERS:
            fail("Đội đã đủ thành viên.", 409)
        team.invitations.add(target)
    elif action in ("decline", "revoke"):
        if not team.invitations.filter(pk=target.pk).exists():
            return {"id": team.pk}
        team.invitations.remove(target)
    elif action == "accept":
        if team.members.filter(pk=user.pk).exists():
            return {"id": team.pk}
        if not team.invitations.filter(pk=user.pk).exists():
            fail("Bạn không có lời mời còn hiệu lực.", 403)
        if team.members.count() >= MAX_PLAYERS:
            fail("Đội đã đủ thành viên.", 409)
        team.invitations.remove(user)
        team.members.add(user)
        synchronize_roster(team)
    elif action in ("leave", "remove"):
        if target.pk == team.owner_id:
            fail("Hãy chuyển quyền đội trưởng trước khi rời đội.")
        if data.get("confirm") is not True:
            fail("Cần xác nhận thay đổi thành viên.")
        if not team.members.filter(pk=target.pk).exists():
            return {"id": team.pk}
        team.members.remove(target)
        synchronize_roster(team)
    elif action == "transfer":
        if data.get("confirm") is not True or not team.members.filter(pk=target.pk).exists():
            fail("Cần xác nhận chuyển quyền cho một thành viên trong đội.")
        synchronize_roster(team, transfer=True)
        team.owner = target
        team.save(update_fields=["owner"])
    elif action == "rename":
        team.name = team_name(data, team.pk)
        team.save(update_fields=["name"])
        synchronize_roster(team)
    else:
        fail("Thao tác đội không hợp lệ.")
    audit(user, action, team, target)
    return {"id": team.pk}
