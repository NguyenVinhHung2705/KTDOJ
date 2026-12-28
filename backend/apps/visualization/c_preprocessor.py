"""Bounded token expansion for the C/C++ teaching parser. No external preprocessor."""
import re

from .language import LIMITS as CAP, TraceError


TOKEN = re.compile(
    r"""\s+|//[^\n]*|/\*[\s\S]*?\*/|##|[a-zA-Z_]\w*|(?:0[xX][\da-fA-F]+|[0-9]+)(?:[uU]?(?:LL|ll))?"""
    r"""|"(?:\\[^\n]|[^"\\\n])*"|'(?:\\[^\n]|[^'\\\n])'"""
    r"""|::|<<=?|>>=?|\+\+|--|[!<>=+\-*/%&|^]=|&&|\|\||[{}(),;.\[\]+*/%=<>!&-]|.""",
    re.ASCII,
)
# Directives start only in source, never inside a replacement list or a literal.
SOURCE = re.compile(r"\#(?:\\\r?\n|[^\r\n])*|" + TOKEN.pattern, re.ASCII)

NAME = r"[a-zA-Z_][a-zA-Z_0-9]{0,31}"


class Word(str):
    """Keep the source line for replay and the whitespace boundary for stringizing."""

    def __new__(cls, text, line, spaced=False):
        word = super().__new__(cls, text)
        word.line, word.spaced = line, spaced
        return word


def significant(text, *, source=False):
    for match in (SOURCE if source else TOKEN).finditer(text):
        value = match[0]
        if not value.isspace() and not value.startswith(("//", "/*")):
            yield match


def stringify(tokens, line):
    raw = "".join((" " if i and w.spaced else "") + w for i, w in enumerate(tokens))
    if len(raw) > CAP["string"]:
        raise TraceError("limit", "Chuỗi tạo bởi macro quá dài.", line)
    return Word('"' + raw.replace("\\", "\\\\").replace('"', '\\"') + '"', line)


def extend_at(result, part, site, line):
    """A later # sees the spacing at the call/parameter site, not at #define."""
    if not part:
        return
    if len(result) + len(part) > CAP["tokens"]:
        raise TraceError("limit", "Macro tạo quá nhiều token.", line)
    start = len(result)
    result.extend(part)
    if site is not None and part[0].spaced != site.spaced:
        result[start] = Word(part[0], line, site.spaced)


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
        text = re.sub(r"\\\r?\n", "", text)
        undef = re.fullmatch(rf"#\s*undef\s+({NAME})\s*(?://.*)?", text)
        if undef:
            self.definitions.pop(undef[1], None)
            return
        definition = re.fullmatch(rf"#\s*define\s+({NAME})\b(.*)", text)
        if not definition:
            raise TraceError("unsupported", "Chỉ hỗ trợ #include, #define và #undef.", line)
        name, body = definition.groups()
        params = None
        if body.startswith("("):
            names, end, body = body[1:].partition(")")
            params = [p.strip() for p in names.split(",")] if names.strip() else []
            if not end or len(set(params)) != len(params) or any(not re.fullmatch(NAME, p) for p in params):
                raise TraceError("syntax", f"Tham số macro {name} không hợp lệ.", line)
        words, end = [], 0
        for match in significant(body):
            words.append(Word(match[0], line, match.start() > end))
            end = match.end()
        for i, word in enumerate(words):
            if word == "\\":
                raise TraceError("syntax", "Dấu nối dòng macro phải đứng ngay trước xuống dòng.", line)
            if word == "#" and (not params or i + 1 == len(words) or words[i + 1] not in params):
                raise TraceError("syntax", "Sau # phải là một tham số của macro.", line)
            if word == "##" and (not i or i + 1 == len(words) or words[i - 1] == "##"):
                raise TraceError("syntax", "Cần hai toán hạng cho ##.", line)
        if name in self.definitions and self.definitions[name] != (params, words):
            raise TraceError("syntax", f"Cần #undef {name} trước khi định nghĩa lại.", line)
        self.definitions[name] = (params, words)

    def substitute(self, body, raw, line, active, depth):
        result, expanded = [], {}
        pos = 0
        paste = False
        while pos < len(body):
            word = body[pos]
            pos += 1
            if word == "##":
                paste = True
                continue
            if word == "#":
                part = [stringify(raw[body[pos]], line)]
                pos += 1
            elif word not in raw:
                part = [Word(word, line, word.spaced)]
            elif paste or (pos < len(body) and body[pos] == "##"):
                part = raw[word]
                if not part:
                    raise TraceError("unsupported", "Chưa hỗ trợ đối số rỗng cạnh ##.", line)
            else:
                if word not in expanded:
                    expanded[word] = self.expand(raw[word], line, active, depth + 1)
                part = expanded[word]
            if paste:
                combined = result[-1] + part[0]
                if not re.fullmatch(rf"{NAME}|(?:0[xX][0-9a-fA-F]+|[0-9]+)(?:[uU]?(?:LL|ll))?", combined):
                    raise TraceError("unsupported", "Chỉ ghép tên hoặc số nguyên bằng ##.", line)
                result[-1] = Word(combined, line, result[-1].spaced)
                extend_at(result, part[1:], None, line)
                paste = False
            else:
                extend_at(result, part, word, line)
        return result

    def expand(self, words, line, active=(), depth=0):
        if depth > CAP["nesting"]:
            raise TraceError("limit", "Macro lồng quá sâu.", line)
        result = []
        pos = 0
        while pos < len(words):
            name = words[pos]
            if not depth:
                line = name.line
            self.remaining -= 1
            if self.remaining < 0:
                raise TraceError("limit", "Vượt giới hạn xử lý macro.", line)
            pos += 1
            macro = self.definitions.get(name)
            if not macro or (macro[0] is not None and words[pos:pos + 1] != ["("]):
                result.append(name if name.line == line else Word(name, line, name.spaced))
                continue
            if name in active:
                raise TraceError("unsupported", f"Macro {name} tham chiếu vòng.", line)
            params, body = macro
            raw = {}
            if params is not None:
                args, pos = arguments(words, pos + 1, line)
                if not params and args == [[]]:
                    args = []
                if len(params) != len(args):
                    raise TraceError("syntax", f"Macro {name} cần {len(params)} đối số.", line)
                raw = dict(zip(params, args))
            replacement = self.substitute(body, raw, line, active, depth)
            extend_at(result, self.expand(replacement, line, active + (name,), depth + 1), name, line)
        return result


def lex(code, cpp):
    headers = {"stdio.h", "stdlib.h"}
    if cpp:
        headers.update(("iostream", "vector", "stack", "queue", "algorithm", "utility", "bits/stdc++.h",
                        "cstdio", "cmath", "numeric", "functional", "tuple", "deque"))
    macros = Macros()
    tokens = []
    words = []
    line = 1

    def flush():
        for word in macros.expand(words, line):
            if len(tokens) >= CAP["tokens"] or len(word) > CAP["string"] + 2:
                raise TraceError("limit", "Vượt giới hạn token hoặc độ dài chuỗi.", word.line)
            tokens.append((str(word), word.line))
        words.clear()

    offset = 0
    for match in significant(code, source=True):
        line += code.count("\n", offset, match.start())
        spaced = match.start() > offset
        offset = match.end()
        value = match[0]
        if not value.startswith("#"):
            words.append(Word(value, line, spaced))
            continue
        if words and words[-1].line == line:
            raise TraceError("syntax", "Chỉ thị # phải đặt ở đầu dòng.", line)
        flush()
        header = re.fullmatch(r"#\s*include\s*<([\w./+]+)>\s*(?://.*)?", value)
        if header:
            if header[1] not in headers:
                raise TraceError("unsupported", "Thư viện ngoài danh sách cho phép.", line)
        else:
            macros.directive(value, line)
        line += value.count("\n")
    flush()
    tokens.append(("", code.count("\n") + 1))
    return tokens
