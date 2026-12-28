"""Private import workspace for reviewed drafts and publication."""
from collections import Counter
import hashlib
import re
import uuid

from django.db.models import F, Q
from django.urls import path
from django.utils.text import slugify
from rest_framework.response import Response

from apps.problems.casefiles import prepare_tests, read_case
from apps.problems.models import Problem, Topic
from apps.submissions.languages import REGISTRY
from apps.visualization.lessons import CATALOG
from common.api import endpoint, fail, text
from judge_bridge.cases import MAX_MEMORY, valid_limits

from . import import_ai, proposals, sources
from .models import Audit, AutoSource, ImportItem
from .polygon import read_package
from .subtasks import assign_groups, grouped_tests

ACTIVE = ("queued", "downloading", "translating", "generating", "pending", "verifying", "ai_pending", "ai_running",
          "auto_pending", "automating")
LIMITS = dict(code=50, title=180, statement=120000, input_format=30000, output_format=30000,
              difficulty=20, author=200, license=500, tags=500, algorithm=100,
              language=8, reference=65536, alternate=65536, wrong=65536, generator=65536, solution=30000)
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


def enqueue(user, urls, ai=False, *, batch=None, automatic=None, ai_model=None):
    workspace(user)
    if not isinstance(urls, list) or not 1 <= len(urls) <= 50:
        fail("Nhập 1–50 URL mỗi đợt.")
    batch = batch or uuid.uuid4()
    if ai_model is None:
        ai_model = import_ai.choose() if ai else ""
    grants = {g.provider: g for g in AutoSource.objects.filter(enabled=True)} if automatic else {}
    results = []
    for url in urls:
        try:
            if not isinstance(url, str) or len(url) > 1000:
                raise ValueError("URL không hợp lệ.")
            info = sources.identify(url.strip())
            if automatic:
                grant = grants.get(info["provider"])
                if info["kind"] != "problem" or not grant or not grant.allows(info["external_id"]):
                    raise ValueError("Cần URL bài cụ thể thuộc phạm vi được phép tự động.")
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
            defaults=dict(**fields, owner=user, batch=batch, ai=ai, ai_model=ai_model, auto_job=automatic,
                          automation={"stage": "download", "calls": 0} if automatic else {}))
        if created:
            log(user, item, "xếp hàng")
        results.append({"url": item.url, "state": "queued" if created else "duplicate",
                        "id": item.pk if user.is_superuser or item.owner_id == user.pk else None})
    return {"batch": str(batch), "results": results}


def summary(item):
    flags = (item.edited_flag or item.unsupported_flag) if hasattr(item, "edited_flag") else (
        item.original.get("edited") or item.original.get("unsupported"))
    return dict(id=item.pk, url=item.url, provider=item.provider, external_id=item.external_id,
                selectable=item.kind == "problem" and item.state == "review" and not item.problem_id
                and not flags and not any(t.get("origin") == "manual" for t in item.tests),
                progress={key: item.automation[key] for key in (
                    "stage", "calls", "repair", "done", "total", "coverage", "runs") if key in item.automation},
                code=item.payload.get("code") if item.state == "published" else None,
                state=item.state, kind=item.kind, batch=item.batch, updated=item.updated.isoformat(),
                title=item.payload.get("title", ""), error=item.error, problem=item.problem_id, ai_model=item.ai_model,
                ai_retry_at=item.ai_retry_at, ai_resume=bool(item.ai_progress.get("solution")),
                ai_calls=item.ai_progress.get("calls", 0),
                counts=Counter(t["origin"] for t in item.tests),
                verdict=item.verification.get("verdict", ""))


def details(item):
    problem = item.problem
    return {**summary(item), "public_code": problem.code if problem and problem.status == "public" else "",
            "groups": grouped_tests(item.tests),
            "programs": {k: item.automation[k] for k in ("generator", "validator") if k in item.automation},
            "payload": item.payload, "original": item.original, "ai": item.ai,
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
    if batch := request.GET.get("batch"):
        try:
            items = items.filter(Q(batch=uuid.UUID(batch)) | Q(auto_job_id=uuid.UUID(batch)))
        except ValueError:
            fail("Mã đợt nhập không hợp lệ.")
    if q := request.GET.get("q"):
        items = items.filter(Q(url__icontains=q) | Q(payload__title__icontains=q))
    if state := request.GET.get("state"):
        items = items.filter(state=state)
    # List polling must never load large source HTML uploads.
    items = items.annotate(edited_flag=F("original__edited"), unsupported_flag=F("original__unsupported")).defer("original")
    config = import_ai.current()
    notice = import_ai.unavailable(config)
    return {"ai_ready": not notice, "ai_notice": notice, "max_memory": MAX_MEMORY,
            "auto_notice": notice or import_ai.automatic_notice(config),
            "ai_settings": import_ai.panel(config) if request.user.is_superuser else None,
            "auto_sources": list(AutoSource.objects.filter(enabled=True).values_list("provider", flat=True))
                            if request.user.is_superuser else [],
            "items": [summary(i) for i in items.order_by("-id")[start:start+50]],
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
    if (values.get("language", p.get("language")) == "PY3") != (p.get("language") == "PY3"):
        p.pop("alternate_language", None)
    old_mode = p.get("scoring", "standard")
    mode = values.get("scoring", old_mode)
    maximum = values.get("points", p.get("points", 100))
    if mode not in ("standard", "subtasks", "all") or type(maximum) is not int or not 1 <= maximum <= 10000:
        fail("Chế độ chấm hoặc thang điểm bài không hợp lệ.")
    p.update(scoring=mode, points=maximum)
    for key, length in LIMITS.items():
        if key in values:
            value = text(values, key, length, required=False)
            p[key] = values[key] if key in ("reference", "alternate", "wrong", "generator") else value
    if not valid_limits(values.get("seconds", p["seconds"]), values.get("memory", p["memory"])):
        fail(f"Giới hạn phải từ 0,1–10 giây và 32–{MAX_MEMORY} MiB.")
    p["seconds"] = values.get("seconds", p["seconds"])
    for key, low, high in (("memory", 32, MAX_MEMORY), ("topic_id", 0, 2147483647)):
        value = values.get(key, p.get(key))
        if type(value) is not int or not low <= value <= high:
            fail(f"{key} phải là số nguyên từ {low} đến {high}.")
        p[key] = value
    if (p["language"] not in REGISTRY or REGISTRY[p["language"]].extension not in (".py", ".cpp")
            or p["difficulty"] not in ("Dễ", "Trung bình", "Khó")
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
    if mode == "subtasks":
        assign_groups(tests, data.get("groups", grouped_tests(tests)), maximum)
    elif old_mode == "subtasks":
        for t in tests:
            t.pop("batch", None)
            t["weight"] = 1
    item.tests = prepare_tests(tests) if tests else []
    item.original["edited"] = True
    item.state = update_review(item)


def update_review(item):
    item.verification = {}
    item.fingerprint = fingerprint(item.payload["statement"])
    item.error = duplicate(item)
    return "duplicate" if item.error else "review"


def ready(item, *, generating=False):
    p = item.payload
    if not valid_limits(p.get("seconds"), p.get("memory")):
        fail("Giới hạn đề vượt cấu hình máy chấm.")
    if item.original.get("unsupported"):
        fail("Bộ chấm hiện tại chưa hỗ trợ dạng bài này.")
    if any(not p.get(k) for k in REQUIRED) or not Topic.objects.filter(pk=p["topic_id"]).exists():
        fail("Cần đủ mã, tiêu đề, mô tả, dữ liệu vào/ra và chủ đề.")
    sample_inputs = {read_case(t)["input"].strip() for t in item.tests if t.get("sample")}
    if not sample_inputs:
        fail("Cần ít nhất một ví dụ.")
    if not generating and not any(read_case(t)["input"].strip() not in sample_inputs for t in item.tests if not t.get("sample")):
        fail("Cần test chấm khác ví dụ.")
    if generating and (not p.get("generator", "").strip() or len(p["generator"].encode()) > 65536):
        fail("Cần mã sinh dữ liệu Python 3 tối đa 64 KiB.")
    if p.get("scoring") == "subtasks":
        if generating:
            fail("Chọn chấm theo test trước khi sinh lại, sau đó phân nhóm bộ test mới.")
        make_problem(item).clean()
    if any(len(p.get(k, "").encode()) > 65536 for k in ("reference", "alternate", "wrong")):
        fail("Mỗi lời giải không được vượt 64 KiB.")
    if not p.get("reference", "").strip():
        fail("Cần lời giải chuẩn để kiểm chứng.")
    if error := duplicate(item):
        fail(error, 409)


def make_problem(item):
    p = item.payload
    return Problem(**{k: p[k] for k in (*REQUIRED, "seconds", "memory", "topic_id", "difficulty")},
                   points=p.get("points", 100), partial=p.get("scoring") != "all",
                   subtasks=p.get("scoring") == "subtasks", solution=p.get("solution", ""),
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
        item.verification = {}
    elif action in ("retry", "html") and item.state in ("failed", "cancelled", "links"):
        if item.payload and (action != "retry" or item.state != "cancelled"):
            fail("Không thể thay nguồn của bài đã biên tập.", 409)
        if action == "html":
            item.original = {"html": text(request.data, "html", 2000000)}
        item.ai = request.data.get("ai", item.ai) is True
        if not item.payload:
            item.ai_model = import_ai.choose() if item.ai else ""
        item.state, item.error, item.attempt = ("review" if item.payload and action == "retry" else "queued"), "", 0
        item.verification = {}
    elif item.state not in ("review", "duplicate"):
        fail("Trạng thái không phù hợp.", 409)
    elif action == "prompt":
        return Response({"prompt": "\n\n".join(m["content"] for m in proposals.messages(item))},
                        headers={"Cache-Control": "private, no-store"})
    elif action in ("ai", "ai_json"):
        if item.original.get("unsupported"):
            fail("Bài cần bộ chấm khác.")
        if action == "ai":
            item.ai_model = import_ai.choose()
            item.ai_progress = ({"solution": item.ai_progress["solution"]}
                                if item.ai_progress.get("solution") and proposals.needs_tests(item) else {})
            item.ai, item.state, item.attempt, item.error = True, "ai_pending", 0, ""
        else:
            try:
                proposals.apply_proposal(item, request.data.get("proposal"))
                item.original["edited"] = True
            except ValueError as exc:
                fail(str(exc) if not isinstance(exc, UnicodeError) else "Ký tự AI không hợp lệ.")
            item.state = update_review(item)
    elif action in ("save", "verify", "generate"):
        edit(item, request.data)
        if action in ("verify", "generate"):
            generating = action == "generate"
            if generating and (item.provider != "vnoj" or not request.user.is_superuser):
                fail("Chỉ quản trị viên được chạy bộ sinh test VNOJ.", 403)
            ready(item, generating=generating)
            if generating:
                item.verification = {"generate": True}
            item.state, item.attempt = "pending", 0
    elif action == "package":
        _, tests = read_package(request.FILES.get("file"))
        item.tests = prepare_tests(item.tests + [dict(t, origin="manual") for t in tests])
        item.original["edited"] = True
        item.verification = {}
    elif action in ("approve", "publish"):
        if action == "publish" and not request.user.is_superuser:
            fail("Chỉ quản trị viên được công khai bài trực tiếp.", 403)
        ready(item)
        if request.data.get("confirmed") is not True or item.verification.get("verdict") != "AC":
            fail("Cần xác nhận quyền sử dụng, bản dịch và bộ test đã kiểm chứng.")
        item.problem = make_problem(item)
        if action == "publish":
            item.problem.status = "public"
        item.problem.save()
        item.state = "published" if action == "publish" else "draft"
    else:
        fail("Thao tác không hợp lệ.")
    if item.auto_job_id and action not in ("approve", "publish"):
        item.automation = {}
        item.auto_job = None
    item.ai_retry_at = None
    if action not in ("ai", "cancel", "retry"):
        item.ai_progress = {}
    item.save()
    log(request.user, item, action)
    return details(item)


urlpatterns = [
    path("ai-settings/", import_ai.configure),
    path("ai-models/", import_ai.models_action),
    path("", queue), path("<int:pk>/", detail), path("<int:pk>/tests/<int:index>/", case),
]
