from collections import defaultdict
from copy import deepcopy

from apps.problems.casefiles import prepare_tests
from judge_bridge.cases import INLINE_BUDGET, PROFILE, SMALL_FIELD, digest
from judge_bridge.protocol import ProtocolError

LANGUAGES = {"CPP17": "C++17 (GCC 12)", "PY3": "Python 3.12"}


def active_languages(station=None):
    if station is None:
        from .models import Station
        station = Station.objects.first()
    if not station:
        return {}
    return {key: LANGUAGES[key] for key, enabled in (
        ("CPP17", station.cpp17), ("PY3", station.python3)
    ) if enabled}


def snapshot(problem, preview, stdin):
    problem.clean()
    tests = [{"input": stdin, "output": "", "weight": 1}] if preview else problem.tests
    # Review jobs can use unsaved problems. Keep the common, already staged
    # submission path free of volume I/O, including when a student runs a preview.
    inline = [t for t in tests if "files" not in t]
    sizes = [len(t[key].encode()) for t in inline for key in ("input", "output")]
    if not preview and (sum(sizes) > INLINE_BUDGET or max(sizes, default=0) > SMALL_FIELD
                        or any(not t.get("sample") and ("origin" in t or len(tests) > 12) for t in inline)):
        tests = prepare_tests(tests)
    data = {
        "profile": PROFILE, "version": problem.version,
        "seconds": problem.seconds, "memory": problem.memory,
        "maximum": problem.points, "partial": problem.partial,
        "tests": deepcopy(tests),
    }
    data["checksum"] = digest(data)
    return data


def score(attempt, manifest, preview):
    summary = attempt.summary()
    cases = []
    groups = defaultdict(list)
    tests = manifest["tests"]
    for pos, result in enumerate(attempt.results):
        test = tests[pos]
        batch = str(test.get("batch") or "")
        groups[("group", batch) if batch else ("test", pos)].append((result.points, test["weight"]))
        cases.append({"position": pos + 1, "verdict": result.verdict, "points": result.points,
                      "maximum": test["weight"], "seconds": result.seconds,
                      "memory": result.memory_kib, "batch": batch})
    if attempt.state == "D":
        if preview:
            summary["points"] = None
            if summary["verdict"] in ("AC", "WA", "PAC"):
                summary["verdict"] = "RUN"
            cases = []
        else:
            points = sum(min(x[0] for x in group) for group in groups.values())
            total = sum(max(x[1] for x in group) for group in groups.values())
            if not total or not 0 <= points <= total:
                raise ProtocolError("Invalid total")
            summary["points"] = round(points * manifest["maximum"] / total, 3) if (
                points == total or manifest["partial"]) else 0
    return dict(state=summary["state"], verdict=summary["verdict"], points=summary["points"],
                seconds=summary.get("seconds"), memory=summary.get("memory_kib"), cases=cases)
