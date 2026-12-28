"""Extract inert text, math and sample pairs from public problem HTML."""
import re
from collections import defaultdict

from bs4 import BeautifulSoup, Comment, NavigableString

from .sources_http import MAX_HTML


def soup_for(html):
    if (not isinstance(html, str) or len(html) > MAX_HTML or len(html.encode("utf-8")) > MAX_HTML
            or "\x00" in html):
        raise ValueError("HTML không hợp lệ hoặc quá lớn.")
    soup = BeautifulSoup(html, "html.parser")
    if soup.select_one("form#challenge-form, #cf-challenge-running"):
        raise ValueError("Nguồn yêu cầu xác thực.")
    return soup


def _text(node):
    return node.get_text(" ", strip=True) if node else ""


def _limits(text, warnings):
    time = re.search(r"(?:time limit|giới hạn thời gian)(?: per test)?[:\s]*"
                     r"(\d{1,5}(?:[.,]\d{1,6})?)\s*(ms|milliseconds?|s|giây)", text, re.I)
    memory = re.search(r"(?:memory limit|giới hạn bộ nhớ)(?: per test)?[:\s]*"
                       r"(\d{1,9}(?:[.,]\d+)?)\s*([KMG])", text, re.I)
    seconds, mib = 1.0, 256
    if time:
        seconds = float(time[1].replace(",", ".")) / (1000 if time[2].lower().startswith("m") else 1)
    else:
        warnings.append("Không có giới hạn thời gian, tạm dùng 1 giây.")
    if memory:
        mib = round(float(memory[1].replace(",", ".")) * {"K": 1 / 1024, "M": 1, "G": 1024}[memory[2].upper()])
    else:
        warnings.append("Không có giới hạn bộ nhớ, tạm dùng 256 MiB.")
    if not (seconds > 0 and mib > 0):
        raise ValueError("Giới hạn tài nguyên không hợp lệ.")
    return seconds, mib


def _math(text):
    text = re.sub(r"\${3,6}", lambda m: "$$" if len(m[0]) == 6 else "$", text)
    text = re.sub(r"~~([^~]+)~~", r"$$\1$$", text)
    text = re.sub(r"(?<!\\)~([^~\n]+)~", r"$\1$", text)
    return re.sub(r"\\\((.+?)\\\)|\\\[(.+?)\\\]", lambda m:
                  "$" + m[1] + "$" if m[1] else "$$" + m[2] + "$$", text)


def _prepare(root, warnings):
    for node in root.select('.katex, mjx-container, span.math, script[type^="math/tex"]'):
        if not node.parent:
            continue
        annotation = node.select_one('annotation[encoding="application/x-tex"]')
        tex = (annotation or node).get_text().strip()
        if node.name == "script":
            tex = str(node.string or "").strip()
        display = ("math-display" in node.get("class", []) or "display" in node.get("type", "")
                   or node.get("display") == "true")
        sep = "$$" if display else "$"
        node.replace_with(sep + tex.strip("$") + sep if tex else "")
    for node in root.select("script, style, noscript, iframe, button, .MathJax, .MathJax_Preview, "
                            ".input-output-copier, .copy-button, .test-example-line .line-number"):
        node.decompose()
    if root.find("img"):
        warnings.append("Đề có hình ảnh. Kiểm tra bản gốc trước khi sử dụng.")
        for img in root.find_all("img"):
            img.replace_with("[" + (img.get("alt") or "Hình minh họa") + "]")
    for br in root.find_all("br"):
        br.replace_with("\n")
    for node in root.select("sup, sub"):
        node.replace_with(("^" if node.name == "sup" else "_") + "{" + node.get_text() + "}")


def _pre(node):
    rows = node.find_all("div", recursive=False)
    text = "\n".join(row.get_text().rstrip("\n") for row in rows) if rows else node.get_text()
    return text.replace("\r\n", "\n").replace("\r", "\n").removeprefix("\n").removesuffix("\n")


def _scoring_table(node):
    """Keep scoring cells editable as Markdown, never copy source HTML."""
    if node.find(["pre", "table"]):
        return
    rows = []
    for tr in node.find_all("tr"):
        cells = [_math(" ".join(cell.get_text().split())) for cell in
                 tr.find_all(["th", "td"], recursive=False)]
        if not rows:
            labels = {cell.casefold() for cell in cells}
            if len(cells) < 2 or not labels.intersection({"subtask", "subtasks", "nhóm", "nhóm test"}):
                return
        elif len(cells) != len(rows[0]):
            return
        rows.append(cells)
    if len(rows) > 1:
        rows.insert(1, ["---"] * len(rows[0]))
        return "\n".join("| " + " | ".join(c.replace("|", r"\|") for c in row) + " |" for row in rows)


def _blocks(node):
    """Emit headings, text blocks and preformatted samples in document order."""
    blocks = "p|div|ul|ol|li|section|pre|table|tr|td|th|h[1-6]|blockquote|article|center|dl|dt|dd|thead|tbody"
    inline = []

    def flush():
        line = re.sub(r"[^\S\n]+", " ", "".join(inline)).strip()
        inline.clear()
        if line:
            yield "text", _math(line)

    for child in node.children:
        if isinstance(child, Comment):
            continue
        if isinstance(child, NavigableString):
            inline.append(str(child).replace("\n", " "))
        elif child.name in ("strong", "b") and _text(child).lower().strip(": ") in (
                "input", "output", "dữ liệu vào", "dữ liệu ra", "đầu vào", "đầu ra"):
            yield from flush()
            yield "heading", _text(child)
        elif not re.fullmatch(blocks, child.name):
            inline.append(child.get_text())
        else:
            yield from flush()
            if child.name == "pre":
                yield "pre", _pre(child)
            elif child.name == "table" and (table := _scoring_table(child)):
                yield "table", table
            elif child.name == "tr" and [_text(cell).lower().strip(": ") for cell in
                                         child.find_all(["th", "td"], recursive=False)] in (
                    ["input", "output"], ["sample input", "sample output"]):
                yield "heading", "Examples"
            elif child.name.startswith("h") or "section-title" in child.get("class", []):
                yield "heading", _text(child)
            else:
                yield from _blocks(child)
    yield from flush()


def sample(inp, out, official=False):
    if max(len(inp.encode()), len(out.encode())) > 16 << 20 or "\0" in inp or "\0" in out:
        raise ValueError("Dữ liệu test quá lớn hoặc không phải văn bản.")
    return {"input": inp, "output": out, "sample": not official,
            "origin": "official" if official else "sample", "weight": 1}


def _sections(blocks, warnings, *, separator="\n\n"):
    fields = defaultdict(list)
    section = "statement"
    examples = []
    pending = None
    mode = False
    for kind, line in blocks:
        label = line.lower().strip(" :.\n")
        if kind == "pre":
            if not mode:
                fields[section].append(line)
            else:
                examples.append((pending, line))
                pending = None
            continue
        if len(label) < 90 and (kind == "heading" or mode or line.endswith(":")
                                or label.startswith(("sample", "example", "ví dụ"))):
            if re.fullmatch(r"(?:sample|example|samples|examples|ví dụ|test mẫu|dữ liệu mẫu)(?:\s*#?\d+)?", label):
                mode, pending = True, None
                continue
            if (re.fullmatch(r"(?:sample |example |ví dụ )?(input|output)(?: (?:sample|mẫu))?(?:\s*#?\d+)?", label)
                    or label == "output for the sample input"):
                side = "output" if "output" in label else "input"
                if mode or label not in ("input", "output"):
                    mode, pending = True, side
                    continue
                section = side + "_format"
                continue
            if label in ("dữ liệu vào", "dữ liệu", "đầu vào", "dữ liệu nhập", "input specification"):
                section = "input_format"
                continue
            if label in ("dữ liệu ra", "kết quả", "đầu ra", "output specification"):
                section = "output_format"
                continue
        if kind == "heading" or mode or label in ("constraints", "notes", "scoring", "ràng buộc"):
            mode, pending, section = False, None, "statement"
        fields[section].append(line)
    tests = []
    for i in range(0, len(examples), 2):
        if (i + 1 == len(examples) or examples[i][0] == "output"
                or examples[i + 1][0] == "input"):
            warnings.append("Ví dụ thiếu cặp input/output. Kiểm tra lại.")
            break
        tests.append(sample(examples[i][1], examples[i + 1][1]))
    return {k: separator.join(fields[k]) for k in ("statement", "input_format", "output_format")}, tests


def finish(result):
    if not result["title"] or not result["statement"]:
        raise ValueError("Không tìm thấy tiêu đề hoặc nội dung đề công khai.")
    if not result["input_format"] or not result["output_format"]:
        result["warnings"].append("Thiếu định dạng input hoặc output. Kiểm tra đề gốc.")
    if not result["tests"]:
        result["warnings"].append("Không tìm thấy cặp ví dụ công khai.")
    text = "\n".join([result[k] for k in ("title", "statement", "input_format", "output_format")]
                     + result.get("tags", []))
    if re.search(r"\bany order\b", result["output_format"], re.I):
        result["unsupported"] = True
    if re.search(r"\b(?:interactive|interaction|output.only|special judge|custom checker|"
                 r"tương tác|nhiều (?:đáp án|kết quả)|any (?:one|valid|correct|solution|answer)|"
                 r"(?:output|print) any|multiple (?:answers|solutions)|absolute or relative|"
                 r"relative (?:error|difference)|sai số|implement the function|"
                 r"any of them|several (?:answers|solutions)|bất kỳ đáp án|đáp án bất kỳ)\b|誤差", text, re.I):
        result["unsupported"] = True
    if result.get("unsupported"):
        result["warnings"].append("Cần kiểm tra cách chấm riêng trước khi sử dụng.")
    return result


def _vnoj(soup):
    tags = _text(soup.select_one("#problem-types .toggled, .problem-types"))
    metadata = {"tags": [t.strip() for t in tags.split(",") if t.strip()]}
    for row in soup.select(".problem-info-entry"):
        key = _text(row.select_one(".pi-name")).lower().strip(": ")
        value = _text(row.select_one(".pi-value"))
        if key in ("author", "authors", "tác giả", "problem author", "problem authors"):
            metadata["author"] = value
        elif key in ("license", "giấy phép"):
            metadata["license"] = value
        elif key in ("input", "output") and value.lower() not in ("stdin", "stdout", "standard input", "standard output"):
            metadata["unsupported"] = True
    if "author" not in metadata:
        authors = [_text(a) for a in soup.select(".authors-value a[href^='/user/']")]
        if authors:
            metadata["author"] = ", ".join(authors)
    return metadata


def _icpc(soup, letter):
    anchor = soup.find(attrs={"name": "section_" + letter}) or soup.find(id="section_" + letter)
    if not anchor:
        raise ValueError("Không tìm thấy bài trong tập đề ICPC.")
    # These archive pages leave anchor tags open across adjacent problems.
    following = anchor.select_one('a[name^="section_"]')
    if following:
        following.decompose()
    for node in anchor.select('div[align="right"], h2'):
        node.decompose()
    heading = anchor.find("h3")
    title = _text(heading)
    if heading:
        heading.decompose()
    return title, anchor


def parse_problem(info, soup):
    provider = info["provider"]
    warnings, meta = [], {}
    if provider == "cf":
        root = soup.select_one(".problem-statement")
        title = re.sub(r"^[A-Z]\d{0,2}\.\s*", "", _text(soup.select_one(".problem-statement .header .title")))
        limits = _text(soup.select_one(".problem-statement .header"))
        meta["tags"] = [_text(t) for t in soup.select(".tag-box") if not _text(t).startswith("*")]
        if root:
            for node in root.select(".input-file, .output-file"):
                if not re.search(r"\b(?:standard\s+(?:input|output)|stdin|stdout|стандартный)\b", _text(node), re.I):
                    meta["unsupported"] = True
            for node in root.select(".header"):
                node.decompose()
            for node in root.select(".input-specification, .output-specification, .sample-tests, .note"):
                name = next((c for c in node["class"] if c in {
                    "input-specification", "output-specification", "sample-tests", "note"}), "")
                heading = node.select_one(".section-title")
                if heading:
                    heading.decompose()
                label = soup.new_tag("h3")
                label.string = {"input-specification": "Input", "output-specification": "Output",
                                "sample-tests": "Examples", "note": "Note"}[name]
                node.insert(0, label)
    elif provider == "cses":
        title = _text(soup.select_one(".title-block h1, .title h1, h1"))
        limits = _text(soup.select_one(".task-constraints"))
        root = soup.select_one(".content .md") or soup.select_one(".content")
        if root:
            for node in root.select(".task-constraints"):
                node.decompose()
    elif provider == "vnoj":
        root = soup.select_one(".content-description.screen, .content-description, #problem-statement")
        title = _text(soup.select_one(".problem-title h2, h2.problem-title, #content h2, h2"))
        limits = " ".join(_text(row) for row in soup.select(".problem-info-entry, .problem-info"))
        meta = _vnoj(soup)
    else:
        title, root = _icpc(soup, info["external_id"][-1])
        limits = _text(root)
    # Some constructive tasks never mention non-unique answers explicitly.
    if (provider == "cses" and info["external_id"] in {
        "1070", "1092", "1755", "1193", "1667", "1668", "1669", "1194"
    }) or (provider == "vnoj" and info["external_id"] == "nkonearc"):
        meta["unsupported"] = True
    if not root:
        raise ValueError("Không tìm thấy nội dung đề công khai.")
    seconds, memory = _limits(limits, warnings)
    _prepare(root, warnings)
    # VNOJ uses separate blocks even for adjacent list items and example steps.
    fields, tests = _sections(_blocks(root), warnings, separator="\n" if provider == "vnoj" else "\n\n")
    return finish(dict(title=title, seconds=seconds, memory=memory, warnings=warnings,
                       tests=tests, **fields, **meta))
