"""Private import workspace. Only approved items become Problem drafts."""
from collections import Counter
import hashlib
import re
import uuid

from django.db.models import Q
from django.urls import path
from django.utils.text import slugify
from rest_framework.response import Response

from apps.problems.casefiles import prepare_tests, read_case
from apps.problems.models import Problem, Topic
from apps.visualization.lessons import CATALOG
from common.api import endpoint, fail, text

from . import sources
from .models import Audit, ImportItem
from .polygon import read_package

ACTIVE = ("queued", "downloading", "translating", "generating", "pending", "verifying")
LIMITS = dict(code=50, title=180, statement=120000, input_format=30000, output_format=30000,
              difficulty=20, author=200, license=500, tags=500, algorithm=100,
              language=8, reference=65536, alternate=65536, wrong=65536)
REQUIRED = ("code", "title", "statement", "input_format", "output_format")


def workspace(user):
    if not user.is_staff or not user.has_perm("problems.add_problem"):
        fail("Cần quyền biên soạn đề.", 403)
    items = ImportItem.objects.all()
    return items if user.is_superuser else items.filter(owner=user)


def log(user, item, action):
    Audit.objects.create(actor=user, action="Nhập đề · " + action, target=f"#{item.pk} {item.url}"[:180])


def fingerprint(statement):
    value = re.sub(r"\s+", "", statement.casefold())
    return hashlib.sha256(value.encode()).hexdigest() if value else ""


def duplicate(item):
    fp = item.fingerprint
    if fp and ImportItem.objects.filter(fingerprint=fp).exclude(pk=item.pk).exclude(
            state__in=["cancelled", "failed", "duplicate"]).exists():
        return "Trùng nội dung với bài đã nhập."
    if fp and any(fingerprint(s) == fp for s in Problem.objects.values_list("statement", flat=True).iterator()):
        return "Nội dung đã có trong kho."
    if Problem.objects.filter(code=item.payload["code"]).exists():
        return "Mã bài đã có trong kho."
    return ""


def enqueue(user, urls, ai=False):
    workspace(user)
    if not isinstance(urls, list) or not 1 <= len(urls) <= 50:
        fail("Nhập 1–50 URL mỗi đợt.")
    batch = uuid.uuid4()
    results = []
    for url in urls:
        try:
            if not isinstance(url, str) or len(url) > 1000:
                raise ValueError("URL không hợp lệ.")
            info = sources.identify(url.strip())
            fields = {key: info[key] for key in ("provider", "external_id", "kind", "url")}
            if len(fields["url"]) > 240 or len(fields["external_id"]) > 160:
                raise ValueError("Đường dẫn quá dài.")
        except ValueError as exc:
            results.append({"url": url if isinstance(url, str) else "", "state": "invalid", "error": str(exc)})
            continue
        lookup = Q(url=fields["url"])
        if fields["kind"] == "problem":
            lookup |= Q(provider=fields["provider"], external_id=fields["external_id"], kind="problem")
        item, created = ImportItem.objects.filter(lookup).get_or_create(
            defaults=dict(**fields, owner=user, batch=batch, ai=ai))
        if created:
            log(user, item, "xếp hàng")
        results.append({"url": item.url, "state": "queued" if created else "duplicate",
                        "id": item.pk if user.is_superuser or item.owner_id == user.pk else None})
    return {"batch": str(batch), "results": results}


def summary(item):
    return dict(id=item.pk, url=item.url, provider=item.provider, external_id=item.external_id,
                state=item.state, kind=item.kind, batch=item.batch, updated=item.updated.isoformat(),
                title=item.payload.get("title", ""), error=item.error, problem=item.problem_id,
                counts=Counter(t["origin"] for t in item.tests),
                verdict=item.verification.get("verdict", ""))


def details(item):
    return {**summary(item), "payload": item.payload, "original": item.original, "ai": item.ai,
            "verification": item.verification,
            "tests": [dict(origin=t["origin"], sample=t.get("sample", False),
                           size=sum(r["size"] for r in t["files"].values()) if "files" in t else
                           len(t["input"].encode()) + len(t["output"].encode()))
                       | (read_case(t) if t.get("sample") and "files" not in t else {})
                      for t in item.tests]}


@endpoint(["GET", "POST"])
def queue(request):
    items = workspace(request.user)
    if request.method == "POST":
        return enqueue(request.user, request.data.get("urls"), request.data.get("ai") is True)
    page = request.GET.get("page", "1")
    if not re.fullmatch(r"[1-9]\d{0,5}", page):
        fail("Số trang không hợp lệ.")
    start = (int(page)-1)*50
    if q := request.GET.get("q"):
        items = items.filter(Q(url__icontains=q) | Q(payload__title__icontains=q))
    if state := request.GET.get("state"):
        items = items.filter(state=state)
    return {"items": [summary(i) for i in items.defer("original").order_by("-id")[start:start+50]],
            "count": items.count(), "topics": list(Topic.objects.values("id", "name")),
            "algorithms": [{"slug": a["slug"], "title": a["title"]} for a in CATALOG.values()]}


def get_item(request, pk):
    query = workspace(request.user)
    if request.method == "POST":
        query = query.select_for_update()
    item = query.filter(pk=pk).first()
    if not item:
        fail("Không tìm thấy bài nhập.", 404)
    if request.method == "POST" and request.data.get("updated") != item.updated.isoformat():
        fail("Bài vừa thay đổi. Vui lòng mở lại.", 409)
    return item


@endpoint()
def case(request, pk, index):
    item = get_item(request, pk)
    if index >= len(item.tests):
        fail("Test không tồn tại.", 404)
    return Response(read_case(item.tests[index]), headers={"Cache-Control": "private, no-store"})


def edit(item, data):
    values = data.get("payload")
    if not isinstance(values, dict):
        fail("Thiếu nội dung.")
    p = item.payload
    for key, length in LIMITS.items():
        if key in values:
            value = text(values, key, length, required=False)
            p[key] = values[key] if key in ("reference", "alternate", "wrong") else value
    for key, low, high in (("seconds", 1, 3), ("memory", 32, 256), ("topic_id", 0, 2147483647)):
        value = values.get(key, p.get(key))
        if type(value) is not int or not low <= value <= high:
            fail(f"{key} phải là số nguyên từ {low} đến {high}.")
        p[key] = value
    if (p["language"] not in ("PY3", "CPP17") or p["difficulty"] not in ("Dễ", "Trung bình", "Khó")
            or (p["algorithm"] and p["algorithm"] not in CATALOG)):
        fail("Kiểm tra lại ngôn ngữ, độ khó và thuật toán.")
    if p["code"] != slugify(p["code"]):
        fail("Mã bài phải viết thường, không dấu.")
    extra, remove = data.get("extra", []), data.get("remove", [])
    if not isinstance(extra, list) or not isinstance(remove, list) or any(
            type(i) is not int or not 0 <= i < len(item.tests) for i in remove):
        fail("Danh sách test không hợp lệ.")
    tests = []
    for index, t in enumerate(item.tests):
        if index not in remove:
            tests.append(t)
        elif t["origin"] == "official":
            fail("Không thể cắt bớt bộ test chính thức.")
    for t in extra:
        if not isinstance(t, dict) or type(t.get("sample", False)) is not bool:
            fail("Mỗi test cần input, output và cờ sample tùy chọn.")
        tests.append(dict(input=t.get("input"), output=t.get("output"), weight=1,
                          origin="manual", sample=t.get("sample", False)))
    item.tests = prepare_tests(tests) if tests else []
    item.verification = {}
    item.fingerprint = fingerprint(p["statement"])
    item.error = duplicate(item)
    item.state = "duplicate" if item.error else "review"


def ready(item):
    p = item.payload
    if item.original.get("unsupported"):
        fail("Bộ chấm hiện tại chưa hỗ trợ dạng bài này.")
    if any(not p.get(k) for k in REQUIRED) or not Topic.objects.filter(pk=p["topic_id"]).exists():
        fail("Cần đủ mã, tiêu đề, mô tả, dữ liệu vào/ra và chủ đề.")
    if not any(t.get("sample") for t in item.tests) or not any(not t.get("sample") for t in item.tests):
        fail("Cần ít nhất một ví dụ và một test chấm riêng.")
    sample_inputs = {read_case(t)["input"].strip() for t in item.tests if t.get("sample")}
    if not any(read_case(t)["input"].strip() not in sample_inputs for t in item.tests if not t.get("sample")):
        fail("Cần test chấm khác ví dụ.")
    if any(len(p.get(k, "").encode()) > 65536 for k in ("reference", "alternate", "wrong")):
        fail("Mỗi lời giải không được vượt 64 KiB.")
    if not p.get("reference", "").strip():
        fail("Cần lời giải chuẩn để kiểm chứng.")
    if error := duplicate(item):
        fail(error, 409)


def make_problem(item):
    p = item.payload
    return Problem(**{k: p[k] for k in (*REQUIRED, "seconds", "memory", "topic_id", "difficulty")},
                   source=item.url, tests=item.tests, author=item.owner, status="draft")


@endpoint(["GET", "POST"])
def detail(request, pk):
    item = get_item(request, pk)
    if request.method == "GET":
        return Response(details(item), headers={"Cache-Control": "private, no-store"})
    action = text(request.data, "action", 24)
    if item.problem_id:
        fail("Bài đã được tạo.", 409)
    if action == "cancel":
        item.state, item.error = "cancelled", ""
    elif action in ("retry", "html") and item.state in ("failed", "cancelled", "links"):
        if item.payload and (action != "retry" or item.state != "cancelled"):
            fail("Không thể thay nguồn của bài đã biên tập.", 409)
        if action == "html":
            item.original = {"html": text(request.data, "html", 2000000)}
        item.ai = request.data.get("ai", item.ai) is True
        item.state, item.error, item.attempt = ("review" if item.payload and action == "retry" else "queued"), "", 0
        item.verification = {}
    elif item.state not in ("review", "duplicate"):
        fail("Trạng thái không phù hợp.", 409)
    elif action in ("save", "verify"):
        edit(item, request.data)
        if action == "verify":
            ready(item)
            item.state, item.attempt = "pending", 0
    elif action == "package":
        _, tests = read_package(request.FILES.get("file"))
        item.tests = prepare_tests(item.tests + [dict(t, origin="manual") for t in tests])
        item.verification = {}
    elif action == "approve":
        ready(item)
        if request.data.get("confirmed") is not True or item.verification.get("verdict") != "AC":
            fail("Cần xác nhận quyền sử dụng, bản dịch và bộ test đã kiểm chứng.")
        item.problem = make_problem(item)
        item.problem.save()
        item.state = "draft"
    else:
        fail("Thao tác không hợp lệ.")
    item.save()
    log(request.user, item, action)
    return details(item)


urlpatterns = [
    path("", queue), path("<int:pk>/", detail), path("<int:pk>/tests/<int:index>/", case),
]
