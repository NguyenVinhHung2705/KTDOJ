"""One authenticated connection, one active attempt, independent tests only."""

from dataclasses import dataclass, field
from math import isfinite

from .protocol import ProtocolError

# Within a test, flags can coexist. Across tests, the ordering differs (spec §3.3).
FLAGS = ((4, "TLE"), (8, "MLE"), (64, "OLE"), (2, "RTE"), (16, "IR"), (1, "WA"), (32, "SC"))
PRIORITY = ("SC", "AC", "PAC", "WA", "MLE", "TLE", "IR", "RTE", "OLE")


def nonnegative(value) -> bool:
    return (type(value) is int or (type(value) is float and isfinite(value))) and value >= 0


@dataclass(frozen=True)
class TestResult:
    verdict: str
    points: float
    seconds: float
    memory_kib: int

    @classmethod
    def parse(cls, case: dict, maximum: float):
        flags = case.get("status")
        points = case.get("points")
        seconds = case.get("time")
        memory = case.get("memory")
        if type(flags) is not int or not 0 <= flags <= 127:
            # IE and unknown bits cannot be counted as a contestant's verdict.
            raise ProtocolError("Unsupported test flags")
        total = case.get("total-points")
        if not nonnegative(total) or total != maximum or not nonnegative(points) or points > maximum:
            raise ProtocolError("Invalid test score")
        if not nonnegative(seconds) or type(memory) is not int or memory < 0:
            raise ProtocolError("Invalid execution metrics")
        verdict = next((code for bit, code in FLAGS if flags & bit), None)
        if verdict == "SC" and points:
            raise ProtocolError("Skipped test cannot earn points")
        if verdict is None:
            verdict = "AC" if points == maximum else "PAC"
        return cls(verdict, points, seconds, memory)


@dataclass
class Attempt:
    wire_id: int
    maxima: tuple[int, ...]
    state: str = field(default="QU", init=False)
    results: list[TestResult] = field(default_factory=list, init=False)
    _retired: bool = field(default=False, init=False)

    def __post_init__(self):
        if type(self.wire_id) is not int or self.wire_id <= 0:
            raise ProtocolError("Invalid attempt ID")
        if not self.maxima or any(type(n) is not int or n <= 0 for n in self.maxima):
            raise ProtocolError("Expected positive integer test weights")

    @property
    def finished(self) -> bool:
        return self.state in {"D", "CE", "IE", "AB"}

    def retire(self) -> None:
        """Disconnect revokes the right to send further results for this ID."""
        self._retired = True

    def accept(self, packet: dict) -> None:
        """The wire ID identifies this attempt, including on rejudge."""
        wire_id = packet.get("submission-id")
        if self._retired or self.finished or type(wire_id) is not int or wire_id != self.wire_id:
            raise ProtocolError("Unexpected or expired submission-id")
        name = packet.get("name")
        if name == "submission-acknowledged" and self.state == "QU":
            self.state = "P"
        elif name == "compile-message" and self.state == "P":
            return
        elif name == "compile-error" and self.state == "P":
            self.state = "CE"
        elif name == "grading-begin" and self.state == "P" and packet.get("pretested") is False:
            self.state = "G"
        elif name == "test-case-status" and self.state == "G":
            self._accept_cases(packet.get("cases"))
        elif name == "grading-end" and self.state == "G":
            if len(self.results) != len(self.maxima) or not self.results:
                raise ProtocolError("Incomplete test results")
            self.state = "D"
        elif name == "internal-error" and self.state in {"P", "G"}:
            self.state = "IE"
        elif name == "submission-terminated" and self.state in {"P", "G"}:
            self.state = "AB"
        else:
            raise ProtocolError(f"Unexpected {name} during {self.state}")

    def _accept_cases(self, cases: list) -> None:
        if not isinstance(cases, list) or not cases:
            raise ProtocolError("Empty test packet")
        pending = []
        for index, case in enumerate(cases, start=len(self.results)):
            position = case.get("position") if isinstance(case, dict) else None
            if type(position) is not int or index >= len(self.maxima) or position != index + 1:
                raise ProtocolError("Duplicate, missing or unknown test position")
            pending.append(TestResult.parse(case, self.maxima[index]))
        self.results.extend(pending)

    def summary(self) -> dict:
        if not self.finished:
            raise ProtocolError("Attempt has no final result")
        if self.state != "D":
            return {"state": self.state, "verdict": self.state, "points": None}
        return {
            "state": "D",
            "verdict": max((r.verdict for r in self.results), key=PRIORITY.index),
            "points": sum(r.points for r in self.results),
            "seconds": max(r.seconds for r in self.results),
            "memory_kib": max(r.memory_kib for r in self.results),
        }
