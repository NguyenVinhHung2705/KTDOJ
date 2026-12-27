"""Local Docker judge. Only the bridge can open the shared Unix socket.

The VNOI process and its sandbox have no database or web credentials. The
problem format is constructed here; author-supplied YAML is never evaluated.
"""
import logging
import os
from pathlib import Path
import re
import secrets
import signal
import socket
import subprocess
import sys
import tempfile
from time import monotonic

import yaml
from language_checks import available

from judge_bridge.cases import (
    MAX_FIELD, PROFILE, SMALL_FIELD, WALL_FACTOR, checked_blob, digest, grading_seconds, validate_tests, valid_limits,
)
from judge_bridge.protocol import authenticate, receive_packet, send_packet

SOCKET = Path("/exchange/judge.sock")
RUNTIMES = {
    "CPP17": {"g++17": "/usr/bin/g++"},
    "CPP03": {"g++": "/usr/bin/g++"},
    "CPP11": {"g++11": "/usr/bin/g++"},
    "CPP14": {"g++14": "/usr/bin/g++"},
    "CPP20": {"g++20": "/usr/bin/g++"},
    "CPP23": {"g++23": "/usr/bin/g++"},
    "PY3": {"python3": "/usr/local/bin/python3"},
    "C11": {"gcc11": "/usr/bin/gcc"},
    "JAVA": {"java": "/usr/bin/java", "javac": "/usr/bin/javac", "java_mode": "server"},
    "RUST": {"rustc": "/usr/bin/rustc"},
    "PAS": {"fpc": "/usr/bin/fpc"},
}


def prepare(root, job, secret):
    manifest = job["manifest"]
    runtime = RUNTIMES[job["language"]]
    folder = root / "problems" / "task"
    folder.mkdir(parents=True)
    tests = manifest["tests"]
    if (manifest["profile"] != PROFILE or manifest["checksum"] != digest(manifest)
            or len(job["source"].encode()) > 65536 or type(job["preview"]) is not bool):
        raise ValueError("Invalid job")
    sizes = validate_tests(tests)
    capture = job.get("capture", False)
    if capture and (os.getenv("KTDOJ_REVIEW") != "1" or job["preview"] or len(tests) != 1):
        raise ValueError("Output capture is restricted to single review cases")
    if job["preview"] and (len(tests) != 1 or set(tests[0]) != {"input", "output", "weight"}
                           or tests[0]["output"] or sizes[0][0] > SMALL_FIELD):
        raise ValueError("Invalid preview")
    cases = []
    for index, (case, (_, expected)) in enumerate(zip(tests, sizes, strict=True)):
        entry = {"points": case["weight"]}
        for ext, field in (("in", "input"), ("out", "output")):
            if "files" in case:
                # DMOJ opens absolute filenames directly. Only use verified paths
                # on the read-only volume, never paths from the job or archive.
                entry[ext] = str(checked_blob(case["files"][field], case.get("sample", False)))
            else:
                entry[ext] = f"{index}.{ext}"
                (folder / entry[ext]).write_bytes(case[field].encode())
        # Allow whitespace differences and a final newline on full-size answers.
        entry["output_limit_length"] = MAX_FIELD if capture else max(65536, min(MAX_FIELD + 65536, 2 * expected + 1024))
        cases.append(entry)
    (folder / "init.yml").write_text(yaml.safe_dump({
        "checker": "standard", "wall_time_factor": WALL_FACTOR,
        "output_prefix_length": MAX_FIELD if capture else SMALL_FIELD if job["preview"] else 0, "test_cases": cases,
    }))
    config = root / "judge.yml"
    config.write_text(yaml.safe_dump({
        "id": "ktdoj-local", "key": secret, "judge_version": 1,
        "runtime": runtime, "problem_storage_globs": [str(folder.parent / "*")],
        "compiler_time_limit": 10, "compiler_size_limit": 16384,
        "compiler_output_character_limit": 8192, "test_size_limit": MAX_FIELD // 1024,
        "tempdir": str(root / "work"),
    }))
    (root / "work").mkdir()
    return config


def dispatch(conn, peer, secret, job, deadline):
    hello = receive_packet(conn, deadline)
    authenticate(hello, "ktdoj-local", secret)
    lang = job["language"]
    if lang not in hello["executors"] or not any(p[0] == "task" for p in hello["problems"]):
        raise RuntimeError("Missing runtime or problem")
    send_packet(conn, {"name": "handshake-success"})
    limits = job["manifest"]
    if not valid_limits(limits["seconds"], limits["memory"]):
        raise ValueError("Invalid limits")
    send_packet(conn, {
        "name": "submission-request", "submission-id": job["id"],
        "problem-id": "task", "language": lang, "source": job["source"],
        "time-limit": limits["seconds"], "memory-limit": limits["memory"] * 1024,
        "short-circuit": False, "meta": {"pretests_only": False},
    })
    # DMOJ's packet reader times out after 300s without inbound traffic.
    next_ping = monotonic() + 90
    while True:
        # Only the offline review process may return a full UTF-8 test via loopback.
        if job.get("capture"):
            packet = receive_packet(conn, deadline, limit=6 * MAX_FIELD + 65536)
        else:
            packet = receive_packet(conn, deadline)
        name = packet["name"]
        if name == "ping-response":
            continue
        if monotonic() >= next_ping:
            send_packet(conn, {"name": "ping", "when": 1})
            next_ping = monotonic() + 90
        if packet.get("submission-id") != job["id"]:
            raise RuntimeError("Attempt ID mismatch")
        if name == "internal-error":
            packet = {"name": name, "submission-id": job["id"]}
        elif name == "grading-end":
            # Fail closed if a volume fault changed data during a long run.
            # Unchanged identities hit the bounded verification cache.
            for test in limits["tests"]:
                for ref in test.get("files", {}).values():
                    checked_blob(ref, test.get("sample", False))
        elif name == "compile-error":
            packet["log"] = re.sub(r"\x1b\[[0-9;]*[mK]", "", packet.get("log", ""))[:4096]
        elif name == "test-case-status":
            fields = ("position", "time", "memory", "status", "total-points", "points")
            results = []
            for case in packet["cases"]:
                result = {field: case[field] for field in fields}
                if job.get("capture"):
                    output = case.get("output", "")
                    if len(output.encode()) > MAX_FIELD or "\ufffd" in output:
                        raise ValueError("Invalid captured output")
                    for offset in range(0, len(output), 32768):
                        send_packet(peer, {"name": "review-output", "submission-id": job["id"],
                                           "chunk": output[offset:offset+32768]})
                if job["preview"]:
                    result["output"] = case.get("output", "")[:SMALL_FIELD]
                results.append(result)
            packet = {"name": name, "submission-id": job["id"], "cases": results}
        send_packet(peer, packet)
        if name in {"grading-end", "compile-error", "internal-error", "submission-terminated"}:
            return


def grade(peer, job):
    key = secrets.token_hex(32)
    with tempfile.TemporaryDirectory() as tmp, socket.create_server(("127.0.0.1", 0)) as listener:
        root = Path(tmp)
        config = prepare(root, job, key)
        listener.settimeout(22)
        process = subprocess.Popen([
            sys.executable, "-m", "dmoj", "127.0.0.1", "-p", str(listener.getsockname()[1]),
            "-c", str(config), "--no-ansi", "--no-watchdog", "--skip-self-test", "-e", job["language"],
            "-l", str(root / "judge.log"),
        ], start_new_session=True, stdout=subprocess.DEVNULL)
        try:
            with listener.accept()[0] as conn:
                config.unlink()
                dispatch(conn, peer, key, job, monotonic() + grading_seconds(job["manifest"]))
                # Allow the grader to finish IPC teardown before disconnecting.
                send_packet(conn, {"name": "ping", "when": 0})
                if receive_packet(conn, monotonic() + 3)["name"] == "ping-response":
                    send_packet(conn, {"name": "disconnect"})
                process.wait(timeout=5)
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()


def main():
    if os.getuid() == 0 or set(os.listdir("/sys/class/net")) != {"lo"}:
        raise SystemExit("Worker requires a non-root, offline container")
    SOCKET.unlink(missing_ok=True)
    languages = available(grade, RUNTIMES)
    if not languages:
        raise SystemExit("No working runtimes")
    with socket.socket(socket.AF_UNIX) as server:
        server.bind(str(SOCKET))
        SOCKET.chmod(0o600)
        server.listen(2)
        print("KTDOJ local judge ready")
        while True:
            with server.accept()[0] as peer:
                try:
                    job = receive_packet(peer, monotonic() + 5)
                    if job["name"] == "judge" and job["language"] in languages:
                        grade(peer, job)
                    elif job["name"] == "ping":
                        send_packet(peer, {"name": "ready", "languages": languages})
                except Exception as exc:
                    logging.error("Judge job failed (%s)", type(exc).__name__)


if __name__ == "__main__":
    main()
