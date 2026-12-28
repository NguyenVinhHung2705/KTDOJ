"""Regression sweep of KTDOJ's own lesson programs with the contest template.

From backend run python -m tests.check_macro_solutions [--native] [--extra 12] [lesson IDs].
Only --native builds the checked-in examples. Never compile submissions here.
"""
import argparse
from collections import Counter
from pathlib import Path
import random
import re
import subprocess
from tempfile import TemporaryDirectory

from apps.visualization.interpreter import trace
from apps.visualization.lessons import CATALOG, example, random_input, simulate, spec_for
from .macro_examples import TEMPLATE


def contest_source(i):
    cpp = example(i)[1].split("using namespace std;\n", 1)[1]
    # Function-like macros conflict with the local vector constructors in two lessons.
    if i in (53, 55):
        cpp = re.sub(r"\b" + ("sz" if i == 53 else "bit") + r"\b", "tree_data", cpp)
    cpp = cpp.replace("int main() {", "int main() {\n    fastIO;")
    cpp = cpp.replace("vector<int>", "vi").replace("long long", "ll")
    cpp = re.sub(r"pair<int,\s*int>", "pii", cpp)
    cpp = re.sub(r"\b([A-Za-z_]\w*)\.size\(\)", r"sz(\1)", cpp)
    for name, alias in (("push_back", "pb"), ("emplace_back", "eb"), ("first", "fi"), ("second", "se")):
        cpp = cpp.replace("." + name, "." + alias)
    return TEMPLATE + cpp


def compile_examples(folder, ids):
    src = Path(folder) / "catalog.cpp"
    binary = src.with_suffix(".exe")
    # One translation unit, isolated namespaces, one fresh process per input.
    bodies = [TEMPLATE]
    for i in ids:
        bodies.append("namespace lesson%d {\n%s\n}" % (i, contest_source(i)[len(TEMPLATE):]))
    bodies.append("int main(int argc, char** argv) { switch (atoi(argv[1])) {")
    bodies.extend("case %d: return lesson%d::main();" % (i, i) for i in ids)
    bodies.append("default: return 2;} }")
    src.write_text("\n".join(bodies), encoding="utf8")
    subprocess.run(["g++", "-std=c++17", "-O0", str(src), "-o", str(binary)], check=True, timeout=120)
    return binary


def inputs(i, extra=0):
    spec = spec_for(i)
    state = random.getstate()
    try:
        random.seed(126000 + i)
        cases = [spec["sample"], spec["edge"]] + [random_input(spec, spec["sample"]) for _ in range(3)]
        random.seed(730000 + i)
        return cases + [random_input(spec, spec["sample"]) for _ in range(extra)]
    finally:
        random.setstate(state)


def verify(ids, binary=None, verbose=False, extra=0):
    counts = Counter()
    passed = 0
    for i in ids:
        code = contest_source(i)
        failures = []
        for case, values in enumerate(inputs(i, extra)):
            stdin = " ".join(map(str, values)) + "\n"
            expected = simulate(i, values)["result"].split()
            if binary:
                run = subprocess.run([str(binary), str(i)], input=stdin, capture_output=True,
                                     text=True, check=True, timeout=4)
                if run.stdout.split() != expected:
                    counts["native_mismatch"] += 1
                    failures.append((case, "native_mismatch", (values, run.stdout, expected)))
                    continue
            data = trace(code, stdin, "cpp17-mini-1")
            events, states = data["events"], data["states"]
            if (len(events) + 1 != len(states)
                    or not all(e["before"] == j and e["after"] == j + 1 and e["line"] in data["lines"]
                               for j, e in enumerate(events))):
                raise AssertionError(("trace", i, case))
            if data["error"]:
                error = data["error"]
                key = error["kind"]
                detail = (error["line"], code.splitlines()[error["line"]-1].strip(), error["message"])
            elif states[-1]["output"].split() != expected:
                key = "mismatch"
                detail = (values, expected, states[-1]["output"])
            else:
                counts["passed"] += 1
                continue
            counts[key] += 1
            failures.append((case, key, detail))
        if not failures:
            passed += 1
        elif verbose:
            print(i, len(failures), failures[0], flush=True)
    print(f"{passed}/{len(ids)} programs, {dict(counts)}")
    return passed == len(ids)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--native", action="store_true")
    cli.add_argument("--verbose", action="store_true")
    cli.add_argument("--extra", type=int, default=0, help="additional deterministic inputs per lesson")
    cli.add_argument("ids", nargs="*", type=int)
    args = cli.parse_args()
    lessons = args.ids or sorted(item["id"] for item in CATALOG.values())
    with TemporaryDirectory() as tmp:
        exe = compile_examples(tmp, lessons) if args.native else None
        raise SystemExit(0 if verify(lessons, exe, args.verbose, args.extra) else 1)
