"""Read a limited Polygon ZIP as inert text. Never extract or execute files."""
import re
import stat
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile, ZIP_DEFLATED, ZIP_STORED, ZipFile
from zlib import error as ZlibError

from defusedxml.ElementTree import fromstring
from defusedxml.common import DefusedXmlException

from apps.problems.casefiles import prepare_tests
from common.api import fail
from judge_bridge.cases import MAX_CASES, MAX_FIELD, MAX_TOTAL

MAX_ZIP = 272 << 20  # Room for problem.xml, auxiliary files and ZIP overhead.


def _pairs(archive):
    items = archive.infolist()
    if len(items) > 500 or sum(item.file_size for item in items) > MAX_ZIP:
        fail("Gói bài vượt giới hạn giải nén.")
    names = set()
    bodies = {}
    total = 0
    for item in items:
        name = item.filename
        kind = stat.S_IFMT(item.external_attr >> 16)
        if (name != item.orig_filename or "\\" in name or ":" in name
                or any(part in ("", ".", "..") for part in name.removesuffix("/").split("/"))
                or name in names or item.flag_bits & 1 or kind not in (0, stat.S_IFREG, stat.S_IFDIR)
                or item.compress_type not in (ZIP_STORED, ZIP_DEFLATED)):
            fail("Đường dẫn, loại tệp hoặc phương thức nén không hợp lệ.")
        names.add(name)
        if not name.startswith("tests/") or item.is_dir():
            continue
        match = re.fullmatch(r"tests/([0-9]{1,3})(\.a)?", name)
        if not match or kind == stat.S_IFDIR:
            fail("Tên tệp test không hợp lệ.")
        if item.file_size > MAX_FIELD:
            fail("Mỗi tệp test tối đa 16 MiB.")
        total += item.file_size
        if total > MAX_TOTAL:
            fail("Tổng dữ liệu test vượt 256 MiB.")
        if not match[2]:
            index = int(match[1])
            if index in bodies or not 1 <= index <= MAX_CASES:
                fail("Test bị trùng hoặc vượt giới hạn 1–100.")
            bodies[index] = name
    keys = [bodies.get(i) for i in range(1, len(bodies) + 1)]
    if (not keys or None in keys
            or {key + ".a" for key in keys} != {n for n in names if n.startswith("tests/") and n.endswith(".a")}):
        fail("Cần 1–100 cặp test liên tiếp dạng tests/01 và tests/01.a.")
    return keys


def _body(archive, name, limit=MAX_FIELD):
    with archive.open(name) as stream:
        content = stream.read(limit + 1)
    if len(content) != archive.getinfo(name).file_size or len(content) > limit or b"\x00" in content:
        fail("Tệp quá lớn hoặc không phải văn bản.")
    return content.decode("utf-8-sig")


def read_package(upload, *, preview=False):
    """Return title and staged tests, or only test metadata for a dry run."""
    if not upload or upload.size > MAX_ZIP:
        fail("Chọn gói ZIP tối đa 272 MiB.")
    try:
        with ZipFile(upload) as archive:
            keys = _pairs(archive)
            root = fromstring(_body(archive, "problem.xml", 262144), forbid_dtd=True)
            titles = [n.get("value") for n in root.findall("./names/name") if n.get("value")]
            definitions = root.findall("./judging/testset/tests/test")
            if len(root.findall("./judging/testset")) > 1 or root.findall(".//dependency"):
                fail("Chỉ hỗ trợ một bộ test và các nhóm độc lập.")
            if definitions and len(definitions) != len(keys):
                fail("Số test trong problem.xml không khớp tệp dữ liệu.")
            tests = []
            weights = {}
            for i, key in enumerate(keys):
                attrs = definitions[i].attrib if definitions else {}
                points = float(attrs.get("points", "1"))
                if not points.is_integer() or not 1 <= points <= 1000:
                    fail("Trọng số test phải là số nguyên từ 1 đến 1000.")
                sample = attrs.get("sample") == "true"
                test = {"sample": sample, "weight": int(points), "origin": "sample" if sample else "official"}
                group = attrs.get("group")
                if group:
                    if len(group) > 32 or weights.setdefault(group, test["weight"]) != test["weight"]:
                        fail("Các test cùng nhóm cần có trọng số bằng nhau.")
                    test["batch"] = group
                if preview:
                    _body(archive, key)
                    _body(archive, key + ".a")
                    tests.append(test)
                else:
                    # Bound live decoded data to one pair, even for multibyte text.
                    test.update(input=_body(archive, key), output=_body(archive, key + ".a"))
                    tests.extend(prepare_tests([test]))
            title = (titles[0] if titles else root.get("short-name", "Bài nhập từ Polygon"))[:180]
            return title, tests if preview else prepare_tests(tests)
    except (BadZipFile, KeyError, UnicodeError, ParseError, DefusedXmlException, RuntimeError,
            OSError, ValueError, EOFError, ZlibError):
        fail("Gói Polygon thiếu problem.xml, đáp án hoặc sai định dạng.")
