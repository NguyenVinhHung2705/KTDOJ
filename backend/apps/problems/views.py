from datetime import timedelta
from io import BytesIO
from urllib.parse import urlsplit
from xml.sax.saxutils import escape, quoteattr

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.db.models import Count, Q
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.cache import never_cache

from apps.administration.models import AutoSource, ImportItem
from apps.administration.sources import identify
from apps.contests.models import Entry
from apps.discussions.models import Comment
from apps.submissions.grading import active_languages
from apps.submissions.models import Submission
from common.api import endpoint, fail, text
from .casefiles import read_case
from .models import Bookmark, Collection, Problem, ProblemPresence, Proposal


def problem_entries(user, problem):
    if not user.is_authenticated:
        return Entry.objects.none()
    return Entry.objects.filter(
        contest__problems=problem, accepted=True, participants=user,
        contest__published=True, contest__cancellation_reason="",
    ).select_related("contest")


def active_entries(entries, now):
    # Virtual sessions have their own clock even after the original contest ends.
    candidates = entries.filter(Q(virtual=True) | Q(contest__start__lte=now, contest__end__gt=now))
    return [e for e in candidates if e.begins <= now < e.deadline]


def in_exam(user, problem):
    return bool(active_entries(problem_entries(user, problem), timezone.now()))


def exam_info(entry, problem):
    contest = entry.contest
    return {
        "id": contest.pk, "entry": entry.pk, "title": contest.title, "format": contest.format,
        "virtual": entry.virtual, "deadline": entry.deadline, "maximum": contest.maximum(problem),
        "partial": contest.format != "ICPC" and contest.partial and problem.partial,
    }


def info(p):
    return dict(id=p.pk, code=p.code, title=p.title, topic=p.topic.name, difficulty=p.difficulty,
                points=p.points, version=p.version)


def public_problem(code):
    return get_object_or_404(Problem.objects.select_related("topic"), code=code, status="public")


def problem_credit(problem, *, locked=False):
    # Keep the original import even if an editor later changes the local code or source.
    fields = () if locked else ("author", "license", "tags", "algorithm")
    item = ImportItem.objects.filter(problem=problem).values(
        "provider", "external_id", "url", *("payload__" + key for key in fields)
    ).first()
    url = item["url"] if item else problem.source.strip()
    try:
        URLValidator(schemes=["http", "https"])(url)
        parts = urlsplit(url)
        if parts.username is not None or not parts.hostname or "\\" in url:
            return None
    except (ValidationError, ValueError):
        return None
    if not item:
        # Polygon and manually created problems can store the URL directly.
        try:
            item = identify(url)
        except ValueError:
            return {"url": url, "name": parts.hostname, "external_id": ""}
        if item["kind"] != "problem":
            return None
    return {
        "url": item["url"], "name": AutoSource.PROVIDERS.get(item["provider"], parts.hostname),
        "external_id": item["external_id"],
        **{key: item.get("payload__" + key) for key in fields},
    }


@endpoint(public=True)
def catalog(request):
    user = request.user
    qs = Submission.objects.filter(preview=False, entry=None, problem__status="public",
                                   current__state__in=["D", "CE"])
    counts = {row["problem_id"]: row for row in qs.values("problem_id").annotate(
        total=Count("id"), ac=Count("id", filter=Q(current__verdict="AC")))}
    mine, saved = {}, {}
    if user.is_authenticated:
        for r in qs.filter(user=user).values("problem_id").annotate(
                done=Count("id", filter=Q(current__verdict="AC"))):
            mine[r["problem_id"]] = "solved" if r["done"] else "tried"
        for pid, label in Bookmark.objects.filter(user=user).values_list("problem_id","label"):
            saved.setdefault(pid, []).append(label)
    rows = []
    public = Problem.objects.filter(status="public").select_related("topic")
    for p in public.annotate(has_solution=~Q(solution="")).only(
        "code", "title", "topic__name", "difficulty", "points", "version", "partial", "subtasks",
    ).order_by("id"):
        stats = counts.get(p.id, {})
        rows.append({**info(p), "total":stats.get("total",0), "ac":stats.get("ac",0),
                     "hasSolution":p.has_solution, "status":mine.get(p.id,""), "lists":saved.get(p.id,[]),
                     "scoring": "subtasks" if p.subtasks else "partial" if p.partial else "full"})
    labels = Collection.objects.filter(user_id=user.pk).order_by("label").values_list("label", flat=True)
    return {"items": rows, "languages": active_languages(), "labels": list(labels)}


@endpoint(public=True)
def detail(request, code):
    p = public_problem(code)
    now = timezone.now()
    entries = problem_entries(request.user, p)
    active = active_entries(entries, now)
    locked = bool(active)
    exam = None
    entry_id = request.GET.get("entry")
    if entry_id:
        if not entry_id.isdecimal() or len(entry_id) > 18 or not request.user.is_authenticated:
            fail("Phiên thi không hợp lệ.", 403)
        entry = next((e for e in active if e.pk == int(entry_id)), None)
        if entry is None:
            # Old submission links still open the original draft after the deadline.
            entry = get_object_or_404(entries, pk=entry_id)
            if now < entry.begins:
                fail("Không tìm thấy phiên thi.", 404)
        exam = exam_info(entry, p)
    credit = problem_credit(p, locked=locked)
    return {**info(p), "credit":credit, "exam":exam, "now":now,
            "sessions":[exam_info(e, p) for e in sorted(active, key=lambda e: (e.deadline, e.pk))],
            "statement":p.statement, "input":p.input_format, "output":p.output_format,
            "source":p.source, "seconds":p.seconds, "memory":p.memory, "partial":p.partial,
            "subtasks":p.subtask_points(),
            "languages":active_languages(), "samples":[{"input":t["input"],"output":t["output"]} for raw in p.tests if raw.get("sample") for t in [read_case(raw)]],
            "hint":"" if locked or not request.user.is_authenticated else p.hint, "solution":"" if locked or not request.user.is_authenticated else p.solution,
            "locked":locked, "lists":list(Bookmark.objects.filter(problem=p, user_id=request.user.pk).values_list("label",flat=True))}


@never_cache
@endpoint(["GET", "POST"], public=True)
def presence(request, code):
    # Avoid loading the statement, solution or test manifest on every heartbeat.
    problem = get_object_or_404(Problem.objects.only("pk"), code=code, status="public")
    now = timezone.now()
    expires = now + timedelta(seconds=25)
    room = "practice"
    entry_id = request.GET.get("entry")
    if entry_id is not None:
        if not request.user.is_authenticated or not entry_id.isdecimal() or len(entry_id) > 18:
            fail("Phiên thi không hợp lệ.", 403)
        entry = get_object_or_404(problem_entries(request.user, problem), pk=entry_id)
        if not entry.begins <= now < entry.deadline:
            fail("Phiên thi không hoạt động.", 409)
        room = ("virtual:" if entry.virtual else "contest:") + str(entry.contest_id)
        expires = min(expires, entry.deadline)
    if request.method == "POST":
        if not request.user.is_authenticated:
            fail("Cần đăng nhập.", 403)
        owner = request.data.get("user")
        if type(owner) is not int or owner != request.user.pk:
            fail("Tài khoản đã thay đổi.", 409)
        if entry_id is None and in_exam(request.user, problem):
            fail("Hãy mở phiên thi đang hoạt động.", 409)
        ProblemPresence.objects.filter(expires__lte=now).delete()
        ProblemPresence.objects.bulk_create(
            [ProblemPresence(problem=problem, room=room, user=request.user, expires=expires)],
            update_conflicts=True, unique_fields=["problem", "room", "user"], update_fields=["expires"],
        )
    return {"count": ProblemPresence.objects.filter(problem=problem, room=room, expires__gt=now).count()}


@endpoint(["POST"])
def collections(request):
    user = User.objects.select_for_update().get(pk=request.user.pk)
    action = request.data.get("action")
    label = text(request.data, "label", 60)
    if label == "Đã lưu":
        fail("Danh sách Đã lưu luôn có sẵn.")
    if action == "create":
        Collection.objects.create(user=user, label=label)
    else:
        item = get_object_or_404(Collection, user=user, label=label)
        entries = Bookmark.objects.filter(user=user, label=label)
        if action == "rename":
            new_label = text(request.data, "name", 60)
            if new_label == "Đã lưu":
                fail("Tên danh sách đã được sử dụng.")
            item.label = new_label
            item.save()
            entries.update(label=new_label)
        elif action == "delete":
            entries.delete()
            item.delete()
        else:
            fail("Thao tác không hợp lệ.")
    return {"ok": True}


@endpoint(["POST"])
def bookmark(request, code):
    label = text(request.data, "label", 60)
    p = public_problem(code)
    User.objects.select_for_update().get(pk=request.user.pk)
    if type(request.data.get("saved")) is not bool:
        fail("Thiếu trạng thái lưu.")
    if request.data["saved"]:
        Collection.objects.get_or_create(user=request.user, label=label)
        Bookmark.objects.get_or_create(user=request.user, problem=p, label=label)
    else:
        Bookmark.objects.filter(user=request.user, problem=p, label=label).delete()
    return {"ok":True}


@endpoint(["GET","POST"], public=True)
def discussion(request, code):
    p = public_problem(code)
    if in_exam(request.user, p):
        fail("Thảo luận tạm đóng khi bạn đang thi.", 403)
    if request.method == "POST":
        if not request.user.is_authenticated:
            fail("Vui lòng đăng nhập.",403)
        if request.data.get("remove"):
            comment = get_object_or_404(Comment, pk=request.data["remove"], problem=p)
            if comment.author != request.user and not request.user.has_perm("discussions.change_comment"):
                fail("Không có quyền xóa.",403)
            comment.hidden = True
            comment.save()
        else:
            Comment.objects.create(author=request.user, problem=p, text=text(request.data,"text",1500))
    return {"items":[{"id":c.id,"author":c.author.username,"text":c.text,"created":c.created}
            for c in Comment.objects.filter(hidden=False,problem=p).select_related("author").order_by("-created")[:100]]}


@endpoint(["GET","POST"])
def proposals(request):
    mine = Proposal.objects.filter(author=request.user)
    if request.method == "POST":
        p = (get_object_or_404(mine.select_for_update(), pk=request.data["id"], state="revise")
             if request.data.get("id") else Proposal(author=request.user))
        p.subject = text(request.data,"subject",160)
        p.body = text(request.data,"body",8000)
        p.state = "pending"
        p.save()
    return {"items":list(mine.order_by("-updated").values("id","subject","body","state","feedback","updated"))}


@endpoint(public=True)
def pdf(request, code):
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
    from reportlab.lib.styles import ParagraphStyle

    p = public_problem(code)
    buf = BytesIO()
    pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
    content = []
    def add(value, size=11):
        style = ParagraphStyle("kt", fontName="DV", fontSize=size, leading=size*1.55)
        content.extend([Paragraph(escape(value).replace("\n","<br/>"),style),Spacer(1,9)])
    add(f"KTDOJ  /  {p.code}  /  v{p.version}")
    add(p.title,20)
    credit = problem_credit(p, locked=in_exam(request.user, p))
    if credit:
        label = " · ".join(filter(None, (credit["name"], credit["external_id"])))
        url = credit["url"]
        style = ParagraphStyle("source", fontName="DV", fontSize=10, leading=15)
        content.extend([Paragraph(
            f'Nguồn · {escape(label)}<br/><link href={quoteattr(url)} color="#9e1a23">'
            f'<u>{escape(url)}</u></link>', style), Spacer(1, 9)])
        if credit.get("author"):
            add("Tác giả · " + credit["author"], 10)
        if credit.get("license"):
            add("Giấy phép · " + credit["license"], 10)
    elif p.source:
        add("Nguồn · " + p.source, 10)
    add(f"{p.points} điểm · {p.seconds} giây · {p.memory} MiB")
    add(p.statement)
    add("Dữ liệu vào",15)
    add(p.input_format)
    add("Dữ liệu ra",15)
    add(p.output_format)
    for t in p.tests:
        if t.get("sample"):
            t = read_case(t)
            add("Ví dụ",15)
            add("Input\n"+t["input"]+"\nOutput\n"+t["output"])
    SimpleDocTemplate(buf,title=p.title).build(content)
    buf.seek(0)
    return FileResponse(buf, filename=p.code+".pdf", content_type="application/pdf",
                        as_attachment=request.GET.get("download")=="1")
