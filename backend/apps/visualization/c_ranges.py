"""Short-lived iterators for bounded C++ vector operations, never native addresses."""
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from functools import cmp_to_key

from .interpreter import Ref
from .language import LIMITS as CAP


@dataclass(frozen=True)
class Cursor:
    ref: Ref
    index: int
    scalar: str
    readonly: bool


ALGORITHMS = {"sort", "stable_sort", "reverse", "min_element", "max_element", "find", "count",
              "fill", "copy", "iota", "lower_bound", "upper_bound", "binary_search", "accumulate"}


class VectorRanges:
    def position(self, cur, ref=None, write=False):
        if not isinstance(cur, Cursor) or (ref is not None and cur.ref != ref):
            self.error("Cần các iterator của cùng một vector.")
        if write and cur.readonly:
            self.error("Không thể thay đổi vector hằng.")
        if not 0 <= cur.index <= len(self.array(cur.ref)):
            self.error("Iterator nằm ngoài vector.")
        return cur.index

    def offset(self, cur, delta):
        self.position(cur)
        moved = Cursor(cur.ref, cur.index + self.integer(delta), cur.scalar, cur.readonly)
        self.position(moved)
        return moved

    def iterator_op(self, op, left, right):
        if isinstance(left, Cursor) and isinstance(right, Cursor):
            a = self.position(left)
            b = self.position(right, left.ref)
            if op in ("-", "<", "<=", ">", ">=", "==", "!="):
                return self.calculate(op, a, b)
        elif op == "+":
            return self.offset(left, right) if isinstance(left, Cursor) else self.offset(right, left)
        elif op == "-" and isinstance(left, Cursor):
            return self.offset(left, -self.integer(right))
        self.error("Phép toán iterator không hợp lệ.")

    def segment(self, first, last, write=False):
        start = self.position(first, write=write)
        stop = self.position(last, first.ref, write)
        if start > stop:
            self.error("Khoảng iterator bị đảo ngược.")
        for i in range(start, stop):
            self.touch(first.ref, i, "write" if write else "read")
        return self.array(first.ref)[start:stop]

    def replace(self, ref, start, stop, values, scalar):
        items = self.array(ref)
        if not 0 <= start <= stop <= len(items):
            self.error("Khoảng thay thế không hợp lệ.")
        values = [self.checked(v, scalar) for v in values]
        delta = len(values) - (stop - start)
        self.reserve(len(items) + delta, max(0, delta))
        items[start:stop] = values
        for i in range(start, start + len(values)):
            self.touch(ref, i, "write")

    def edit_vector(self, ref, scalar, method, values):
        size = len(self.array(ref))
        if method == "clear" and not values:
            self.array(ref).clear()
            return
        if method == "resize" and len(values) in (1, 2):
            length = self.length(values[0])
            fill = values[1] if len(values) == 2 else self.zero(scalar)
            self.replace(ref, min(length, size), size, [fill] * max(0, length - size), scalar)
            return
        if not values:
            self.error("Cần vị trí trong vector.")
        start = self.position(values[0], ref)
        if method == "erase" and len(values) in (1, 2):
            stop = self.position(values[1], ref) if len(values) == 2 else start + 1
            self.replace(ref, start, stop, [], scalar)
        elif method == "insert" and len(values) in (2, 3):
            if len(values) == 3:
                data = self.segment(*values[1:]) if isinstance(values[1], Cursor) else [values[2]] * self.length(values[1])
            else:
                data = values[1] if isinstance(values[1], list) else [values[1]]
            self.replace(ref, start, start, data, scalar)
        else:
            self.error("Kiểm tra đối số của phương thức vector.")
        return values[0]

    def length(self, value):
        length = self.integer(value)
        if length < 0:
            self.error("Kích thước không hợp lệ.")
        self.check(length > CAP["items"], "Mảng vượt 64 phần tử.")
        return length

    def algorithm(self, name, values):
        sorting = name in ("sort", "stable_sort")
        arity = 2 if sorting or name in ("reverse", "min_element", "max_element") else 3
        if len(values) != arity and not (sorting and len(values) == 3):
            self.error(f"Số đối số của {name} không hợp lệ.")
        first, last = values[:2]
        data = self.segment(first, last, sorting or name in ("reverse", "fill", "iota"))
        arg = values[2] if len(values) == 3 else None
        if name in ("min_element", "max_element"):
            if not data:
                return first
            return self.offset(first, data.index((min if name == "min_element" else max)(data)))
        if name == "copy":
            start = self.position(arg, write=True)
            self.replace(arg.ref, start, start + len(data), data, arg.scalar)
            return self.offset(arg, len(data))
        if name == "accumulate":
            return self.integer(self.integer(arg) + sum(self.integer(x) for x in data))
        if name in ("find", "count", "lower_bound", "upper_bound", "binary_search"):
            arg = self.checked(arg, first.scalar)
            if name == "count":
                return data.count(arg)
            if name == "find":
                return self.offset(first, data.index(arg) if arg in data else len(data))
            index = (bisect_right if name == "upper_bound" else bisect_left)(data, arg)
            if name == "binary_search":
                return int(index < len(data) and data[index] == arg)
            return self.offset(first, index)
        if sorting:
            if len(values) == 2:
                data.sort()
            else:
                if getattr(arg, "kind", None) != "lambda" or arg.args[3]:
                    self.error("Cần lambda so sánh không bắt biến.", "unsupported")
                def compare(x, y):
                    return -1 if self.integer(self.invoke("compare", arg.line, *arg.args[:3], [x, y], [], None)) else 0
                data.sort(key=cmp_to_key(compare))
        elif name == "reverse":
            data.reverse()
        elif name == "fill":
            data = [arg] * len(data)
        elif name == "iota":
            data = [self.integer(arg) + i for i in range(len(data))]
        self.replace(first.ref, first.index, last.index, data, first.scalar)
