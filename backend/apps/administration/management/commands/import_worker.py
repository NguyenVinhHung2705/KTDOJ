"""One leased import at a time. No transaction is held across HTTP or judge calls."""
from datetime import timedelta
import logging
import socket
import time
from types import SimpleNamespace

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand
from django.db import close_old_connections, transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.text import slugify

from apps.administration import import_ai, model_catalog, proposals, sources
from apps.administration.crawl import claim_page, scan
from apps.administration.imports import ACTIVE, duplicate, fingerprint, make_problem, ready, update_review
from apps.administration.models import ImportItem
from apps.administration.recipes import build
from apps.problems.casefiles import prepare_tests, read_case
from judge_bridge.cases import MAX_MEMORY, SMALL_FIELD, valid_limits
from apps.problems.models import Topic
from apps.submissions.grading import snapshot
from apps.submissions.management.commands.bridge import execute, grading_slot, serial_grading
from apps.submissions.models import Run
from common.api import RequestError

LOG = logging.getLogger("ktdoj")


@transaction.atomic
def claim():
    stale = timezone.now() - timedelta(minutes=65)
    item = ImportItem.objects.select_for_update(skip_locked=True).filter(
        Q(ai_retry_at=None) | Q(ai_retry_at__lte=timezone.now()),
        Q(state__in=("queued", "pending", "ai_pending", "auto_pending")) | Q(state__in=ACTIVE, updated__lt=stale)
    ).order_by("id").first()
    if not item:
        return
    if item.attempt >= 2:
        item.state, item.error = "review" if item.payload else "failed", "Tác vụ bị gián đoạn hai lần. Hãy thử lại."
        item.verification = {}
        item.save()
        return
    item.attempt += 1
    item.ai_retry_at = None
    if item.state in ("auto_pending", "automating"):
        item.state = "automating"
    elif item.state in ("ai_pending", "ai_running"):
        item.state = "ai_running"
    elif item.state in ("pending", "verifying"):
        item.state = "verifying"
    else:
        item.state = "downloading"
    item.error = ""
    item.save()
    return item


class Cancelled(Exception):
    pass


def checkpoint(item, state, **fields):
    now = timezone.now()
    if not ImportItem.objects.filter(pk=item.pk, state=item.state, updated=item.updated).update(
            updated=now, state=state, **fields):
        raise Cancelled()
    item.state, item.updated = state, now


def suggest(item):
    if not item.owner.is_active or not item.owner.is_staff or not item.owner.has_perm("problems.add_problem"):
        raise ValueError("Tài khoản không còn quyền nhập đề.")
    try:
        proposal = proposals.request_proposal(item, heartbeat=lambda: checkpoint(
            item, "ai_running", ai_progress=item.ai_progress))
        proposals.apply_proposal(item, proposal)
    except UnicodeError:
        raise ValueError("Dữ liệu AI chứa ký tự không hợp lệ. Kiểm tra mã hóa UTF-8.") from None
    state = update_review(item)
    checkpoint(item, state, original=item.original, payload=item.payload, tests=item.tests,
               fingerprint=item.fingerprint, error=item.error, verification={}, attempt=0, ai_progress={})


def defer_busy(item, exc):
    automatic = bool(item.auto_job_id)
    progress = item.automation if automatic else item.ai_progress
    calls = progress.get("calls", 0)
    required = 1
    if automatic:
        required = int(not progress.get("solution_ok")) + int(not progress.get("design_ok"))
        if not (progress.get("official") or progress.get("alternate_ok") or progress.get("recipe") and item.payload.get("alternate")):
            required += 1
    available = import_ai.remaining(import_ai.current())
    fields = {"automation": progress} if automatic else {}
    if calls + required > 4 or (available is not None and available < required):
        reason = ("Không đủ lượt trong giới hạn 4 yêu cầu cho bài này." if calls + required > 4
                  else "Không đủ lượt AI hôm nay của KTDOJ.")
        checkpoint(item, "review", error=f"{exc} {reason}", verification={}, **fields)
        return
    checkpoint(item, "auto_pending" if automatic else "ai_pending",
               ai_retry_at=exc.until, error="", attempt=0, verification={}, **fields)


def review_run(item, sub, *, capture=False):
    while True:
        checkpoint(item, item.state)
        with grading_slot() as available:
            if available and (not serial_grading() or not Run.objects.filter(state__in=("QU", "P", "G")).exists()):
                with socket.socket(socket.AF_UNIX) as conn:
                    conn.settimeout(10)
                    conn.connect("/exchange/judge.sock")
                    return execute(conn, SimpleNamespace(pk=item.pk, submission=sub), track=False, capture=capture)
        time.sleep(2)


def run_code(item, key, language, stdin=None):
    preview = stdin is not None
    data = snapshot(make_problem(item), preview, stdin, review=True)
    sub = SimpleNamespace(source=item.payload[key], language=language, manifest=data, preview=preview)
    return review_run(item, sub)


def check(item, key, language):
    result = run_code(item, key, language)
    return {"verdict": result["verdict"], "language": language,
            "failed": [c["position"] for c in result["cases"] if c["verdict"] != "AC"],
            "log": result["output"][:1500] if result["verdict"] == "CE" else ""}


def preview_output(item, key, language, stdin):
    checkpoint(item, "verifying")
    result = run_code(item, key, language, stdin)
    label = "Bộ sinh" if key == "generator" else "Lời giải chuẩn"
    if result["verdict"] != "RUN":
        raise ValueError(f"{label}: {result['verdict']}. Kiểm tra mã và giới hạn.")
    output = result["output"]
    if not output.strip() or "\x00" in output or len(output.encode()) >= SMALL_FIELD:
        raise ValueError(f"{label} phải in dữ liệu hợp lệ, không rỗng và dưới 16 KiB.")
    return output


def generate(item):
    ready(item, generating=True)
    # Only use the isolated review judge. Never execute submitted code in the importer.
    raw = preview_output(item, "generator", "PY3", "").replace("\r\n", "\n")
    inputs = list(dict.fromkeys(x.rstrip("\n") for x in raw.rstrip("\n").split("\n---\n")))
    kept = [t for t in item.tests if t["origin"] != "generated"]
    seen = {read_case(t)["input"].strip() for t in kept}
    fresh = []
    for value in inputs:
        if value.strip() and value.strip() not in seen:
            fresh.append(value + "\n")
            seen.add(value.strip())
    if not 1 <= len(fresh) <= min(20, 100-len(kept)):
        raise ValueError("Cần 1–20 test mới khác ví dụ và test đã giữ, tổng tối đa 100.")
    for value in fresh:
        answer = preview_output(item, "reference", item.payload["language"], value)
        kept.append(dict(input=value, output=answer, origin="generated", sample=False, weight=1))
    item.tests = prepare_tests(kept)
    item.original["generator"] = "Python 3 · máy chấm riêng"
    item.original["warnings"] = [s for s in item.original.get("warnings", []) if s != "Chưa có test chấm riêng."]
    checkpoint(item, "verifying", tests=item.tests, original=item.original, verification={})


def verify(item):
    if item.verification.get("generate"):
        generate(item)
    ready(item)
    p = item.payload
    results = {}
    verdict = "AC"
    for key, lang in (("reference", p["language"]),
                      ("alternate", p.get("alternate_language") or ("CPP17" if p["language"] == "PY3" else "PY3")),
                      ("wrong", p["language"])):
        if not p.get(key, "").strip():
            continue
        checkpoint(item, "verifying")
        result = results[key] = check(item, key, lang)
        if key == "wrong":
            if result["verdict"] not in ("WA", "PAC"):
                verdict = "WEAK"
        elif result["verdict"] != "AC":
            verdict = result["verdict"]
    return {"verdict": verdict, "runs": results, "time": timezone.now().isoformat()}


def download(item):
    raw = item.original.get("html")
    src = sources.parse(item.url, raw) if raw else sources.fetch(item.url)
    if "links" in src:
        checkpoint(item, "links", original=src)
        return
    src["via"] = "html" if raw else "url"
    tests = src.pop("tests", [])
    warnings = src.setdefault("warnings", [])
    seconds, memory = src.get("seconds"), src.get("memory")
    if not valid_limits(seconds, memory):
        warnings.append("Đối chiếu giới hạn gốc với cấu hình máy chấm KTDOJ trước khi duyệt.")
    p = dict(code=slugify(item.provider+"-"+item.external_id)[:50], topic_id=0, difficulty="Dễ",
             seconds=min(10, max(0.1, seconds or 1)), memory=min(MAX_MEMORY, max(32, int(memory or 256))),
             tags=", ".join(src.get("tags") or []), algorithm="", language="PY3",
             reference="", alternate="", wrong="", scoring="standard", points=100, solution="")
    p.update({k: src.get(k) or "" for k in ("title", "statement", "input_format", "output_format", "author", "license")})
    hidden = any(not t.get("sample") for t in tests)
    profile, generated = build(item.provider, item.external_id)
    if profile:
        checkpoint(item, "generating")
        topic = profile.pop("topic")
        p["topic_id"] = Topic.objects.filter(name=topic).values_list("pk", flat=True).first() or 0
        p.update(profile)
        if not hidden and not src.get("unsupported"):
            examples = {t["input"].strip() for t in tests}
            tests.extend(t for t in generated if t["input"].strip() not in examples)
            src["generator"] = "KTDOJ · subtask" if p["scoring"] == "subtasks" else "KTDOJ v1"
    if item.provider != "vnoj" and p["statement"] == src.get("statement"):
        warnings.append("Chưa có bản dịch tiếng Việt.")
    if not any(not t.get("sample") for t in tests):
        warnings.append("Chưa có test chấm riêng.")
    if src.get("unsupported"):
        warnings.append("Bài cần bộ chấm khác. Chưa thể tạo nháp.")
    item.original, item.payload = src, p
    item.tests = prepare_tests(tests) if tests else []
    item.fingerprint = fingerprint(p["statement"])
    item.error = duplicate(item)
    auto = bool(profile and not item.error and not src.get("unsupported") and p["topic_id"]
                and all(p.get(k) for k in ("statement", "input_format", "output_format", "reference"))
                and any(t.get("sample") for t in tests) and any(not t.get("sample") for t in tests))
    state = "pending" if auto else "review"
    if item.auto_job_id:
        state = "auto_pending"
    elif item.ai and not src.get("unsupported") and not (auto and p.get("solution") and p.get("alternate")):
        state = "ai_pending"
    checkpoint(item, "duplicate" if item.error else state,
               original=src, payload=p, tests=item.tests, fingerprint=item.fingerprint,
               error=item.error, verification={}, attempt=0)


def process(item):
    try:
        if item.auto_job_id:
            from apps.administration.automatic import authorize, automate
            authorize(item)
            if item.state == "automating":
                automate(item)
            else:
                download(item)
        elif item.state == "ai_running":
            suggest(item)
        elif item.state == "verifying":
            result = verify(item)
            checkpoint(item, "review", verification=result, error="")
        else:
            download(item)
    except Cancelled:
        return
    except import_ai.ServiceBusy as exc:
        try:
            defer_busy(item, exc)
        except Cancelled:
            pass
    except Exception as exc:
        LOG.warning("Import #%s: %s", item.pk, type(exc).__name__)
        error = str(exc)[:400] if isinstance(exc, (ValueError, RequestError, ValidationError)) else (
            "Máy chấm chưa sẵn sàng." if item.state in ("verifying", "automating")
            else "Không đọc được nguồn. Hãy thử lại hoặc nhập HTML.")
        try:
            checkpoint(item, "review" if item.state in ("verifying", "ai_running", "automating") else "failed",
                       error=error, verification={})
        except Cancelled:
            pass


class Command(BaseCommand):
    help = "Fetch public tasks or check reviewed reference programs on a dedicated judge"

    def handle(self, **options):
        while True:
            close_old_connections()
            model_catalog.sync_pending()
            job = claim_page()
            if job:
                scan(job)
            item = claim()
            if item:
                process(item)
            elif not job:
                time.sleep(1)
