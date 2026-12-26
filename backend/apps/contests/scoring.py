"""Pilot rules for §3.4. Only the published Run contributes to a standing."""
from collections import defaultdict
from hashlib import sha256
from math import isfinite

from django.core.exceptions import ValidationError
from django.db.models import Exists, F, OuterRef, Q
from django.utils import timezone

from apps.submissions.models import Run, Submission

from .models import Entry


def validate_problems(problems):
    if not problems:
        raise ValidationError("Hãy chọn ít nhất một bài thi.")
    for problem in problems:
        if problem.status != "public":
            raise ValidationError("Thử nghiệm chỉ dùng bài luyện tập công khai.")
        problem.clean()
        groups = {}
        for test in problem.tests:
            batch = test.get("batch", "")
            if not isinstance(batch, str) or (batch and groups.setdefault(batch, test["weight"]) != test["weight"]):
                raise ValidationError(f"{problem.code} có nhóm test không cùng thang điểm.")


def group_scores(cases):
    # Separate namespaces prevent a named batch from colliding with a test position.
    groups, maxima = {}, {}
    for case in cases:
        key = ("batch", case["batch"]) if case.get("batch") else ("test", case["position"])
        score, weight = case["points"], case["maximum"]
        if (not isfinite(score) or not isfinite(weight) or weight <= 0 or not 0 <= score <= weight
                or maxima.setdefault(key, weight) != weight):
            raise ValueError("Invalid group score")
        groups[key] = min(groups.get(key, weight), score)
    if not groups:
        raise ValueError("Missing group scores")
    return groups, maxima


def score_cell(contest, problem, submissions, start):
    maximum = contest.maximum(problem)
    best = elapsed = before = attempts = 0
    pending = False
    groups, maxima = {}, {}
    for submission in submissions:
        run = submission.current
        if submission.in_flight:
            pending = True
        if run and run.state == "CE":
            continue
        if (not run or run.state != "D" or not run.verdict or run.verdict in ("AB", "IE", "SC")
                or any(case.get("verdict") == "SC" for case in run.cases)):
            pending = True
            continue
        if not isinstance(submission.scale, (float, int)) or submission.scale <= 0:
            pending = True
            continue
        if contest.format == "ICPC":
            value = int(run.verdict == "AC" and run.points == submission.scale)
        elif contest.format == "IOI":
            try:
                raw, weights = group_scores(run.cases)
            except (KeyError, TypeError, ValueError):
                pending = True
                continue
            if maxima and weights != maxima:
                pending = True
                continue
            maxima = weights
            for key, points in raw.items():
                groups[key] = max(groups.get(key, 0), points)
            value = round(sum(groups.values()) * maximum / sum(maxima.values()), 3)
        else:
            if run.points is None or not 0 <= run.points <= submission.scale:
                pending = True
                continue
            value = round(run.points * maximum / submission.scale, 3)
        if value < maximum and not (contest.partial and submission.partial_allowed):
            value = 0
        if value > best:
            best = value
            elapsed = (submission.created - start).total_seconds()
            before = attempts
        attempts += 1

    return {
        "points": best, "solved": best == maximum, "elapsed": elapsed,
        "attempts": len(submissions), "penalty": before * contest.penalty, "pending": pending,
        "first": False,
    }


def individual_score(submission):
    """Scale one entry submission using the same rules as a single-row standing."""
    contest = submission.entry.contest
    maximum = contest.maximum(submission.problem)
    points = None
    if submission.current and submission.current.state == "D":
        submission.in_flight = False
        submission.scale = submission.manifest.get("maximum", submission.problem.points)
        submission.partial_allowed = submission.manifest.get("partial", submission.problem.partial)
        cell = score_cell(contest, submission.problem, [submission], submission.entry.begins)
        if not cell["pending"]:
            points = cell["points"]
    return {"points": points, "maximum": maximum, "contest": contest.pk,
            "format": contest.format, "virtual": submission.entry.virtual}


def ranking_key(contest, row):
    if contest.format == "IOI":
        return (-row["points"], row["time"] if contest.ioi_time else 0)
    return (-row["points"], row["time"], row["last"])


def visible_submissions(contest, now, virtual=None):
    start, end = (virtual.begins, virtual.deadline) if virtual else (contest.start, contest.end)
    if not virtual and contest.frozen(now):
        end = contest.freeze
    roster = Entry.participants.through.objects.filter(
        entry_id=OuterRef("entry_id"), user_id=OuterRef("user_id"),
    )
    qs = Submission.objects.filter(
        Q(entry__team__isnull=True, entry__user_id=F("user_id"))
        | (Q(entry__team__isnull=False) & Exists(roster)),
        entry__contest=contest, entry__virtual=bool(virtual), entry__accepted=True,
        preview=False, created__gte=start, created__lt=end,
        problem__in=contest.problems.all(),
    )
    if virtual:
        qs = qs.filter(entry=virtual)
    return qs.order_by("created", "pk")


def standings(contest, now=None, *, virtual=None, problems=None):
    """Return a consistent public projection or one private virtual session."""
    now = now or timezone.now()
    if not contest.published or contest.cancellation_reason or (not virtual and now < contest.start):
        return {"rows": [], "pending": False, "version": ""}
    if problems is None:
        problems = list(contest.problems.only("pk", "points", "partial").order_by("pk"))
    entries = contest.entries.filter(accepted=True, virtual=bool(virtual)).order_by("pk")
    if virtual:
        entries = entries.filter(pk=virtual.pk)
    entries = list(entries)
    entry_ids = {e.pk for e in entries}
    live = Run.objects.filter(submission=OuterRef("pk"), state__in=("QU", "P", "G"))
    submissions = visible_submissions(contest, now, virtual).annotate(
        in_flight=Exists(live), scale=F("manifest__maximum"), partial_allowed=F("manifest__partial"),
    ).select_related("current").only(
        "entry_id", "user_id", "problem_id", "created", "current__id", "current__state", "current__finished",
        "current__verdict", "current__points", "current__cases",
    )
    grouped = defaultdict(list)
    version = sha256()
    by_id = {p.pk: p for p in problems}
    for s in submissions.iterator(chunk_size=200):
        if s.problem_id not in by_id or s.entry_id not in entry_ids:
            continue
        p = by_id[s.problem_id]
        if s.scale is None:
            s.scale = p.points
        if s.partial_allowed is None:
            s.partial_allowed = p.partial
        if not virtual and contest.frozen(now):
            # A pre-freeze receipt may still be waiting for its first result.
            if s.current and s.current.finished and s.current.finished >= contest.freeze:
                s.current = None
            s.in_flight = False
        grouped[s.entry_id, s.problem_id].append(s)
        version.update(f"{s.pk}/{s.current_id}/{int(s.in_flight)};".encode())

    first = {}
    rows = []
    start = virtual.begins if virtual else contest.start
    for entry in entries:
        cells = [score_cell(contest, p, grouped[entry.pk, p.pk], start) for p in problems]
        for i, cell in enumerate(cells):
            if cell["solved"]:
                first[i] = min(first.get(i, cell["elapsed"]), cell["elapsed"])
        last = max((cell["elapsed"] for cell in cells), default=0)
        penalty = sum(cell["penalty"] for cell in cells)
        if contest.format == "ICPC":
            # Whole elapsed minutes per solve. The final tie-break retains the exact instant.
            total = sum(int(cell["elapsed"] // 60) for cell in cells) + penalty
        else:
            elapsed = last if contest.lso else sum(cell["elapsed"] for cell in cells)
            total = round(elapsed + 60 * penalty, 6)
        rows.append({
            "entry_id": entry.pk, "name": entry.name, "user_id": entry.user_id, "team_id": entry.team_id,
            "points": round(sum(cell["points"] for cell in cells), 3), "time": total, "penalty": penalty,
            "last": last, "cells": cells, "attempts": sum(cell["attempts"] for cell in cells),
            "pending": any(cell["pending"] for cell in cells),
        })
    rows.sort(key=lambda row: ranking_key(contest, row))
    previous = None
    rank = 0
    for i, row in enumerate(rows, 1):
        key = ranking_key(contest, row)
        if key != previous:
            rank = i
        previous = key
        row["rank"] = rank
        for j, cell in enumerate(row["cells"]):
            cell["first"] = cell["solved"] and first[j] == cell["elapsed"]
        version.update(repr(row).encode())
    return {"rows": rows, "pending": any(r["pending"] for r in rows), "version": version.hexdigest()[:12]}
