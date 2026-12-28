"""Public problem sources. identify() and parse() never make network requests."""
import json
import re
import tomllib
from urllib.parse import urljoin, urlsplit

from .sources_html import finish, parse_problem, sample, soup_for
from .sources_http import read
from .sources_icpc import add_judge_data

_VNOJ = "https://oj.vnoi.info"
_CF = "https://codeforces.com"
_CSES = "https://cses.fi"
_LC = "https://judge.yosupo.jp"
_API = "https://v3.api.judge.yosupo.jp/problems"
_STORAGE = "https://storage.googleapis.com/v2-prod-library-checker-data-public/v4"
_ICPC = "https://fileserv.icpc.jp"
_NAME = r"[a-zA-Z0-9_][a-zA-Z0-9_-]{0,99}"
_NUMBER = r"[1-9][0-9]{0,8}"
_INDEX = r"[A-Za-z][0-9]{0,2}"


def identify(url):
    if (not isinstance(url, str) or len(url) > 500 or not url.startswith("https://")
            or not re.fullmatch(r"[a-zA-Z0-9.:/?=#_&-]+", url)):
        raise ValueError("Cần URL HTTPS công khai hợp lệ.")
    parts = urlsplit(url)
    base = "https://" + parts.netloc
    path = url[len(base):]

    def result(provider, key, canonical, kind="problem"):
        return dict(url=base + canonical, provider=provider, external_id=key, kind=kind)

    if base == _VNOJ:
        if m := re.fullmatch(fr"/problems/?\?has_public_editorial=1(?:&page=({_NUMBER}))?", path):
            page = m[1] or "1"
            suffix = "" if page == "1" else "&page=" + page
            return result("vnoj", "editorials-" + page, "/problems/?has_public_editorial=1" + suffix, "list")
        if m := re.fullmatch(fr"/problem/({_NAME})/?", path):
            return result("vnoj", m[1], "/problem/" + m[1])
        if m := re.fullmatch(fr"/contest/({_NAME})/?", path):
            return result("vnoj", m[1], "/contest/" + m[1], "list")
        if m := re.fullmatch(fr"/problems/?(?:\?page=({_NUMBER}))?", path):
            page = m[1] or "1"
            return result("vnoj", page, "/problems/" + ("?page=" + page if page != "1" else ""), "list")
    elif base == _CF:
        if m := re.fullmatch(fr"/problemset/problem/({_NUMBER})/({_INDEX})/?", path):
            return result("cf", m[1] + m[2].upper(), f"/problemset/problem/{m[1]}/{m[2].upper()}")
        if m := re.fullmatch(fr"/contest/({_NUMBER})/problem/({_INDEX})/?", path):
            return result("cf", m[1] + m[2].upper(), f"/problemset/problem/{m[1]}/{m[2].upper()}")
        if m := re.fullmatch(fr"/contest/({_NUMBER})/?", path):
            return result("cf", m[1], "/contest/" + m[1], "list")
        if m := re.fullmatch(fr"/problemset(?:/page/({_NUMBER}))?/?", path):
            page = m[1] or "1"
            return result("cf", page, "/problemset" + ("/page/" + page if page != "1" else ""), "list")
    elif base == _CSES:
        if m := re.fullmatch(fr"/problemset/task/({_NUMBER})/?", path):
            return result("cses", m[1], "/problemset/task/" + m[1] + "/")
        if re.fullmatch(r"/problemset(?:/list)?/?", path):
            return result("cses", "problemset", "/problemset/", "list")
    elif base == _LC:
        if m := re.fullmatch(r"/problem/([a-z0-9_]{1,100})/?", path):
            return result("yosupo", m[1], "/problem/" + m[1])
        if path in ("/problems", "/problems/"):
            return result("yosupo", "problems", "/problems", "list")
    elif base == _ICPC:
        if m := re.fullmatch(r"/domestic(20[0-9]{2})/contest/all_(ja|en)\.html(?:#section_([A-Z]))?", path):
            return result("icpc", "jp" + m[1] + (m[3] or ""), path, "problem" if m[3] else "list")
    raise ValueError("Địa chỉ hoặc đường dẫn nguồn chưa được hỗ trợ.")


def _links(info, hrefs):
    links = {}
    for href in hrefs:
        if not isinstance(href, str) or len(href) > 500 or "\\" in href:
            continue
        try:
            item = identify(urljoin(info["url"], href))
        except ValueError:
            continue
        if item["provider"] != info["provider"] or item["kind"] != "problem":
            continue
        if info["url"].startswith(_CF + "/contest/") and not re.fullmatch(info["external_id"] + _INDEX, item["external_id"]):
            continue
        if info["provider"] == "icpc" and not item["url"].startswith(info["url"] + "#"):
            continue
        links[item["url"]] = None
        if len(links) > 1000:
            raise ValueError("Danh sách quá dài.")
    if not links:
        raise ValueError("Không tìm thấy liên kết đề công khai trong danh sách.")
    return {"links": list(links)}


def _editorials(info, soup):
    from .recipes_vnoj import SUPPORTED

    rows = {}
    for row in soup.select("#problem-table tbody tr"):
        name = row.select_one("td.problem-name a[href]")
        if not name:
            continue
        url = urljoin(info["url"], name["href"])
        match = re.fullmatch(re.escape(_VNOJ) + fr"/problem/({_NAME})", url)
        if not match or not any(
            urljoin(info["url"], a["href"]) == url + "/editorial" and a.select_one(".has-editorial-color.fa-check-circle")
            for a in row.select("td a[href]")
        ):
            continue
        rows[url] = {"title": name.get_text(" ", strip=True)[:180], "automatic": match[1] in SUPPORTED}
    if not rows:
        raise ValueError("Không tìm thấy bài có dấu xanh trên trang VNOJ này.")
    page = int(info["external_id"].split("-")[1])
    more = any(urljoin(info["url"], a["href"]) == f"{_VNOJ}/problems/?has_public_editorial=1&page={page+1}"
               for a in soup.select(".pagination a[href]"))
    return {"links": list(rows), "editorials": rows, "page": page, "more": more}


def vnoj_page(page, editorials):
    """Scan only the problem table, never links in navigation, notices or sidebars."""
    if editorials:
        return fetch(_VNOJ + "/problems/?has_public_editorial=1" + (f"&page={page}" if page > 1 else ""))
    url = _VNOJ + "/problems/" + (f"?page={page}" if page > 1 else "")
    soup = soup_for(read(url).decode("utf-8-sig"))
    result = _links(identify(url), (node["href"] for node in soup.select("#problem-table tbody td.problem-name a[href]")))
    result["more"] = any(urljoin(url, a["href"]) == f"{_VNOJ}/problems/?page={page+1}"
                         for a in soup.select(".pagination a[href]"))
    return result


def parse(url, html):
    """Parse an authorized HTML snapshot without loading any linked resources."""
    info = identify(url)
    try:
        soup = soup_for(html)
        if info["kind"] == "list":
            if info["provider"] == "vnoj" and info["external_id"].startswith("editorials-"):
                return _editorials(info, soup)
            return _links(info, (a.get("href") for a in soup.find_all("a", href=True)))
        if info["provider"] == "yosupo":
            raise ValueError("Library Checker cần nội dung từ API công khai.")
        return parse_problem(info, soup)
    except (RecursionError, OverflowError, UnicodeError) as exc:
        raise ValueError("Cấu trúc HTML không hợp lệ.") from exc


def _text(url, limit=256 * 1024):
    value = read(url, limit).decode("utf-8-sig")
    if "\0" in value:
        raise ValueError("Nguồn không phải văn bản.")
    return value


def _library_checker(info):
    name = info["external_id"]
    if info["kind"] == "list":
        rows = json.loads(_text(_API))["problems"]
        return _links(info, ("/problem/" + row["name"] for row in rows))
    data = json.loads(_text(_API + "/" + name))
    version, tests = data["overall_version"], data["testcases_version"]
    if not all(re.fullmatch("[0-9a-f]{64}", key) for key in (version, tests)):
        raise ValueError("Phiên bản Library Checker không hợp lệ.")
    base = f"{_STORAGE}/files/{name}/{version}/{name}"
    config = tomllib.loads(_text(base + "/info.toml", 65536))
    task = _text(base + "/task.md")
    # Only literal substitutions in the published English statement. Never
    # interpret templates, fetch generators, or execute the supplied checker.
    task = re.sub(r"@\{lang\.ja\}.*?(?=@\{lang\.(?:en|end)\}|\Z)", "", task, flags=re.S)
    task = re.sub(r"@\{lang\.(?:en|end)\}", "", task)
    params = config.get("params", {})

    def param(match):
        value = str(params.get(match[1], match[0]))
        if len(value) > 100:
            raise ValueError("Tham số đề quá dài.")
        return value

    task = re.sub(r"@\{param\.(\w+)\}", param, task)
    fields = {"statement": [], "input_format": [], "output_format": []}
    section, examples = "statement", []
    for line in task.splitlines():
        if m := re.fullmatch(r"#+\s+@\{keyword\.(\w+)\}", line.strip()):
            section = {"input": "input_format", "output": "output_format"}.get(m[1], "statement")
            if m[1] not in ("statement", "input", "output", "sample"):
                fields[section].append(m[1].capitalize())
        elif m := re.fullmatch(r"@\{example\.([a-zA-Z0-9_]{1,64})\}", line.strip()):
            examples.append(m[1])
        elif not line.strip().startswith("~~~") and not line.strip().startswith(chr(96) * 3):
            fields[section].append(line)
    fields = {k: "\n".join(lines).strip() for k, lines in fields.items()}
    seconds = float(data["time_limit"])
    if not 0 < seconds <= 3600 or not isinstance(data["title"], str):
        raise ValueError("Thông tin đề không hợp lệ.")
    warnings = ["API không công bố bộ nhớ, tạm dùng 256 MiB."]
    result = dict(title=data["title"], seconds=seconds, memory=256, warnings=warnings,
                  tests=[], **fields)
    if config.get("function") or config.get("grader") or "@{" in "".join(fields.values()):
        result["unsupported"] = True
    if isinstance(config.get("author"), str):
        result["author"] = config["author"]
    if len(examples) > 100:
        raise ValueError("Quá 100 ví dụ.")
    size = 0
    for key in examples:
        folder = f"{_STORAGE}/examples/{name}/{tests}"
        pair = sample(_text(f"{folder}/in/{key}.in", 16 << 20),
                      _text(f"{folder}/out/{key}.out", 16 << 20))
        size += len(pair["input"].encode()) + len(pair["output"].encode())
        if size > 256 << 20:
            raise ValueError("Tổng ví dụ vượt 256 MiB.")
        result["tests"].append(pair)
    return finish(result)


def fetch(url):
    info = identify(url)
    try:
        if info["provider"] == "yosupo":
            return _library_checker(info)
        canonical = info["url"]
        page = canonical.split("#")[0]
        result = parse(canonical, read(page).decode("utf-8-sig"))
        if info["provider"] == "icpc" and info["kind"] == "problem":
            add_judge_data(info, result)
        return result
    except (KeyError, TypeError, AttributeError, IndexError, RecursionError, OverflowError, UnicodeError) as exc:
        raise ValueError("Dữ liệu nguồn sai định dạng hoặc không đầy đủ.") from exc
