"""Bounded, single-line C/C++ macros. Only expanded tokens reach the teaching parser."""
import re

from .language import LIMITS as CAP, TraceError


TOKEN = re.compile(
    r"""\s+|//[^\n]*|/\*[\s\S]*?\*/|\#[^\n]*|[a-zA-Z_]\w*|[0-9]+(?:LL|ll)?"""
    r"""|"(?:\\[^\n]|[^"\\\n])*"|'(?:\\[^\n]|[^'\\\n])'"""
    r"""|::|<<|>>|\+\+|--|[!<>=+\-*/%]=|&&|\|\||[{}(),;.\[\]+*/%=<>!&-]|.""",
    re.ASCII,
)

NAME = r"[a-zA-Z_][a-zA-Z_0-9]{0,31}"


def significant(text):
    for match in TOKEN.finditer(text):
        value = match[0]
        if not value.isspace() and not value.startswith(("//", "/*")):
            yield match


def arguments(tokens, pos, line):
    """Read a function-like macro call, preserving commas inside nested calls."""
    args = [[]]
    depth = 0
    while pos < len(tokens):
        word = tokens[pos]
        pos += 1
        if word == ")" and not depth:
            return args, pos
        if word == "," and not depth:
            args.append([])
        else:
            depth += (word == "(") - (word == ")")
            args[-1].append(word)
    raise TraceError("syntax", "Thiếu dấu ) khi gọi macro.", line)


class Macros:
    def __init__(self):
        self.definitions = {}
        self.remaining = CAP["operations"]

    def directive(self, text, line):
        undef = re.fullmatch(rf"#\s*undef\s+({NAME})\s*(?://.*)?", text)
        if undef:
            self.definitions.pop(undef[1], None)
            return
        definition = re.fullmatch(rf"#\s*define\s+({NAME})\b(.*)", text)
        if not definition:
            raise TraceError("unsupported", "Chỉ hỗ trợ #include, #define và #undef trên một dòng.", line)
        name, body = definition.groups()
        params = None
        if body.startswith("("):
            names, end, body = body[1:].partition(")")
            params = [p.strip() for p in names.split(",")] if names.strip() else []
            if not end or len(set(params)) != len(params) or any(not re.fullmatch(NAME, p) for p in params):
                raise TraceError("syntax", f"Tham số macro {name} không hợp lệ.", line)
        words = [m[0] for m in significant(body)]
        if any(w.startswith("#") or w == "\\" for w in words):
            raise TraceError("unsupported", "Chưa hỗ trợ macro nhiều dòng, # hoặc ##.", line)
        if name in self.definitions and self.definitions[name] != (params, words):
            raise TraceError("syntax", f"Cần #undef {name} trước khi định nghĩa lại.", line)
        self.definitions[name] = (params, words)

    def expand(self, words, line, active=(), depth=0):
        if depth > CAP["nesting"]:
            raise TraceError("limit", "Macro lồng quá sâu.", line)
        result = []
        pos = 0
        while pos < len(words):
            self.remaining -= 1
            if self.remaining < 0:
                raise TraceError("limit", "Vượt giới hạn xử lý macro.", line)
            name = words[pos]
            pos += 1
            macro = self.definitions.get(name)
            if not macro or (macro[0] is not None and words[pos:pos + 1] != ["("]):
                result.append(name)
                continue
            if name in active:
                raise TraceError("unsupported", f"Macro {name} tham chiếu vòng.", line)
            params, body = macro
            replacement = body
            if params is not None:
                args, pos = arguments(words, pos + 1, line)
                if not params and args == [[]]:
                    args = []
                if len(params) != len(args):
                    raise TraceError("syntax", f"Macro {name} cần {len(params)} đối số.", line)
                bindings = {p: self.expand(a, line, active, depth + 1) for p, a in zip(params, args)}
                replacement = []
                for word in body:
                    replacement.extend(bindings.get(word, [word]))
                    if len(replacement) > CAP["tokens"]:
                        raise TraceError("limit", "Macro tạo quá nhiều token.", line)
            result.extend(self.expand(replacement, line, active + (name,), depth + 1))
            if len(result) > CAP["tokens"]:
                raise TraceError("limit", "Macro tạo quá nhiều token.", line)
        return result


def lex(code, cpp):
    headers = {"stdio.h", "stdlib.h"}
    if cpp:
        headers.update(("iostream", "vector", "algorithm", "utility", "bits/stdc++.h", "cstdio", "cmath"))
    macros = Macros()
    tokens = []
    words = []
    line = 1

    def flush():
        for word in macros.expand(words, line):
            if len(tokens) >= CAP["tokens"] or len(word) > CAP["string"] + 2:
                raise TraceError("limit", "Vượt giới hạn token hoặc độ dài chuỗi.", line)
            tokens.append((word, line))
        words.clear()

    offset = 0
    for match in significant(code):
        newlines = code.count("\n", offset, match.start())
        if newlines:
            flush()
            line += newlines
        offset = match.start()
        value = match[0]
        if not value.startswith("#"):
            words.append(value)
            continue
        if words:
            raise TraceError("syntax", "Chỉ thị # phải đặt ở đầu dòng.", line)
        header = re.fullmatch(r"#\s*include\s*<([\w./+]+)>\s*(?://.*)?", value)
        if header:
            if header[1] not in headers:
                raise TraceError("unsupported", "Thư viện ngoài danh sách cho phép.", line)
        else:
            macros.directive(value, line)
    flush()
    tokens.append(("", code.count("\n") + 1))
    return tokens
