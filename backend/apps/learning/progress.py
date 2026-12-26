"""Derive learning data from the published judge generation on every request."""
from dataclasses import dataclass
from hashlib import sha256
import json

from django.core.exceptions import ValidationError

from apps.submissions.models import Submission

from .catalog import ALGORITHM, by_topic, catalog, validate_units
from .models import Assessment, Curriculum

GRADED = {"AC", "PAC", "WA", "MLE", "TLE", "IR", "RTE", "OLE"}


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


@dataclass
class Record:
    verdict: str = ""
    submission: int | None = None
    run: int | None = None
    pending: bool = False
    excluded: bool = False

    def add(self, sid, rid, state, verdict):
        if not rid or state in ("QU", "P", "G"):
            self.pending = True
        elif state == "D" and verdict in GRADED:
            # The latest graded attempt is representative unless any AC survives.
            if self.verdict != "AC":
                self.verdict, self.submission, self.run = verdict, sid, rid
        else:
            self.excluded = True


def problem_info(p, record):
    return {
        "code": p.code, "title": p.title, "difficulty": p.difficulty, "topic": p.topic_id,
        "verdict": record.verdict or None, "pending": record.pending, "excluded": record.excluded,
    }


class Progress:
    def __init__(self, user, *, lock=False):
        curricula = Curriculum.objects.filter(published=True)
        self.edition = (curricula.select_for_update() if lock else curricula).first()
        self.topics, self.problems = catalog()
        self.groups = by_topic(self.problems)
        self.units = {}
        self.issue = ""
        if not self.edition or self.edition.algorithm != ALGORITHM:
            self.issue = "Chưa cấu hình mô hình học tập thử nghiệm."
        else:
            try:
                self.units = validate_units(self.edition.units, self.topics, self.problems, publishing=False)
            except ValidationError as exc:
                self.issue = " ".join(exc.messages)

        self.session = Assessment.objects.filter(user=user, curriculum=self.edition).first() if self.edition else None
        self.records = {pid: Record() for pid in self.problems}
        self.tests = {u["test"]: Record() for u in self.units.values() if u.get("test")}
        self.test_available = bool(self.tests) and all(
            u["test"] in self.problems and self.problems[u["test"]].topic_id == tid
            for tid, u in self.units.items() if u.get("test")
        )
        self.generation = self._read_results(user, lock)
        self.stats = self._summaries()

    def _read_results(self, user, lock):
        header = [
            (self.edition.version, self.edition.algorithm, self.edition.units) if self.edition else None,
            [(t.id, t.name, t.prerequisite_id) for t in self.topics.values()],
            [(p.id, p.topic_id, p.version, p.code, p.difficulty) for p in self.problems.values()],
            (self.session.pk, bool(self.session.finished)) if self.session else None,
        ]
        generation = sha256(digest(header).encode())
        rows = Submission.objects.filter(
            user=user, entry=None, preview=False, problem__status="public"
        ).order_by("id")
        if lock:
            rows = rows.select_for_update(of=("self",))
        fields = ("id", "created", "problem_id", "current_id", "current__submission_id",
                  "current__state", "current__verdict")
        for sid, created, pid, rid, owner, state, verdict in rows.values_list(*fields).iterator():
            if pid not in self.records or (rid and owner != sid):
                continue
            generation.update(f"{sid}/{pid}/{rid}/{state}/{verdict};".encode())
            self.records[pid].add(sid, rid, state, verdict)
            if (self.session and pid in self.tests and created >= self.session.started
                    and (not self.session.finished or created <= self.session.finished)):
                self.tests[pid].add(sid, rid, state, verdict)
        return generation.hexdigest()

    def assessment(self):
        items = []
        if self.session and self.test_available:
            items = [problem_info(self.problems[pid], record) for pid, record in self.tests.items()]
        return {
            "available": self.test_available, "count": len(self.tests), "items": items,
            "started": self.session.started if self.session else None,
            "finished": self.session.finished if self.session else None,
            "ready": bool(items) and all(i["verdict"] and not i["pending"] for i in items),
            "changed": bool(self.session and self.session.finished and (
                not self.test_available or self.session.result.get("evidence") != self.test_evidence()
            )),
        }

    def test_evidence(self):
        return [
            {"problem": pid, "topic": self.problems[pid].topic_id, "submission": rec.submission,
             "run": rec.run, "verdict": rec.verdict}
            for pid, rec in self.tests.items() if pid in self.problems
        ]

    def _summaries(self):
        stats = {}
        for tid, topic in self.topics.items():
            unit = self.units.get(tid, {})
            problems = self.groups.get(tid, [])
            records = [self.records[p.pk] for p in problems]
            attempted = sum(bool(r.verdict) for r in records)
            solved = sum(r.verdict == "AC" for r in records)
            minimum, target = unit.get("minimum"), unit.get("target")
            issue = ""
            if not unit:
                issue = "Chưa có bài học trong phiên bản này."
            elif len(problems) < max(target, minimum):
                issue = "Không còn đủ bài công khai cho bộ tiêu chí này."
            mastery = strength = None
            if not issue and attempted >= minimum:
                mastery = round(100 * solved / attempted, 1)
                strength = "strong" if solved == attempted else ("weak" if not solved else "mixed")
            stats[tid] = {
                "id": tid, "name": topic.name, "requires": topic.prerequisite_id, "issue": issue,
                "attempted": attempted, "solved": solved, "total": len(problems),
                "minimum": minimum, "target": target, "mastery": mastery, "strength": strength,
                "complete": bool(not issue and solved >= target), "blocked": [],
            }

        # Resolve the whole chain, even if the immediate parent has an AC from earlier practice.
        for tid in self.units:
            parent = stats[tid]["requires"]
            while parent is not None:
                if not stats[parent]["complete"]:
                    stats[tid]["blocked"].append(parent)
                parent = stats[parent]["requires"]
            stats[tid]["blocked"].reverse()
            if stats[tid]["blocked"]:
                stats[tid]["complete"] = False
        return stats

    def can_open(self, tid):
        stat = self.stats.get(tid)
        return bool(stat and not stat["issue"] and not stat["blocked"])

    def exercises(self, tid):
        return [problem_info(p, self.records[p.pk]) for p in self.groups.get(tid, [])]

    def next_problem(self, tid):
        if not self.can_open(tid):
            return None
        candidates = [p for p in self.groups[tid] if self.records[p.pk].verdict != "AC"
                      and not self.records[p.pk].pending]
        # Stable order within each group is difficulty, then primary key.
        return next((p for p in candidates if self.records[p.pk].verdict), candidates[0] if candidates else None)
