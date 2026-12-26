"""ICPC Japan archive. Read only bounded text pairs from public judge data."""
import re
import zlib
from io import BytesIO
from zipfile import BadZipFile, ZIP_DEFLATED, ZIP_STORED, ZipFile

from judge_bridge.cases import MAX_CASES, MAX_FIELD, MAX_TOTAL
from .sources_html import sample
from .sources_http import read


def _pairs(data, letter):
    if not data.startswith(b"PK\x03\x04") or data.count(b"PK\x01\x02") > 1000:
        raise ValueError("Tệp ZIP không hợp lệ.")
    with ZipFile(BytesIO(data)) as archive:
        members = {}
        if len(archive.filelist) > 1000 or sum(f.file_size for f in archive.filelist) > MAX_TOTAL:
            raise ValueError("Gói test quá lớn.")
        for entry in archive.filelist:
            path = entry.filename.lower()
            if (not re.fullmatch(r"[a-z0-9._/-]+", path) or ".." in path.split("/")
                    or path.startswith("/") or path in members or entry.flag_bits & 1
                    or entry.compress_type not in (ZIP_STORED, ZIP_DEFLATED)
                    or (entry.external_attr >> 16) & 0o170000 == 0o120000):
                raise ValueError("Mục ZIP không an toàn.")
            members[path] = entry

        def body(key):
            with archive.open(members[key]) as stream:
                data = stream.read(MAX_FIELD+1)
            if len(data) > MAX_FIELD:
                raise ValueError("Test quá lớn.")
            return data.decode("utf-8-sig")

        pairs = []
        for key in sorted(members):
            if not re.fullmatch(
                rf"(?:judgedata/)?(?:{letter}/(?:[a-z0-9_-]+)|{letter}[-_]?[0-9]*)\.in", key
            ) or "sample" in key:
                continue
            answers = [key[:-3] + ext for ext in (".out", ".ans") if key[:-3] + ext in members]
            if len(answers) != 1 or max(members[name].file_size for name in (key, answers[0])) > MAX_FIELD:
                raise ValueError("Thiếu đáp án hoặc test quá lớn.")
            pairs.append(sample(body(key), body(answers[0]), official=True))
            if len(pairs) > MAX_CASES:
                raise ValueError("Quá nhiều test chính thức.")
        return pairs


def add_judge_data(info, result):
    # Editions with an explicit judgedata.zip link on icpc.jp/about/history/.
    year = info["external_id"][2:6]
    if year not in ("2023", "2024") or result.get("unsupported"):
        return
    try:
        data = read(f"https://fileserv.icpc.jp/domestic{year}/judgedata.zip", MAX_TOTAL)
        pairs = _pairs(data, info["external_id"][-1].lower())
    except (ValueError, BadZipFile, OSError, RuntimeError, EOFError, zlib.error):
        result["warnings"].append("Không đọc được trọn gói test chính thức. Kiểm tra nguồn hoặc thêm gói hợp lệ.")
        return
    if pairs:
        result["tests"].extend(pairs)
        result["judge_data"] = f"https://fileserv.icpc.jp/domestic{year}/judgedata.zip"
    else:
        result["warnings"].append("Không đọc được cặp test chính thức phù hợp từ kho công khai.")
