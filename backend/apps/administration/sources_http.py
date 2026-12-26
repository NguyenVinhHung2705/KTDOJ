"""Bounded HTTPS reads for the problem adapters. No cookies, proxies or redirects."""
import ipaddress
import re
import socket
import threading
import time
from fnmatch import fnmatchcase
from urllib.parse import urlsplit

import httpx

MAX_HTML = 2 * 1024**2
_HOSTS = {
    "oj.vnoi.info", "codeforces.com", "cses.fi", "judge.yosupo.jp",
    "v3.api.judge.yosupo.jp", "fileserv.icpc.jp", "storage.googleapis.com",
}
_AGENT = "KTDOJ"
_locks = {host: threading.Lock() for host in _HOSTS}
_next = {}
_robots = {}


def _public_address(host):
    addresses = []
    for *_, sockaddr in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM):
        ip = ipaddress.ip_address(sockaddr[0])
        if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
            ip = ip.ipv4_mapped
        if not ip.is_global or ip.is_multicast or ip.is_reserved or ip.is_loopback:
            raise ValueError("DNS trả về địa chỉ không công khai.")
        addresses.append(ip)
    if not addresses:
        raise ValueError("DNS không có địa chỉ công khai.")
    return str(min(addresses, key=lambda ip: ip.version))


def _body(response, limit, deadline):
    if response.headers.get("content-encoding", "identity").lower() != "identity":
        raise ValueError("Không nhận nội dung nén HTTP.")
    length = int(response.headers.get("content-length", 0))
    if not 0 <= length <= limit:
        raise ValueError("Phản hồi quá lớn.")
    data = bytearray()
    for chunk in response.iter_raw():
        if time.monotonic() > deadline or len(data) + len(chunk) > limit:
            raise ValueError("Phản hồi quá lớn hoặc quá chậm.")
        data.extend(chunk)
    return bytes(data)


def _request(host, path, limit, delay):
    wait = _next.get(host, 0) - time.monotonic()
    if wait > 10:
        raise ValueError("Máy chủ yêu cầu thử lại sau.")
    if wait > 0:
        time.sleep(wait)
    _next[host] = time.monotonic() + delay
    deadline = time.monotonic() + 20
    # Pin the connection to the checked address. Keep TLS verification and Host
    # against the original DNS name, including when the answer is IPv6.
    address = _public_address(host)
    ip = f"[{address}]" if ":" in address else address
    headers = {"Host": host, "User-Agent": _AGENT + "/1.0", "Accept-Encoding": "identity"}
    with httpx.Client(trust_env=False, follow_redirects=False, timeout=8) as client:
        with client.stream("GET", f"https://{ip}{path}", headers=headers,
                           extensions={"sni_hostname": host}) as response:
            status = response.status_code
            if status in (404, 410) and path == "/robots.txt":
                return b""
            if status == 302 and host == "fileserv.icpc.jp" and re.fullmatch(
                r"/domestic20[0-9]{2}/(?:contest/all_(?:ja|en)\.html|judgedata\.zip)", path
            ):
                # Only the archive's exact static bucket mapping. Re-check
                # DNS and robots on that origin, never follow arbitrary Location.
                target = "https://storage.googleapis.com/files.icpc.jp" + path
                if response.headers.get("location") == target:
                    return read(target, limit)
            if status in (429, 503):
                retry = response.headers.get("retry-after", "")
                seconds = int(retry) if re.fullmatch(r"[0-9]{1,6}", retry) else 60
                _next[host] = time.monotonic() + max(delay, seconds)
            if status != 200:
                raise ValueError(f"Nguồn {host} trả HTTP {status}. Không theo chuyển hướng.")
            return _body(response, limit, deadline)


def _policy(data, path):
    # Merge matching groups, including repeated wildcard groups (Codeforces).
    # RobotFileParser alone misses wildcard paths such as /problem/*/data.
    groups = []
    agents, rules = [], []
    for line in data.decode("utf-8-sig").splitlines():
        key, sep, value = line.partition("#")[0].partition(":")
        key, value = key.strip().lower(), value.strip()
        if not sep:
            continue
        if key == "user-agent":
            if rules:
                groups.append((agents, rules))
                agents, rules = [], []
            agents.append(value.lower())
        elif agents and key in ("allow", "disallow", "crawl-delay", "request-rate"):
            rules.append((key, value))
    groups.append((agents, rules))
    token = _AGENT.lower()
    if not any(token in names for names, _ in groups):
        token = "*"
    best = (0, True)
    delay = 1.0
    for names, entries in groups:
        if token not in names:
            continue
        for key, value in entries:
            if not value:
                continue
            if key == "crawl-delay":
                delay = max(delay, float(value))
            elif key == "request-rate":
                count, span = value.split("/")
                delay = max(delay, float(span) / max(1, int(count)))
            else:
                pattern = re.sub(r"%([0-9a-fA-F]{2})", _unreserved, value)
                glob = pattern[:-1] if pattern.endswith("$") else pattern + "*"
                glob = glob.replace("[", "[[]").replace("?", "[?]")
                if fnmatchcase(path, glob):
                    best = max(best, (len(pattern.rstrip("$")), key == "allow"))
    if not best[1] or delay > 10:
        raise ValueError("robots.txt không cho phép yêu cầu này hoặc cần chờ lâu hơn.")
    return delay


def _unreserved(match):
    char = chr(int(match[1], 16))
    return char if re.fullmatch(r"[a-zA-Z0-9._~-]", char) else match[0]


def read(url, limit=MAX_HTML):
    parts = urlsplit(url)
    host = parts.netloc
    path = parts.path + ("?" + parts.query if parts.query else "")
    if parts.scheme != "https" or host not in _HOSTS or parts.fragment:
        raise ValueError("Nguồn không được phép.")
    try:
        with _locks[host]:
            checked, data = _robots.get(host, (-1800, b""))
            if checked + 1800 <= time.monotonic():
                data = _request(host, "/robots.txt", 512 * 1024, 1)
                if data.lstrip().startswith(b"<"):
                    raise ValueError("Không đọc được robots.txt.")
                checked = time.monotonic()
                _robots[host] = (checked, data)
            delay = _policy(data, path)
            # The first content request must also respect Crawl-delay.
            _next[host] = max(_next.get(host, 0), checked + delay)
            return _request(host, path, limit, delay)
    except (OSError, httpx.HTTPError, UnicodeError, OverflowError) as exc:
        raise ValueError(f"Không thể đọc an toàn từ {host}.") from exc
