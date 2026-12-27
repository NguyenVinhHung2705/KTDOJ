"""Individual, unlisted contests. All mutating endpoints run in endpoint's transaction."""
import secrets
from datetime import timedelta

from django.conf import settings
from django.db.models import Count, Q
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.problems.models import Problem
from common.api import endpoint, fail, text

from .models import Contest
from .scoring import validate_problems
from .services import create_entry


def owned(request, contest_id):
    if not 0 < contest_id < 2**63:
        fail("Không tìm thấy phòng.", 404)
    room = Contest.objects.select_for_update().filter(pk=contest_id, owner=request.user).first()
    if not room:
        fail("Không tìm thấy phòng.", 404)
    if room.cancellation_reason or (room.published and timezone.now() >= room.end):
        fail("Cuộc thi đã đóng.", 409)
    return room


def invite_url(room):
    return f"{settings.PUBLIC_URL}/#/invite/{room.invite_code}" if room.invite_code else ""


def controls(room, now):
    active = not room.cancellation_reason and now < room.end
    return {
        "url": invite_url(room) if active else "",
        "members": list(room.entries.filter(accepted=True).order_by("pk").values("id", "name")),
    }


def config(room):
    return {
        "id": room.pk, "published": room.published, "title": room.title, "rules": room.rules,
        "format": room.format, "problem_ids": room.problem_order,
        "start": room.start if room.published or room.start > timezone.now() else None,
        "duration": (room.end - room.start) // timedelta(minutes=1),
        "freeze_minutes": (room.end - room.freeze) // timedelta(minutes=1) if room.freeze else 0,
        "participate": room.entries.filter(user_id=room.owner_id, accepted=True).exists(),
    }


def save_room(room, data):
    publish = data.get("publish", room.published)
    if type(publish) is not bool or (room.published and not publish):
        fail("Không thể chuyển phòng đã mở về bản nháp.")
    ids = data.get("problem_ids", room.problem_order)
    if (not isinstance(ids, list) or len(ids) > 26 or any(type(pk) is not int or not 0 < pk < 2**63 for pk in ids)
            or len(set(ids)) != len(ids)):
        fail("Chọn tối đa 26 bài khác nhau.")
    problems = list(Problem.objects.filter(pk__in=ids, status="public").order_by("pk"))
    if len(problems) != len(ids):
        fail("Có bài không còn công khai. Hãy chọn lại bộ đề.")
    if publish:
        validate_problems(problems)
    room.title = text(data, "title", 180)
    room.rules = text(data, "rules", 5000, required=False)
    room.format = data.get("format", "ICPC")
    if room.format not in ("ICPC", "IOI", "VNOJ"):
        fail("Thể thức không hợp lệ.")
    duration = data.get("duration", 120)
    freeze = data.get("freeze_minutes", 0)
    participate = data.get("participate", False)
    if type(duration) is not int or not 5 <= duration <= 1440:
        fail("Thời lượng phải từ 5 đến 1440 phút.")
    if type(freeze) is not int or not 0 <= freeze < duration:
        fail("Số phút đóng băng phải nhỏ hơn thời lượng thi.")
    if type(participate) is not bool:
        fail("Lựa chọn tham gia không hợp lệ.")
    now = timezone.now()
    if room.published and now >= room.start:
        fail("Đã bắt đầu thi, không thể sửa phòng.", 409)
    try:
        start = parse_datetime(data["start"]) if data.get("start") is not None else now
        if not start or timezone.is_naive(start) or (publish and start < now) or not 2000 <= start.year <= 9998:
            raise ValueError
        room.start = start
        room.end = start + timedelta(minutes=duration)
    except (TypeError, ValueError, OverflowError):
        fail("Chọn thời điểm trong tương lai hoặc chọn bắt đầu ngay.")
    room.freeze = room.end - timedelta(minutes=freeze) if freeze else None
    room.problem_order = ids
    room.published = publish
    if publish and not room.invite_code:
        room.invite_code = secrets.token_urlsafe(32)
    room.save()
    room.problems.set(problems)
    room.entries.update(started=room.start)
    host = room.entries.filter(user_id=room.owner_id)
    if participate and not host.exists():
        create_entry(room, room.owner, [room.owner_id])
    elif not participate:
        host.delete()  # Before start only. A host can switch back to spectating.
    return config(room)


@endpoint(["POST"])
def create(request):
    return save_room(Contest(owner=request.user, allow_virtual=False), request.data)


@endpoint(["GET", "PATCH"])
def edit(request, contest_id):
    room = owned(request, contest_id)
    if room.published and timezone.now() >= room.start:
        fail("Đã bắt đầu thi, không thể sửa phòng.", 409)
    if request.method == "GET":
        return config(room)
    previous = config(room)
    if previous["start"]:
        previous["start"] = room.start.isoformat()
    return save_room(room, {**previous, **request.data})


@endpoint()
def mine(request):
    now = timezone.now()
    rooms = Contest.objects.filter(owner__isnull=False).filter(
        Q(owner=request.user) | Q(published=True, entries__user=request.user, entries__accepted=True)
    ).distinct()
    rooms = Contest.objects.filter(pk__in=rooms.values("pk")).annotate(
        joined=Count("entries", filter=Q(entries__accepted=True)),
    ).order_by("-pk")
    return {"items": [{
        "id": c.pk, "title": c.title, "format": c.format, "owner": c.owner_id == request.user.pk,
        "start": c.start, "end": c.end, "count": len(c.problem_order), "joined": c.joined,
        "status": "draft" if not c.published else "cancelled" if c.cancellation_reason else
                  "upcoming" if now < c.start else "live" if now < c.end else "ended",
    } for c in rooms]}


def invited(request, *, lock=False):
    token = text(request.data, "token", 64)
    qs = Contest.objects.filter(owner__isnull=False, published=True, invite_code=token, cancellation_reason="")
    room = (qs.select_for_update() if lock else qs).first()
    if not room or timezone.now() >= room.end:
        fail("Liên kết mời đã hết hạn hoặc không còn hiệu lực.", 404)
    entry = room.entries.filter(user=request.user).first()
    if entry and not entry.accepted:
        fail("Bạn không còn quyền tham gia phòng này.", 403)
    return room, entry


@endpoint(["POST"])
def preview(request):
    room, entry = invited(request)
    return {"id": room.pk, "title": room.title, "rules": room.rules, "host": room.owner.username,
            "format": room.format, "start": room.start, "end": room.end, "count": len(room.problem_order),
            "joined": bool(entry), "owner": room.owner_id == request.user.pk}


@endpoint(["POST"])
def join(request):
    room, entry = invited(request, lock=True)
    if not entry:
        if request.user.pk == room.owner_id:
            fail("Chủ phòng chọn tham gia khi thiết lập cuộc thi.", 409)
        entry = create_entry(room, request.user, [request.user.pk])
    return {"id": room.pk, "entry": entry.pk}


def open_room(request, contest_id):
    room = owned(request, contest_id)
    if not room.published:
        fail("Hãy mở phòng trước.", 409)
    return room


@endpoint(["POST"])
def rotate(request, contest_id):
    room = open_room(request, contest_id)
    room.invite_code = secrets.token_urlsafe(32)
    room.save(update_fields=["invite_code"])
    return {"url": invite_url(room)}


@endpoint(["POST"])
def remove(request, contest_id):
    room = open_room(request, contest_id)
    if timezone.now() >= room.start:
        fail("Không thể loại thí sinh khi đã bắt đầu thi.", 409)
    pk = request.data.get("entry")
    if type(pk) is not int or not 0 < pk < 2**63:
        fail("Mã đăng ký không hợp lệ.")
    changed = room.entries.filter(pk=pk, accepted=True).exclude(user=request.user).update(
        accepted=False, rejected=True, decision_reason="Chủ phòng đã loại khỏi cuộc thi.")
    if not changed:
        fail("Không tìm thấy thí sinh.", 404)
    return {"ok": True}


@endpoint(["POST"])
def cancel(request, contest_id):
    room = open_room(request, contest_id)
    room.cancellation_reason = text(request.data, "reason", 500, required=False) or "Chủ phòng đã hủy cuộc thi."
    room.invite_code = None
    room.save(update_fields=["cancellation_reason", "invite_code"])
    return {"ok": True}


@endpoint(["POST"])
def announce(request, contest_id):
    room = open_room(request, contest_id)
    message = room.announcements.create(text=text(request.data, "text", 2000))
    return {"id": message.pk}
