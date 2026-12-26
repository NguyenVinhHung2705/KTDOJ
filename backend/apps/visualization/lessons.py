"""Trusted, versioned KTDOJ examples. Only integer operands cross the API boundary."""
import ast
from collections import deque
from functools import lru_cache
from io import StringIO
import json
from pathlib import Path
import random
import re
import sys
from textwrap import dedent, indent

ROWS = json.loads(Path(__file__).with_name("catalog.json").read_text(encoding="utf8"))
CATALOG = {slug: dict(id=i, group=g, title=t, en=en, slug=slug)
           for i, (g, t, en, slug) in enumerate(ROWS, 1)}
PRACTICE = {**{i: ["trungvi", "capbang"] for i in range(1, 11)}, 13: ["daytang"],
            35: ["tramphat"], 36: ["tramphat"], 45: ["thapcanh"], 48: ["thapcanh"],
            54: ["chieucao"], 57: ["noicap"], 63: ["trungvi"], 70: ["catday"],
            78: ["phathang", "dao"], 79: ["dao"], 93: ["dao"], 112: ["daytang"], 118: ["vuontao"]}


class Limit(ValueError):
    pass


@lru_cache
def spec_for(i):
    if i <= 44:
        from .pack_first import SPECS
    elif 75 <= i <= 118:
        from .pack_graph import SPECS
    else:
        from .pack_core import SPECS
    return SPECS[i]


def check(spec, a):
    if (type(a) is not list or not 1 <= len(a) <= 24 or
            not all(type(x) is int and abs(x) <= 999 for x in a)):
        return False
    try:
        return bool(spec["valid"](a.copy()))
    except (ArithmeticError, ValueError, IndexError, TypeError):
        return False


def random_input(spec, previous):
    for _ in range(120):
        v = spec["sample"].copy()
        for _ in range(random.randint(1, len(v))):
            j = random.randrange(len(v))
            v[j] = random.randint(1, 9) if random.random() < .5 else v[j]+random.choice([-1, 1])
        if v != previous and check(spec, v):
            return v
    return spec["edge"] if spec["edge"] != previous else spec["sample"]


def source(body, lang):
    tags = {}
    lines = []
    prefix = "#" if lang == "py" else "//"
    for n, line in enumerate(dedent(body).strip("\n").splitlines(), 2 if lang == "py" else 5):
        code, marker, note = line.partition(prefix+"@")
        if marker:
            key, _, label = note.strip().partition(" ")
            if key in tags:
                raise ValueError("Repeated tag " + key)
            tags[key] = (n, label.strip())
        lines.append(code.rstrip())
    inner = indent("\n".join(lines), "    ")
    if lang == "py":
        code = "def solve(a):\n"+inner+"\n\nsolve(list(map(int, input().split())))"
    else:
        code = ("#include <bits/stdc++.h>\nusing namespace std;\n\nvoid solve(vector<int> a) {\n"+
                inner+"\n}\n\nint main() {\n    vector<int> a;\n    int x;\n"
                "    while (cin >> x) a.push_back(x);\n    solve(a);\n    return 0;\n}")
    return code, tags


class Annotate(ast.NodeTransformer):
    """Instrument only shipped functions, never a user program."""
    def __init__(self, lines):
        self.lines = lines

    def visit(self, node):
        result = super().visit(node)
        if isinstance(node, ast.stmt):
            if isinstance(node, (ast.For, ast.While, ast.FunctionDef)):
                node.body.insert(0, ast.parse("_tick()").body[0])
            if node.lineno in self.lines:
                return [ast.parse(f"_step({node.lineno})").body[0], result]
        return result


@lru_cache(maxsize=150)
def example(i):
    spec = spec_for(i)
    py, pt = source(spec["py"], "py")
    cpp, ct = source(spec["cpp"], "cpp")
    if not pt or pt.keys() != ct.keys():
        raise ValueError(f"Unpaired steps {i}: {pt.keys() ^ ct.keys()}")
    marks = {n: dict(py=n, cpp=ct[key][0], tag=key, label=label)
             for key, (n, label) in pt.items()}
    tree = ast.parse(py)
    tree.body = tree.body[:1]  # discard the standalone stdin driver
    Annotate(marks).visit(tree)
    compiled = compile(ast.fix_missing_locations(tree), f"<lesson-{i}>", "exec")
    return py, cpp, marks, compiled


def freeze(v, depth=0):
    if isinstance(v, (str, int, bool, float)) or v is None:
        return v
    if depth > 4:
        return "…"
    if isinstance(v, dict):
        return {str(k): freeze(x, depth+1) for k, x in v.items()}
    if isinstance(v, (list, tuple, set, deque, range)):
        return [freeze(x, depth+1) for x in v]
    return None


def simulate(i, values):
    spec = spec_for(i)
    if not check(spec, values):
        raise ValueError(spec["rule"])
    py, cpp, marks, compiled = example(i)
    events, out = [], StringIO()
    ticks = size = 0

    def tick():
        nonlocal ticks
        ticks += 1
        if ticks > 30000:
            raise Limit

    def step(line):
        nonlocal size
        frame = sys._getframe(1)
        stack, state = [], {}
        while frame and frame.f_code.co_filename == compiled.co_filename:
            stack.append(frame.f_code.co_name)
            for key, value in frame.f_locals.items():
                if key not in state and not key.startswith("_") and not callable(value):
                    snapshot = freeze(value)
                    if snapshot is not None or value is None:
                        state[key] = snapshot
            frame = frame.f_back
        event = dict(**marks[line], vars=state, stack=stack[::-1], output=out.getvalue().strip())
        size += len(json.dumps(event))
        if len(events) >= 2000 or size > 2_000_000:
            raise Limit
        events.append(event)

    env = dict(_step=step, _tick=tick, print=lambda *v, **kw: print(*v, **kw, file=out))
    # compiled comes exclusively from the static registry, inputs are passed by value.
    exec(compiled, env)
    env["solve"](values.copy())
    if not events:
        raise ValueError("Thiếu bước mô phỏng.")
    result = out.getvalue().strip()
    events.append(dict(events[-1], label="Hoàn thành. Kiểm tra kết quả bên dưới.", output=result, done=True))
    return dict(py=py, cpp=cpp, marks=list(marks.values()), events=events, result=result, input=values,
                practice=PRACTICE.get(i, []), **{k: spec[k] for k in ("sample","rule","intro","time","space")})
