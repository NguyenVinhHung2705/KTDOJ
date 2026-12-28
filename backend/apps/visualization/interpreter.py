"""Bounded AST interpreter. The only values are primitives and logical list IDs."""
import ast
import hashlib
import json
import operator
import re
import time
import uuid
from dataclasses import dataclass

from .language import LIMITS as CAP, RUNTIME, SCHEMA, TraceError, is_call, is_numbers, parse

ARITHMETIC = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
              ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod}
COMPARISONS = {ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Gt: operator.gt,
               ast.GtE: operator.ge, ast.Lt: operator.lt, ast.LtE: operator.le}
SYMBOLS = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.FloorDiv: "//", ast.Mod: "%",
           ast.Eq: "==", ast.NotEq: "!=", ast.Gt: ">", ast.GtE: ">=", ast.Lt: "<", ast.LtE: "<=",
           ast.Is: "is", ast.IsNot: "is not"}


@dataclass(frozen=True)
class Ref:
    id: int


@dataclass
class Frame:
    id: int
    name: str
    values: dict
    locals: set


class Flow(Exception):
    """Exit the innermost loop or function, carrying a return value if present."""

    def __init__(self, kind, value=None):
        self.kind = kind
        self.value = value


def encoded_size(item):
    return len(json.dumps(item, ensure_ascii=False, separators=(",", ":")).encode())


def same_target(target, expr):
    """Recognize the two sides of a tuple swap, ignoring Load vs Store context."""
    if isinstance(target, ast.Name) and isinstance(expr, ast.Name):
        return target.id == expr.id
    if isinstance(target, ast.Subscript) and isinstance(expr, ast.Subscript):
        return ast.dump(target.value) == ast.dump(expr.value) and ast.dump(target.slice) == ast.dump(expr.slice)
    return False


class Machine:
    def __init__(self, stdin):
        self.deadline = time.monotonic() + CAP["milliseconds"] / 1000
        self.lines = stdin.splitlines()
        self.read = 0
        self.output = ""
        self.stack = [Frame(0, "Toàn cục", {}, set())]
        self.serial = 0
        self.functions = {}
        self.heap = {}
        self.cells = 0
        self.operations = 0
        self.operation_limit = CAP["operations"]
        self.line = 1
        self.first = True
        # An argument can call another function before its own statement is emitted.
        self.pending = {}
        self.events = []
        self.states = [self.snapshot()]
        self.size = encoded_size(self.states)

    def error(self, message, kind="runtime"):
        raise TraceError(kind, message, self.line)

    def check(self, exceeded, message):
        if exceeded:
            self.error(message, "limit")

    def tick(self):
        self.operations += 1
        self.check(self.operations > self.operation_limit, "Đạt giới hạn số phép toán.")
        self.check(time.monotonic() > self.deadline, "Hết thời gian tạo bản ghi.")

    def snapshot(self, result=None):
        # Traverse just the graph reachable from visible roots, once per object.
        pending, seen = [], set()

        def freeze(val):
            if isinstance(val, tuple):
                return "(" + ", ".join(map(str, val)) + ")"
            if not isinstance(val, Ref):
                return val
            if val.id not in seen:
                seen.add(val.id)
                pending.append(val.id)
            return {"ref": val.id}

        frames = [{"id": f.id, "name": f.name,
                   "vars": {k: freeze(v) for k, v in f.values.items()}} for f in self.stack]
        state = {"frames": frames, "heap": {}, "output": self.output, "read": self.read}
        if result is not None:
            state["result"] = freeze(result)
        while pending:
            key = pending.pop()
            state["heap"][str(key)] = [freeze(v) for v in self.heap[key]]
        return state

    def touch(self, ref, index, mode="read"):
        facts = self.pending.setdefault(self.stack[-1].id, {})
        cells = facts.setdefault("accesses", {}).setdefault(str(ref.id), {})
        index = str(index)
        if cells.get(index) != "write":
            cells[index] = mode
        if mode == "read":
            facts.setdefault("reads", {}).setdefault(str(ref.id), {})[index] = True

    def operation(self, op, a, b, result):
        """Record evaluated operands, without evaluating the expression again."""
        facts = self.pending.setdefault(self.stack[-1].id, {})
        if op in ("==", "!=", ">", ">=", "<", "<=", "is", "is not"):
            facts["comparisons"] = facts.get("comparisons", 0) + 1
        if op == "swap":
            facts["swaps"] = facts.get("swaps", 0) + 1
        if all(v is None or type(v) in (bool, int) for v in (a, b, result)):
            steps = facts.setdefault("operations", [])
            if len(steps) < 16:
                steps.append({"op": op, "a": a, "b": b, "value": result})
            else:
                facts["truncated"] = True
        return result

    def count_builtin(self):
        facts = self.pending.setdefault(self.stack[-1].id, {})
        facts["builtins"] = facts.get("builtins", 0) + 1

    def emit(self, kind, label, result=None, frame=None, *, condition=None):
        self.tick()
        index = len(self.events)
        self.check(index >= CAP["steps"], f"Đạt giới hạn {CAP['steps']} bước.")
        event = {"before": index, "after": index + 1, "line": self.line,
                 "frame": self.stack[-1].id if frame is None else frame,
                 "kind": kind, "label": label, "first": self.first}
        event.update(self.pending.pop(event["frame"], {}))
        if condition is not None:
            event["condition"] = bool(condition)
        state = self.snapshot(result)
        self.size += encoded_size(event) + encoded_size(state) + 2
        self.check(self.size > CAP["trace_bytes"], "Bản ghi đã đạt giới hạn dung lượng.")
        self.first = False
        self.events.append(event)
        self.states.append(state)

    def integer(self, value):
        if type(value) is not int:
            self.error("Cần một số nguyên.")
        self.check(abs(value) > CAP["integer"], "Số nguyên vượt miền an toàn 53 bit.")
        return value

    def array(self, ref):
        if not isinstance(ref, Ref):
            self.error("Cần một danh sách.")
        return self.heap[ref.id]

    def reserve(self, size, extra):
        self.check(size > CAP["items"], "Mỗi danh sách có tối đa 64 phần tử.")
        self.cells += extra
        self.check(self.cells > CAP["cells"], "Vượt giới hạn ô nhớ danh sách.")

    def allocate(self, items):
        key = len(self.heap) + 1
        self.check(key > CAP["objects"], "Vượt số danh sách được tạo.")
        self.reserve(len(items), len(items))
        self.heap[key] = items
        return Ref(key)

    def index(self, items, pos):
        self.integer(pos)
        if not -len(items) <= pos < len(items):
            self.error(f"Chỉ số {pos} ngoài danh sách có {len(items)} phần tử.")
        return pos

    def truth(self, val):
        return bool(self.array(val)) if isinstance(val, Ref) else bool(val)

    def lookup(self, name):
        frame = self.stack[-1]
        if name in frame.values:
            return frame.values[name]
        if name not in frame.locals and name in self.stack[0].values:
            return self.stack[0].values[name]
        self.error(f"Biến {name} chưa có giá trị trong phạm vi này.")

    def binary(self, op, a, b):
        self.integer(a)
        self.integer(b)
        if isinstance(op, (ast.FloorDiv, ast.Mod)) and b == 0:
            self.error("Không thể chia cho 0.")
        return self.operation(SYMBOLS[type(op)], a, b, self.integer(ARITHMETIC[type(op)](a, b)))

    def compare(self, op, a, b):
        if isinstance(op, (ast.Is, ast.IsNot)):
            if a is not None and b is not None and not (isinstance(a, Ref) and isinstance(b, Ref)):
                self.error("Chỉ dùng is với None hoặc hai danh sách.", "unsupported")
            return (a == b) == isinstance(op, ast.Is)
        if isinstance(a, Ref) or isinstance(b, Ref):
            self.error("Dùng is để kiểm tra hai tham chiếu. Chưa hỗ trợ so sánh mảng.", "unsupported")
        if not isinstance(op, (ast.Eq, ast.NotEq)):
            self.integer(a)
            self.integer(b)
        return COMPARISONS[type(op)](a, b)

    def value(self, node):
        self.tick()
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Name):
            return self.lookup(node.id)
        if isinstance(node, ast.List):
            return self.allocate([self.value(x) for x in node.elts])
        if isinstance(node, ast.Subscript):
            ref = self.value(node.value)
            obj = self.array(ref)
            pos = self.index(obj, self.value(node.slice))
            self.touch(ref, pos % len(obj))
            return obj[pos]
        if isinstance(node, ast.BinOp):
            return self.binary(node.op, self.value(node.left), self.value(node.right))
        if isinstance(node, ast.UnaryOp):
            val = self.value(node.operand)
            if isinstance(node.op, ast.Not):
                return not self.truth(val)
            return -self.integer(val) if isinstance(node.op, ast.USub) else self.integer(val)
        if isinstance(node, ast.BoolOp):
            for expr in node.values:
                val = self.value(expr)
                if self.truth(val) == isinstance(node.op, ast.Or):
                    break
            return val
        if isinstance(node, ast.Compare):
            a = self.value(node.left)
            for op, expr in zip(node.ops, node.comparators):
                b = self.value(expr)
                if not self.operation(SYMBOLS[type(op)], a, b, self.compare(op, a, b)):
                    return False
                a = b
            return True
        if isinstance(node, ast.Call):
            return self.call(node)
        self.error("Biểu thức chưa được hỗ trợ.", "unsupported")

    def write(self, piece):
        self.check(len(self.output) + len(piece) > CAP["output"], "Đầu ra vượt 2.048 ký tự.")
        self.output += piece

    def display(self, val, path):
        # Charge per visit, including repeated aliases in a highly shared graph.
        self.tick()
        if not isinstance(val, Ref):
            self.write(repr(val) if path else str(val))
        elif val.id in path:
            self.write("[...]")
        else:
            self.write("[")
            for i, item in enumerate(self.array(val)):
                if i:
                    self.write(", ")
                self.display(item, path | {val.id})
            self.write("]")

    def read_line(self):
        if self.read == len(self.lines):
            self.error("Đã hết dữ liệu đầu vào.")
        line = self.lines[self.read]
        self.read += 1
        return line

    def to_int(self, val):
        if type(val) is int:
            return val
        if not isinstance(val, str) or not re.fullmatch(r"[+-]?[0-9]+", val.strip()):
            self.error("Đầu vào cần số nguyên thập phân.")
        digits = val.strip().lstrip("+-").lstrip("0") or "0"
        self.check(len(digits) > 16, "Số nguyên đầu vào quá lớn.")
        return self.integer(int(digits) * (-1 if val.strip().startswith("-") else 1))

    def call(self, node):
        if not isinstance(node.func, ast.Name) or node.func.id not in self.functions:
            self.count_builtin()
        if is_numbers(node) or is_call(node, "numbers", 0):
            return self.allocate([self.to_int(s) for s in self.read_line().split()])
        fn = node.func
        if isinstance(fn, ast.Attribute):
            ref = self.value(fn.value)
            items = self.array(ref)
            args = [self.value(a) for a in node.args]
            if fn.attr == "append" and len(args) == 1:
                self.reserve(len(items) + 1, 1)
                self.touch(ref, len(items), "write")
                items.append(args[0])
                self.operation("append", ref.id, len(items) - 1, args[0])
                return None
            if fn.attr == "pop" and len(args) <= 1:
                pos = self.index(items, args[0] if args else -1)
                index = pos % len(items)
                self.touch(ref, index, "write")
                return self.operation("pop", ref.id, index, items.pop(pos))
            self.error("Dùng append(x), pop() hoặc pop(i).")
        name = fn.id
        args = [self.value(a) for a in node.args]
        if name == "print":
            for i, value in enumerate(args):
                if i:
                    self.write(" ")
                self.display(value, set())
            self.write("\n")
            return None
        if name == "input" and not args:
            line = self.read_line()
            self.check(len(line) > CAP["string"], "Dòng đầu vào quá dài cho input().")
            return line
        if name == "int" and len(args) == 1:
            return self.to_int(args[0])
        if name == "len" and len(args) == 1:
            return len(args[0]) if isinstance(args[0], str) else len(self.array(args[0]))
        if name in {"sum", "min", "max"} and len(args) == 1:
            values = [self.integer(x) for x in self.array(args[0])]
            for pos in range(len(values)):
                self.touch(args[0], pos)
            if not values and name != "sum":
                self.error("Danh sách rỗng không có cực trị.")
            return self.integer({"sum": sum, "min": min, "max": max}[name](values))
        if name in self.functions:
            return self.invoke(self.functions[name], args)
        self.error(f"Hàm {name} chưa được định nghĩa hoặc sai số đối số.")

    def invoke(self, definition, args):
        params = [p.arg for p in definition.args.args]
        if len(args) != len(params):
            self.error(f"Hàm {definition.name} cần {len(params)} đối số.")
        self.check(len(self.stack) >= CAP["frames"], "Đạt giới hạn độ sâu lời gọi.")
        local = {n.id for n in ast.walk(definition)
                 if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
        frame = Frame(self.serial + 1, definition.name, dict(zip(params, args)), local)
        self.serial = frame.id
        self.stack.append(frame)
        self.emit("call", f"Gọi {frame.name} · khung {frame.id}")
        parent = self.line, self.first
        result = None
        try:
            self.block(definition.body)
        except Flow as flow:
            if flow.kind != "return":
                raise
            result = flow.value
        else:
            self.line, self.first = definition.lineno, False
        self.stack.pop()
        self.emit("return", f"Rời {frame.name} · khung {frame.id}", result, frame.id)
        self.line, self.first = parent
        return result

    def assign(self, target, val):
        if isinstance(target, ast.Name):
            self.stack[-1].values[target.id] = val
        else:
            ref = self.value(target.value)
            items = self.array(ref)
            pos = self.index(items, self.value(target.slice))
            self.touch(ref, pos % len(items), "write")
            items[pos] = val

    def augment(self, node):
        target = node.target
        if isinstance(target, ast.Name):
            self.assign(target, self.binary(node.op, self.lookup(target.id), self.value(node.value)))
        else:
            ref = self.value(target.value)
            items = self.array(ref)
            index = self.index(items, self.value(target.slice))
            old = items[index]
            result = self.binary(node.op, old, self.value(node.value))
            items[self.index(items, index)] = result
            self.touch(ref, index % len(items), "write")

    def loop(self, node):
        is_for = isinstance(node, ast.For)
        ref = None
        if is_for:
            if is_call(node.iter, "range"):
                args = [self.integer(self.value(v)) for v in node.iter.args]
                if not 1 <= len(args) <= 3 or len(args) == 3 and not args[2]:
                    self.error("range cần 1–3 số nguyên và bước khác 0.")
                sequence = iter(range(*args))
            else:
                ref = self.value(node.iter)
                sequence = enumerate(self.array(ref))
        while True:
            self.tick()
            if is_for:
                try:
                    item = next(sequence)
                except StopIteration:
                    break
                if ref is not None:
                    pos, item = item
                    self.touch(ref, pos)
                self.assign(node.target, item)
                label = f"Gán phần tử tiếp theo cho {node.target.id}"
            else:
                if not self.truth(self.value(node.test)):
                    break
                label = "Điều kiện đúng · tiếp tục lặp"
            self.emit("loop", label, condition=True)
            try:
                self.block(node.body)
            except Flow as flow:
                if flow.kind == "break":
                    return
                if flow.kind != "continue":
                    raise
            self.line, self.first = node.lineno, True
        self.emit("end", "Kết thúc vòng lặp", condition=False)
        self.block(node.orelse)

    def block(self, statements):
        for node in statements:
            self.line, self.first = node.lineno, True
            self.tick()
            if isinstance(node, ast.FunctionDef):
                self.functions[node.name] = node
                self.emit("define", f"Định nghĩa hàm {node.name}")
            elif isinstance(node, ast.Return):
                raise Flow("return", self.value(node.value) if node.value else None)
            elif isinstance(node, ast.Assign):
                target = node.targets[0]
                if isinstance(target, ast.Tuple):
                    values = [self.value(expr) for expr in node.value.elts]
                    if len(values) == 2 and all(same_target(t, v) for t, v in zip(target.elts, reversed(node.value.elts))):
                        self.operation("swap", values[1], values[0], None)
                    for t, val in zip(target.elts, values):
                        self.assign(t, val)
                    label = "Gán đồng thời"
                else:
                    self.assign(target, self.value(node.value))
                    label = f"Gán giá trị cho {target.id}" if isinstance(target, ast.Name) else "Ghi phần tử"
                self.emit("assign", label)
            elif isinstance(node, ast.AugAssign):
                self.augment(node)
                self.emit("assign", "Cập nhật giá trị")
            elif isinstance(node, ast.Expr):
                self.value(node.value)
                if is_call(node.value, "print"):
                    self.emit("print", "Ghi ra màn hình")
                else:
                    self.emit("expression", "Thực hiện biểu thức")
            elif isinstance(node, ast.If):
                ok = self.truth(self.value(node.test))
                self.emit("branch", "Điều kiện đúng" if ok else "Điều kiện sai", condition=ok)
                self.block(node.body if ok else node.orelse)
            elif isinstance(node, (ast.While, ast.For)):
                self.loop(node)
            elif isinstance(node, ast.Break):
                self.emit("break", "Thoát vòng lặp")
                raise Flow("break")
            elif isinstance(node, ast.Continue):
                self.emit("continue", "Chuyển sang lượt tiếp theo")
                raise Flow("continue")
            elif isinstance(node, ast.Pass):
                self.emit("pass", "Bỏ qua")
            else:
                self.error("Lệnh chưa hỗ trợ.", "unsupported")


RUNTIMES = (RUNTIME, "c-mini-1", "cpp17-mini-1")


def trace(code, stdin="", runtime=RUNTIME):
    """Return an ephemeral trace. Never publish a partially evaluated event."""
    if runtime == RUNTIME:
        machine = Machine(stdin)
    else:
        from .c_machine import CMachine
        from .c_parser import Parser
        machine = CMachine(stdin)
    lines, error = [], None
    try:
        if len(code) > CAP["code"] or len(stdin) > CAP["input"]:
            raise TraceError("limit", "Mã nguồn hoặc đầu vào quá dài.", 1)
        if len(code.splitlines()) > CAP["lines"]:
            raise TraceError("limit", "Mã nguồn vượt 160 dòng.", CAP["lines"] + 1)
        if runtime == RUNTIME:
            body, lines = parse(code)
            machine.block(body)
        elif runtime in RUNTIMES:
            parser = Parser(code, runtime == "cpp17-mini-1")
            declarations, functions, lines = parser.parse()
            machine.coordinate_queue = parser.coordinate_queue
            machine.run(declarations, functions)
        else:
            raise TraceError("unsupported", "Ngôn ngữ chưa được hỗ trợ.", 1)
    except TraceError as exc:
        error = exc.detail
    except RecursionError:
        error = TraceError("limit", "Biểu thức hoặc lời gọi lồng quá sâu.", machine.line).detail
    except (OverflowError, ValueError):
        error = TraceError("syntax", "Giá trị hoặc cú pháp không hợp lệ.", machine.line).detail

    status = "complete"
    if error:
        status = "partial" if error["kind"] == "limit" and machine.events else "error"
    return {
        "id": uuid.uuid4().hex, "schema": SCHEMA, "status": status, "error": error,
        "manifest": {"runtime": runtime, "limits": {**CAP, "operations": machine.operation_limit},
                     "compact_grid": getattr(machine, "compact_grid", False),
                     "compact_steps": getattr(machine, "compact_steps", False),
                     "code": hashlib.sha256(code.encode()).hexdigest(),
                     "input": hashlib.sha256(stdin.encode()).hexdigest()},
        "lines": lines, "events": machine.events, "states": machine.states,
    }
