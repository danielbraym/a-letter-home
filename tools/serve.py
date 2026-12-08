#!/usr/bin/env python3
"""Local server for A Letter Home (dev only, never for production).

  python3 tools/serve.py [--port 8765] [--no-build]

- builds the site (tools/build.py) and serves www/
- POST /api/contact  -> validates and appends to data-local/messages.jsonl  (emulates the serverless function)
- /admin/            -> local content editor for content/*.json (validate + save + rebuild). Bound to 127.0.0.1 only.
"""
import json, re, subprocess, sys, time, argparse, html
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlparse
ROOT = Path(__file__).resolve().parent.parent; WWW = ROOT / "www"; LOCAL = ROOT / "data-local"
sys.path.insert(0, str(ROOT / "tools")); from validate import validate
FILES = ["home", "seals", "sources", "people", "documents", "events", "pages", "illustrations", "site"]
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

def build(): return subprocess.run([sys.executable, str(ROOT / "tools" / "build.py")], capture_output=True, text=True)

def check_contact(f):
    if f.get("bot-field"): return "spam"
    if not f.get("name", "").strip(): return "name required"
    if not EMAIL.match(f.get("email", "")): return "valid email required"
    if not f.get("message", "").strip(): return "message required"
    if len(f.get("message", "")) > 5000: return "message too long"
    if not f.get("consent"): return "consent required"
    return None

ADMIN = """<!doctype html><meta charset=utf-8><meta name=robots content=noindex><title>A Letter Home · admin local</title>
<style>body{font:16px/1.5 system-ui;margin:0;background:#f2e8d3;color:#251b13}header{background:#17120e;color:#f3e7cf;padding:12px 20px}main{display:grid;grid-template-columns:200px 1fr;gap:20px;padding:20px}
a{color:#7b2321}nav a{display:block;padding:6px 0}textarea{width:100%;height:70vh;font:13px/1.45 ui-monospace,monospace;padding:10px;border:1px solid #cdb48a;background:#fffaf0}
button{background:#7b2321;color:#fff;border:0;padding:9px 18px;border-radius:999px;font-size:15px;cursor:pointer}.msg{white-space:pre-wrap;font-family:monospace;padding:10px;margin:10px 0}.ok{background:#dfeedd}.bad{background:#f6d8d2}</style>
<header><b>A Letter Home</b> · admin local (só neste computador) · <a style="color:#d9b26f" href="/">ver site</a></header>
<main><nav>%(nav)s</nav><section>%(body)s</section></main>"""

class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(WWW), **k)
    def log_message(self, fmt, *a): sys.stderr.write("[serve] " + fmt % a + "\n")
    def send_json(self, code, obj):
        b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def send_html(self, code, s):
        b = s.encode(); self.send_response(code); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 200_000: return None
        return self.rfile.read(n).decode("utf-8", "replace")
    def admin_page(self, name, msg="", cls="ok", text=None):
        nav = "".join('<a href="/admin/%s">%s.json</a>' % (f, f) for f in FILES)
        if not name: body = "<p>Escolha um arquivo de conteúdo. Ao salvar, o conteúdo é validado e o site é gerado de novo.</p>"
        else:
            text = text if text is not None else (ROOT / "content" / (name + ".json")).read_text(encoding="utf-8")
            body = ('<h2>content/%s.json</h2>%s<form method=post action="/admin/%s"><textarea name=json spellcheck=false>%s</textarea><p><button>Validar, salvar e gerar o site</button></p></form>'
                    % (name, ('<div class="msg %s">%s</div>' % (cls, html.escape(msg))) if msg else "", name, html.escape(text)))
        self.send_html(200, ADMIN.replace("%(nav)s", nav).replace("%(body)s", body))
    def do_GET(self):
        p = urlparse(self.path).path
        if p.startswith("/admin"):
            name = p.strip("/").split("/")[1] if p.strip("/").count("/") else ""
            if name and name not in FILES: return self.send_html(404, "not found")
            return self.admin_page(name)
        return super().do_GET()
    def do_POST(self):
        p = urlparse(self.path).path; raw = self.body()
        if raw is None: return self.send_json(413, {"ok": False, "error": "too large"})
        if p.rstrip("/").endswith("/api/contact"):
            f = {k: v[0] for k, v in parse_qs(raw).items()} if "json" not in (self.headers.get("Content-Type") or "") else json.loads(raw or "{}")
            err = check_contact(f)
            if err: return self.send_json(400, {"ok": False, "error": err})
            LOCAL.mkdir(exist_ok=True)
            rec = {"at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **{k: f.get(k, "") for k in ("form-name", "lang", "name", "email", "branch", "message")}}
            with open(LOCAL / "messages.jsonl", "a", encoding="utf-8") as fh: fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            return self.send_json(200, {"ok": True})
        if p.startswith("/admin/"):
            name = p.strip("/").split("/")[1]
            if name not in FILES: return self.send_html(404, "not found")
            text = parse_qs(raw).get("json", [""])[0]
            try: obj = json.loads(text)
            except ValueError as ex: return self.admin_page(name, "JSON inválido: %s" % ex, "bad", text)
            path = ROOT / "content" / (name + ".json"); old = path.read_text(encoding="utf-8")
            path.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            errs = validate()
            if errs:
                path.write_text(old, encoding="utf-8")
                return self.admin_page(name, "Não salvo. Erros de conteúdo:\n" + "\n".join(errs), "bad", text)
            r = build()
            return self.admin_page(name, "Salvo e gerado. " + r.stdout.strip() + r.stderr.strip(), "ok" if r.returncode == 0 else "bad")
        self.send_json(404, {"ok": False})

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--port", type=int, default=8765); ap.add_argument("--no-build", action="store_true"); a = ap.parse_args()
    if not a.no_build:
        r = build(); print(r.stdout.strip(), r.stderr.strip())
        if r.returncode: sys.exit(r.returncode)
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
    print("A Letter Home · http://127.0.0.1:%d/  (admin: /admin/)" % a.port); srv.serve_forever()
