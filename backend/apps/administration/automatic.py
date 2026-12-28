"""Leased, opt-in automatic publication. Only the review judge executes untrusted programs."""
import hashlib
import re
from types import SimpleNamespace

from django.contrib.auth.models import User
from django.db import connection, transaction
from django.utils import timezone

from apps.problems.casefiles import prepare_tests, read_case
from apps.submissions.grading import snapshot
from judge_bridge.cases import MAX_FIELD, MAX_TOTAL, valid_limits
from . import auto_ai, import_ai, proposals
from .imports import duplicate, fingerprint, log, make_problem, ready
from .management.commands.import_worker import Cancelled, checkpoint, review_run
from .models import AutoSource, CrawlJob, ImportItem


class Repairable(ValueError):
    def __init__(self, stage, message):
        super().__init__(message)
        self.stage = stage


def authorize(item, *, lock=False):
    def rows(model):
        return model.objects.select_for_update() if lock else model.objects

    job = rows(CrawlJob).filter(pk=item.auto_job_id, automatic=True).first()
    if not job or job.state == "cancelled":
        raise Cancelled()
    user = rows(User).filter(pk=job.owner_id, is_active=True, is_staff=True, is_superuser=True).first()
    grant = rows(AutoSource).filter(provider=item.provider, enabled=True).first()
    if not user or not grant or not grant.allows(item.external_id):
        raise ValueError("Quyền chạy tự động hoặc phạm vi nguồn đã thay đổi.")
    if (item.problem_id or item.original.get("edited") or item.kind != "problem"
            or any(t.get("origin") == "manual" for t in item.tests)):
        raise ValueError("Bài đã được xử lý hoặc chỉnh sửa thủ công.")
    return user


def save(item, stage, **changes):
    item.automation["stage"] = stage
    checkpoint(item, "automating", automation=item.automation, **changes)


def prepare(item):
    src = item.original
    if src.get("unsupported") or src.get("via") == "html":
        raise ValueError("Cần duyệt thủ công nguồn hoặc cách chấm của bài.")
    if not all((src.get(k) or "").strip() for k in proposals.FIELDS) or not any(t.get("sample") for t in item.tests):
        raise ValueError("Đề gốc thiếu dữ liệu vào/ra hoặc ví dụ.")
    if not valid_limits(src.get("seconds"), src.get("memory")):
        raise ValueError("Giới hạn gốc vượt cấu hình máy chấm. Không tự giảm giới hạn.")
    warnings = [w for w in src.get("warnings", []) if not w.startswith((
        "Đối chiếu giới hạn gốc", "Chưa có bản dịch", "Chưa có test chấm riêng"))]
    if warnings:
        raise ValueError("Cần đối chiếu nguồn. " + warnings[0])
    if error := duplicate(item):
        raise ValueError(error)
    recipe = str(src.get("generator", "")).startswith("KTDOJ")
    official = any(t["origin"] == "official" for t in item.tests)
    required = 2 if official or (recipe and item.payload.get("alternate")) else 3
    available = import_ai.remaining(import_ai.current())
    if available is not None and available < required:
        raise ValueError(f"Bài này cần ít nhất {required} lượt AI để tự động kiểm chứng. "
                         f"Còn {available} lượt. Chưa gửi yêu cầu AI cho bài này.")
    groups = auto_ai.scoring(src["statement"])
    item.payload.update(seconds=src["seconds"], memory=src["memory"])
    # AI-generated pairs from an earlier manual request are not an oracle.
    item.tests = [t for t in item.tests if t["origin"] != "generated" or recipe]
    item.automation.update(recipe=recipe, groups=groups, base=len(item.tests), official=official)
    save(item, "solution", payload=item.payload, tests=item.tests)


def same_solution(left, right):
    # Reject superficial whitespace/comment changes as a second implementation.
    def normalized(source):
        return re.sub(r"//[^\n]*|/\*.*?\*/|\s+", "", source, flags=re.S)
    return normalized(left) == normalized(right)


def propose(item, stage):
    a = item.automation
    reason = a.get("reason", "") if a.get("repair") == stage else ""
    if a["calls"] >= 4:
        raise ValueError("Đã dùng hết 4 yêu cầu AI.")
    authorize(item)
    a["calls"] += 1
    # Reserve each paid attempt before sending. Never replay a request after an ambiguous crash.
    a["sending"] = stage
    save(item, stage)
    try:
        reply = auto_ai.ask(item, stage, reason)
    except import_ai.ServiceBusy as exc:
        if not exc.sent:
            a["calls"] -= 1
        raise
    except ValueError as exc:
        if not reason and any(s in str(exc) for s in ("JSON", "Chat Completions.", "ngắt do giới hạn token")):
            raise Repairable(stage, "Phản hồi cần đúng định dạng JSON.") from exc
        raise
    finally:
        a.pop("sending", None)
    if reply.get("unsupported"):
        raise ValueError("AI báo đề không rõ hoặc cần checker riêng.")
    groups = reply.get("groups")
    if (groups != a["groups"] or not isinstance(groups, dict)
            or any(type(v) is not int for v in groups.values())):
        raise ValueError("Thang điểm AI không khớp với bảng subtask gốc.")
    try:
        if stage == "solution":
            p = auto_ai.edited(item, reply)
            if p.get("alternate") and same_solution(p["reference"], p["alternate"]):
                raise ValueError("Hai mã lời giải trùng nhau.")
            if auto_ai.scoring(p["statement"]) != groups:
                raise ValueError("Bản dịch làm thay đổi bảng điểm.")
            p.update(scoring="subtasks" if groups else "standard", points=sum(groups.values()) or 100)
            item.payload = p
            item.fingerprint = fingerprint(p["statement"])
        elif stage == "alternate":
            alternate = auto_ai.program(reply, "reference")
            if same_solution(alternate, item.payload["reference"]):
                raise ValueError("Hai mã lời giải trùng nhau.")
            item.payload.update(alternate=alternate, alternate_language="CPP17")
        else:
            if type(reply.get("overflow")) is not bool:
                raise ValueError("Thiếu phân tích nguy cơ tràn số.")
            a.update(generator=auto_ai.program(reply, "generator"), validator=auto_ai.program(reply, "validator"),
                     overflow=reply["overflow"])
            item.payload["wrong"] = auto_ai.program(reply, "wrong")
    except ValueError as exc:
        raise Repairable(stage, str(exc)) from exc
    a[stage + "_ok"] = True
    save(item, stage, payload=item.payload, fingerprint=item.fingerprint)


def run(item, source, language, tests, *, capture=False):
    authorize(item)
    # A validator, generator or partial verification slice has its own ungrouped manifest.
    problem = make_problem(item)
    problem.tests, problem.subtasks = tests, False
    data = snapshot(problem, False, "", review=True)
    sub = SimpleNamespace(source=source, language=language, manifest=data, preview=False)
    return review_run(item, sub, capture=capture)


def output(item, source, language, stdin, stage):
    test = dict(input=stdin, output="", weight=1, sample=False)
    result = run(item, source, language, [test], capture=True)
    value = result.get("output", "")
    if result["verdict"] in ("IE", "AB"):
        raise ValueError("Máy chấm kiểm chứng chưa sẵn sàng.")
    if (result["verdict"] not in ("AC", "WA", "PAC") or not value.strip() or "\0" in value
            or len(value.encode()) > MAX_FIELD):
        raise Repairable(stage, f"Chương trình {stage} trả về {result['verdict']} hoặc dữ liệu không hợp lệ.")
    return value


def classify(item, value, group):
    labels = output(item, item.automation["validator"], "PY3", value, "design").split()
    if not labels or labels[0] != "OK" or (group and "@"+group not in labels):
        raise Repairable("design", "Dữ liệu không hợp lệ hoặc không đạt ràng buộc nhóm.")
    return set(labels[1:]).intersection(auto_ai.CATEGORIES)


def identity(value):
    return hashlib.sha256(value.strip().encode()).digest()


def exhaustive(item):
    # Only waive the minimum for a single, explicitly bounded integer with every value covered.
    spec = item.original["input_format"].replace("$", "")
    match = re.fullmatch(r"\s*(-?\d+)\s*(?:≤|<=|\\leq?)\s*\w+\s*(?:≤|<=|\\leq?)\s*(-?\d+)\s*", spec)
    if not match:
        return False
    low, high = map(int, match.groups())
    return (0 <= high-low < 20 and
            {read_case(t)["input"].strip() for t in item.tests} == {str(n) for n in range(low, high+1)})


def generate(item):
    a, p = item.automation, item.payload
    groups = a["groups"]
    categories = list(auto_ai.CATEGORIES[:7 if a["overflow"] else 6])
    required = set(categories)
    seen, total = set(), 0
    for t in item.tests:
        pair = read_case(t)
        key = identity(pair["input"])
        if key in seen:
            raise ValueError("Trùng đầu vào trong bộ test có sẵn.")
        seen.add(key)
        total += sum(len(pair[k].encode()) for k in ("input", "output"))
    base = a["base"]
    if not a.get("validator_checked") and identity("") not in seen:
        response = output(item, a["validator"], "PY3", "\n", "design")
        if response.strip() != "INVALID":
            raise Repairable("design", "Bộ kiểm tra phải từ chối đầu vào trống bằng INVALID.")
        a["validator_checked"] = True
    # Preserve local recipe answers and all source examples/official tests.
    for i in range(a.get("checked", 0), base):
        test = item.tests[i]
        value = read_case(test)["input"]
        group = ""
        if groups and not test["sample"]:
            group = test.get("batch", "").split(" ")[0]
            if group not in groups or test["weight"] != groups[group]:
                raise ValueError("Không ghép được test sẵn có với nhóm gốc.")
            test["batch"] = group
        labels = classify(item, value, group)
        if not test["sample"]:
            a["coverage"] = sorted(set(a.get("coverage", [])) | labels)
        a["checked"] = i+1
        save(item, "validate", tests=item.tests)
    hidden = sum(not t["sample"] for t in item.tests)
    target = min(100 - (len(item.tests)-hidden), max(36, len(groups)*3))
    a["total"] = target
    for index in range(a.get("index", 0), 60):
        missing = required.difference(a.get("coverage", []))
        absent = set(groups) - {t.get("batch") for t in item.tests}
        if len(item.tests) >= 100 or (not absent and not missing and hidden >= target):
            break
        if not absent and hidden and exhaustive(item):
            break
        group = min(absent) if absent else (list(groups)[index % len(groups)] if groups else "")
        category = categories[index % len(categories)] if index < 36 or not missing else sorted(missing)[index % len(missing)]
        seed = item.pk * 100 + index
        raw = output(item, a["generator"], "PY3", f"{seed} {category} {group or '0'}\n", "design")
        key = identity(raw)
        if key not in seen:
            labels = classify(item, raw, group)
            answer = output(item, p["reference"], p["language"], raw, "solution")
            total += len(raw.encode()) + len(answer.encode())
            if total > MAX_TOTAL:
                break
            test = dict(input=raw, output=answer, origin="generated", sample=False, weight=groups.get(group, 1))
            if group:
                test["batch"] = group
            item.tests.extend(prepare_tests([test]))
            a["coverage"] = sorted(set(a.get("coverage", [])) | labels)
            hidden += 1
            seen.add(key)
        a.update(index=index+1, done=hidden)
        save(item, "generate", tests=item.tests)
    if set(groups) != {t["batch"] for t in item.tests if not t["sample"] and t.get("batch")}:
        raise Repairable("design", "Thiếu test cho một số subtask.")
    missing = required.difference(a.get("coverage", []))
    if (missing or hidden < 20) and not exhaustive(item):
        raise Repairable("design", "Test ẩn chưa đủ hoặc thiếu nhóm " + ", ".join(sorted(missing)))
    ready(item)
    save(item, "verify", tests=item.tests)


def verify(item):
    a, p = item.automation, item.payload
    runs = a.setdefault("runs", {})
    for key, lang in (("reference", p["language"]), ("alternate", p.get("alternate_language", "CPP17")),
                      ("wrong", p["language"])):
        if key == "alternate" and a["official"] and not p.get(key):
            continue
        if key in runs:
            continue
        # Release the shared grading slot frequently on small servers.
        failed, killed = [], False
        for start in range(0, len(item.tests), 5):
            tests = item.tests[start:start+5]
            result = run(item, p[key], lang, tests)
            verdict = result["verdict"]
            if verdict in ("IE", "AB"):
                raise ValueError("Máy chấm kiểm chứng bị gián đoạn.")
            if key != "wrong" and verdict != "AC":
                stage = "alternate" if key == "alternate" else "solution"
                raise Repairable(stage, f"Lời giải {key} không đạt ({verdict}).")
            if key == "wrong" and verdict not in ("WA", "PAC", "AC"):
                raise Repairable("design", f"Mã sai phải chạy được và trả lời sai, nhận {verdict}.")
            for case in result["cases"]:
                if case["verdict"] in ("WA", "PAC"):
                    if tests[case["position"]-1]["sample"]:
                        raise Repairable("design", "Lời giải sai cần vượt qua các ví dụ gốc.")
                    killed = True
                    failed.append(start+case["position"])
        if key == "wrong" and not killed:
            raise Repairable("design", "Không phát hiện được lời giải sai trên test ẩn.")
        runs[key] = {"verdict": "WA" if killed else "AC", "language": lang, "failed": failed}
        save(item, "verify")


@transaction.atomic
def publish(item):
    if item.problem_id:
        raise Cancelled()
    actor = authorize(item, lock=True)
    current = ImportItem.objects.select_for_update().filter(
        pk=item.pk, updated=item.updated, auto_job_id=item.auto_job_id, state="automating",
        problem=None).first()
    if not current:
        raise Cancelled()
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(64673013)")
    ready(current)
    a = current.automation
    runs = a.get("runs", {})
    if (a["stage"] != "verify" or runs.get("reference", {}).get("verdict") != "AC"
            or (not a["official"] and runs.get("alternate", {}).get("verdict") != "AC")
            or runs.get("wrong", {}).get("verdict") != "WA"):
        raise ValueError("Thiếu kết quả kiểm chứng.")
    current.problem = make_problem(current)
    current.problem.status = "public"
    current.problem.save()
    current.state = "published"
    current.error = ""
    a["stage"] = "published"
    current.verification = {"verdict": "AC", "runs": runs, "time": timezone.now().isoformat()}
    current.save()
    log(actor, current, "tự động công khai")


def automate(item):
    a = item.automation
    if a.get("sending"):
        raise ValueError("Yêu cầu AI đã gửi nhưng chưa rõ kết quả. Cần kiểm tra trước khi chạy lại.")
    if "base" not in a:
        prepare(item)
    while True:
        try:
            if not a.get("solution_ok"):
                propose(item, "solution")
            if not a.get("alternate_ok") and not a["official"]:
                if a["recipe"] and item.payload.get("alternate"):
                    item.payload["alternate_language"] = "CPP17"
                    a["alternate_ok"] = True
                else:
                    propose(item, "alternate")
            if not a.get("design_ok"):
                propose(item, "design")
            if a["stage"] != "verify":
                generate(item)
            verify(item)
            publish(item)
            return
        except Repairable as exc:
            if a.get("repair") or a["calls"] >= 4:
                raise
            a["reason"] = str(exc)
            a["repair"] = exc.stage
            a.pop(exc.stage+"_ok", None)
            if exc.stage == "alternate":
                item.payload["alternate"] = ""
            if exc.stage == "solution" and a["recipe"]:
                raise
            # A revised program invalidates all derived answers and verification.
            item.tests = item.tests[:a["base"]]
            a.update(index=0, checked=0, done=0, coverage=[], runs={}, validator_checked=False)
            save(item, exc.stage, tests=item.tests, payload=item.payload)
