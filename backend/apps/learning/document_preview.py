"""Bounded, read-only text previews. Never execute macros or resolve external relationships."""
from io import BytesIO
from pathlib import PurePath
import re
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile, ZIP_DEFLATED, ZIP_STORED, ZipFile
from zlib import error as ZlibError

from defusedxml.ElementTree import fromstring
from defusedxml.common import DefusedXmlException

MAX_XML = 8 << 20
MAX_TEXT = 500_000


def _paragraphs(root):
    for p in root.iterfind(".//{*}p"):
        yield "".join(node.text or "" for node in p.iterfind(".//{*}t"))


def _rows(root, strings):
    for row in root.iterfind(".//{*}row"):
        cells = []
        size = 0
        for cell in row.iterfind("{*}c"):
            value = cell.findtext("{*}v", "") or ""
            if cell.get("t") == "s":
                index = int(value)
                if not 0 <= index < len(strings):
                    raise ValueError
                value = strings[index]
            elif cell.get("t") == "inlineStr":
                value = "".join(t.text or "" for t in cell.iterfind(".//{*}t"))
            size += len(value)
            if size > MAX_TEXT:
                raise ValueError
            cells.append(value)
            if len(cells) > 512:
                break
        yield "\t".join(cells)


def _parts(archive, extension):
    names = archive.namelist()
    if len(names) > 2048:
        raise ValueError
    if extension == ".zip":
        yield from names
        return

    budget = MAX_XML

    def xml(path):
        nonlocal budget
        entry = archive.getinfo(path)
        if (entry.file_size > budget or entry.flag_bits & 1
                or entry.compress_type not in (ZIP_STORED, ZIP_DEFLATED)):
            raise ValueError
        budget -= entry.file_size
        return fromstring(archive.read(entry), forbid_dtd=True)

    if extension == ".docx":
        yield from _paragraphs(xml("word/document.xml"))
        return
    slides = extension == ".pptx"
    prefix = "ppt/slides/slide" if slides else "xl/worksheets/sheet"
    numbers = sorted(int(m[1]) for name in names if (m := re.fullmatch(prefix + r"([1-9]\d{0,5})\.xml", name)))
    strings = []
    if not slides and "xl/sharedStrings.xml" in names:
        strings = ["".join(t.text or "" for t in s.iterfind(".//{*}t"))
                   for s in xml("xl/sharedStrings.xml").iterfind("{*}si")]
    for number in numbers:
        root = xml(f"{prefix}{number}.xml")
        yield ("Trang chiếu " if slides else "Trang tính ") + str(number)
        yield from (_paragraphs(root) if slides else _rows(root, strings))
        yield ""


def text_preview(filename, data):
    extension = PurePath(filename).suffix.lower()
    if extension in (".txt", ".md"):
        return data.decode("utf-8-sig")
    if extension not in (".zip", ".docx", ".pptx", ".xlsx"):
        raise ValueError
    result, length = [], 0
    try:
        with ZipFile(BytesIO(data)) as archive:
            for line in _parts(archive, extension):
                length += len(line) + 1
                if length > MAX_TEXT:
                    result.append("… Bản xem trước đã rút gọn. Tải tệp để đọc toàn bộ.")
                    break
                result.append(line)
    except (BadZipFile, KeyError, ParseError, DefusedXmlException, ZlibError, NotImplementedError,
            RuntimeError, EOFError) as exc:
        raise ValueError from exc
    return "\n".join(result).strip()
