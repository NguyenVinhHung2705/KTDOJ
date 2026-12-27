from datetime import timedelta
from uuid import UUID

from django.contrib.auth.models import User
from django.db.models import Count, F, Prefetch, Q, Window
from django.db.models.functions import RowNumber
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.administration.models import Audit
from apps.contests.scoring import individual_score
from apps.problems.models import Problem
from apps.problems.views import in_exam
from common.api import endpoint, fail
from judge_bridge.cases import valid_limits
from .grading import LANGUAGES, active_languages, snapshot
from .languages import REGISTRY
from .models import Submission, Station, Run
from .queueing import CAPACITY, HEARTBEAT_TTL, LIVE, enqueue, workers

PAGE_SIZE = 50


def station_ready():
    return Station.objects.filter(enabled=True, last_seen__gt=timezone.now()-HEARTBEAT_TTL).exists()


@endpoint(public=True)
def status(request):
    queued = Run.objects.filter(state__in=LIVE)
    station = Station.objects.first()
    pool = list(workers())
    online = bool(station and station.enabled and station.last_seen > timezone.now() - HEARTBEAT_TTL)
    return {"online":online, "queued":queued.filter(state="QU").count(),
            "busy":queued.exclude(state="QU").count(), "languages":active_languages(station, pool),
            "workers":len(pool) if online else 0, "capacity":CAPACITY,
            "seen":station.last_seen if station else None}


def source_field(data, key, size):
    value = data.get(key,"")
    if not isinstance(value,str) or "\x00" in value or len(value.encode()) > size:
        fail(f"Dữ liệu không hợp lệ hoặc vượt {size // 1024} KiB.")
    return value


@endpoint(["POST"])
def submit(request):
    data = request.data
    if "expected_user" in data and data["expected_user"] != request.user.pk:
        fail("Tài khoản đã thay đổi. Hãy kiểm tra lại tài khoản và bản nháp trước khi gửi.", 409)
    try:
        token = UUID(str(data.get("token")))
        entry = int(data.get("entry") or 0) or None
    except (ValueError, TypeError):
        fail("Mã yêu cầu hoặc phiên thi không hợp lệ.")
    source = source_field(data,"source",65536)
    preview = data.get("preview") is True
    stdin = source_field(data,"stdin",16384) if preview else ""
    filename = source_field(data,"filename",160)
    language = data.get("language")
    if not source.strip() or not isinstance(language,str) or language not in LANGUAGES:
        fail("Hãy chọn ngôn ngữ và nhập mã nguồn.")
    if filename and not filename.lower().endswith(REGISTRY[language].extension):
        fail("Loại tệp không khớp ngôn ngữ.")
    user = User.objects.select_for_update().get(pk=request.user.pk)
    if not user.is_active:
        fail("Tài khoản bị khóa.",403)
    existing = Submission.objects.filter(user=user,token=token).select_related("problem").first()
    if existing:
        if (existing.source, existing.language, existing.stdin, existing.preview, existing.entry_id,
            existing.problem.code, existing.filename) != (source, language, stdin, preview, entry, data.get("problem"), filename):
            fail("Mã yêu cầu đã được dùng cho nội dung khác.",409)
        return {"id":existing.id}
    p = get_object_or_404(Problem.objects.select_for_update(),code=data.get("problem"),status="public")
    now = timezone.now()
    if entry:
        from apps.contests.services import authorize_entry
        authorize_entry(user,entry,p,now,preview=preview)
    elif in_exam(user,p):
        fail("Hãy mở bài từ cuộc thi đang tham gia.",403)
    if not station_ready():
        fail("Máy chấm chưa sẵn sàng. Bản soạn đã được giữ lại.",503)
    if not valid_limits(p.seconds, p.memory):
        fail("Máy chấm hiện không đủ tài nguyên cho giới hạn của bài này.", 503)
    station = Station.objects.first()
    if language not in active_languages(station):
        fail("Ngôn ngữ đang tạm ngừng. Hãy chọn lại.", 409)
    if Submission.objects.filter(user=user,created__gte=now-timedelta(minutes=1)).count() >= station.per_minute:
        fail(f"Đã đạt giới hạn {station.per_minute} lần gửi/phút.", 429)
    sub = Submission.objects.create(user=user,problem=p,language=language,source=source,token=token,filename=filename,
                                    preview=preview,stdin=stdin,entry_id=entry,created=now,
                                    manifest=snapshot(p,preview,stdin))
    enqueue(sub)
    return {"id":sub.pk}


def base_set():
    return Submission.objects.select_related("user","problem","current","entry__contest")


def row(s, live, manifest):
    # Keep the last published score while a rejudge runs.
    r = s.current or live or s.runs.order_by("-id").first()
    exam = individual_score(s, manifest=manifest) if s.entry_id and not s.preview else None
    if exam:
        exam["title"] = s.entry.contest.title
    progress = None
    if live:
        progress = {"state": live.state, "completed": live.completed_cases, "total": live.total_cases}
    return {"exam":exam, "id":s.id,"user":s.user.username,"code":s.problem.code,"title":s.problem.title,
            "entry":s.entry_id, "created":s.created,"language":s.language,"preview":s.preview,
            "progress":progress, "rejudging":bool(s.current_id and live),
            "state":r.state,"verdict":r.verdict,"points":r.points,"maximum":manifest["maximum"],
            "seconds":r.seconds,"memory":r.memory,"shared":s.shared}


@endpoint(public=True)
def submissions(request):
    params = request.GET
    user = request.user
    qs = Submission.objects.filter(preview=False)
    now = timezone.now()
    if params.get("mine") == "1":
        if not user.is_authenticated:
            fail("Vui lòng đăng nhập.",403)
        qs = qs.filter(user=user)
        scope = params.get("entry")
        if scope == "practice":
            qs = qs.filter(entry=None)
        elif scope == "contest":
            qs = qs.filter(entry__isnull=False)
        elif scope:
            if not scope.isdecimal() or len(scope) > 18:
                fail("Phiên thi không hợp lệ.")
            qs = qs.filter(entry_id=scope)
    else:
        qs = qs.filter(entry=None,problem__status="public")
    qs = qs.exclude(entry__contest__freeze__lte=now,entry__contest__end__gt=now,entry__virtual=False)
    if params.get("problem"):
        qs = qs.filter(problem__code=params["problem"])
    if params.get("q"):
        term = params["q"].strip()[:180]
        qs = qs.filter(Q(problem__code__icontains=term) | Q(problem__title__icontains=term))
    if params.get("username"):
        qs = qs.filter(user__username__iexact=params["username"])
    if params.get("language"):
        qs = qs.filter(language=params["language"])
    status = params.get("verdict")
    if status in LIVE:
        qs = qs.filter(runs__state=status)
    elif status:
        qs = qs.filter(current__verdict=status)
    if params.get("best") == "1":
        qs = qs.filter(current__state="D").annotate(
            place=Window(RowNumber(), partition_by=[F("problem_id"), F("user_id")],
                         order_by=[F("current__points").desc(), F("current__seconds").asc(), F("id").asc()])
        ).filter(place=1).order_by("-current__points", "current__seconds", "id")
    else:
        qs = qs.order_by("-id")

    stats = qs.aggregate(total=Count("pk"), accepted=Count("pk", filter=Q(current__verdict="AC")),
                         partial=Count("pk", filter=Q(current__verdict="PAC")),
                         pending=Count("pk", filter=Q(current__isnull=True)))
    pages = max(1, (stats["total"] + PAGE_SIZE - 1) // PAGE_SIZE)
    page_arg = params.get("page", "1")
    if not page_arg.isdecimal() or len(page_arg) > 10 or int(page_arg) < 1:
        fail("Số trang không hợp lệ.")
    page = min(int(page_arg), pages)
    start = (page - 1) * PAGE_SIZE
    # Do not read source, compiler output or entire test manifests on every refresh.
    runs = Run.objects.filter(state__in=LIVE).only(
        "submission_id", "state", "completed_cases", "total_cases", "verdict", "points", "seconds", "memory",
    )
    qs = qs.select_related("user", "problem", "current", "entry__contest").prefetch_related(
        Prefetch("runs", queryset=runs, to_attr="live_runs"),
    ).annotate(scale=F("manifest__maximum"), partial_allowed=F("manifest__partial")).only(
        "created", "language", "preview", "shared", "user__username",
        "problem__title", "problem__code", "problem__points", "problem__partial",
        "entry__started", "entry__virtual", "entry__contest__start", "entry__contest__format", "entry__contest__title",
        "entry__contest__problem_points", "entry__contest__partial", "entry__contest__penalty_minutes",
        "current__state", "current__verdict", "current__points", "current__seconds", "current__memory",
        "current__cases",
    )
    if params.get("mine") != "1" or params.get("entry") == "practice":
        qs = qs.defer("current__cases")
    items = [row(s, next(iter(s.live_runs), None), {"maximum": s.scale, "partial": s.partial_allowed})
             for s in qs[start:start + PAGE_SIZE]]
    return {"items": items, "page": page, "pages": pages, "page_size": PAGE_SIZE,
            "stats": stats, "now": now, "languages": LANGUAGES}


@endpoint(["GET","POST"],public=True)
def result(request, pk):
    s = get_object_or_404(base_set(),pk=pk)
    user = request.user
    own = user.pk == s.user_id
    if s.entry_id and not s.entry.virtual and s.entry.contest.frozen():
        if own:
            return {"id":pk,"frozen":True,"entry":s.entry_id,"code":s.problem.code,"title":s.problem.title}
        fail("Kết quả đang đóng băng.",403)
    if not own and (s.preview or s.entry_id or s.problem.status != "public"):
        fail("Bài nộp riêng tư.",403)
    if request.method == "POST":
        if not own or s.entry_id or s.preview:
            fail("Không thể chia sẻ bài nộp này.",403)
        s.shared = request.data.get("shared") is True
        s.save(update_fields=["shared"])
    allowed = own or (user.is_authenticated and (s.shared or user.has_perm("submissions.read_code"))
                      and not in_exam(user,s.problem))
    if not s.entry_id and in_exam(user, s.problem):
        allowed = False
    live = s.runs.filter(state__in=LIVE).first()
    r = s.current or live or s.runs.order_by("-pk").first()
    history = []
    if own or user.has_perm("submissions.rejudge"):
        history = list(s.runs.order_by("-id").values("id", "state", "verdict", "created", "finished")[:25])
    return {**row(s, live, s.manifest), "history":history, "mine":own, "cases":r.cases if own else [], "output":r.output if own else "",
            "subtasks": bool(s.manifest.get("subtasks")),
            "source":s.source if allowed else None,"filename":s.filename if allowed else None,
            "version":s.manifest["version"], "run":r.pk, "finished":r.finished}


def queue_again(sub, actor):
    if "memory" in sub.manifest and not valid_limits(sub.manifest.get("seconds"), sub.manifest["memory"]):
        fail("Máy chấm không đủ tài nguyên cho phiên bản này.", 409)
    if sub.preview or sub.runs.filter(state__in=LIVE).exists():
        fail("Lượt này đang xử lý hoặc chỉ là lần chạy thử.",409)
    if sub.entry_id and sub.entry.contest.rated and sub.entry.contest.finalized:
        from apps.contests.models import Contest
        contest = Contest.objects.select_for_update().get(pk=sub.entry.contest_id)
        if Run.objects.filter(submission__entry__contest=contest, state__in=LIVE).exists():
            fail("Hãy chờ lượt chấm lại của kỳ này hoàn tất để đồng bộ Rating.", 409)
    run = enqueue(sub)
    Audit.objects.create(actor=actor, action="Chấm lại theo bộ test đã nộp",
                         target=f"#{sub.pk} · lượt {run.pk} · {sub.manifest.get('checksum', '')}")


@endpoint(["POST"])
def rejudge(request, pk):
    if not request.user.has_perm("submissions.rejudge"):
        fail("Thiếu quyền vận hành.",403)
    queue_again(get_object_or_404(Submission.objects.select_for_update(),pk=pk),request.user)
    return {"ok":True}
