"""C and C++ integer subset. Uses only the bounded logical heap and event recorder."""
import math
import operator
import re
from contextlib import contextmanager

from .c_ranges import ALGORITHMS, Cursor, VectorRanges
from .interpreter import Flow, Frame, Machine, Ref, encoded_size
from .language import LIMITS as CAP

OPS = {
    "&": operator.and_, "|": operator.or_, "^": operator.xor,
    "+": operator.add, "-": operator.sub, "*": operator.mul, "==": operator.eq,
    "!=": operator.ne, "<": operator.lt, ">": operator.gt, "<=": operator.le, ">=": operator.ge,
}


class CMachine(VectorRanges, Machine):
    def __init__(self, stdin):
        super().__init__(stdin)
        self.types = [{}]
        self.closures = [{}]
        self.captures = [None]
        self.references = [{}]
        self.input_tokens = iter((i, token) for i, text in enumerate(self.lines, 1) for token in text.split())
        self.input_tail = ""
        self.coordinate_queue = False
        self.compact_grid = False
        self.compact_steps = False
        self.blocks = []
        self.grid_rows = set()
        self.omitted = {}

    @staticmethod
    def significant(kind, facts):
        return (kind in ("call", "return", "input", "print") or "coordinate" in facts or facts.get("extracted")
                or "structures" in facts or any("write" in cells.values()
                                                for cells in facts.get("accesses", {}).values()))

    def group(self, kind, facts):
        self.omitted["grouped"] = self.omitted.get("grouped", 0) + 1
        if kind == "loop":
            self.omitted["loops"] = self.omitted.get("loops", 0) + 1
        for key in ("comparisons", "swaps", "builtins"):
            if key in facts:
                self.omitted[key] = self.omitted.get(key, 0) + facts[key]

    def flush_group(self, facts):
        for key, count in self.omitted.items():
            facts[key] = facts.get(key, 0) + count
        self.omitted.clear()

    def compact(self):
        # Keep complete call boundaries and actual snapshots. Only coalesce
        # when a long recording already contains meaningful milestones.
        keep = [self.significant(e["kind"], e) for e in self.events]
        if not any(keep) or all(keep):
            return
        self.compact_steps = True
        # Dense loops can do more work per visible event. Keep the same
        # wall-clock deadline, output, memory and replay-size ceilings.
        self.operation_limit = max(self.operation_limit, 2 * CAP["operations"])
        events, states = self.events, self.states
        self.events, self.states = [], [states[0]]
        self.size = encoded_size(self.states)
        for event, state, preserve in zip(events, states[1:], keep):
            if not preserve:
                self.group(event["kind"], event)
                continue
            self.flush_group(event)
            event.update(before=len(self.events), after=len(self.events) + 1)
            self.events.append(event)
            self.states.append(state)
            self.size += encoded_size(event) + encoded_size(state) + 2

    def emit(self, kind, label, result=None, frame=None, *, condition=None):
        # Large BFS runs spend most steps checking neighbours. Preserve the
        # input, queue, grid mutations and frame boundaries within the same
        # replay size budget. Keep aggregate counts, never invent operations.
        if not (self.compact_grid or self.compact_steps) and len(self.events) == CAP["steps"]:
            self.compact()
        if self.compact_grid or self.compact_steps:
            owner = self.stack[-1].id if frame is None else frame
            facts = self.pending.setdefault(owner, {})
            written = any(ref in self.grid_rows and "write" in cells.values()
                          for ref, cells in facts.get("accesses", {}).items())
            if (kind not in ("call", "return", "input", "print", "finish") and not written
                    and "coordinate" not in facts and "structures" not in facts
                    and not (self.compact_steps and self.significant(kind, facts))):
                self.tick()
                self.group(kind, facts)
                self.pending.pop(owner)
                self.first = False
                return
            self.flush_group(facts)
        super().emit(kind, label, result, frame, condition=condition)

    def run(self, declarations, functions):
        self.functions = functions
        for node in declarations:
            self.execute(node)
        line, _, _, body = functions["main"]
        self.line = line
        self.stack.append(Frame(1, "main", {}, set()))
        self.types.append({})
        self.closures.append({})
        self.captures.append(None)
        self.references.append({})
        self.serial = 1
        try:
            self.block(body.args[0])
        except Flow as flow:
            if flow.kind != "return":
                self.error("Lệnh thoát ngoài vòng lặp.")
            self.integer(flow.value)
            self.emit("return", "Kết thúc main", flow.value)
        else:
            if self.omitted:
                self.emit("finish", "Kết thúc main")
            elif not self.events:
                self.emit("end", "Kết thúc main")

    def bind(self, name, value, kind, constant=False, scalar="int"):
        if name in self.types[-1]:
            if not self.blocks or self.blocks[-1][0] != self.stack[-1].id:
                self.error(f"Biến {name} đã tồn tại.")
            _, old, shadow = self.blocks[-1]
            if name not in old or name in shadow:
                self.error(f"Biến {name} đã tồn tại trong khối này.")
            shadow[name] = (self.stack[-1].values[name], self.types[-1][name], self.references[-1].pop(name, None))
        self.types[-1][name] = (kind, constant, scalar)
        self.stack[-1].values[name] = value
        if kind in ("stack", "queue", "matrix", "grid"):
            shape = kind
            if kind in ("matrix", "grid"):
                shape = "characters" if scalar == "char" else "matrix"
            self.pending.setdefault(self.stack[-1].id, {}).setdefault("structures", {})[str(value.id)] = shape

    @contextmanager
    def scope(self):
        frame, types = self.stack[-1], self.types[-1]
        closures, refs = self.closures[-1], self.references[-1]
        previous = closures.copy()
        old = set(types)
        shadow = {}
        self.blocks.append((frame.id, old, shadow))
        try:
            yield
        finally:
            self.blocks.pop()
            for name, (value, dtype, ref) in shadow.items():
                frame.values[name], types[name] = value, dtype
                refs.pop(name, None)
                if ref is not None:
                    refs[name] = ref
            for name in types.keys() - old:
                del types[name], frame.values[name]
                refs.pop(name, None)
            closures.clear()
            closures.update(previous)

    def visible(self):
        pos = len(self.stack) - 1
        while pos:
            yield pos
            pos = self.captures[pos]
        yield 0

    def binding(self, name):
        for pos in self.visible():
            if name in self.types[pos]:
                return self.stack[pos].values, self.types[pos][name]
        self.error(f"Biến {name} chưa được khai báo.")

    def integer(self, value):
        if isinstance(value, str) and len(value) == 1:
            return ord(value)
        return super().integer(value)

    @staticmethod
    def zero(kind):
        return {"char": "\0", "pair": (0, 0), "longpair": (0, 0), "triple": (0, 0, 0)}.get(kind, 0)

    @staticmethod
    def inferred(value):
        if isinstance(value, tuple):
            return "longpair" if len(value) == 2 else "triple"
        return "char" if isinstance(value, str) else "long"

    def checked(self, value, kind="int"):
        if kind == "auto":
            kind = self.inferred(value)
        if kind == "bool":
            return int(bool(self.integer(value)))
        if kind in ("pair", "longpair", "triple"):
            if not isinstance(value, (tuple, list)) or len(value) != (3 if kind == "triple" else 2):
                self.error("Số phần tử không khớp với kiểu pair hoặc tuple.")
            return tuple(self.checked(x, "long" if kind == "longpair" else "int") for x in value)
        value = self.integer(value)
        if kind == "ull":
            if value < 0:
                self.error("Chưa mô phỏng tràn số không dấu.", "unsupported")
            return value
        if kind == "char":
            if not 0 <= value < 128:
                self.error("Mô phỏng char chỉ nhận ký tự ASCII.", "unsupported")
            return chr(value)
        if kind != "long" and not -(2**31) <= value < 2**31:
            self.error("Giá trị vượt miền int 32 bit. Có thể dùng long long.")
        return value

    def locate(self, node, write=False, indices=None):
        if node.kind == "member":
            target = self.locate(node.args[0], write, indices)
            if target[2] not in ("pair", "longpair"):
                self.error("first và second cần một pair.")
            return target, node.args[1], "int" if target[2] == "pair" else "long"
        if node.kind not in ("var", "index"):
            self.error("Cần một biến hoặc phần tử mảng.")
        name = node.args[0]
        values, (kind, constant, scalar) = self.binding(name)
        if write and constant:
            self.error(f"Không thể thay đổi hằng {name}.")
        if node.kind == "var":
            for i in self.visible():
                if self.stack[i].values is values and name in self.references[i]:
                    return self.references[i][name]
            if write and kind in ("array", "vector", "matrix", "grid", "stack", "queue", "deque", "maxheap", "minheap"):
                self.error("Cần chỉ rõ chỉ số phần tử.")
            return values, name, kind
        if kind in ("stack", "queue", "minheap", "maxheap"):
            self.error("Dùng top hoặc front để đọc phần tử.")
        row_only = kind == "grid" and len(node.args) == 2 and not write
        if not row_only and (len(node.args) == 3) != (kind in ("matrix", "grid")):
            self.error("Số chỉ số không khớp với số chiều của mảng.")
        ref = values[name]
        items = self.array(ref)
        pos = self.integer(self.value(node.args[1]))
        if not 0 <= pos < len(items):
            self.error(f"Chỉ số {name}[{pos}] nằm ngoài mảng có {len(items)} phần tử.")
        if indices is not None:
            indices.append(pos)
        if row_only:
            return items, pos, "vector"
        if kind in ("matrix", "grid"):
            ref = items[pos]
            items = self.array(ref)
            pos = self.integer(self.value(node.args[2]))
            if not 0 <= pos < len(items):
                self.error(f"Chỉ số cột {pos} nằm ngoài ma trận.")
            if indices is not None:
                indices.append(pos)
        self.touch(ref, pos, "write" if write else "read")
        return items, pos, scalar

    def read_value(self, location):
        items, key, _ = location
        if isinstance(items, tuple):
            return self.read_value(items)[key]
        if isinstance(items, list) and key >= len(items):
            self.error("Phần tử đã bị xóa khi tính biểu thức.")
        if items[key] is None:
            self.error(f"Chưa khởi tạo giá trị tại {key}.")
        return items[key]

    def put(self, location, value):
        items, key, kind = location
        if isinstance(items, tuple):
            pair = list(self.read_value(items))
            pair[key] = self.checked(value, kind)
            self.put(items, pair)
            return
        if isinstance(items, list) and key >= len(items):
            self.error("Phần tử đã bị xóa khi tính biểu thức.")
        items[key] = self.checked(value, kind)
        for frame, refs in zip(self.stack, self.references):
            for name, (owner, index, _) in refs.items():
                if owner is items and index == key:
                    frame.values[name] = items[key]

    def row_copy(self, value, dtype):
        data = value if isinstance(value, list) else self.array(value)
        row = self.allocate([self.checked(v, dtype) for v in data])
        self.grid_rows.add(str(row.id))
        return row

    def declare(self, entries):
        for name, kind, size, init, const, dtype in entries:
            if const and init is None:
                self.error("Cần khởi tạo hằng.")
            if kind == "grid" and size is None:
                rows = [self.value(row) for row in init] if isinstance(init, list) else (
                    self.array(self.value(init)) if init else [])
                value = self.allocate([self.row_copy(row, dtype) for row in rows])
            elif kind in ("matrix", "grid"):
                rows, columns = (self.integer(self.value(dim)) for dim in size)
                if min(rows, columns) < (1 if kind == "matrix" else 0):
                    self.error("Kích thước ma trận không hợp lệ.")
                self.check(max(rows, columns) > CAP["items"] or rows * columns > CAP["cells"],
                           "Ma trận vượt giới hạn bộ nhớ.")
                if kind == "grid":
                    fill = self.checked(self.value(init) if init else self.zero(dtype), dtype)
                    init = []
                elif init and (len(init) > rows or any(len(row) > columns for row in init)):
                    self.error("Quá nhiều phần tử khởi tạo ma trận.")
                else:
                    fill = None if init is None and len(self.stack) > 1 else self.checked(0, dtype)
                matrix = []
                for i in range(rows):
                    row = init[i] if init and i < len(init) else []
                    data = [self.checked(self.value(x), dtype) for x in row]
                    matrix.append(self.allocate(data + [fill] * (columns - len(data))))
                value = self.allocate(matrix)
                self.grid_rows.update(str(ref.id) for ref in matrix)
                if self.coordinate_queue and dtype == "char" and rows * columns > 12:
                    self.compact_grid = True
                    # Keep the same time, memory, event and payload limits.
                    self.operation_limit = 4 * CAP["operations"]
            elif kind in ("array", "vector", "stack", "queue", "deque", "minheap", "maxheap"):
                length = self.value(size) if size else None
                if isinstance(length, Cursor) and kind in ("vector", "deque") and init:
                    data = self.segment(length, self.value(init))
                    self.bind(name, self.allocate([self.checked(v, dtype) for v in data]), kind, const, dtype)
                    continue
                if length is not None:
                    length = self.integer(length)
                    self.check(length > CAP["items"], "Mảng vượt 64 phần tử.")
                    if length < 0 or (kind == "array" and not length):
                        self.error("Kích thước mảng không hợp lệ.")
                values = []
                fill = self.zero(dtype)
                if isinstance(init, list):
                    values = [self.checked(self.value(x), dtype) for x in init]
                elif init is not None:
                    value = self.value(init)
                    if kind not in ("vector", "deque"):
                        self.error("Khởi tạo mảng bằng danh sách trong { }.")
                    if size:
                        fill = self.checked(value, dtype)
                    else:
                        values = [self.checked(v, dtype) for v in self.array(value)]
                elif kind == "array" and len(self.stack) > 1:
                    fill = None
                if length is None:
                    length = len(values)
                if len(values) > length or (not length and kind == "array"):
                    self.error("Số phần tử khởi tạo không khớp kích thước.")
                value = self.allocate(values + [fill] * (length - len(values)))
            elif kind in ("pair", "longpair", "triple") and (isinstance(init, list) or init is None):
                value = self.checked([self.value(x) for x in init], kind) if init else self.zero(kind)
            elif init is None:
                value = 0 if len(self.stack) == 1 else None
            else:
                if isinstance(init, list):
                    if len(init) > 1:
                        self.error("Chỉ khởi tạo một số nguyên.")
                    init = init[0] if init else None
                raw = self.value(init) if init else 0
                if kind == "auto":
                    kind = self.inferred(raw)
                value = self.checked(raw, kind)
            self.bind(name, value, kind, const, dtype)
        self.emit("declare", "Khai báo " + ", ".join(item[0] for item in entries))

    def calculate(self, op, a, b):
        a, b = self.integer(a), self.integer(b)
        return self.operation(op, a, b, self.arithmetic(op, a, b))

    def arithmetic(self, op, a, b):
        self.integer(a)
        self.integer(b)
        if op in ("/", "%"):
            if not b:
                self.error("Không thể chia cho 0.")
            quotient = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                quotient = -quotient
            return self.integer(quotient if op == "/" else a - quotient * b)
        if op in ("<<", ">>"):
            if not 0 <= b < 64:
                self.error("Số bit dịch phải từ 0 đến 63.")
            return self.integer(a << b if op == "<<" else a >> b)
        return self.integer(int(OPS[op](a, b)))

    def value(self, node):
        self.tick()
        args = node.args
        if node.kind == "number":
            return self.integer(args[0])
        if node.kind == "extract":
            success = self.read_input(args[0], until_eof=True)
            if success:
                self.pending.setdefault(self.stack[-1].id, {})["extracted"] = True
            return int(success)
        if node.kind == "conditional":
            return self.value(args[1] if self.integer(self.value(args[0])) else args[2])
        if node.kind == "increment":
            target, op, postfix = args
            location = self.locate(target, True)
            old = self.read_value(location)
            self.put(location, self.calculate(op[0], old, 1))
            return old if postfix else self.read_value(location)
        if node.kind == "store":
            value = self.value(args[1])
            location = self.locate(args[0], True)
            self.put(location, value)
            return self.read_value(location)
        if node.kind == "char":
            return self.checked(args[0], "char")
        if node.kind == "list":
            return [self.value(x) for x in args[0]]
        if node.kind == "lambda":
            return node
        if node.kind == "member":
            return self.checked(self.value(args[0]), "longpair")[args[1]]
        if node.kind in ("deref", "subscript"):
            base = self.value(args[0])
            if node.kind == "deref":
                index = self.position(base)
                ref = base.ref
            else:
                ref = base
                index = self.integer(self.value(args[1]))
            data = self.array(ref)
            if not 0 <= index < len(data):
                self.error("Vị trí nằm ngoài vector.")
            self.touch(ref, index)
            return data[index]
        if node.kind == "cast_int":
            if args[0].kind == "call" and args[0].args[0] == "sqrt" and len(args[0].args[1]) == 1:
                n = self.integer(self.value(args[0].args[1][0]))
                if n < 0:
                    self.error("Căn bậc hai cần số không âm.")
                self.count_builtin()
                return math.isqrt(n)
            return self.checked(self.value(args[0]))
        if node.kind in ("index", "var"):
            return self.read_value(self.locate(node))
        if node.kind == "unary":
            op, operand = args
            v = self.integer(self.value(operand))
            if op == "!":
                return int(not v)
            if op == "~":
                return self.operation("~", v, None, self.integer(~v))
            return -v if op == "-" else v
        if node.kind == "binary":
            op, left, right = args
            a = self.value(left)
            if op == "&&":
                return int(bool(self.integer(a) and self.integer(self.value(right))))
            if op == "||":
                return int(bool(self.integer(a) or self.integer(self.value(right))))
            b = self.value(right)
            if isinstance(a, Cursor) or isinstance(b, Cursor):
                return self.iterator_op(op, a, b)
            return self.calculate(op, self.integer(a), self.integer(b))
        if node.kind == "method":
            return self.method(*args)
        if node.kind == "call":
            return self.call_function(*args)
        self.error("Biểu thức chưa được hỗ trợ.", "unsupported")

    def method(self, name, method, args, row=None):
        self.count_builtin()
        variables, (kind, const, scalar) = self.binding(name)
        ref = variables[name]
        if row is not None:
            if kind != "grid":
                self.error("Cần một hàng của vector hai chiều.")
            grid = self.array(ref)
            i = self.integer(self.value(row))
            if not 0 <= i < len(grid):
                self.error(f"Chỉ số {name}[{i}] nằm ngoài vector có {len(grid)} hàng.")
            kind, ref = "vector", grid[i]
        items = self.array(ref)
        values = [self.value(arg) for arg in args]
        if method in ("size", "empty") and not args and kind != "array":
            return len(items) if method == "size" else int(not items)
        if kind in ("vector", "deque") and method in ("begin", "end") and not args:
            return Cursor(ref, 0 if method == "begin" else len(items), scalar, const)
        allowed = {
            "vector": ("push_back", "pop_back", "back", "front"),
            "grid": ("push_back", "pop_back", "back", "front"),
            "deque": ("push_back", "push_front", "pop_back", "pop_front", "front", "back"),
            "stack": ("push", "pop", "top"), "queue": ("push", "pop", "front", "back"),
            "minheap": ("push", "pop", "top"), "maxheap": ("push", "pop", "top"),
        }
        if method in ("back", "top", "front") and method in allowed.get(kind, ()) and not args:
            if not items:
                self.error(f"{kind} rỗng.")
            index = 0 if method == "front" else len(items) - 1
            self.touch(ref, index)
            return items[index]
        if const:
            self.error("Không thể thay đổi cấu trúc hằng.")
        if kind in ("vector", "deque") and method in ("erase", "insert", "resize", "clear"):
            return self.edit_vector(ref, scalar, method, values)
        construct = method.startswith("emplace")
        method = method.replace("emplace", "push")
        if method not in allowed.get(kind, ()):
            self.error("Kiểm tra kiểu dữ liệu và phương thức.")
        if method.startswith("push"):
            if kind == "grid" and construct and len(values) in (1, 2) and type(values[0]) is int:
                value = self.row_copy([values[1] if len(values) == 2 else self.zero(scalar)] * self.length(values[0]), scalar)
            elif kind == "grid" and len(values) == 1:
                value = self.row_copy(values[0], scalar)
            elif construct and scalar in ("pair", "longpair", "triple") and len(values) > 1:
                value = self.checked(values, scalar)
            elif len(values) == 1:
                value = self.checked(values[0], scalar)
            else:
                self.error("Số đối số không hợp lệ.")
            self.reserve(len(items) + 1, 1)
            index = 0 if method == "push_front" else len(items)
            items.insert(index, value)
            if kind in ("minheap", "maxheap"):
                items.sort(reverse=kind == "minheap")
                index = items.index(value)
            self.touch(ref, index, "write")
            self.operation("append", ref.id, index, value)
            action = "push"
        elif method in ("pop", "pop_back", "pop_front") and not args:
            if not items:
                self.error(f"Không thể xóa khỏi {kind} rỗng.")
            index = 0 if kind == "queue" or method == "pop_front" else len(items) - 1
            self.touch(ref, index, "write")
            value = items.pop(index)
            self.operation("pop", ref.id, index, value)
            action = "pop"
        else:
            self.error("Kiểm tra phương thức và số đối số.")
        if scalar == "pair" and kind == "queue":
            self.pending.setdefault(self.stack[-1].id, {})["coordinate"] = {
                "action": action, "queue": ref.id, "row": value[0], "column": value[1],
            }

    def call_function(self, name, args):
        for pos in self.visible():
            if name in self.closures[pos]:
                fn = self.closures[pos][name]
                values = [self.value(arg) for arg in args]
                return self.invoke(name, fn.line, *fn.args[:3], values, args, pos if fn.args[3] else None)
        if name not in self.functions:
            self.count_builtin()
        if name == "swap" and len(args) == 2:
            a, b = (self.locate(x, True) for x in args)
            left, right = self.read_value(a), self.read_value(b)
            self.put(a, right)
            self.put(b, left)
            self.operation("swap", left, right, None)
            return None
        if name in self.functions and name != "main":
            params = self.functions[name][2]
            if len(params) != len(args):
                self.error(f"Hàm {name} cần {len(params)} đối số.")
            values, refs = [], {}
            for (param, kind, const, scalar), arg in zip(params, args):
                if kind == "scalar_ref" and (not const or arg.kind in ("var", "index")):
                    location = self.locate(arg, not const)
                    if scalar not in ("auto", location[2]):
                        self.error("Kiểu đối số không khớp tham chiếu.")
                    refs[param] = location
                    values.append(self.read_value(location))
                else:
                    values.append(self.value(arg))
            return self.invoke(name, *self.functions[name], values, args, None, refs)
        values = [self.value(arg) for arg in args]
        if name in ALGORITHMS:
            return self.algorithm(name, values)
        if name == "make_pair":
            return self.checked(values, "longpair")
        if name in ("min", "max") and len(values) == 1 and isinstance(values[0], list) and values[0]:
            return (min if name == "min" else max)(self.integer(x) for x in values[0])
        if name in ("__builtin_popcount", "__builtin_popcountll", "__builtin_clz", "__builtin_clzll",
                    "__builtin_ctz", "__builtin_ctzll"):
            if len(values) != 1:
                self.error(f"Hàm {name} cần 1 đối số.")
            width = 64 if name.endswith("ll") else 32
            bits = self.integer(values[0]) & ((1 << width) - 1)
            if "popcount" in name:
                result = bits.bit_count()
            elif not bits:
                self.error(f"{name}(0) không xác định.")
            elif "clz" in name:
                result = width - bits.bit_length()
            else:
                result = (bits & -bits).bit_length() - 1
            return self.operation(name, values[0], None, result)
        if name in ("gcd", "__gcd", "lcm"):
            if len(values) != 2:
                self.error(f"Hàm {name} cần 2 đối số.")
            a, b = (self.integer(v) for v in values)
            if name == "__gcd":
                # GNU __gcd uses signed remainders. std::gcd uses magnitudes.
                while b:
                    a, b = b, self.arithmetic("%", a, b)
                return self.operation(name, *values, a)
            result = self.integer(math.lcm(a, b) if name == "lcm" else math.gcd(a, b))
            return self.operation(name, a, b, result)
        if (name == "abs" and len(args) == 1) or (name in ("min", "max") and len(args) == 2):
            return {"abs": abs, "min": min, "max": max}[name](*(self.integer(x) for x in values))
        self.error(f"Lời gọi {name} không hợp lệ.")

    def invoke(self, name, line, dtype, params, body, values, args, capture, refs=None):
        if len(values) != len(params):
            self.error(f"Hàm {name} cần {len(params)} đối số.")
        self.check(len(self.stack) >= CAP["frames"], "Đạt giới hạn độ sâu lời gọi.")
        for (_, kind, const, scalar), arg in zip(params, args):
            if kind in ("grid", "grid_ref"):
                if arg.kind != "var":
                    self.error("Tham số cần vector hai chiều.")
                _, (actual, readonly, element) = self.binding(arg.args[0])
                if actual != "grid" or element != scalar or (kind == "grid_ref" and readonly and not const):
                    self.error("Kiểu vector hai chiều hoặc quyền ghi không khớp tham số.")
            elif kind in ("array", "vector", "vector_ref"):
                if arg.kind not in ("var", "index"):
                    self.error("Tham số cần mảng hoặc vector.")
                _, (actual, readonly, element) = self.binding(arg.args[0])
                if actual == "grid" and arg.kind == "index" and len(arg.args) == 2:
                    actual = "vector"
                if (actual != kind.removesuffix("_ref") or element != scalar
                        or (readonly and not const and kind != "vector")):
                    self.error("Kiểu mảng hoặc quyền ghi không khớp tham số.", "unsupported")
        self.serial += 1
        frame = Frame(self.serial, name, {}, set())
        self.stack.append(frame)
        self.types.append({})
        self.closures.append({})
        self.captures.append(capture)
        self.references.append(refs or {})
        for (param, kind, const, scalar), value in zip(params, values):
            if kind == "scalar_ref":
                kind = refs[param][2] if param in refs else scalar
            if kind == "auto":
                kind = self.inferred(value)
            if kind in ("grid", "grid_ref"):
                if kind == "grid":
                    value = self.allocate([self.allocate(self.array(row).copy()) for row in self.array(value)])
                kind = "grid"
            elif kind in ("array", "vector", "vector_ref"):
                items = self.array(value)
                if kind == "vector":
                    value = self.allocate(items.copy())
                if kind == "vector_ref":
                    kind = "vector"
            else:
                value = self.checked(value, kind)
            self.bind(param, value, kind, const, scalar)
        self.emit("call", f"Gọi {name}")
        caller = self.line, self.first
        result = None
        try:
            self.block(body.args[0])
        except Flow as flow:
            if flow.kind != "return":
                raise
            result = flow.value
        else:
            self.line, self.first = line, False
        if dtype == "void" and result is not None:
            self.error("Hàm void không trả giá trị.")
        if dtype != "void" and not (dtype == "auto" and result is None):
            result = self.checked(result, dtype)
        self.stack.pop()
        self.types.pop()
        self.closures.pop()
        self.references.pop()
        self.captures.pop()
        self.emit("return", f"Trở về từ {name}", result, frame.id)
        self.line, self.first = caller
        return result

    def read_input(self, args, until_eof=False):
        for arg in args:
            location = self.locate(arg, True)
            if not self.input_tail:
                try:
                    self.read, self.input_tail = next(self.input_tokens)
                except StopIteration:
                    if until_eof:
                        return False
                    self.error("Đã hết dữ liệu đầu vào.")
            if location[2] == "char":
                raw, self.input_tail = self.input_tail[0], self.input_tail[1:]
                self.put(location, raw)
            else:
                raw, self.input_tail = self.input_tail, ""
                self.put(location, self.to_int(raw))
        return True

    def io(self, mode, fmt, args):
        reading = mode in ("scanf", "cin")
        if fmt is not None:
            parts = re.split(r"(%lld|%d|%%)", fmt)
            if any("%" in piece for piece in parts[::2]) or sum(p != "%%" for p in parts[1::2]) != len(args):
                self.error("Kiểm tra số đối số và định dạng %d, %lld.", "unsupported")
            if reading and ("%%" in parts or any(piece.strip() for piece in parts[::2])):
                self.error("scanf chỉ đọc số nguyên cách nhau bằng khoảng trắng.", "unsupported")
        if reading:
            self.read_input(args)
            self.emit("input", "Đọc dữ liệu đầu vào")
        else:
            if fmt is None:
                for arg in args:
                    value = arg if isinstance(arg, str) else self.value(arg)
                    self.write(value if isinstance(value, str) else str(self.integer(value)))
            else:
                numbers = iter(self.integer(self.value(arg)) for arg in args)
                for index, part in enumerate(parts):
                    if index % 2 == 0:
                        self.write(part)
                    else:
                        self.write("%" if part == "%%" else str(next(numbers)))
            self.emit("print", "Ghi ra màn hình")

    def unpack(self, names, value, const=False):
        values = self.checked(value, "longpair" if len(names) == 2 else "triple")
        for name, v in zip(names, values):
            self.bind(name, v, "long", const)

    def foreach(self, node):
        dtype, names, source, body, by_ref, const = node.args
        ref = self.value(source)
        scalar, readonly = "int", False
        if isinstance(ref, list):
            ref = self.allocate([self.checked(x) for x in ref])
            readonly = True
        elif source.kind in ("var", "index"):
            _, (kind, readonly, scalar) = self.binding(source.args[0])
            if kind not in ("array", "vector", "grid", "deque"):
                self.error("Vòng lặp cần mảng hoặc vector.")
        items = self.array(ref)
        length = len(items)
        for index in range(length):
            self.line, self.first = node.line, True
            self.touch(ref, index)
            with self.scope():
                value = self.read_value((items, index, scalar))
                if isinstance(names, list):
                    if by_ref and not const:
                        self.error("Chưa hỗ trợ tách cặp theo tham chiếu ghi.", "unsupported")
                    self.unpack(names, value, const)
                elif isinstance(value, Ref):
                    self.bind(names, value if by_ref else self.row_copy(value, scalar),
                              "vector", const or (by_ref and readonly), scalar)
                else:
                    kind = scalar if dtype == "auto" else dtype
                    self.bind(names, self.checked(value, kind), kind, const or (by_ref and readonly))
                    if by_ref:
                        self.references[-1][names] = (items, index, scalar)
                self.emit("loop", f"Đọc phần tử [{index}] vào {names}", condition=True)
                try:
                    self.execute(body)
                except Flow as flow:
                    if flow.kind == "break":
                        return
                    if flow.kind != "continue":
                        raise
            if len(items) != length:
                self.error("Không đổi kích thước vector khi đang duyệt.", "unsupported")
        self.line, self.first = node.line, True
        self.emit("end", "Đã duyệt hết mảng", condition=False)

    def loop(self, node):
        init, test, update, body = node.args
        if init:
            self.execute(init)
        while True:
            self.line, self.first = node.line, True
            if test and not self.integer(self.value(test)):
                self.emit("end", "Điều kiện sai · kết thúc vòng lặp", condition=False)
                return
            self.emit("loop", "Điều kiện đúng · tiếp tục lặp", condition=True)
            try:
                with self.scope():
                    self.execute(body)
            except Flow as flow:
                if flow.kind == "break":
                    return
                if flow.kind != "continue":
                    raise
            if update:
                self.execute(update)

    def execute(self, node):
        self.tick()
        self.line, self.first = node.line, True
        kind, args = node.kind, node.args
        if kind == "block":
            with self.scope():
                self.block(args[0])
        elif kind == "declare":
            self.declare(args[0])
        elif kind == "sequence":
            self.block(args[0])
        elif kind == "closure":
            self.closures[-1][args[0]] = args[1]
            self.emit("declare", f"Khai báo hàm {args[0]}")
        elif kind == "unpack":
            names, expr, const = args
            self.unpack(names, self.value(expr), const)
            self.emit("declare", "Tách giá trị vào " + ", ".join(names))
        elif kind == "if":
            test, yes, no = args
            condition = self.integer(self.value(test))
            self.emit("branch", "Điều kiện đúng" if condition else "Điều kiện sai", condition=condition)
            body = yes if condition else no
            if body:
                with self.scope():
                    self.execute(body)
        elif kind == "stream":
            self.emit(kind, "Cấu hình luồng nhập xuất · giữ nguyên dữ liệu mô phỏng")
        elif kind == "disabled_file":
            self.error("Không hỗ trợ truy cập tệp trong mô phỏng.", "unsupported")
        elif kind == "foreach":
            self.foreach(node)
        elif kind == "loop":
            with self.scope():
                self.loop(node)
        elif kind == "return":
            raise Flow("return", self.value(args[0]) if args[0] else None)
        elif kind in ("continue", "break"):
            self.emit(kind, "Thoát vòng lặp" if kind == "break" else "Chuyển lượt lặp")
            raise Flow(kind)
        elif kind in ("scanf", "printf", "cin", "cout"):
            self.io(kind, *args)
        elif kind == "assign":
            left, op, right = args
            val = self.value(right)
            if op == "=" and left.kind == "call" and left.args[0] == "tie":
                pair = self.checked(val, "longpair")
                if len(left.args[1]) != 2:
                    self.error("tie cần hai biến.")
                targets = [self.locate(x, True) for x in left.args[1]]
                for target, v in zip(targets, pair):
                    self.put(target, v)
                self.emit(kind, f"Gán cặp {pair}")
                return
            if op == "=" and left.kind == "var" and isinstance(val, (Ref, list)):
                variables, (target, const, scalar) = self.binding(left.args[0])
                if target == "vector" and not const:
                    ref = variables[left.args[0]]
                    self.replace(ref, 0, len(self.array(ref)), val if isinstance(val, list) else self.array(val), scalar)
                    self.emit(kind, "Gán vector " + left.args[0])
                    return
            indices = []
            location = self.locate(left, True, indices)
            if op != "=":
                val = self.calculate(op[:-1], self.read_value(location), val)
            self.put(location, val)
            base = left.args[0] if left.kind == "member" else left
            label = base.args[0] + "".join(f"[{i}]" for i in indices)
            if left.kind == "member":
                label += ".second" if left.args[1] else ".first"
            self.emit(kind, f"{label} = {val}")
        elif kind == "expression":
            expr = args[0]
            self.value(expr)
            self.emit(kind, "Đổi chỗ hai giá trị" if expr.args[0] == "swap" else "Thực hiện lời gọi")
        elif kind == "empty":
            self.emit(kind, "Lệnh rỗng")
        else:
            self.error("Lệnh chưa được hỗ trợ.", "unsupported")

    def block(self, statements):
        for node in statements:
            self.execute(node)
