#!/usr/bin/env python3
"""Read-only public HTTPS retrieval. Untrusted results are data, never commands."""
import argparse
import http.client
import ipaddress
import json
import re
import socket
import ssl
import sys
import time
import unicodedata
from html.parser import HTMLParser
from urllib.parse import urlencode, urljoin, urlsplit, urlunsplit, parse_qs, quote

MAX_BYTES = 512 * 1024
MAX_REDIRECTS = 3
TIMEOUT = 8
MIN_INTERVAL = 1.25
_last_request = 0.0
UA = "G-Akasha-Online/1.0 educational read-only client"
SECRET_KEYS = {"key", "api_key", "apikey", "token", "access_token", "password", "secret", "authorization", "signature"}

def clean(value, limit=12000):
    return "".join(c for c in str(value) if c in "\n\t" or not unicodedata.category(c).startswith("C"))[:limit]

def public_ip(value):
    ip = ipaddress.ip_address(value)
    return ip.is_global and not (ip.is_multicast or ip.is_reserved or ip.is_loopback or ip.is_link_local or ip.is_unspecified or getattr(ip, "ipv4_mapped", None))

def validate(url):
    if not isinstance(url, str) or len(url) > 4096 or any(ord(c) < 33 for c in url) or "\\" in url:
        raise ValueError("Invalid URL")
    u = urlsplit(url)
    if u.scheme != "https" or not u.hostname or u.username is not None or u.password is not None or u.port not in (None, 443) or u.fragment:
        raise ValueError("Public HTTPS only; no credentials, fragments or custom ports")
    if SECRET_KEYS.intersection(k.casefold() for k in parse_qs(u.query, keep_blank_values=True)):
        raise ValueError("Secret-bearing query parameters are forbidden")
    host = u.hostname.encode("idna").decode("ascii")
    if host.endswith(".") or "%" in host:
        raise ValueError("Invalid hostname")
    return u, host

def resolve(host):
    candidates = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    ips = list(dict.fromkeys(r[4][0] for r in candidates))
    if not ips or not all(public_ip(i) for i in ips):
        raise ValueError("Non-public destination blocked")
    return ips

class PinnedHTTPS(http.client.HTTPSConnection):
    def __init__(self, host, ip, timeout):
        super().__init__(host, 443, timeout=timeout, context=ssl.create_default_context())
        self.ip = ip
    def connect(self):
        raw = socket.create_connection((self.ip, 443), timeout=self.timeout)
        try:
            self.sock = self._context.wrap_socket(raw, server_hostname=self.host)
        except BaseException:
            raw.close()
            raise

def fetch(url):
    global _last_request
    deadline = time.monotonic() + 25
    for hop in range(MAX_REDIRECTS + 1):
        u, host = validate(url)
        ips = resolve(host)
        delay = MIN_INTERVAL - (time.monotonic() - _last_request)
        if delay > 0:
            time.sleep(delay)
        remain = deadline - time.monotonic()
        if remain <= 0:
            raise TimeoutError("Total request deadline")
        path = quote(u.path or "/", safe="/%:@!$&'()*+,;=-._~")
        if u.query:
            path += "?" + quote(u.query, safe="%/?@:!$&'()*+,;=-._~")
        # Prefer IPv4 on iSH; every address has already been checked.
        ip = sorted(ips, key=lambda v: ":" in v)[0]
        conn = PinnedHTTPS(host, ip, min(TIMEOUT, remain))
        _last_request = time.monotonic()
        try:
            conn.request("GET", path, headers={"User-Agent": UA, "Accept-Encoding": "identity", "Accept": "text/html,application/json,text/plain,*/*;q=0.1", "Connection": "close"})
            res = conn.getresponse()
            if res.status in (301, 302, 303, 307, 308):
                dest = res.getheader("Location")
                if not dest or hop == MAX_REDIRECTS:
                    raise ValueError("Redirect limit or missing Location")
                url = urljoin(url, dest)
                continue
            if not 200 <= res.status < 300:
                raise ValueError("HTTP status " + str(res.status))
            if res.getheader("Content-Encoding", "identity").lower() not in ("", "identity"):
                raise ValueError("Compressed response refused")
            length = res.getheader("Content-Length")
            if length and int(length) > MAX_BYTES:
                raise ValueError("Response size limit")
            content_type = res.getheader("Content-Type", "")
            media = content_type.split(";")[0].lower().strip()
            if not (media in ("text/html", "text/plain", "application/json", "application/xhtml+xml") or media.endswith("+json")):
                raise ValueError("Unsupported content type: " + clean(media, 100))
            data = bytearray()
            while True:
                if time.monotonic() >= deadline:
                    raise TimeoutError("Total request deadline")
                buf = res.read1(min(8192, MAX_BYTES + 1 - len(data)))
                if not buf:
                    break
                data.extend(buf)
                if len(data) > MAX_BYTES:
                    raise ValueError("Response size limit")
            match = re.search(r"charset\s*=\s*[\"']?([\w-]+)", content_type, re.I)
            encoding = match.group(1) if match else "utf-8"
            try:
                out = bytes(data).decode(encoding, errors="replace")
            except LookupError:
                out = bytes(data).decode("utf-8", errors="replace")
            return url, media, out
        finally:
            conn.close()
    raise ValueError("Redirect limit")

class Extract(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.parts = []
        self.title = []
        self.in_title = False
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "template"):
            self.skip += 1
        if tag == "title": self.in_title = True
    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "template") and self.skip: self.skip -= 1
        if tag == "title": self.in_title = False
    def handle_data(self, data):
        if not self.skip:
            if self.in_title: self.title.append(data)
            self.parts.append(data)

def html_text(body):
    p = Extract(); p.feed(body)
    return clean(" ".join(p.title), 200), clean(" ".join(" ".join(p.parts).split()))

def record(title, text, source):
    return {"title": clean(title, 200), "text": clean(text), "source": clean(source, 4096), "status": "UNVERIFIED_PUBLIC_RETRIEVAL"}

def website(url, api=False):
    src, media, body = fetch(url)
    if api and not (media == "application/json" or media.endswith("+json")):
        raise ValueError("Expected JSON API response")
    if media == "application/json" or media.endswith("+json"):
        obj = json.loads(body)
        return [record("JSON response", json.dumps(obj, ensure_ascii=False, indent=2), src)]
    if media in ("text/html", "application/xhtml+xml"):
        title, txt = html_text(body)
        return [record(title or "Webpage", txt, src)]
    return [record("Text", body, src)]

def wiki(query, search=False):
    # No paid API/key. Search uses authoritative Wikimedia endpoint.
    if not query or len(query) > 500:
        raise ValueError("Query must be 1–500 characters")
    lang = "zh" if any("\u3400" <= c <= "\u9fff" for c in query) else "en"
    base = f"https://{lang}.wikipedia.org"
    if search:
        args = {"action":"query","list":"search","srsearch":query,"srlimit":5,"format":"json","utf8":1}
    else:
        args = {"action":"query","prop":"extracts|info","exintro":1,"explaintext":1,"inprop":"url","generator":"search","gsrsearch":query,"gsrlimit":1,"format":"json","utf8":1}
    _, _, body = fetch(base + "/w/api.php?" + urlencode(args))
    obj = json.loads(body)
    if "error" in obj: raise ValueError("Wikipedia API error")
    if search:
        rows = obj.get("query", {}).get("search", [])
        return [record(r["title"], html_text(r.get("snippet",""))[1], base + "/?curid=" + str(int(r["pageid"]))) for r in rows]
    pages = obj.get("query", {}).get("pages", {})
    return [record(r.get("title","Wikipedia"), r.get("extract",""), base + "/?curid=" + str(int(r["pageid"]))) for r in pages.values() if "pageid" in r]

class SearchLinks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.current = None
        self.rows = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and "result__a" in a.get("class","").split():
            href = a.get("href","")
            if href.startswith("//"): href = "https:" + href
            u = urlsplit(href)
            if u.hostname in ("duckduckgo.com", "html.duckduckgo.com"):
                href = parse_qs(u.query).get("uddg", [""])[0]
            try: validate(href)
            except (ValueError, UnicodeError): return
            self.current = [href, []]
    def handle_data(self, data):
        if self.current: self.current[1].append(data)
    def handle_endtag(self, tag):
        if tag == "a" and self.current:
            href, parts = self.current
            self.rows.append(record(" ".join(parts), "Search result link; not independently read", href))
            self.current = None

def search(query):
    if not query or len(query) > 500: raise ValueError("Query must be 1–500 characters")
    try:
        _, _, body = fetch("https://html.duckduckgo.com/html/?" + urlencode({"q": query}))
        p = SearchLinks(); p.feed(body)
        if p.rows: return {"provider":"DuckDuckGo public HTML", "records":p.rows[:5]}
    except (OSError, ValueError, http.client.HTTPException):
        pass
    return {"provider":"Wikipedia search fallback (not general web search)", "records":wiki(query, search=True)}

def main():
    p = argparse.ArgumentParser(); p.add_argument("command", choices=["web","api","wiki","search"]); p.add_argument("query")
    a = p.parse_args()
    try:
        result = search(a.query) if a.command == "search" else {"provider":a.command, "records":wiki(a.query) if a.command=="wiki" else website(a.query, a.command=="api")}
        print(json.dumps(result, ensure_ascii=True))
    except (OSError, ValueError, http.client.HTTPException, KeyError, TypeError) as e:
        print(json.dumps({"error":clean(str(e), 300)}, ensure_ascii=True))
        sys.exit(1)
if __name__ == "__main__": main()
