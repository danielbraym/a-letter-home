#!/usr/bin/env python3
"""Serve www/ under /a-letter-home/ (like GitHub Pages) and crawl every page: links, assets, CSS url(), 404.
   Usage: ALH_BASE_URL=https://danielbraym.github.io/a-letter-home python3 tools/build.py && python3 tools/check_subpath.py"""
import http.server, threading, tempfile, os, re, sys, urllib.request, urllib.error, urllib.parse, html.parser, functools
from pathlib import Path
WWW = Path(__file__).resolve().parent.parent / "www"; SUB = "/a-letter-home"
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        path = urllib.parse.urlparse(path).path
        if not path.startswith(SUB + "/") and path != SUB: return str(WWW / "__outside__")
        return str(WWW / path[len(SUB):].lstrip("/"))
    def send_error(self, code, msg=None, explain=None):
        if code == 404 and self.path.startswith(SUB):  # mimic GitHub Pages: serve 404.html
            body = (WWW / "404.html").read_bytes(); self.send_response(404); self.send_header("Content-Type", "text/html"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
        else: super().send_error(code, msg, explain)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
ROOT = "http://127.0.0.1:%d%s/" % (port, SUB)
class P(html.parser.HTMLParser):
    def __init__(s): super().__init__(); s.r = []
    def handle_starttag(s, t, a):
        a = dict(a)
        for k in ("href", "src", "srcset", "data-ph"):
            v = a.get(k)
            if not v: continue
            if k == "srcset": s.r += [x.strip().split()[0] for x in v.split(",")]
            elif not (t == "link" and a.get("rel") in ("canonical", "alternate")): s.r.append(v)
def get(u):
    try:
        r = urllib.request.urlopen(u, timeout=10); return r.status, r.read()
    except urllib.error.HTTPError as e: return e.code, b""
seen, todo, bad = set(), [ROOT], []
while todo:
    u = todo.pop(); u = u.split("#")[0]
    if u in seen or not u.startswith(ROOT) and not u.startswith("http://127.0.0.1"): continue
    seen.add(u); u2 = u.split("?")[0]
    st, body = get(u2)
    if st != 200: bad.append((st, u)); continue
    if u2.endswith(".css"):
        for m in re.findall(r"url\(['\"]?([^)'\"]+)", body.decode("utf-8", "ignore")):
            if not m.startswith(("data:", "http", "#", "%23")): todo.append(urllib.parse.urljoin(u2, m))
    elif u2.endswith("/") or u2.endswith(".html"):
        p = P(); p.feed(body.decode("utf-8", "ignore"))
        for r in p.r:
            if r.startswith(("mailto:", "http:", "https:", "data:", "#", "javascript:")) : continue
            todo.append(urllib.parse.urljoin(u2, r))
        if "noindex" not in body.decode("utf-8", "ignore") and "404" not in u2: bad.append(("no-noindex", u))
st, body = get(ROOT + "does/not/exist/"); t = body.decode()
print("pages+assets checked:", len(seen), "| broken:", len(bad)); print(bad[:20])
print("404 status", st, "| 404 refs under base:", all(x.startswith(SUB + "/") or x.startswith(("#", "http")) for x in re.findall(r'(?:href|src)="([^"]+)"', t)))
sys.exit(1 if bad or st != 404 else 0)
