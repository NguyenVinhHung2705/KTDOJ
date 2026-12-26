from io import BytesIO
from xml.sax.saxutils import escape

from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.contests.models import Entry
from apps.discussions.models import Comment
from apps.submissions.grading import active_languages
from apps.submissions.models import Submission
from common.api import endpoint, fail, text
from .casefiles import read_case
from .models import Bookmark, Collection, Problem, Proposal


def in_exam(user, problem):
    if not user.is_authenticated:
        return False
    now = timezone.now()
    entries = Entry.objects.filter(contest__problems=problem, accepted=True,
                                   participants=user, contest__published=True, contest__cancellation_reason="").select_related("contest")
    return any(e.begins <= now < e.deadline for e in entries)


def info(p):
    return dict(id=p.pk, code=p.code, title=p.title, topic=p.topic.name, difficulty=p.difficulty,
                points=p.points, version=p.version)


def public_problem(code):
    return get_object_or_404(Problem.objects.select_related("topic"), code=code, status="public")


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
    for p in public.annotate(has_solution=~Q(solution="")).defer("tests", "solution").order_by("id"):
        stats = counts.get(p.id, {})
        rows.append({**info(p), "total":stats.get("total",0), "ac":stats.get("ac",0),
                     "hasSolution":p.has_solution, "status":mine.get(p.id,""), "lists":saved.get(p.id,[])})
    labels = Collection.objects.filter(user_id=user.pk).order_by("label").values_list("label", flat=True)
    return {"items": rows, "languages": active_languages(), "labels": list(labels)}


@endpoint(public=True)
def detail(request, code):
    p = public_problem(code)
    locked = in_exam(request.user, p)
    exam = None
    entry_id = request.GET.get("entry")
    if entry_id:
        if not entry_id.isdecimal() or len(entry_id) > 18 or not request.user.is_authenticated:
            fail("Phiên thi không hợp lệ.", 403)
        entry = get_object_or_404(
            Entry.objects.select_related("contest"), pk=entry_id, participants=request.user,
            accepted=True, contest__published=True, contest__problems=p, contest__cancellation_reason="",
        )
        contest = entry.contest
        exam = {"id": contest.id, "title": contest.title, "format": contest.format,
                "virtual": entry.virtual, "deadline": entry.deadline, "maximum": contest.maximum(p),
                "partial": contest.format != "ICPC" and contest.partial and p.partial}
    imported = getattr(p, "importitem", None)
    credit = (dict(url=imported.url, **{k: imported.payload.get(k) for k in ("author", "license", "tags", "algorithm")})
              if imported and not locked else None)
    return {**info(p), "credit":credit, "exam":exam, "statement":p.statement, "input":p.input_format, "output":p.output_format,
            "source":p.source, "seconds":p.seconds, "memory":p.memory, "partial":p.partial,
            "languages":active_languages(), "samples":[{"input":t["input"],"output":t["output"]} for raw in p.tests if raw.get("sample") for t in [read_case(raw)]],
            "hint":"" if locked or not request.user.is_authenticated else p.hint, "solution":"" if locked or not request.user.is_authenticated else p.solution,
            "locked":locked, "lists":list(Bookmark.objects.filter(problem=p, user_id=request.user.pk).values_list("label",flat=True))}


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
    add("Nguồn · "+p.source)
    SimpleDocTemplate(buf,title=p.title).build(content)
    buf.seek(0)
    return FileResponse(buf, filename=p.code+".pdf", content_type="application/pdf",
                        as_attachment=request.GET.get("download")=="1")
