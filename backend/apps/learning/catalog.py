"""Public catalogue and publication checks shared by the pilot and the admin."""
from django.core.exceptions import ValidationError

from apps.problems.models import Problem, Topic

ALGORITHM = "pilot-1"
DIFFICULTY = {"Dễ": 0, "Trung bình": 1, "Khó": 2}


def catalog():
    topics = {t.pk: t for t in Topic.objects.order_by("id")}
    problems = {
        p.pk: p for p in Problem.objects.filter(status="public").only(
            "id", "topic_id", "title", "code", "difficulty", "version"
        ).order_by("id")
    }
    return topics, problems


def by_topic(problems):
    groups = {}
    for p in sorted(problems.values(), key=lambda p: (DIFFICULTY.get(p.difficulty, 3), p.pk)):
        groups.setdefault(p.topic_id, []).append(p)
    return groups


def positive(value):
    return type(value) is int and value > 0


def validate_units(units, topics, problems, *, publishing=True):
    if not isinstance(units, list) or not units:
        raise ValidationError("Bộ học chưa có chủ đề.")
    groups = by_topic(problems)
    indexed = {}
    for unit in units:
        if not isinstance(unit, dict) or not positive(unit.get("topic")):
            raise ValidationError("Mỗi chủ đề phải có mã số hợp lệ.")
        tid = unit["topic"]
        topic = topics.get(tid)
        if not topic or tid in indexed:
            raise ValidationError("Chủ đề bị trùng hoặc đã ngừng cung cấp.")
        parent = unit.get("requires")
        if (parent is not None and not positive(parent)) or parent != topic.prerequisite_id:
            raise ValidationError("Quan hệ tiên quyết đã thay đổi. Cần công bố lại bộ học.")
        if not isinstance(unit.get("lesson"), str) or not unit["lesson"].strip():
            raise ValidationError("Mỗi chủ đề cần có nội dung bài học.")
        for key in ("target", "minimum"):
            if not positive(unit.get(key)) or (publishing and unit[key] > len(groups.get(tid, []))):
                raise ValidationError("Số bài yêu cầu phải dương và không vượt số bài công khai.")
        check = unit.get("test")
        if check is not None:
            if not positive(check) or parent is not None:
                raise ValidationError("Bài đánh giá đầu vào phải thuộc chủ đề không có tiên quyết.")
            if publishing and (check not in problems or problems[check].topic_id != tid):
                raise ValidationError("Bài đánh giá phải công khai và thuộc đúng chủ đề.")
        indexed[tid] = unit
    checked = set()
    for tid in indexed:
        chain = set()
        while tid is not None and tid not in checked:
            if tid in chain:
                raise ValidationError("Quan hệ tiên quyết tạo vòng lặp.")
            if tid not in indexed:
                raise ValidationError("Bộ học thiếu chủ đề tiên quyết.")
            chain.add(tid)
            tid = indexed[tid].get("requires")
        checked.update(chain)
    if not any(u.get("test") for u in units):
        raise ValidationError("Chưa cấu hình bài đánh giá đầu vào.")
    return {tid: indexed[tid] for tid in topics if tid in indexed}
