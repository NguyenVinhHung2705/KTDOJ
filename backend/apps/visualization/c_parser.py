"""Parser for the integer/array teaching subset. No external preprocessor, compiler or eval."""
import re
from dataclasses import dataclass

from .c_preprocessor import lex
from .language import LIMITS as CAP, TraceError


@dataclass(frozen=True)
class Node:
    line: int
    kind: str
    args: tuple = ()


PRIORITY = {"||": 1, "&&": 2, "==": 3, "!=": 3, "<": 4, ">": 4, "<=": 4,
            ">=": 4, "+": 5, "-": 5, "*": 6, "/": 6, "%": 6}
TYPES = {"int", "long", "void", "vector", "const"}
KEYWORDS = TYPES | {"if", "else", "for", "while", "return", "break", "continue", "using",
                    "double", "struct", "char", "float", "unsigned", "auto", "switch", "goto"}


class Parser:
    def __init__(self, code, cpp):
        self.tokens = lex(code, cpp)
        self.cpp = cpp
        self.pos = self.depth = self.count = self.loops = 0
        self.lines = set()
        self.calls = []

    @property
    def token(self):
        return self.tokens[self.pos][0]

    @property
    def line(self):
        return self.tokens[self.pos][1]

    def fail(self, message, kind="syntax"):
        raise TraceError(kind, message, self.line)

    def take(self, expected):
        if self.token != expected:
            return False
        self.pos += 1
        return True

    def expect(self, expected):
        if not self.take(expected):
            self.fail(f"Cần có {expected} tại đây.")

    def identifier(self):
        name = self.token
        if name in KEYWORDS or not re.fullmatch("[A-Za-z_][A-Za-z_0-9]{0,31}", name):
            self.fail("Cần tên biến hoặc hàm hợp lệ.")
        self.pos += 1
        return name

    def node(self, line, kind, *args):
        self.count += 1
        if self.count > CAP["nodes"]:
            self.fail("Mã có quá nhiều biểu thức.", "limit")
        return Node(line, kind, args)

    def nested(self, method, *args):
        self.depth += 1
        if self.depth > CAP["nesting"]:
            self.fail("Cấu trúc lồng quá sâu.", "limit")
        result = method(*args)
        self.depth -= 1
        return result

    def namespace(self):
        if self.cpp and self.take("std"):
            self.expect("::")

    def datatype(self):
        self.namespace()
        if self.cpp and self.take("vector"):
            self.expect("<")
            self.expect("int")
            self.expect(">")
            return "vector"
        if self.take("long"):
            self.expect("long")
            self.take("int")
            return "long"
        if self.take("void"):
            return "void"
        self.expect("int")
        return "int"

    def arguments(self, end):
        args = []
        if not self.take(end):
            while True:
                args.append(self.nested(self.expression))
                if self.take(end):
                    break
                self.expect(",")
        return args

    def atom(self):
        line = self.line
        token = self.token
        if token in ("!", "-", "+"):
            self.pos += 1
            return self.node(line, "unary", token, self.nested(self.atom))
        if self.take("("):
            value = self.nested(self.expression)
            self.expect(")")
            return value
        if re.fullmatch(r"\d+(?:LL|ll)?", token):
            self.pos += 1
            digits = token.rstrip("lL")
            if len(digits) > 1 and digits.startswith("0"):
                raise TraceError("unsupported", "Chỉ hỗ trợ hằng thập phân.", line)
            return self.node(line, "number", int(digits))
        self.namespace()
        name = self.identifier()
        if self.cpp and name in ("true", "false"):
            return self.node(line, "number", int(name == "true"))
        if self.take("("):
            args = self.arguments(")")
            self.calls.append((name, line))
            return self.node(line, "call", name, args)
        if self.take("["):
            index = self.nested(self.expression)
            self.expect("]")
            return self.node(line, "index", name, index)
        if self.cpp and self.take("."):
            member = self.identifier()
            if member not in ("size", "push_back", "pop_back", "back", "empty"):
                self.fail("Phương thức vector chưa được hỗ trợ.", "unsupported")
            self.expect("(")
            return self.node(line, "method", name, member, self.arguments(")"))
        return self.node(line, "var", name)

    def expression(self, minimum=1):
        left = self.atom()
        while PRIORITY.get(self.token, 0) >= minimum:
            op = self.token
            self.pos += 1
            right = self.nested(self.expression, PRIORITY[op] + 1)
            left = self.node(left.line, "binary", op, left, right)
        return left

    def literal(self):
        token = self.token
        if not token or token[0] not in "\"'" or len(token) < 2:
            self.fail("Cần chuỗi định dạng hằng.", "unsupported")
        self.pos += 1
        escapes = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"', "'": "'"}
        def decode(match):
            if match[1] not in escapes:
                self.fail("Ký tự thoát chưa được hỗ trợ.", "unsupported")
            return escapes[match[1]]
        return re.sub(r"\\(.)", decode, token[1:-1])

    def declare(self, line, dtype, name, const):
        items = []
        if dtype == "void":
            self.fail("Biến không thể có kiểu void.")
        while True:
            size = init = None
            kind = dtype
            if self.take("["):
                if dtype == "vector":
                    self.fail("Chỉ hỗ trợ mảng một chiều.", "unsupported")
                kind = "array"
                if self.token != "]":
                    size = self.expression()
                self.expect("]")
            if kind == "vector" and self.take("("):
                size = self.expression()
                if self.take(","):
                    init = self.expression()
                self.expect(")")
            elif self.take("=") or (self.cpp and self.token == "{"):
                if self.take("{"):
                    init = self.arguments("}")
                else:
                    init = self.expression()
            if kind == "array" and size is None and not isinstance(init, list):
                self.fail("Cần kích thước hoặc danh sách khởi tạo mảng.")
            items.append((name, kind, size, init, const, dtype))
            if not self.take(","):
                break
            name = self.identifier()
        return self.node(line, "declare", items)

    def io(self, line, name):
        self.pos += 1
        args = []
        if name in ("printf", "scanf"):
            self.expect("(")
            fmt = self.literal()
            while self.take(","):
                if name == "scanf":
                    self.expect("&")
                args.append(self.expression())
            self.expect(")")
            return self.node(line, name, fmt, args)
        while self.take(">>" if name == "cin" else "<<"):
            self.namespace()
            if name == "cout" and self.take("endl"):
                args.append("\n")
            elif name == "cout" and self.token.startswith(('"', "'")):
                args.append(self.literal())
            else:
                args.append(self.expression())
        if not args:
            self.fail("Cần cung cấp dữ liệu cho cin hoặc cout.")
        return self.node(line, name, None, args)

    def simple(self):
        line = self.line
        self.lines.add(line)
        const = self.take("const")
        self.namespace()
        if const or self.token in TYPES:
            return self.declare(line, self.datatype(), self.identifier(), const)
        if self.cpp and self.token in ("ios", "ios_base", "cin", "cout"):
            stream = self.token
            if stream in ("ios", "ios_base") or self.tokens[self.pos + 1][0] == ".":
                self.pos += 1
                if stream in ("ios", "ios_base"):
                    self.expect("::")
                    self.expect("sync_with_stdio")
                    options = {"true", "false", "0", "1"}
                else:
                    self.expect(".")
                    self.expect("tie")
                    options = {"nullptr", "NULL", "0"}
                self.expect("(")
                if self.token not in options:
                    self.fail("Tùy chọn luồng chưa được hỗ trợ.", "unsupported")
                self.pos += 1
                self.expect(")")
                return self.node(line, "stream")
        if self.token in ("scanf", "printf") or (self.cpp and self.token in ("cin", "cout")):
            return self.io(line, self.token)
        prefix = self.token if self.token in ("++", "--") else None
        if prefix:
            self.pos += 1
        left = self.expression()
        if prefix or self.token in ("++", "--"):
            op = prefix or self.token
            if not prefix:
                self.pos += 1
            return self.node(line, "assign", left, op[0] + "=", self.node(line, "number", 1))
        if self.token in ("=", "+=", "-=", "*=", "/=", "%="):
            op = self.token
            self.pos += 1
            return self.node(line, "assign", left, op, self.expression())
        if left.kind not in ("call", "method"):
            self.fail("Cần phép gán hoặc lời gọi hàm.", "unsupported")
        return self.node(line, "expression", left)

    def statement(self):
        line = self.line
        if self.take("{"):
            body = []
            while not self.take("}"):
                if not self.token:
                    self.fail("Thiếu dấu } kết thúc khối.")
                body.append(self.nested(self.statement))
            return self.node(line, "block", body)
        self.lines.add(line)
        if self.take("if"):
            self.expect("(")
            test = self.expression()
            self.expect(")")
            yes = self.nested(self.statement)
            no = self.nested(self.statement) if self.take("else") else None
            return self.node(line, "if", test, yes, no)
        if self.token in ("for", "while"):
            counted = self.token == "for"
            self.pos += 1
            self.expect("(")
            if (counted and self.cpp and self.token in ("int", "auto")
                    and self.pos + 2 < len(self.tokens) and self.tokens[self.pos + 2][0] == ":"):
                dtype = self.token
                self.pos += 1
                name = self.identifier()
                self.expect(":")
                source = self.identifier()
                self.expect(")")
                self.loops += 1
                body = self.nested(self.statement)
                self.loops -= 1
                return self.node(line, "foreach", dtype, name, source, body)
            init = update = None
            if counted:
                if self.token != ";":
                    init = self.simple()
                self.expect(";")
            test = None if counted and self.token == ";" else self.expression()
            if counted:
                self.expect(";")
                if self.token != ")":
                    update = self.simple()
            self.expect(")")
            self.loops += 1
            body = self.nested(self.statement)
            self.loops -= 1
            return self.node(line, "loop", init, test, update, body)
        if self.take("return"):
            result = self.node(line, "return", None if self.token == ";" else self.expression())
        elif self.token in ("continue", "break"):
            if not self.loops:
                self.fail("Lệnh này chỉ dùng trong vòng lặp.")
            result = self.node(line, self.token)
            self.pos += 1
        elif self.token == ";":
            result = self.node(line, "empty")
        else:
            result = self.simple()
        self.expect(";")
        return result

    def parse(self):
        globals_, functions = [], {}
        while self.token:
            if self.cpp and self.take("using"):
                self.expect("namespace")
                self.expect("std")
                self.expect(";")
                continue
            line = self.line
            const = self.take("const")
            dtype = self.datatype()
            name = self.identifier()
            self.lines.add(line)
            if self.token != "(" or dtype == "vector":
                globals_.append(self.declare(line, dtype, name, const))
                self.expect(";")
                continue
            self.expect("(")
            params = []
            if self.take("void"):
                self.expect(")")
            elif not self.take(")"):
                while True:
                    const_param = self.take("const")
                    scalar = kind = self.datatype()
                    if self.cpp and kind == "vector" and self.take("&"):
                        kind = "vector_ref"
                    param = self.identifier()
                    if self.take("["):
                        self.expect("]")
                        kind = "array"
                    if any(p[0] == param for p in params) or scalar == "void":
                        self.fail("Tham số không hợp lệ.")
                    params.append((param, kind, const_param, scalar if kind == "array" else "int"))
                    if self.take(")"):
                        break
                    self.expect(",")
            if self.token != "{" or name in functions:
                self.fail("Cần định nghĩa hàm duy nhất có thân trong { }.")
            functions[name] = (line, dtype, params, self.statement())
        if "main" not in functions or functions["main"][1:3] != ("int", []):
            raise TraceError("syntax", "Cần hàm int main() không có tham số.", 1)
        builtins = {"abs"} | ({"swap", "min", "max"} if self.cpp else set())
        for name, line in self.calls:
            if name not in functions and name not in builtins:
                raise TraceError("unsupported", f"Chưa hỗ trợ hàm {name}.", line)
        return globals_, functions, sorted(self.lines)
