"""Official standings and private, time-aligned replays of past contests."""
from collections import defaultdict
from datetime import timedelta
from hashlib import sha256
from math import isfinite

from django.core.exceptions import ValidationError
from django.db.models import Exists, F, OuterRef, Prefetch, Q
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


def score_cell(contest, problem, submissions, start, *, replay=False):
    maximum = contest.maximum(problem)
    best = elapsed = before = attempts = wrong = 0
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
        if run.verdict != "AC":
            wrong += 1
        attempts += 1

    return {
        "points": best, "solved": best == maximum, "elapsed": elapsed,
        "attempts": len(submissions), "penalty": before * contest.penalty, "pending": pending,
        "first": False,
        **({"wrong": wrong} if replay else {}),
    }


def individual_score(submission, *, manifest=None):
    """Scale one entry submission using the same rules as a single-row standing."""
    contest = submission.entry.contest
    maximum = contest.maximum(submission.problem)
    points = None
    if submission.current and submission.current.state == "D":
        submission.in_flight = False
        if manifest is None:
            manifest = submission.manifest
        submission.scale = manifest.get("maximum", submission.problem.points)
        submission.partial_allowed = manifest.get("partial", submission.problem.partial)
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


def _historical_submissions(submissions, cutoff):
    """Reconstruct the result published by the judge at cutoff, including rejudges."""
    runs = Run.objects.filter(
        finished__lte=cutoff, state__in=("D", "CE"),
    ).only("submission_id", "state", "verdict", "points", "cases").order_by("-finished", "-pk")
    live = Run.objects.filter(submission=OuterRef("pk"), created__lte=cutoff).filter(
        Q(finished__gt=cutoff) | Q(finished=None, state__in=("QU", "P", "G"))
    )
    return submissions.filter(created__lte=cutoff).annotate(in_flight=Exists(live)).prefetch_related(
        Prefetch("runs", queryset=runs, to_attr="past_runs")
    )


def standings(contest, now=None, *, virtual=None, problems=None, replay=False):
    """Return a consistent public projection or one private virtual session."""
    now = now or timezone.now()
    if not contest.published or contest.cancellation_reason or (not virtual and now < contest.start):
        return {"rows": [], "pending": False, "version": ""}
    if problems is None:
        problems = list(contest.ordered_problems().only("pk", "points", "partial"))
    entries = contest.entries.filter(accepted=True, virtual=bool(virtual)).order_by("pk")
    if virtual:
        entries = entries.filter(pk=virtual.pk)
    entries = list(entries)
    entry_ids = {e.pk for e in entries}
    submissions = visible_submissions(contest, now, virtual).annotate(
        scale=F("manifest__maximum"), partial_allowed=F("manifest__partial"),
    )
    fields = ("entry_id", "user_id", "problem_id", "created")
    historical = replay and not virtual and now < contest.end
    if historical:
        # Freeze is exclusive for both submissions and completed runs.
        cutoff = contest.freeze - timedelta(microseconds=1) if contest.frozen(now) else now
        submissions = _historical_submissions(submissions.only(*fields), cutoff)
    else:
        if virtual:
            submissions = submissions.filter(created__lte=now)
        live = Run.objects.filter(submission=OuterRef("pk"), state__in=("QU", "P", "G"))
        submissions = submissions.annotate(in_flight=Exists(live)).select_related("current").only(
            *fields, "current__id", "current__state", "current__finished",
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
        if historical:
            # A failed rejudge or skipped case never replaces an earlier published result.
            s.current = next((run for run in s.past_runs
                              if not any(case.get("verdict") == "SC" for case in run.cases)), None)
            del s.past_runs
        elif not virtual and contest.frozen(now):
            # A pre-freeze receipt may still be waiting for its first result.
            if s.current and s.current.finished and s.current.finished >= contest.freeze:
                s.current = None
            s.in_flight = False
        grouped[s.entry_id, s.problem_id].append(s)
        version.update(f"{s.pk}/{s.current_id}/{int(s.in_flight)};".encode())

    rows = []
    start = virtual.begins if virtual else contest.start
    for entry in entries:
        cells = [score_cell(contest, p, grouped[entry.pk, p.pk], start, replay=replay) for p in problems]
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
    return _rank(contest, rows, version)


def _rank(contest, rows, version):
    first = {}
    for row in rows:
        for i, cell in enumerate(row["cells"]):
            if cell["solved"]:
                first[i] = min(first.get(i, cell["elapsed"]), cell["elapsed"])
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


def replay_boards(contest, practice, now, problems=None):
    """Return the official snapshot and a separately ranked copy with just this virtual entry."""
    if problems is None:
        problems = list(contest.ordered_problems().only("pk", "points", "partial"))
    elapsed = min(max(now - practice.begins, timedelta()), contest.end - contest.start)
    replay_at = contest.start + elapsed
    official = standings(contest, replay_at, problems=problems, replay=True)
    personal = standings(contest, now, virtual=practice, problems=problems, replay=True)
    # Ranks and first solves can change in the simulation, never in the official snapshot.
    rows = [dict(row, cells=[cell.copy() for cell in row["cells"]]) for row in official["rows"]]
    rows.extend(personal["rows"])
    version = sha256((official["version"] + personal["version"]).encode())
    combined = _rank(contest, rows, version)
    combined.update(replay_at=replay_at, elapsed=int(elapsed.total_seconds()),
                    frozen=contest.frozen(replay_at), finished=now >= practice.deadline)
    return official, combined
