from django.contrib.auth.models import User
from datetime import timedelta

from django.db.models import Avg, Count, F
from django.utils import timezone
from django.utils.text import slugify
from django.urls import include, path
from apps.problems.models import Topic, Problem
from apps.submissions.models import Run, Submission
from common.api import endpoint, fail, text
from .crawl import crawls, control
from .models import Audit
from .resources import collection, detail, sections
from .polygon import read_package
from .search import search


@endpoint()
def overview(request):
    if not request.user.is_staff:
        fail("Cần quyền quản trị.",403)
    window = Run.objects.filter(finished__gte=timezone.now() - timedelta(hours=1))
    metrics = window.aggregate(
        completed=Count("id"), wait=Avg(F("started") - F("created")),
        runtime=Avg(F("finished") - F("started")),
    )
    for key in ("wait", "runtime"):
        value = metrics[key]
        metrics[key] = round(value.total_seconds(), 3) if value is not None else None
    return {"sections": sections(request._request),
            "metrics": metrics, "users":User.objects.count(), "problems":Problem.objects.count(),
            "submissions":Submission.objects.filter(preview=False).count(),
            "runs":list(Run.objects.values("state").annotate(count=Count("id"))),
            "log":list(Audit.objects.order_by("-pk").values("actor__username","action","target","created")[:25])
                  if request.user.has_perm("administration.view_audit") else [],
            "topics":list(Topic.objects.values("id","name"))}


@endpoint(["POST"])
def polygon(request):
    if not request.user.is_staff or not request.user.has_perm("problems.add_problem"):
        fail("Thiếu quyền biên soạn.",403)
    preview = request.data.get("confirm") != "yes"
    # Accept file-only previews, but check supplied metadata before staging any test files.
    code = text(request.data, "code", 50, required=not preview or "code" in request.data)
    if code and code != slugify(code):
        fail("Mã bài cần viết thường, không dấu, dùng dấu gạch ngang hoặc gạch dưới giữa các từ.")
    if code and Problem.objects.filter(code=code).exists():
        fail("Mã bài đã tồn tại. Hãy chọn mã khác.", 409)
    source = text(request.data, "source", 240, required=not preview or "source" in request.data)
    topic = str(request.data.get("topic", ""))
    if not preview or "topic" in request.data:
        if not topic.isascii() or not topic.isdigit() or len(topic)>9 or not Topic.objects.filter(pk=topic).exists():
            fail("Chọn chủ đề hợp lệ.")
    title, tests = read_package(request.FILES.get("file"), preview=preview)
    if preview:
        return {"title": title, "count": len(tests), "tests": [
            {"batch": t.get("batch"), "weight": t["weight"], "sample": t["sample"]} for t in tests
        ]}
    problem = Problem.objects.create(title=title,code=code,source=source,author=request.user,tests=tests,
        topic_id=int(topic),difficulty="Dễ",statement="Cần bổ sung đề bài",input_format="Chưa xác minh",
        output_format="Chưa xác minh",status="draft")
    Audit.objects.create(actor=request.user,action="Nhập nháp Polygon",target=problem.code)
    return {"id":problem.id}


urlpatterns = [
    path("manage/resources/<str:key>/", collection),
    path("manage/resources/<str:key>/new/", detail),
    path("manage/resources/<str:key>/<int:pk>/", detail),
    path("search/", search),
    path("manage/imports/crawls/", crawls),
    path("manage/imports/crawls/<uuid:pk>/", control),
    path("manage/imports/", include("apps.administration.imports")),
    path("manage/", overview), path("manage/polygon/", polygon),
]
