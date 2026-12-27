from collections import defaultdict
from copy import deepcopy

from apps.problems.casefiles import prepare_tests
from judge_bridge.cases import INLINE_BUDGET, PROFILE, SMALL_FIELD, digest
from judge_bridge.protocol import ProtocolError

from .languages import LANGUAGES, LEGACY, REGISTRY


def active_languages(station=None, pool=None):
    if station is None:
        from .models import Station
        station = Station.objects.first()
    if not station or not station.enabled:
        return {}
    if pool is None:
        from .queueing import workers
        pool = list(workers())
    ready = set(station.runtimes if station.runtimes is not None else LEGACY)
    if pool:
        ready.intersection_update(code for worker in pool for code in worker.runtimes)
    return {code: lang.label for code, lang in REGISTRY.items()
            if code in ready and getattr(station, lang.switch)}


def snapshot(problem, preview, stdin, *, review=False):
    problem.clean()
    tests = [{"input": stdin, "output": "", "weight": 1}] if preview else problem.tests
    # The review judge verifies the original examples too. Student points come only from hidden groups.
    grouped = problem.subtasks and not preview and not review
    if grouped:
        tests = [test for test in tests if not test.get("sample")]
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
    if grouped:
        data["subtasks"] = True
    data["checksum"] = digest(data)
    return data


def scaled_points(earned, total, maximum):
    """Keep the last thousandth for a complete solution, even on a small scale."""
    if earned == total:
        return maximum
    return min(round(earned * maximum / total, 3), round(maximum - 0.001, 3))


def score(attempt, manifest, preview):
    summary = attempt.summary()
    cases = []
    groups = defaultdict(list)
    tests = manifest["tests"]
    for pos, result in enumerate(attempt.results):
        test = tests[pos]
        batch = str(test.get("batch") or "")
        earned = result.points
        if manifest.get("subtasks") and result.verdict != "AC":
            earned = 0
        groups[("group", batch) if batch else ("test", pos)].append((earned, test["weight"]))
        cases.append({"position": pos + 1, "verdict": result.verdict, "points": earned,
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
            summary["points"] = scaled_points(points, total, manifest["maximum"]) if (
                points == total or manifest["partial"]) else 0
            if manifest.get("subtasks") and 0 < points < total:
                summary["verdict"] = "PAC"
    return dict(state=summary["state"], verdict=summary["verdict"], points=summary["points"],
                seconds=summary.get("seconds"), memory=summary.get("memory_kib"), cases=cases)
