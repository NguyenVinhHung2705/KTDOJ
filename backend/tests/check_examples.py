"""Run from backend with python -m tests.check_examples. Needs a C++17 compiler."""
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import random
import subprocess
import sys
from tempfile import TemporaryDirectory

from apps.visualization.lessons import CATALOG, check, example, random_input, simulate, spec_for


def run(cmd, stdin=None, timeout=5):
    r = subprocess.run(cmd, input=stdin, capture_output=True, text=True, encoding="utf8",
                       errors="replace", timeout=timeout)
    if r.returncode:
        raise AssertionError(r.stderr[:450] or r.returncode)
    return r.stdout.split()


def verify(i):
    spec = spec_for(i)
    py, cpp, marks, _ = example(i)
    assert all(m["label"] and 1 <= m["cpp"] <= len(cpp.splitlines()) for m in marks.values())
    with TemporaryDirectory() as tmp:
        src = Path(tmp)/"example.cpp"
        exe = Path(tmp)/"example.exe"
        src.write_text(cpp, encoding="utf8")
        run(["g++", "-std=c++17", "-O0", str(src), "-o", str(exe)], timeout=55)
        cases = [spec["sample"], spec["edge"]]
        cases += [random_input(spec, cases[0]) for _ in range(3)]
        for values in cases:
            assert check(spec, values), values
            data = simulate(i, values)
            stdin = " ".join(map(str, values))+"\n"
            expected = data["result"].split()
            for cmd in ([sys.executable, "-c", py], [str(exe)]):
                actual = run(cmd, stdin)
                assert actual == expected, (values, actual[:20], expected[:20])
            assert data["events"][-1]["done"] and len(data["events"]) >= 2
    return i


if __name__ == "__main__":
    random.seed(126)
    ids = [int(n) for n in sys.argv[1:]] or [item["id"] for item in CATALOG.values()]
    failed = []
    with ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        jobs = [(i,pool.submit(verify,i)) for i in ids]
        for i, job in jobs:
            try:
                job.result()
            except Exception as e:
                failed.append(i)
                print(i, type(e).__name__, str(e)[:500], flush=True)
    print(f"{len(ids)-len(failed)}/{len(ids)} pairs passed, 5 cases per pair. Failed: {failed}")
    sys.exit(bool(failed))
