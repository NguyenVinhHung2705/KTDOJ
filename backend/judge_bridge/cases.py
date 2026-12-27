"""Test metadata shared by Django and the standalone judge (standard library only)."""
import hashlib
import json
import math
import os
import re
import stat
from functools import lru_cache
from pathlib import Path

MAX_CASES = 100
MAX_MEMORY = int(os.environ.get("KTDOJ_MAX_MEMORY_MIB", "1024"))
if not 32 <= MAX_MEMORY <= 1024:
    raise ValueError("KTDOJ_MAX_MEMORY_MIB must be in 32..1024")


def valid_limits(seconds, memory):
    return (type(seconds) in (int, float) and 0.1 <= seconds <= 10
            and type(memory) is int and 32 <= memory <= MAX_MEMORY)


MAX_FIELD = 16 << 20
MAX_TOTAL = 256 << 20
SMALL_FIELD = 16 << 10
# Leave room in a 1 MiB frame for a 64 KiB source, metadata and 6x JSON escaping.
INLINE_BUDGET = 80 << 10
FIELDS = ("input", "output")
ORIGINS = ("sample", "generated", "official", "manual")
WALL_FACTOR = 3
PROFILE = "vnoi-23759617-standard-v1"


def digest(data):
    # Keep the original canonical encoding, including whitespace, for old submissions.
    encoded = json.dumps({k: v for k, v in data.items() if k != "checksum"}, sort_keys=True)
    return hashlib.sha256(encoded.encode()).hexdigest()


def grading_seconds(manifest):
    seconds = manifest["seconds"]
    count = len(manifest["tests"])
    if not valid_limits(seconds, manifest.get("memory", 32)) or not 1 <= count <= MAX_CASES:
        raise ValueError("Invalid grading limits")
    # Compilation, per-case sandbox startup/checking, and worst-case wall time.
    return max(125, math.ceil(45 + count * (WALL_FACTOR * seconds + 2)))


def validate_tests(tests):
    """Validate the entire budget before touching storage. Return sizes in field order."""
    if not isinstance(tests, list) or not 1 <= len(tests) <= MAX_CASES:
        raise ValueError("Cần 1–100 test.")
    groups = {}
    sizes = []
    total = 0
    for test in tests:
        if (not isinstance(test, dict)
                or test.keys() - {"weight", "batch", "sample", "origin", "input", "output", "files"}
                or type(test.get("weight")) is not int or not 1 <= test["weight"] <= 1000
                or type(test.get("sample", False)) is not bool
                or ("origin" in test and test["origin"] not in ORIGINS)):
            raise ValueError("Dữ liệu test sai định dạng.")
        batch = test.get("batch", "")
        if (not isinstance(batch, str) or len(batch) > 32 or "\x00" in batch
                or (batch and groups.setdefault(batch, test["weight"]) != test["weight"])):
            raise ValueError("Các test cùng nhóm phải có cùng trọng số và mã nhóm hợp lệ.")
        batch.encode()
        if "files" in test:
            refs = test["files"]
            if (not isinstance(refs, dict) or refs.keys() != set(FIELDS)
                    or any(k in test for k in FIELDS)):
                raise ValueError("Tham chiếu test sai định dạng.")
            pair = tuple(ref_size(refs[field]) for field in FIELDS)
        else:
            pair = tuple(len(text_bytes(test.get(field))) for field in FIELDS)
        total += sum(pair)
        if total > MAX_TOTAL:
            raise ValueError("Tổng dữ liệu test vượt 256 MiB.")
        sizes.append(pair)
    return sizes


def text_bytes(value):
    if not isinstance(value, str) or "\x00" in value or len(value) > MAX_FIELD:
        raise ValueError("Test phải là văn bản UTF-8 tối đa 16 MiB mỗi tệp.")
    data = value.encode()
    if len(data) > MAX_FIELD:
        raise ValueError("Mỗi tệp test tối đa 16 MiB.")
    return data


def ref_size(ref):
    if (not isinstance(ref, dict) or ref.keys() != {"sha256", "size"}
            or not isinstance(ref["sha256"], str) or not re.fullmatch("[0-9a-f]{64}", ref["sha256"])
            or type(ref["size"]) is not int or not 0 <= ref["size"] <= MAX_FIELD):
        raise ValueError("Tham chiếu test sai định dạng.")
    return ref["size"]


def blob_path(ref, sample):
    ref_size(ref)
    root = Path(os.environ.get("KTDOJ_TEST_ROOT", "/testdata"))
    if (not root.is_absolute() or ".." in root.parts or root.resolve(strict=True) != root
            or not root.is_dir()):
        raise ValueError("Thư mục test không hợp lệ.")
    # Separate namespaces prevent relabelling a hidden reference as a public sample.
    return root / (("sample-" if sample else "hidden-") + ref["sha256"])


def _identity(info):
    # On Windows fstat and lstat can disagree on creation vs change time.
    changed = info.st_ctime_ns if os.name == "posix" else None
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, changed


def _read(path, identity, checksum, *, hydrate):
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags | getattr(os, "O_BINARY", 0)), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or _identity(info) != identity:
            raise ValueError("Tệp test không hợp lệ.")
        if hydrate:
            data = stream.read(info.st_size + 1)
            actual = hashlib.sha256(data)
        else:
            actual = hashlib.file_digest(stream, "sha256")
        if actual.hexdigest() != checksum or _identity(os.fstat(stream.fileno())) != identity:
            raise ValueError("Tệp test bị thay đổi.")
        if hydrate:
            if b"\x00" in data:
                raise ValueError("Tệp test không hợp lệ.")
            return data.decode()


# Cache only verified identities on the immutable volume. Never cache test bodies.
@lru_cache(maxsize=1024)
def _verify(path, identity, checksum):
    _read(path, identity, checksum, hydrate=False)


def checked_blob(ref, sample, *, hydrate=False):
    path = blob_path(ref, sample)
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size != ref["size"]:
        raise ValueError("Tệp test không hợp lệ.")
    args = path, _identity(info), ref["sha256"]
    if hydrate:
        return _read(*args, hydrate=True)
    if os.name == "posix":
        _verify(*args)
    else:
        _read(*args, hydrate=False)
    return path
