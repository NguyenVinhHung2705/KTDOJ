"""C and C++ integer subset. Uses only the bounded logical heap and event recorder."""
import operator
import re
from contextlib import contextmanager

from .interpreter import Flow, Frame, Machine
from .language import LIMITS as CAP

OPS = {
    "+": operator.add, "-": operator.sub, "*": operator.mul, "==": operator.eq,
    "!=": operator.ne, "<": operator.lt, ">": operator.gt, "<=": operator.le, ">=": operator.ge,
}


class CMachine(Machine):
    def __init__(self, stdin):
        super().__init__(stdin)
        self.types = [{}]
        self.input_tokens = iter((i, token) for i, text in enumerate(self.lines, 1) for token in text.split())

    def run(self, declarations, functions):
        self.functions = functions
        for node in declarations:
            self.execute(node)
        line, _, _, body = functions["main"]
        self.line = line
        self.stack.append(Frame(1, "main", {}, set()))
        self.types.append({})
        self.serial = 1
        try:
            self.block(body.args[0])
        except Flow as flow:
            if flow.kind != "return":
                self.error("Lệnh thoát ngoài vòng lặp.")
            self.integer(flow.value)
            self.emit("return", "Kết thúc main", flow.value)
        else:
            if not self.events:
                self.emit("end", "Kết thúc main")

    def bind(self, name, value, kind, constant=False, scalar="int"):
        if name in self.types[-1]:
            self.error(f"Biến {name} đã tồn tại. Hãy dùng tên riêng cho từng phạm vi.", "unsupported")
        self.types[-1][name] = (kind, constant, scalar)
        self.stack[-1].values[name] = value

    @contextmanager
    def scope(self):
        frame, types = self.stack[-1], self.types[-1]
        old = set(types)
        try:
            yield
        finally:
            for name in types.keys() - old:
                del types[name], frame.values[name]

    def binding(self, name):
        for pos in (-1, 0):
            if name in self.types[pos]:
                return self.stack[pos].values, self.types[pos][name]
        self.error(f"Biến {name} chưa được khai báo.")

    def checked(self, value, kind="int"):
        value = self.integer(value)
        if kind != "long" and not -(2**31) <= value < 2**31:
            self.error("Giá trị vượt miền int 32 bit. Có thể dùng long long.")
        return value

    def locate(self, node, write=False):
        if node.kind not in ("var", "index"):
            self.error("Cần một biến hoặc phần tử mảng.")
        name = node.args[0]
        values, (kind, constant, scalar) = self.binding(name)
        if write and constant:
            self.error(f"Không thể thay đổi hằng {name}.")
        if node.kind == "var":
            if write and kind in ("array", "vector"):
                self.error("Cần chỉ rõ chỉ số phần tử.")
            return values, name, kind
        ref = values[name]
        items = self.array(ref)
        pos = self.integer(self.value(node.args[1]))
        if not 0 <= pos < len(items):
            self.error(f"Chỉ số {name}[{pos}] nằm ngoài mảng có {len(items)} phần tử.")
        self.touch(ref, pos, "write" if write else "read")
        return items, pos, scalar

    def read_value(self, location):
        items, key, _ = location
        if isinstance(items, list) and key >= len(items):
            self.error("Phần tử đã bị xóa khi tính biểu thức.")
        if items[key] is None:
            self.error(f"Chưa khởi tạo giá trị tại {key}.")
        return items[key]

    def put(self, location, value):
        items, key, kind = location
        items[key] = self.checked(value, kind)

    def declare(self, entries):
        for name, kind, size, init, const, dtype in entries:
            if const and init is None:
                self.error("Cần khởi tạo hằng.")
            if kind in ("array", "vector"):
                length = self.integer(self.value(size)) if size else None
                if length is not None:
                    self.check(length > CAP["items"], "Mảng vượt 64 phần tử.")
                    if length < 0 or (kind == "array" and not length):
                        self.error("Kích thước mảng không hợp lệ.")
                values = []
                fill = 0
                if isinstance(init, list):
                    values = [self.checked(self.value(x), dtype) for x in init]
                elif init is not None:
                    value = self.value(init)
                    if kind != "vector":
                        self.error("Khởi tạo mảng bằng danh sách trong { }.")
                    if size:
                        fill = self.checked(value)
                    else:
                        values = self.array(value).copy()
                elif kind == "array" and len(self.stack) > 1:
                    fill = None
                if length is None:
                    length = len(values)
                if len(values) > length or (not length and kind == "array"):
                    self.error("Số phần tử khởi tạo không khớp kích thước.")
                value = self.allocate(values + [fill] * (length - len(values)))
            elif init is None:
                value = 0 if len(self.stack) == 1 else None
            else:
                if isinstance(init, list):
                    if len(init) > 1:
                        self.error("Chỉ khởi tạo một số nguyên.")
                    init = init[0] if init else None
                value = self.checked(self.value(init), kind) if init else 0
            self.bind(name, value, kind, const, dtype if kind == "array" else "int")
        self.emit("declare", "Khai báo " + ", ".join(item[0] for item in entries))

    def calculate(self, op, a, b):
        self.integer(a)
        self.integer(b)
        if op in ("/", "%"):
            if not b:
                self.error("Không thể chia cho 0.")
            quotient = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                quotient = -quotient
            return quotient if op == "/" else a - quotient * b
        return self.integer(int(OPS[op](a, b)))

    def value(self, node):
        self.tick()
        args = node.args
        if node.kind == "number":
            return self.integer(args[0])
        if node.kind in ("index", "var"):
            return self.read_value(self.locate(node))
        if node.kind == "unary":
            op, operand = args
            v = self.integer(self.value(operand))
            if op == "!":
                return int(not v)
            return -v if op == "-" else v
        if node.kind == "binary":
            op, left, right = args
            a = self.integer(self.value(left))
            if op == "&&":
                return int(bool(a and self.integer(self.value(right))))
            if op == "||":
                return int(bool(a or self.integer(self.value(right))))
            return self.calculate(op, a, self.value(right))
        if node.kind == "method":
            return self.method(*args)
        if node.kind == "call":
            return self.call_function(*args)
        self.error("Biểu thức chưa được hỗ trợ.", "unsupported")

    def method(self, name, method, args):
        variables, (kind, const, _) = self.binding(name)
        if kind != "vector" or len(args) != int(method == "push_back"):
            self.error("Kiểm tra kiểu vector và số đối số.")
        ref = variables[name]
        items = self.array(ref)
        if method == "size":
            return len(items)
        if method == "empty":
            return int(not items)
        if method == "back":
            if not items:
                self.error("Vector rỗng.")
            self.touch(ref, len(items) - 1)
            return items[-1]
        if const:
            self.error("Không thể thay đổi vector hằng.")
        if method == "push_back":
            value = self.checked(self.value(args[0]))
            self.reserve(len(items) + 1, 1)
            self.touch(ref, len(items), "write")
            items.append(value)
        elif items:
            self.touch(ref, len(items) - 1, "write")
            items.pop()
        else:
            self.error("Không thể xóa khỏi vector rỗng.")

    def call_function(self, name, args):
        if name == "swap" and len(args) == 2:
            a, b = (self.locate(x, True) for x in args)
            left, right = self.read_value(a), self.read_value(b)
            self.put(a, right)
            self.put(b, left)
            return None
        values = [self.value(arg) for arg in args]
        if (name == "abs" and len(args) == 1) or (name in ("min", "max") and len(args) == 2):
            return {"abs": abs, "min": min, "max": max}[name](*(self.integer(x) for x in values))
        if name not in self.functions or name == "main":
            self.error(f"Lời gọi {name} không hợp lệ.")
        line, dtype, params, body = self.functions[name]
        if len(values) != len(params):
            self.error(f"Hàm {name} cần {len(params)} đối số.")
        self.check(len(self.stack) >= CAP["frames"], "Đạt giới hạn độ sâu lời gọi.")
        self.serial += 1
        frame = Frame(self.serial, name, {}, set())
        self.stack.append(frame)
        self.types.append({})
        for (param, kind, const, scalar), value in zip(params, values):
            if kind in ("array", "vector", "vector_ref"):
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
        if dtype != "void":
            result = self.checked(result, dtype)
        self.stack.pop()
        self.types.pop()
        self.emit("return", f"Trở về từ {name}", result, frame.id)
        self.line, self.first = caller
        return result

    def io(self, mode, fmt, args):
        reading = mode in ("scanf", "cin")
        if fmt is not None:
            parts = re.split(r"(%lld|%d|%%)", fmt)
            if any("%" in piece for piece in parts[::2]) or sum(p != "%%" for p in parts[1::2]) != len(args):
                self.error("Kiểm tra số đối số và định dạng %d, %lld.", "unsupported")
            if reading and ("%%" in parts or any(piece.strip() for piece in parts[::2])):
                self.error("scanf chỉ đọc số nguyên cách nhau bằng khoảng trắng.", "unsupported")
        if reading:
            for arg in args:
                location = self.locate(arg, True)
                try:
                    self.read, raw = next(self.input_tokens)
                except StopIteration:
                    self.error("Đã hết dữ liệu đầu vào.")
                self.put(location, self.to_int(raw))
            self.emit("input", "Đọc dữ liệu đầu vào")
        else:
            if fmt is None:
                for arg in args:
                    self.write(arg if isinstance(arg, str) else str(self.integer(self.value(arg))))
            else:
                numbers = iter(self.integer(self.value(arg)) for arg in args)
                for index, part in enumerate(parts):
                    if index % 2 == 0:
                        self.write(part)
                    else:
                        self.write("%" if part == "%%" else str(next(numbers)))
            self.emit("print", "Ghi ra màn hình")

    def foreach(self, node):
        dtype, name, source, body = node.args
        variables, (_, _, scalar) = self.binding(source)
        ref = variables[source]
        items = self.array(ref)
        if dtype == "auto":
            dtype = scalar
        length = len(items)
        for index in range(length):
            self.line, self.first = node.line, True
            self.touch(ref, index)
            with self.scope():
                value = self.read_value((items, index, dtype))
                self.bind(name, self.checked(value, dtype), dtype)
                self.emit("loop", f"{name} = {source}[{index}]")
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
        self.emit("end", "Đã duyệt hết mảng")

    def loop(self, node):
        init, test, update, body = node.args
        if init:
            self.execute(init)
        while True:
            self.line, self.first = node.line, True
            if test and not self.integer(self.value(test)):
                self.emit("end", "Điều kiện sai · kết thúc vòng lặp")
                return
            self.emit("loop", "Điều kiện đúng · tiếp tục lặp")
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
        elif kind == "if":
            test, yes, no = args
            condition = self.integer(self.value(test))
            self.emit("branch", "Điều kiện đúng" if condition else "Điều kiện sai")
            body = yes if condition else no
            if body:
                with self.scope():
                    self.execute(body)
        elif kind == "stream":
            self.emit(kind, "Cấu hình luồng nhập xuất · giữ nguyên dữ liệu mô phỏng")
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
            location = self.locate(left, True)
            if op != "=":
                val = self.calculate(op[0], self.read_value(location), val)
            self.put(location, val)
            label = left.args[0]
            if left.kind == "index":
                label += f"[{location[1]}]"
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
