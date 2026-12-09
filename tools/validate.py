#!/usr/bin/env python3
"""Integrity checks for content/*.json. Used by build.py, serve.py (admin save) and the tests."""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
LEVELS = {"doc", "strong", "trad"}; STATUS = {"draft", "placeholder", "tradition", "confirmed"}
TOKEN = re.compile(r"\[\[seal:(doc|strong|trad)(?::([a-z0-9]+))?\]\]")

def validate(data=None):
    d = data or {n: json.loads((ROOT / "content" / (n + ".json")).read_text(encoding="utf-8")) for n in ("site", "home", "seals", "sources", "people", "documents", "events", "pages", "illustrations", "cartas")}
    err = []; src = {s["id"] for s in d["sources"]}; ppl = {p["id"] for p in d["people"]}
    seals = {k: v for k, v in d["seals"].items() if not k.startswith("_")}
    def refs(where, ids):
        for i in ids:
            if i not in src: err.append("%s: unknown source %r" % (where, i))
        if not ids: err.append("%s: no source" % where)
    for s in d["sources"]:
        if s["status"] not in STATUS: err.append("source %s: bad status" % s["id"])
        for k in ("id", "title", "citation"):
            if not s.get(k): err.append("source %s: missing %s" % (s.get("id"), k))
    if len(src) != len(d["sources"]): err.append("duplicate source ids")
    for k, v in seals.items():
        if v["level"] not in LEVELS: err.append("seal %s: bad level" % k)
        if not v.get("en") or not v.get("pt"): err.append("seal %s: missing en/pt" % k)
        refs("seal " + k, v["sources"])
    for lang in ("en", "pt"):
        for key, txt in d["home"][lang].items():
            for lvl, sid in TOKEN.findall(txt):
                if sid not in seals: err.append("home.%s.%s: token for unknown seal %s" % (lang, key, sid))
                elif seals[sid]["level"] != lvl: err.append("home.%s.%s: token level %s != seal level %s (%s)" % (lang, key, lvl, seals[sid]["level"], sid))
    if set(d["home"]["en"]) != set(d["home"]["pt"]): err.append("home: en/pt keys differ: %s" % sorted(set(d["home"]["en"]) ^ set(d["home"]["pt"])))
    if set(d["pages"]["en"]) != set(d["pages"]["pt"]): err.append("pages: en/pt keys differ: %s" % sorted(set(d["pages"]["en"]) ^ set(d["pages"]["pt"])))
    if len(ppl) != len(d["people"]): err.append("duplicate person ids")
    for p in d["people"]:
        w = "person " + p["id"]
        if p.get("sex") not in ("M", "F"): err.append(w + ": sex must be M/F")
        for r in p.get("parents", []) + p.get("spouses", []):
            if r not in ppl: err.append("%s: unknown relative %s" % (w, r))
        for k in ("born", "died"):
            ev = p.get(k)
            if ev:
                if p["living"]: err.append(w + ": living person must not carry %s data" % k)
                if ev.get("seal") and ev["seal"] not in LEVELS: err.append(w + ": bad seal")
                if ev.get("sources"): refs(w + "." + k, ev["sources"])
                if ev.get("conflict"):
                    if not ev.get("readings") or len(ev["readings"]) < 2: err.append(w + ": conflict needs at least two readings")
                for i, r in enumerate(ev.get("readings") or []):
                    if r.get("seal") and r["seal"] not in LEVELS: err.append("%s.%s.reading%d: bad seal" % (w, k, i))
                    if not r.get("date"): err.append("%s.%s.reading%d: missing date" % (w, k, i))
                    refs("%s.%s.reading%d" % (w, k, i), r.get("sources") or [])
                if not ev.get("sources") and not ev.get("readings"): err.append(w + "." + k + ": no source")
        for i, f in enumerate(p.get("facts", [])):
            if f["seal"] not in LEVELS: err.append(w + ": bad fact seal")
            if not f.get("en") or not f.get("pt"): err.append("%s.fact%d: missing en/pt" % (w, i))
            refs("%s.fact%d" % (w, i), f["sources"])
        if p.get("photo") and not (ROOT / p["photo"]).exists(): err.append(w + ": photo missing " + p["photo"])
        for l in ("en", "pt"):
            if not p.get("summary", {}).get(l): err.append(w + ": summary." + l + " missing")
    for doc in d["documents"]:
        w = "document " + doc["id"]
        if doc["seal"] not in LEVELS: err.append(w + ": bad seal")
        if doc.get("seal_kind") not in (None, "secondary"): err.append(w + ": bad seal_kind")
        refs(w, doc["sources"])
        for i in doc["people"]:
            if i not in ppl: err.append("%s: unknown person %s" % (w, i))
        if doc.get("image") and not (ROOT / doc["image"]).exists(): err.append(w + ": image missing")
    for ev in d["events"]:
        w = "event " + ev["id"]
        if ev["seal"] not in LEVELS: err.append(w + ": bad seal")
        refs(w, ev["sources"])
        for i in ev["people"]:
            if i not in ppl: err.append("%s: unknown person %s" % (w, i))
    for k, il in d.get("illustrations", {}).items():
        if k.startswith("_"): continue
        w = "illustration " + k
        for key in ("image", "thumb"):
            if not (ROOT / il[key]).exists(): err.append("%s: %s missing" % (w, key))
        for key in ("alt", "caption", "credit"):
            if not il.get(key, {}).get("en") or not il.get(key, {}).get("pt"): err.append("%s: %s needs en/pt" % (w, key))
        if "imagin" not in il["credit"]["en"].lower() or "imagin" not in il["credit"]["pt"].lower(): err.append("RULE: %s credit must say it is an imagined scene" % w)
        if il["seal"] not in seals: err.append("%s: unknown seal" % w)
        for i in il.get("people", []):
            if i not in ppl: err.append("%s: unknown person %s" % (w, i))
    # ---- Cartas / Letters (content/cartas.json + content/cartas/*.md)
    ct = d["cartas"]; cfg = ct["config"]; cdir = ROOT / "content" / "cartas"
    if cfg["tradicao_cor"] not in ("purple", "blue"): err.append("cartas.config.tradicao_cor must be purple|blue")
    if cfg["capa_abjuracao"] not in ("reg13", "cena05"): err.append("cartas.config.capa_abjuracao must be reg13|cena05")
    if not isinstance(cfg["nav_separado"], bool): err.append("cartas.config.nav_separado must be true|false")
    if set(ct["ui"]["en"]) != set(ct["ui"]["pt"]): err.append("cartas.ui: en/pt keys differ: %s" % sorted(set(ct["ui"]["en"]) ^ set(ct["ui"]["pt"])))
    for k, im in ct["imagens"].items():
        if im.get("illustration"):
            if im["illustration"] not in d["illustrations"]: err.append("cartas image %s: unknown illustration" % k)
            continue
        if not (ROOT / im["src"]).exists(): err.append("cartas image %s: file missing" % k)
        if k != "mesa" and (not im["alt"].get("en") or not im["alt"].get("pt")): err.append("cartas image %s: alt en/pt needed" % k)
    if "imagin" not in ct["credito"]["ilustracao"]["en"].lower() or "imagin" not in ct["credito"]["ilustracao"]["pt"].lower(): err.append("RULE: illustration credit must say 'imagined scene'")
    cats = {c["id"] for c in ct["categorias"]}; slugs = sorted(p.name[:-6] for p in cdir.glob("*.pt.md")); feat = 0
    for slug in slugs:
        w = "carta " + slug
        if not (cdir / (slug + ".en.md")).exists(): err.append(w + ": missing .en.md"); continue
        for lang in ("pt", "en"):
            txt = (cdir / ("%s.%s.md" % (slug, lang))).read_text(encoding="utf-8")
            fm = re.match(r"\A---\n(.*?)\n---", txt, re.S)
            if not fm: err.append("%s.%s: front-matter missing" % (w, lang)); continue
            keys = dict(l.split(":", 1) for l in fm.group(1).split("\n") if ":" in l and not l.startswith("#"))
            need = ("titulo", "chamada", "data_texto") + (("categoria", "capa", "selo", "status", "ordem") if lang == "pt" else ())
            for k in need:
                if k not in keys: err.append("%s.%s: front-matter field %s missing" % (w, lang, k))
            if lang == "pt":
                if keys.get("categoria", "").strip() not in cats: err.append(w + ": unknown categoria")
                if keys.get("selo", "").strip() not in ("comprovado", "provavel", "tradicao", "lacuna"): err.append(w + ": bad selo")
                if keys.get("status", "").strip() not in ("publicado", "em-breve"): err.append(w + ": bad status")
                cap = keys.get("capa", "").strip().strip('"')
                capk = cfg[cap[7:]] if cap.startswith("config:") else cap
                if capk not in ct["imagens"]: err.append(w + ": unknown capa " + capk)
                if keys.get("destaque", "").strip() == "true": feat += 1
            body = txt.split("\n---", 1)[1] if "\n---" in txt else ""
            for par in re.split(r"\n\s*\n", body):
                toks = TOKEN.findall(re.sub(r"\[\[selo:", "[[seal:", par))
                if len(re.findall(r"\[\[seal?o?:", par)) > 3: err.append("%s.%s: too many seal tokens in a paragraph" % (w, lang))
                for lvl, sid in toks:
                    if not sid: continue
                    if sid not in seals: err.append("%s.%s: token for unknown seal %s" % (w, lang, sid))
                    elif seals[sid]["level"] != lvl: err.append("%s.%s: token level %s != seal level (%s)" % (w, lang, lvl, sid))
                if toks and not re.search(r"(?:\[\[seal:(?:doc|strong|trad)(?::[a-z0-9]+)?\]\])+\s*$", par): err.append("%s.%s: seal token must end the paragraph" % (w, lang))
    if feat > 1: err.append("cartas: more than one featured letter")
    # Rule from the project: the Alabama = Campinas bridge is 'strong', never 'doc'.
    if seals.get("petition", {}).get("level") != "strong": err.append("RULE: seal 'petition' (Alabama=Campinas bridge) must stay 'strong'")
    for p in d["people"]:
        for f in p.get("facts", []):
            if re.search(r"(Ponte|Bridge|Identity with Leonidas)", f["en"] + f["pt"]) and f["seal"] != "strong":
                err.append("RULE: bridge/identity fact of %s must be 'strong'" % p["id"])
    return err

if __name__ == "__main__":
    e = validate()
    print("\n".join(e) if e else "content OK")
    sys.exit(1 if e else 0)
