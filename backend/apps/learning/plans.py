"""Deterministic pilot ordering, explanations and immutable plan revisions."""
from django.core import signing

from common.api import fail
from .catalog import positive
from .models import Plan
from .progress import problem_info

SALT = "learning.plan.preview"
PRIORITY = {"weak": 0, "mixed": 1, None: 2, "strong": 3}


def ordered_topics(progress, goal=None):
    units, stats = progress.units, progress.stats
    if not units:
        fail(progress.issue or "Chưa có bộ học hợp lệ.", 409)
    if goal is not None and (not positive(goal) or goal not in units):
        fail("Mục tiêu không thuộc bộ học hiện tại.")
    remaining = set(units)
    if goal:
        remaining = set()
        while goal:
            remaining.add(goal)
            goal = stats[goal]["requires"]
    if any(stats[tid]["issue"] for tid in remaining):
        fail("Không đủ nội dung cho mục tiêu này. Hãy chọn một chủ đề còn khả dụng.", 409)
    order = []
    while remaining:
        ready = (tid for tid in remaining if stats[tid]["requires"] not in remaining)
        selected = min(ready, key=lambda tid: (PRIORITY[stats[tid]["strength"]], tid))
        order.append(selected)
        remaining.remove(selected)
    return order


def explanation(stat):
    if stat["blocked"]:
        return "Học sau khi hoàn thành các chủ đề tiên quyết."
    attempted, solved = stat["attempted"], stat["solved"]
    if stat["strength"] == "weak":
        return f"Cần luyện thêm. Chưa có AC trong {attempted} bài đã chấm."
    if stat["strength"] == "mixed":
        return f"Ôn lại các bài chưa đạt. Đã AC {solved}/{attempted} bài đã chấm."
    if stat["strength"] == "strong":
        return f"Đã AC cả {solved} bài đã chấm. Có thể luyện mở rộng."
    return f"Theo thứ tự mặc định. Cần thêm {stat['minimum'] - attempted} bài có kết quả để nhận xét."


def suggestions(progress, order):
    if not any(progress.stats[t]["attempted"] for t in order):
        return []
    result = []
    for tid in order:
        p = progress.next_problem(tid)
        if p is None:
            continue
        record = progress.records[p.pk]
        why = (f"Lần chấm gần nhất là {record.verdict}. Ưu tiên sửa bài này." if record.verdict
               else "Bài chưa giải có độ khó thấp nhất còn phù hợp.")
        result.append({**problem_info(p, record), "reason": f"{explanation(progress.stats[tid])} {why}"})
        if len(result) == 4:
            break
    return result


def proposal(progress, goal, previous):
    order = ordered_topics(progress, goal)
    old = previous.topic_ids if previous else []
    old_data = previous.assessment if previous else {}
    focus, evidence, steps = {}, {}, []
    for index, tid in enumerate(order):
        stat = progress.stats[tid]
        p = progress.next_problem(tid)
        focus[str(tid)] = p.pk if p else None
        evidence[str(tid)] = {k: stat[k] for k in ("solved", "attempted", "total", "complete", "mastery")}
        steps.append({
            "topic": tid, "reason": explanation(stat),
            "from": old.index(tid) + 1 if tid in old else None, "to": index + 1,
            "problem": problem_info(p, progress.records[p.pk]) if p else None,
            "refocused": tid in old and old_data.get("focus", {}).get(str(tid)) != focus[str(tid)],
        })
    snapshot = {
        "algorithm": progress.edition.algorithm, "generation": progress.generation, "goal": goal,
        "assessment": progress.session.id if progress.session and progress.session.finished else None,
        "focus": focus, "evidence": evidence,
    }
    changed = (not previous or order != old or old_data.get("goal") != goal
               or previous.version != progress.edition.version or old_data.get("focus") != focus)
    return {
        "goal": goal, "steps": steps, "removed": [tid for tid in old if tid not in order],
        "changed": changed, "default": not any(progress.stats[t]["attempted"] for t in order),
        "version": progress.edition.version, "generation": progress.generation,
    }, snapshot


def review_key(user, progress, goal, current):
    return [user.pk, progress.generation, goal, current.pk if current else None]


def verify_preview(token, key):
    try:
        if isinstance(token, str) and token.isascii() and signing.loads(token, salt=SALT, max_age=1800) == key:
            return
    except signing.BadSignature:
        pass
    fail("Kết quả hoặc kế hoạch đã thay đổi, hoặc bản xem trước đã hết hạn. Hãy xem lại trước khi xác nhận.", 409)


def save_plan(user, progress, preview, snapshot):
    return Plan.objects.create(
        user=user, version=progress.edition.version, assessment=snapshot,
        topic_ids=[s["topic"] for s in preview["steps"]],
    )


def plan_info(plan):
    data = plan.assessment
    return {
        "id": plan.pk, "created": plan.created, "version": plan.version,
        "goal": data.get("goal"), "topics": plan.topic_ids, "algorithm": data.get("algorithm"),
        "generation": data.get("generation"), "evidence": data.get("evidence", {}),
        "assessment": data.get("assessment"),
    }
