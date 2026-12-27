from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.utils import timezone

from apps.submissions.models import Submission
from common.api import endpoint, fail

from .exports import export_permissions
from .models import Contest, Entry
from .private import controls
from .scoring import individual_score, replay_boards, standings
from .services import contest_by_id, register_entry


def summary(contest, now):
    status = "upcoming" if now < contest.start else "live" if now < contest.end else "ended"
    if contest.cancellation_reason:
        status = "cancelled"
    return {
        "id": contest.pk, "title": contest.title, "format": contest.format, "status": status,
        "start": contest.start, "end": contest.end, "closes": contest.closes, "freeze": contest.freeze,
        "frozen": contest.frozen(now) and status == "live", "team": contest.team_mode, "rated": contest.rated,
        "private": bool(contest.owner_id),
        "auto_accept": contest.auto_accept, "register": not contest.owner_id and not contest.cancellation_reason and now < contest.closes,
        "virtual": status == "ended" and contest.allow_virtual,
        "reason": contest.cancellation_reason,
    }


def entry_info(entry):
    return {
        "id": entry.pk, "name": entry.name, "virtual": entry.virtual, "accepted": entry.accepted,
        "rejected": entry.rejected, "reason": entry.decision_reason, "start": entry.begins,
        "end": entry.deadline, "team": entry.team_id, "roster": [u.username for u in entry.participants.all()],
    }


@endpoint(public=True)
def contests(request):
    now = timezone.now()
    contests = Contest.objects.filter(published=True, owner__isnull=True).annotate(
        registered=Count("entries", filter=Q(entries__accepted=True, entries__virtual=False))
    ).order_by("start", "pk")
    items = [dict(summary(c, now), registered=c.registered) for c in contests]
    return {"now": now, "items": items}


@endpoint(["POST"])
def register(request, contest_id):
    if request.data.get("confirm") is not True:
        fail("Hãy xác nhận bạn đã đọc điều lệ.")
    return entry_info(register_entry(request.user, contest_id, request.data.get("team")))


@endpoint(["POST"])
def virtual(request, contest_id):
    if request.data.get("confirm") is not True:
        fail("Hãy xác nhận bắt đầu đồng hồ thi ảo.")
    return entry_info(register_entry(request.user, contest_id, virtual=True))


def personal_entries(user):
    if not user.is_authenticated:
        return Entry.objects.none()
    return Entry.objects.filter(
        Q(team__isnull=True, user=user) | Q(team__isnull=False, participants=user),
        contest__published=True,
    ).exclude(contest__owner__isnull=False, accepted=False).select_related("contest").prefetch_related("participants").distinct()


def personal_results(user, entry, page):
    if not entry or not entry.accepted:
        return {"items": [], "pages": 1}
    qs = Submission.objects.filter(
        entry=entry, user=user, preview=False, created__gte=entry.begins,
        created__lt=entry.deadline, problem__status="public",
    ).order_by("-created", "-pk").select_related("problem", "current", "entry__contest")
    result = Paginator(qs, 20).get_page(page)
    items = []
    for sub in result:
        items.append({
            "id": sub.pk, "created": sub.created, "problem__code": sub.problem.code,
            "current__state": sub.current.state if sub.current else None,
            "current__verdict": sub.current.verdict if sub.current else None,
            "current__points": individual_score(sub)["points"],
        })
    return {"items": items, "pages": result.paginator.num_pages}


@endpoint(public=True)
def detail(request, contest_id):
    contest = contest_by_id(contest_id, viewer=request.user)
    now = timezone.now()
    user = request.user
    info = summary(contest, now)
    entries = list(personal_entries(user).filter(contest=contest).order_by("-accepted", "-pk"))
    official = next((e for e in entries if not e.virtual), None)
    practice = next((e for e in entries if e.virtual), None)
    admitted = official and official.accepted
    host = bool(contest.owner_id and contest.owner_id == request.user.pk)
    opened = info["status"] == "ended" or (info["status"] == "live" and (admitted or host))
    problems = list(contest.ordered_problems().defer("tests", "statement", "solution", "hint"))
    tasks = []
    visible_problems = problems if opened or not contest.owner_id else []
    for p in visible_problems:
        task = {"maximum": contest.maximum(p), "partial": contest.format != "ICPC" and contest.partial and p.partial}
        if opened and p.status == "public":
            task.update(code=p.code, title=p.title)
        tasks.append(task)
    announcements = contest.announcements.select_related("problem").order_by("-updated")
    if not admitted and not (practice and practice.accepted):
        announcements = announcements.filter(participants_only=False)
    if not opened:
        announcements = announcements.filter(problem=None)
    else:
        announcements = announcements.filter(Q(problem=None) | Q(problem__status="public"))
    virtual_view = request.GET.get("virtual") == "1"
    snapshot = virtual_board = None
    if practice and practice.accepted and info["status"] == "ended":
        snapshot, virtual_board = replay_boards(contest, practice, now, problems)
    # A replay request gets only the standings visible at its simulated time.
    # The regular detail endpoint still includes the participant's private board.
    board = snapshot if virtual_view and snapshot else standings(contest, now, problems=problems)
    page = request.GET.get("page", 1)
    own = practice if virtual_view else official
    return {
        **info, "now": now, "rules": contest.rules, "limit": contest.submission_limit,
        "penalty": contest.penalty, "lso": contest.lso, "ioi_time": contest.ioi_time,
        "finalized": (contest.finalized or (bool(contest.owner_id) and info["status"] == "ended")) and not board["pending"],
        "finalized_at": contest.finalized_at,
        "controls": controls(contest, now) if host else None, "task_count": len(problems),
        "tasks": tasks, "official": entry_info(official) if official else None,
        "practice": entry_info(practice) if practice else None,
        "board": board, "virtual_board": virtual_board,
        "exports": [] if virtual_view and virtual_board else export_permissions(user, contest, now),
        "submissions": personal_results(user, own, page) if not info["frozen"] and opened else None,
        "announcements": [{
            "id": a.pk, "title": a.title, "text": a.text, "updated": a.updated, "edited": bool(a.revisions),
            "private": a.participants_only, "code": a.problem.code if a.problem_id else None,
        } for a in announcements],
    }


@endpoint()
def history(request):
    now = timezone.now()
    qs = personal_entries(request.user).order_by("-started", "-pk")
    kind = request.GET.get("kind")
    if kind == "official":
        qs = qs.filter(virtual=False, contest__owner__isnull=True)
    elif kind == "private":
        qs = qs.filter(contest__owner__isnull=False)
    elif kind == "virtual":
        qs = qs.filter(virtual=True)
    elif kind == "team":
        qs = qs.filter(team__isnull=False)
    if request.GET.get("q"):
        query = request.GET["q"][:180]
        qs = qs.filter(Q(name__icontains=query) | Q(contest__title__icontains=query))
    for field, op in (("from", "gte"), ("to", "lte")):
        if request.GET.get(field):
            qs = qs.filter(**{f"started__date__{op}": request.GET[field]})
    page = Paginator(qs, 12).get_page(request.GET.get("page", 1))
    items = []
    for entry in page:
        contest = entry.contest
        if entry.virtual:
            _, board = replay_boards(contest, entry, now)
        else:
            board = standings(contest, now)
        row = next((r for r in board["rows"] if r["entry_id"] == entry.pk), None)
        items.append({
            **entry_info(entry), "contest": contest.pk, "title": contest.title, "format": contest.format,
            "private": bool(contest.owner_id),
            "frozen": board.get("frozen", contest.frozen(now)), "cancelled": bool(contest.cancellation_reason),
            "rank": row["rank"] if row else None, "points": row["points"] if row else None,
            "final": not contest.cancellation_reason and not board["pending"] and (
                now >= entry.deadline if entry.virtual or contest.owner_id else contest.finalized
            ),
            "version": board["version"],
        })
    return {"items": items, "pages": page.paginator.num_pages}
