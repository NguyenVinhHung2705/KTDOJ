"""Syntax and static checks for the pilot integer/list teaching language."""
import ast
import io
import token
import tokenize

RUNTIME = "python-mini-1"
SCHEMA = "ktdoj.trace.1"
LIMITS = {
    "code": 4096, "input": 1024, "lines": 160, "tokens": 768, "nodes": 512,
    "nesting": 24, "frames": 20, "steps": 500, "operations": 12000,
    "objects": 64, "items": 64, "cells": 512, "string": 256, "output": 2048,
    "trace_bytes": 1_048_576, "milliseconds": 500, "integer": 2**53 - 1,
}
BUILTINS = {"print", "len", "input", "int", "numbers", "sum", "min", "max"}
RESERVED = BUILTINS | {"range", "list", "map"}
NODES = (
    ast.Module, ast.FunctionDef, ast.arguments, ast.arg, ast.Return,
    ast.Assign, ast.AugAssign, ast.Expr, ast.For, ast.While, ast.If,
    ast.Break, ast.Continue, ast.Pass, ast.Load, ast.Store,
    ast.Name, ast.Constant, ast.List, ast.Subscript, ast.Call,
    ast.BinOp, ast.Add, ast.Sub, ast.Mult, ast.FloorDiv, ast.Mod,
    ast.UnaryOp, ast.USub, ast.UAdd, ast.Not, ast.BoolOp, ast.And, ast.Or,
    ast.Compare, ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE,
    ast.Is, ast.IsNot,
)


class TraceError(Exception):
    def __init__(self, kind, message, line, column=1):
        super().__init__(message)
        self.detail = {"kind": kind, "message": message, "line": line, "column": column}


def reject(node, message):
    raise TraceError("unsupported", message, node.lineno, node.col_offset + 1)


def is_call(node, name, count=None):
    return (isinstance(node, ast.Call) and not node.keywords
            and isinstance(node.func, ast.Name) and node.func.id == name
            and (count is None or len(node.args) == count))


def is_numbers(node):
    """Recognize exactly list(map(int, input().split())) as a single intrinsic."""
    if not is_call(node, "list", 1) or not is_call(node.args[0], "map", 2):
        return False
    cast, split = node.args[0].args
    return (isinstance(cast, ast.Name) and cast.id == "int"
            and isinstance(split, ast.Call) and not split.args and not split.keywords
            and isinstance(split.func, ast.Attribute) and split.func.attr == "split"
            and is_call(split.func.value, "input", 0))


def check_tokens(code):
    # Keep deeply nested or very long expression chains out of the host parser.
    level = 0
    try:
        for total, part in enumerate(tokenize.generate_tokens(io.StringIO(code).readline), 1):
            kind = token.tok_name[part.type]
            line, column = part.start
            if total > LIMITS["tokens"]:
                raise TraceError("limit", "Mã có quá nhiều thành phần.", line)
            if kind.startswith(("FSTRING", "TSTRING")):
                raise TraceError("unsupported", "Chưa hỗ trợ chuỗi nội suy.", line, column + 1)
            if part.type == token.OP:
                level += int(part.string in "([{") - int(part.string in ")]}")
                if level > LIMITS["nesting"]:
                    raise TraceError("limit", "Biểu thức lồng quá sâu.", line)
            if part.type == token.NUMBER and len(part.string) > 32:
                raise TraceError("limit", "Hằng số quá dài.", line)
            if part.type == token.STRING and "\\" in part.string:
                raise TraceError("unsupported", "Chưa hỗ trợ ký tự thoát trong chuỗi.", line)
    except tokenize.TokenError as error:
        line, column = error.args[1]
        raise TraceError("syntax", "Kiểm tra dấu nháy và dấu ngoặc.", line, column + 1) from None


def parse(code):
    try:
        check_tokens(code)
        tree = ast.parse(code, filename="<ktdoj>")
    except SyntaxError as error:
        raise TraceError("syntax", f"Sai cú pháp Python. {error.msg}",
                         error.lineno or 1, error.offset or 1) from None

    if not tree.body:
        raise TraceError("syntax", "Cần ít nhất một câu lệnh.", 1)
    if sum(1 for _ in ast.walk(tree)) > LIMITS["nodes"]:
        raise TraceError("limit", "Mã vượt giới hạn cây cú pháp.", 1)
    functions = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
    lines = set()

    def check_name(name, node, binding=False):
        if name.startswith("__") or not name.isascii() or len(name) > 32:
            reject(node, "Tên chỉ dùng ASCII, tối đa 32 ký tự và không bắt đầu bằng __.")
        if binding and (name in RESERVED or name in functions):
            reject(node, f"Tên {name} đã dành cho hàm.")

    def visit(node, depth=0, inside=False, loop=False):
        if depth > LIMITS["nesting"]:
            raise TraceError("limit", "Cú pháp lồng quá sâu.", getattr(node, "lineno", 1))
        if type(node) not in NODES:
            reject(node, f"Chưa hỗ trợ cấu trúc {type(node).__name__}.")
        if isinstance(node, ast.stmt):
            lines.add(node.lineno)
        children = ast.iter_child_nodes(node)
        if isinstance(node, ast.FunctionDef):
            args = node.args
            check_name(node.name, node)
            if depth != 1 or node.name in RESERVED or node.decorator_list or node.returns or node.type_params:
                reject(node, "Chỉ hỗ trợ hàm đơn giản ở cấp ngoài cùng.")
            if args.posonlyargs or args.kwonlyargs or args.vararg or args.kwarg or args.defaults:
                reject(node, "Hàm chỉ nhận tham số vị trí, không có giá trị mặc định.")
            if len({p.arg for p in args.args}) != len(args.args):
                raise TraceError("syntax", "Tên tham số bị trùng.", node.lineno)
            inside = True
        elif isinstance(node, ast.arg):
            check_name(node.arg, node, True)
            if node.annotation:
                reject(node, "Chưa hỗ trợ chú thích kiểu.")
        elif isinstance(node, ast.Name):
            check_name(node.id, node, isinstance(node.ctx, ast.Store))
        elif isinstance(node, ast.Constant):
            val = node.value
            if type(val) not in (int, bool, str, type(None)):
                reject(node, "Chỉ nhận số nguyên, chuỗi, True, False và None.")
            if (type(val) is int and abs(val) > LIMITS["integer"]
                    or type(val) is str and len(val) > LIMITS["string"]):
                raise TraceError("limit", "Hằng số vượt giới hạn.", node.lineno)
        elif isinstance(node, ast.Call):
            if is_numbers(node):
                return
            if node.keywords:
                reject(node, "Chỉ nhận đối số theo vị trí.")
            fn = node.func
            if isinstance(fn, ast.Attribute) and fn.attr in {"append", "pop"}:
                children = [fn.value, *node.args]
            elif not isinstance(fn, ast.Name) or fn.id not in functions | BUILTINS:
                reject(node, "Lời gọi nằm ngoài bộ hàm được hỗ trợ.")
        elif isinstance(node, ast.Assign):
            if len(node.targets) != 1:
                reject(node, "Hãy tách phép gán thành từng lệnh.")
            target = node.targets[0]
            if isinstance(target, ast.Tuple) and isinstance(node.value, ast.Tuple):
                if len(target.elts) != len(node.value.elts):
                    reject(node, "Số biến và số giá trị phải bằng nhau.")
                if not all(isinstance(t, (ast.Name, ast.Subscript)) for t in target.elts):
                    reject(node, "Chỉ gán đồng thời cho biến hoặc phần tử mảng.")
                children = [*target.elts, *node.value.elts]
            elif not isinstance(target, (ast.Name, ast.Subscript)):
                reject(node, "Chỉ gán cho biến hoặc phần tử mảng.")
        elif isinstance(node, ast.For):
            if not isinstance(node.target, ast.Name):
                reject(node, "Biến lặp phải là một tên.")
            if is_call(node.iter, "range"):
                children = [node.target, *node.iter.args, *node.body, *node.orelse]
        elif isinstance(node, ast.Return) and not inside:
            raise TraceError("syntax", "return chỉ dùng trong hàm.", node.lineno)
        elif isinstance(node, (ast.Break, ast.Continue)) and not loop:
            raise TraceError("syntax", "break và continue chỉ dùng trong vòng lặp.", node.lineno)
        for child in children:
            if type(child) not in NODES and not hasattr(child, "lineno"):
                reject(node, f"Chưa hỗ trợ phép toán {type(child).__name__}.")
            in_body = isinstance(node, (ast.For, ast.While)) and child in node.body
            visit(child, depth + 1, inside, loop or in_body)

    visit(tree)
    return tree.body, sorted(lines)
