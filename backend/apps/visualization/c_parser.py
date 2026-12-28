"""Parser for the integer/array teaching subset. No external preprocessor, compiler or eval."""
import re
from collections import Counter
from dataclasses import dataclass

from .c_preprocessor import lex
from .c_ranges import ALGORITHMS
from .language import LIMITS as CAP, TraceError


@dataclass(frozen=True)
class Node:
    line: int
    kind: str
    args: tuple = ()


PRIORITY = {"||": 1, "&&": 2, "|": 3, "^": 4, "&": 5, "==": 6, "!=": 6,
            "<": 7, ">": 7, "<=": 7, ">=": 7, "<<": 8, ">>": 8,
            "+": 9, "-": 9, "*": 10, "/": 10, "%": 10}
TYPES = {"int", "long", "void", "vector", "const"}
CONTAINERS = {"vector", "stack", "queue", "deque", "priority_queue"}
STORAGE = CONTAINERS | {"minheap", "maxheap", "grid"}
KEYWORDS = TYPES | {"if", "else", "for", "while", "return", "break", "continue", "using",
                    "double", "struct", "char", "float", "unsigned", "auto", "switch", "goto"}


def container_type(dtype):
    """Return storage kind and element type, keeping int as the default."""
    scalar, _, kind = dtype.rpartition("_")
    return kind, scalar or "int"


class Parser:
    def __init__(self, code, cpp):
        self.tokens = lex(code, cpp)
        self.cpp = cpp
        self.pos = self.depth = self.count = self.loops = 0
        self.lines = set()
        self.calls = []
        self.aliases = {}
        self.lambda_names = set()
        self.disabled = False
        self.coordinate_queue = False
        self.occurrences = Counter(word for word, _ in self.tokens) if cpp else {}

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

    def skip_unused_helper(self):
        """An unreferenced C++ helper may use types outside the teaching subset.

        Only skip an entire function definition, never a global initializer or
        an unsupported statement inside main. Match delimiters in token space.
        """
        if not self.cpp:
            return False
        pos = self.pos
        while self.tokens[pos][0] not in ("", "(", ";", "{", "=", "["):
            pos += 1
        if self.tokens[pos][0] != "(" or pos < self.pos + 2:
            return False
        name = self.tokens[pos - 1][0]
        if name == "main" or self.occurrences[name] != 1 or not name.isidentifier():
            return False
        pairs = {"(": ")", "[": "]", "{": "}"}
        for opening in ("(", "{"):
            if self.tokens[pos][0] != opening:
                return False
            stack = []
            while True:
                word, line = self.tokens[pos]
                if word in pairs:
                    stack.append(pairs[word])
                    if len(stack) > CAP["nesting"]:
                        raise TraceError("limit", "Cấu trúc lồng quá sâu.", line)
                elif not word or word in (")", "]", "}"):
                    if word != stack.pop():
                        raise TraceError("syntax", f"Dấu ngoặc không khớp trong hàm {name}.", line)
                pos += 1
                if not stack:
                    break
        self.pos = pos
        return True

    def close_template(self):
        # Split >> only in a template argument list. Keep shifts and cin intact.
        if self.token == ">>":
            self.tokens[self.pos] = (">", self.line)
        else:
            self.expect(">")

    def datatype(self):
        self.namespace()
        if self.cpp and self.token in self.aliases:
            name = self.token
            self.pos += 1
            return self.aliases[name]
        if self.cpp and self.token in CONTAINERS:
            container = self.token
            self.pos += 1
            self.expect("<")
            element = self.nested(self.datatype)
            if container == "priority_queue":
                container = "maxheap"
                if self.take(","):
                    if self.nested(self.datatype) != ("vector" if element == "int" else element + "_vector"):
                        self.fail("Kiểu vector không khớp với hàng đợi ưu tiên.")
                    if self.take(","):
                        self.expect("greater")
                        self.expect("<")
                        if self.nested(self.datatype) != element:
                            self.fail("Kiểu so sánh không khớp.")
                        self.close_template()
                        container = "minheap"
            self.close_template()
            kind, scalar = container_type(element)
            if container == "vector" and kind == "vector":
                container, element = "grid", scalar
            if element not in ("int", "long", "ull", "char", "bool", "pair", "longpair", "triple"):
                self.fail("Kiểu phần tử chưa được hỗ trợ.", "unsupported")
            if container == "queue" and element == "pair":
                self.coordinate_queue = True
            return container if element == "int" else element + "_" + container
        if self.cpp and self.token in ("pair", "tuple"):
            triple = self.token == "tuple"
            self.pos += 1
            self.expect("<")
            element = self.nested(self.datatype)
            if element not in ("int", "long") or (triple and element != "int"):
                self.fail("Cần pair hai số nguyên cùng kiểu hoặc tuple ba int.", "unsupported")
            for _ in range(2 if triple else 1):
                self.expect(",")
                if self.nested(self.datatype) != element:
                    self.fail("Các phần tử cần cùng kiểu số nguyên.", "unsupported")
            self.close_template()
            return "triple" if triple else ("longpair" if element == "long" else "pair")
        if self.cpp and self.take("unsigned"):
            self.expect("long")
            self.expect("long")
            self.take("int")
            return "ull"
        if self.cpp and self.take("char"):
            return "char"
        if self.cpp and self.take("bool"):
            return "bool"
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
        if self.cpp and self.take("*"):
            return self.node(line, "deref", self.nested(self.atom))
        if self.cpp and self.take("{"):
            return self.node(line, "list", self.arguments("}"))
        if self.cpp and token == "[":
            return self.lambda_body(line, "auto")
        if self.cpp and token.startswith("'"):
            return self.node(line, "char", self.literal())
        if self.cpp and self.take("int"):
            self.expect("(")
            value = self.nested(self.expression)
            self.expect(")")
            return self.node(line, "cast_int", value)
        if token in ("++", "--"):
            self.pos += 1
            return self.node(line, "increment", self.nested(self.atom), token, False)
        if token in ("!", "-", "+", "~"):
            self.pos += 1
            return self.node(line, "unary", token, self.nested(self.atom))
        if self.take("("):
            if self.take("int"):
                self.expect(")")
                return self.node(line, "cast_int", self.nested(self.atom))
            value = self.nested(self.expression)
            self.expect(")")
            if self.cpp and value.kind in ("var", "index") and self.take("."):
                return self.vector_method(line, *value.args)
            return value
        if re.fullmatch(r"0[xX][0-9a-fA-F]+(?:[uU]?(?:LL|ll))?", token):
            self.pos += 1
            return self.node(line, "number", int(token.rstrip("lLuU"), 16))
        if re.fullmatch(r"\d+(?:[uU]?(?:LL|ll))?", token):
            self.pos += 1
            digits = token.rstrip("lLuU")
            if len(digits) > 1 and digits.startswith("0"):
                raise TraceError("unsupported", "Chưa hỗ trợ hằng bát phân bắt đầu bằng 0.", line)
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
            if self.take("["):
                column = self.nested(self.expression)
                self.expect("]")
                return self.node(line, "index", name, index, column)
            if self.cpp and self.take("."):
                return self.vector_method(line, name, index)
            return self.node(line, "index", name, index)
        if self.cpp and self.take("."):
            return self.vector_method(line, name)
        return self.node(line, "var", name)

    def vector_method(self, line, name, *indices):
        member = self.identifier()
        if member in ("first", "second"):
            target = self.node(line, "index" if indices else "var", name, *indices)
            return self.node(line, "member", target, int(member == "second"))
        if member not in ("size", "push_back", "pop_back", "back", "empty", "push", "pop", "top", "front",
                          "push_front", "pop_front", "emplace", "emplace_back", "emplace_front",
                          "begin", "end", "resize", "insert", "erase", "clear"):
            self.fail("Phương thức vector chưa được hỗ trợ.", "unsupported")
        self.expect("(")
        method = self.node(line, "method", name, member, self.arguments(")"), *indices)
        if self.take("["):
            index = self.nested(self.expression)
            self.expect("]")
            return self.node(line, "subscript", method, index)
        return method

    def expression(self, minimum=1, as_target=False):
        left = self.atom()
        if not as_target and self.token in ("++", "--"):
            left = self.node(left.line, "increment", left, self.token, True)
            self.pos += 1
        while PRIORITY.get(self.token, 0) >= minimum:
            op = self.token
            self.pos += 1
            right = self.nested(self.expression, PRIORITY[op] + 1)
            left = self.node(left.line, "binary", op, left, right)
        if minimum == 1 and self.take("?"):
            yes = self.nested(self.expression)
            self.expect(":")
            left = self.node(left.line, "conditional", left, yes, self.nested(self.expression))
        if minimum == 1 and not as_target and self.take("="):
            left = self.node(left.line, "store", left, self.nested(self.expression))
        return left

    def literal(self):
        token = self.token
        if not token or token[0] not in "\"'" or len(token) < 2:
            self.fail("Cần chuỗi định dạng hằng.", "unsupported")
        self.pos += 1
        escapes = {"n": "\n", "t": "\t", "r": "\r", "0": "\0", "\\": "\\", '"': '"', "'": "'"}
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
            kind, element = container_type(dtype)
            if kind in ("stack", "queue", "minheap", "maxheap") and self.token not in (",", ";"):
                self.fail("Hãy khai báo ngăn xếp hoặc hàng đợi rỗng rồi dùng push.", "unsupported")
            if self.take("["):
                if kind in STORAGE or kind == "auto":
                    self.fail("Mảng cần kiểu phần tử int hoặc long long.", "unsupported")
                kind = "array"
                if self.token != "]":
                    size = self.expression()
                self.expect("]")
                if self.take("["):
                    if size is None:
                        self.fail("Cần số hàng và số cột của ma trận.")
                    kind = "matrix"
                    size = (size, self.expression())
                    self.expect("]")
            if kind == "grid" and self.take("("):
                rows = self.expression()
                size = (rows, self.node(line, "number", 0))
                if self.take(","):
                    if container_type(self.datatype()) != ("vector", element):
                        self.fail("Kiểu hàng phải khớp với phần tử của vector hai chiều.")
                    self.expect("(")
                    size = (rows, self.expression())
                    if self.take(","):
                        init = self.expression()
                    self.expect(")")
                self.expect(")")
            elif kind in ("vector", "deque") and self.take("("):
                size = self.expression()
                if self.take(","):
                    init = self.expression()
                self.expect(")")
            elif self.take("=") or (self.cpp and self.token == "{"):
                if kind == "matrix":
                    self.expect("{")
                    init = []
                    if self.token == "{":
                        while self.take("{"):
                            init.append(self.arguments("}"))
                            if not self.take(","):
                                break
                    elif self.token != "}":
                        self.expect("0")
                    self.expect("}")
                elif self.take("{"):
                    init = self.arguments("}")
                else:
                    init = self.expression()
            if kind == "array" and size is None and not isinstance(init, list):
                self.fail("Cần kích thước hoặc danh sách khởi tạo mảng.")
            if kind == "auto" and (init is None or isinstance(init, list)):
                self.fail("Cần một biểu thức số nguyên để khởi tạo auto.", "unsupported")
            scalar = element if kind in STORAGE else dtype
            items.append((name, kind, size, init, const, scalar))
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
                # Insertion/extraction separates operands. Nested shifts still
                # parse normally within parentheses and function arguments.
                args.append(self.expression(PRIORITY["<<"] + 1))
        if not args:
            self.fail("Cần cung cấp dữ liệu cho cin hoặc cout.")
        return self.node(line, name, None, args)

    def stream_setup(self, line):
        while True:
            if self.take("ios") or self.take("ios_base"):
                self.expect("::")
                self.expect("sync_with_stdio")
                options = {"true", "false", "0", "1"}
            elif self.take("cin") or self.take("cout"):
                self.expect(".")
                self.expect("tie")
                options = {"nullptr", "NULL", "0"}
            else:
                self.fail("Chỉ nối các lệnh cấu hình luồng bằng dấu phẩy.", "unsupported")
            self.expect("(")
            if self.token not in options:
                self.fail("Tùy chọn luồng chưa được hỗ trợ.", "unsupported")
            self.pos += 1
            self.expect(")")
            if not self.take(","):
                return self.node(line, "stream")
            self.namespace()

    def names(self):
        if not self.take("["):
            return self.identifier()
        names = [self.identifier()]
        self.expect(",")
        names.append(self.identifier())
        if self.take(","):
            names.append(self.identifier())
        self.expect("]")
        return names

    def lambda_body(self, line, result):
        self.expect("[")
        capture = self.take("&")
        self.expect("]")
        self.expect("(")
        params = []
        if not self.take(")"):
            while True:
                dtype = "auto" if self.take("auto") else self.datatype()
                if dtype not in ("auto", "bool", "int", "long", "pair", "triple"):
                    self.fail("Kiểu tham số lambda chưa được hỗ trợ.", "unsupported")
                params.append((self.identifier(), dtype, False, dtype))
                if self.take(")"):
                    break
                self.expect(",")
        loops, self.loops = self.loops, 0
        if self.token != "{":
            self.fail("Cần thân hàm lambda.")
        body = self.nested(self.statement)
        self.loops = loops
        return self.node(line, "lambda", result, params, body, capture)

    def simple(self):
        line = self.line
        self.lines.add(line)
        const = self.take("const")
        self.namespace()
        if self.cpp and self.take("using"):
            name = self.identifier()
            self.expect("=")
            self.aliases[name] = self.datatype()
            return self.node(line, "empty")
        if self.cpp and self.take("function"):
            self.expect("<")
            result = self.datatype()
            self.expect("(")
            signature = []
            if not self.take(")"):
                while True:
                    signature.append(self.datatype())
                    if self.take(")"):
                        break
                    self.expect(",")
            self.close_template()
            name = self.identifier()
            self.expect("=")
            fn = self.lambda_body(line, result)
            if signature != [p[1] for p in fn.args[1]]:
                self.fail("Tham số lambda khác khai báo function.", "unsupported")
            self.lambda_names.add(name)
            return self.node(line, "closure", name, fn)
        if self.cpp and self.take("auto"):
            name = self.names()
            if isinstance(name, list):
                self.expect("=")
                return self.node(line, "unpack", name, self.expression(), const)
            if self.token == "=" and self.tokens[self.pos + 1][0] == "[":
                self.pos += 1
                self.lambda_names.add(name)
                return self.node(line, "closure", name, self.lambda_body(line, "auto"))
            return self.declare(line, "auto", name, const)
        if const or self.token in TYPES or (self.cpp and (self.token in ("bool", "char", "unsigned") or self.token in self.aliases)) or (
                self.cpp and self.token in CONTAINERS | {"pair", "tuple"} and self.tokens[self.pos + 1][0] == "<"):
            return self.declare(line, self.datatype(), self.identifier(), const)
        if self.cpp and (self.token in ("ios", "ios_base") or
                         (self.token in ("cin", "cout") and self.tokens[self.pos + 1][0] == ".")):
            return self.stream_setup(line)
        if self.cpp and self.token == "freopen":
            if not self.disabled:
                self.fail("Không thể mở tệp khi mô phỏng. Hãy tắt freopen và nhập dữ liệu vào ô Đầu vào.", "unsupported")
            self.pos += 1
            self.expect("(")
            self.literal()
            self.expect(",")
            self.literal()
            self.expect(",")
            if self.token not in ("stdin", "stdout", "stderr"):
                self.fail("Cần tên luồng chuẩn.")
            self.pos += 1
            self.expect(")")
            return self.node(line, "disabled_file")
        if self.token in ("scanf", "printf") or (self.cpp and self.token in ("cin", "cout")):
            return self.io(line, self.token)
        prefix = self.token if self.token in ("++", "--") else None
        if prefix:
            self.pos += 1
        left = self.expression(as_target=True)
        if prefix or self.token in ("++", "--"):
            op = prefix or self.token
            if not prefix:
                self.pos += 1
            return self.node(line, "assign", left, op[0] + "=", self.node(line, "number", 1))
        if self.token in ("=", "+=", "-=", "*=", "/=", "%=", "|=", "^=", "&=", "<<=", ">>="):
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
            disabled = self.disabled
            constant = test.args[0] if test.kind == "number" else None
            self.disabled = disabled or constant == 0
            yes = self.nested(self.statement)
            self.disabled = disabled or bool(constant)
            no = self.nested(self.statement) if self.take("else") else None
            self.disabled = disabled
            return self.node(line, "if", test, yes, no)
        if self.token in ("for", "while"):
            counted = self.token == "for"
            self.pos += 1
            self.expect("(")
            if counted and self.cpp and self.token in ("const", "auto", "int", "long", "char"):
                start = self.pos
                const = self.take("const")
                dtype = "auto" if self.take("auto") else self.datatype()
                by_ref = self.take("&")
                names = self.names()
                if self.take(":"):
                    source = self.expression()
                    self.expect(")")
                    self.loops += 1
                    body = self.nested(self.statement)
                    self.loops -= 1
                    return self.node(line, "foreach", dtype, names, source, body, by_ref, const)
                self.pos = start
            init = update = None
            if counted:
                if self.token != ";":
                    init = self.simple()
                self.expect(";")
            if self.cpp and not counted and self.token == "cin":
                extraction = self.io(line, "cin")
                test = self.node(line, "extract", extraction.args[1])
            else:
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
            if self.token == ",":
                parts = [result]
                while self.take(","):
                    parts.append(self.simple())
                result = self.node(line, "sequence", parts)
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
            if self.skip_unused_helper():
                continue
            template = None
            if self.cpp and self.take("template"):
                self.expect("<")
                if not self.take("typename"):
                    self.expect("class")
                template = self.identifier()
                self.expect(">")
                self.aliases[template] = "auto"
            line = self.line
            const = self.take("const")
            dtype = self.datatype()
            name = self.identifier()
            if self.token != "(" or container_type(dtype)[0] in STORAGE:
                if template:
                    self.fail("Chỉ hỗ trợ template hàm một tham số kiểu.", "unsupported")
                decl = self.declare(line, dtype, name, const)
                # Unused fixed scratch arrays need no simulated storage. Never
                # elide expressions with side effects or a referenced array.
                entries = decl.args[0]
                entries[:] = [entry for entry in entries if not (
                    self.cpp and entry[1] == "matrix" and self.occurrences[entry[0]] == 1
                    and all(dim.kind == "number" and dim.args[0] > 0 for dim in entry[2])
                    and entry[3] in (None, [])
                )]
                if entries:
                    self.lines.add(line)
                    globals_.append(decl)
                self.expect(";")
                continue
            self.lines.add(line)
            self.expect("(")
            params = []
            if self.take("void"):
                self.expect(")")
            elif not self.take(")"):
                while True:
                    const_param = self.take("const")
                    scalar = kind = self.datatype()
                    container, element = container_type(kind)
                    if container in ("stack", "queue", "minheap", "maxheap", "deque"):
                        self.fail("Kiểu tham số chưa được hỗ trợ.", "unsupported")
                    if container in ("vector", "grid"):
                        scalar, kind = element, container
                        if self.take("&"):
                            kind += "_ref"
                    elif self.cpp and self.take("&"):
                        kind = "scalar_ref"
                    param = self.identifier()
                    if self.take("["):
                        if container in ("vector", "grid"):
                            self.fail("Chưa hỗ trợ tham số là mảng vector.", "unsupported")
                        self.expect("]")
                        kind = "array"
                    if any(p[0] == param for p in params) or scalar == "void":
                        self.fail("Tham số không hợp lệ.")
                    params.append((param, kind, const_param, scalar))
                    if self.take(")"):
                        break
                    self.expect(",")
            if self.token != "{" or name in functions:
                self.fail("Cần định nghĩa hàm duy nhất có thân trong { }.")
            functions[name] = (line, dtype, params, self.statement())
            if template:
                del self.aliases[template]
        if "main" not in functions or functions["main"][1:3] != ("int", []):
            raise TraceError("syntax", "Cần hàm int main() không có tham số.", 1)
        builtins = {"abs", "__builtin_popcount", "__builtin_popcountll", "__builtin_clz", "__builtin_clzll",
                    "__builtin_ctz", "__builtin_ctzll"}
        if self.cpp:
            builtins.update(self.lambda_names)
            builtins.update(ALGORITHMS)
            builtins.update(("swap", "min", "max", "gcd", "__gcd", "lcm", "sqrt", "tie", "make_pair"))
        for name, line in self.calls:
            if name not in functions and name not in builtins:
                raise TraceError("unsupported", f"Chưa hỗ trợ hàm {name}.", line)
        return globals_, functions, sorted(self.lines)
