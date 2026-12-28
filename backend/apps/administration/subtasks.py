"""Map the test numbers displayed in review to the judge's independent batches."""
import re

from common.api import fail, text


def grouped_tests(tests):
    groups = {}
    for index, t in enumerate(tests, 1):
        if t.get("sample") or not t.get("batch"):
            continue
        group = groups.setdefault(t["batch"], dict(name=t["batch"], points=t["weight"], tests=[]))
        group["tests"].append(str(index))
    return [{**g, "tests": ", ".join(g["tests"])} for g in groups.values()]


def assign_groups(tests, groups, maximum):
    if not isinstance(groups, list) or not 1 <= len(groups) <= 100:
        fail("Hãy tạo ít nhất một subtask.")
    hidden = {i for i, t in enumerate(tests, 1) if not t.get("sample")}
    names = set()
    total = 0
    for group in groups:
        if not isinstance(group, dict):
            fail("Subtask không hợp lệ.")
        name = text(group, "name", 32)
        points = group.get("points")
        if name in names or type(points) is not int or not 1 <= points <= 1000:
            fail("Tên subtask phải khác nhau và điểm mỗi nhóm phải là số nguyên từ 1 đến 1000.")
        names.add(name)
        total += points
        for part in text(group, "tests", 1000).split(","):
            match = re.fullmatch(r"([1-9][0-9]{0,2})(?:\s*-\s*([1-9][0-9]{0,2}))?", part.strip())
            if not match:
                fail("Nhập số test cách nhau bằng dấu phẩy hoặc khoảng như 2-5.")
            start, end = int(match[1]), int(match[2] or match[1])
            if not start <= end <= len(tests):
                fail(f"Khoảng test của nhóm {name} không hợp lệ.")
            for index in range(start, end+1):
                if index not in hidden:
                    fail(f"Test #{index} là ví dụ hoặc đã được phân nhóm.")
                hidden.remove(index)
                tests[index-1].update(batch=name, weight=points)
    if hidden:
        fail(f"Chưa phân nhóm cho test #{min(hidden)}.")
    if total != maximum:
        fail(f"Tổng điểm các subtask là {total}, cần đúng {maximum}.")
    for t in tests:
        if t.get("sample"):
            t.pop("batch", None)
            t["weight"] = 1
