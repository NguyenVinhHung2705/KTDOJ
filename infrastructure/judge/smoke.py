"""Run only the fixed A+B fixtures against a real local Judge process."""

import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

from judge_bridge.attempt import Attempt
from judge_bridge.protocol import authenticate, receive_packet, send_packet

# This profile is for these four independent, equally weighted tests only.
MAXIMA = (25, 25, 25, 25)
PROGRAM = """
#include <cstdio>
int main() {
    long long a, b;
    if (std::scanf("%lld%lld", &a, &b) != 2) return 1;
    std::printf("%lld\\n", a + b);
}
"""
WRONG = PROGRAM.replace("a + b", "a < 0 ? a - b : a + b")
DELAY = "for (volatile long long i = 0; i < 6000000000LL; ++i) {}"
SLOW = "int main() { " + DELAY + " }"


def check(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def handshake(conn, key):
    deadline = time.monotonic() + 10
    hello = receive_packet(conn, deadline)
    authenticate(hello, "ktdoj-smoke", key)
    check("CPP17" in hello["executors"], "Judge failed its CPP17 self-test")
    check(any(p[0] == "aplusb" for p in hello["problems"]), "Missing A+B data")
    send_packet(conn, {"name": "handshake-success"})
    ping(conn)
    print("PASS handshake v1, ping, aplusb, CPP17", hello["executors"]["CPP17"])


def ping(conn):
    now = time.time()
    send_packet(conn, {"name": "ping", "when": now})
    reply = receive_packet(conn, time.monotonic() + 5)
    check(reply["name"] == "ping-response" and reply["when"] == now, "Bad heartbeat")


def request(conn, wire_id, source, stop_early):
    attempt = Attempt(wire_id, MAXIMA)
    send_packet(conn, {
        "name": "submission-request",
        "submission-id": wire_id,
        "problem-id": "aplusb",
        "language": "CPP17",
        "source": source,
        "time-limit": 1,
        "memory-limit": 262144,
        "short-circuit": stop_early,
        "meta": {"pretests_only": False},
    })
    return attempt


def grade(conn, wire_id, source, expected, cases, points, *, stop_early=False, cancel=False):
    attempt = request(conn, wire_id, source, stop_early)
    events = []
    deadline = time.monotonic() + 35
    while not attempt.finished:
        packet = receive_packet(conn, deadline)
        name = packet["name"]
        events.append(name)
        if name == "current-submission-id" and cancel:
            check(packet["submission-id"] == wire_id, "Refusing to abort the wrong attempt")
            send_packet(conn, {"name": "terminate-submission", "submission-id": wire_id})
            continue
        attempt.accept(packet)
        if name == "grading-begin" and cancel:
            send_packet(conn, {"name": "get-current-submission"})
        if name == "compile-error":
            check(bool(packet.get("log")), "Missing compiler diagnostic")
    result = attempt.summary()
    received = " ".join(test.verdict for test in attempt.results)
    print(f"#{wire_id} {' -> '.join(events)}")
    print(f"  {received} {result}")
    check(
        result["verdict"] == expected and result["points"] == points and received == cases,
        f"#{wire_id}: expected {expected} ({cases}) with points={points}",
    )
    for test in attempt.results:
        check(test.points == (25 if test.verdict == "AC" else 0), "Unexpected fixture points")
        if test.verdict != "SC":
            check(test.seconds > 0 and test.memory_kib > 0, "Missing resource measurements")


def wait_idle(conn, judge):
    # grading-end can precede worker cleanup. Check it locally before disconnecting.
    deadline = time.monotonic() + 5
    tasks = Path(f"/proc/{judge.pid}/task")
    while True:
        check(judge.poll() is None, "Judge exited before cleanup")
        check(time.monotonic() < deadline, "Worker did not shut down")
        try:
            if not any(p.read_text().strip() for p in tasks.glob("*/children")):
                break
        except FileNotFoundError:
            pass  # A grading thread can disappear while enumerating /proc.
        time.sleep(0.05)
    ping(conn)


@contextmanager
def local_judge(*, stderr=None):
    key = secrets.token_hex(32)
    with socket.create_server(("127.0.0.1", 0)) as server, tempfile.TemporaryDirectory() as tmp:
        server.settimeout(25)
        config = Path(tmp) / "judge.yml"
        config.write_text(Path("judge.yml").read_text() + f'\nkey: "{key}"\n')
        judge = subprocess.Popen([
            sys.executable, "-m", "dmoj", "127.0.0.1", "-p", str(server.getsockname()[1]),
            "--no-ansi", "--no-watchdog", "-e", "CPP17", "-c", str(config),
        ], stderr=stderr)
        try:
            yield server, judge, key
        finally:
            if judge.poll() is None:
                judge.kill()
                judge.wait()


def finish(conn, judge):
    wait_idle(conn, judge)
    send_packet(conn, {"name": "disconnect"})
    check(judge.wait(timeout=8) == 0, "Judge failed on disconnect")


def run():
    with local_judge() as (server, judge, key):
        with server.accept()[0] as conn:
            handshake(conn, key)
            grade(conn, 1001, PROGRAM, "AC", "AC AC AC AC", 100)
            grade(conn, 1002, WRONG, "WA", "AC WA AC AC", 75)
            grade(conn, 1003, WRONG, "WA", "AC WA SC SC", 25, stop_early=True)
            grade(conn, 1004, "int main( {", "CE", "", None)
            grade(conn, 1005, SLOW, "TLE", "TLE SC SC SC", 0, stop_early=True)
            grade(conn, 1006, SLOW, "AB", "", None, cancel=True)
            wait_idle(conn, judge)

        # Drop the idle connection. Require a new handshake on the same Judge.
        with server.accept()[0] as conn:
            handshake(conn, key)
            grade(conn, 1007, PROGRAM, "AC", "AC AC AC AC", 100)
            finish(conn, judge)
    print("PASS 7/7 A+B attempts and idle reconnect")


def interrupt():
    # First test passes. The second runs long enough to interrupt a live attempt.
    source = PROGRAM.replace("std::printf", "if (a < 0) " + DELAY + " std::printf")
    with tempfile.TemporaryFile(mode="w+") as log, local_judge(stderr=log) as (server, judge, key):
        with server.accept()[0] as conn:
            handshake(conn, key)
            old = request(conn, 1008, source, True)
            deadline = time.monotonic() + 20
            while not old.results and not old.finished:
                old.accept(receive_packet(conn, deadline))
            check(old.state == "G" and len(old.results) == 1, "Expected one partial result")
            print("#1008 interrupting TCP after test 1, no final score")
        old.retire()
        check(old.results[0].verdict == "AC" and not old.finished, "Expected partial AC only")
        # At the pinned revision, a failed send is fatal (dmoj/packet.py).
        status = judge.wait(timeout=10)
        log.seek(0)
        diagnostic = log.read()
        check(status == 1 and "Exception while sending packet" in diagnostic,
              f"Unexpected failure mode after TCP loss ({status}): {diagnostic}")
        print("Confirmed Judge exit 1 on failed send. Retrying once on a new Judge.")

    with local_judge() as (server, judge, key), server.accept()[0] as conn:
        handshake(conn, key)
        grade(conn, 1009, source, "TLE", "AC TLE SC SC", 25, stop_early=True)
        finish(conn, judge)
    print("PASS interrupted attempt and one retry with a fresh ID")


if __name__ == "__main__":
    check(os.getuid() != 0, "Run the judge as a non-root user")
    if sys.argv[1:] == ["--interrupt"]:
        interrupt()
    elif len(sys.argv) == 1:
        run()
    else:
        raise SystemExit("Usage: python smoke.py [--interrupt]")
