"""A Letter Home · tests (stdlib unittest).   python3 -m unittest discover -s tests -v"""
import json, re, subprocess, sys, time, unittest, urllib.request, urllib.error, socket, html.parser, xml.etree.ElementTree as ET
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; WWW = ROOT / "www"
sys.path.insert(0, str(ROOT / "tools")); from validate import validate

class Links(html.parser.HTMLParser):
    def __init__(self): super().__init__(); self.refs = []; self.robots = None; self.ids = set()
    def handle_starttag(self, tag, a):
        a = dict(a)
        if "id" in a: self.ids.add(a["id"])
        for k in ("href", "src"):
            if a.get(k) and not (tag == "link" and a.get("rel") in ("canonical", "alternate")) and not (tag == "use"): self.refs.append(a[k])
        if tag == "meta" and a.get("name") == "robots": self.robots = a.get("content")

def build():
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "build.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr

class T1Content(unittest.TestCase):
    def test_integrity(self): self.assertEqual(validate(), [])
    def test_bridge_is_strong_not_doc(self):
        seals = json.loads((ROOT / "content/seals.json").read_text()); self.assertEqual(seals["petition"]["level"], "strong")
    def test_placeholders_are_marked(self):
        for s in json.loads((ROOT / "content/sources.json").read_text()):
            if s["status"] == "placeholder": self.assertIn("PLACEHOLDER", s["citation"])
    def test_no_unproven_titles(self):
        for p in json.loads((ROOT / "content/people.json").read_text()): self.assertNotRegex(p["name"], r"^Dr\.?\s", p["id"])
    def test_photo_captions_sealed(self):
        h = (ROOT / "index.html").read_text(encoding="utf-8")
        for k, sid in (("cap.leonidas", "photo03"), ("cap.oval", "photo03"), ("cap.couple", "photo03"),
                       ("cap.family03", "photo03"), ("mini.p1", "photo03"), ("mini.p2", "photo03"),
                       ("cap.1924", "baby1924"), ("cap.workshop", "workshop")):
            self.assertRegex(h, r'data-i18n="%s"></span><em>.*data-seals="%s"' % (re.escape(k), sid), k)
        self.assertNotIn("legend__seals", h)
        self.assertIn("foot.know", h)

    def test_one_mark_per_home_paragraph(self):
        home = json.loads((ROOT / "content/home.json").read_text(encoding="utf-8"))
        tok = re.compile(r"\[\[seal:(doc|strong|trad):([a-z0-9]+)\]\]")
        for lang in ("en", "pt"):
            for k, v in home[lang].items():
                found = tok.findall(v)
                if not found: continue
                self.assertEqual(len(found), len(set(found)), k)  # no duplicates
                self.assertRegex(v, r"(?:\[\[seal:(?:doc|strong|trad):[a-z0-9]+\]\])+$", k)
    def test_living_people_private(self):
        for p in json.loads((ROOT / "content/people.json").read_text()):
            if p["living"]: self.assertFalse(p.get("born") or p.get("died"), p["id"])

class T2Build(unittest.TestCase):
    @classmethod
    def setUpClass(cls): build(); cls.pages = sorted(WWW.rglob("*.html"))
    def test_page_count_and_languages(self):
        en = [p for p in self.pages if not str(p.relative_to(WWW)).startswith("pt/") and p.name == "index.html" and p.parent != WWW]
        pt = [p for p in self.pages if str(p.relative_to(WWW)).startswith("pt/") and p.parent != WWW / "pt"]
        self.assertEqual(len(en), len(pt)); self.assertGreaterEqual(len(en), 20)
    def test_noindex_everywhere(self):
        site = json.loads((ROOT / "content/site.json").read_text())
        if not site["noindex"]: self.skipTest("launched")
        for p in self.pages:
            L = Links(); L.feed(p.read_text(encoding="utf-8")); self.assertIsNotNone(L.robots, p); self.assertIn("noindex", L.robots, p)
        self.assertIn("Disallow: /", (WWW / "robots.txt").read_text())
        self.assertIn("noindex", (WWW / "_headers").read_text())
    def test_internal_links_resolve(self):
        bad = []
        for p in self.pages:
            L = Links(); L.feed(p.read_text(encoding="utf-8"))
            for ref in L.refs:
                if re.match(r"^(https?:|mailto:|data:|#|javascript:)", ref): continue
                path = ref.split("#")[0].split("?")[0]
                if not path: continue
                t = (WWW / path.lstrip("/")).resolve() if path.startswith("/") else (p.parent / path).resolve()
                if t.is_dir(): t = t / "index.html"
                if not t.exists(): bad.append("%s -> %s" % (p.relative_to(WWW), ref))
        self.assertEqual(bad, [])
    def test_no_raw_tokens_and_seals_have_sources(self):
        for p in self.pages:
            s = p.read_text(encoding="utf-8"); self.assertNotIn("[[seal:", s, p)
            for m in re.finditer(r'<button type="button" class="src-mark[^>]*>', s):
                tag = m.group(0)
                self.assertTrue("data-src=\"src-" in tag or "data-seals=\"" in tag, (p, tag))
        # generated story: at most one source mark per paragraph
        for rel in ("the-story/index.html", "pt/the-story/index.html"):
            html = (WWW / rel).read_text(encoding="utf-8")
            for para in re.findall(r"<p\b[^>]*>(.*?)</p>", html, re.S):
                self.assertLessEqual(para.count("class=\"src-mark"), 1, rel)
    def test_sitemap(self):
        root = ET.parse(WWW / "sitemap.xml").getroot(); locs = [u[0].text for u in root]
        self.assertIn("https://aletterhomegen.com/pt/family-tree/", locs); self.assertEqual(len(locs), len(set(locs)))
    def test_generated_seals_link_sources(self):
        js = (ROOT / "js/content.js").read_text(encoding="utf-8")
        data = json.loads(re.search(r"window.ALH_SEALS = (\{.*?\});\n", js, re.S).group(1))
        for k, v in data.items(): self.assertTrue(v["src"], k); self.assertIn(v["level"], ("doc", "strong", "trad"))
    def test_gedcom(self):
        g = (WWW / "data/tree.ged").read_text(encoding="utf-8")
        self.assertTrue(g.startswith("0 HEAD") and g.rstrip().endswith("0 TRLR"))
        self.assertIn("1 NAME Living /Braym/", g); self.assertNotIn("Daniel", g)
    def test_home_routes(self):
        s = (WWW / "index.html").read_text(encoding="utf-8")
        for r in re.findall(r'data-route="([^"]+)"', s):
            self.assertTrue((WWW / r / "index.html").exists(), r); self.assertTrue((WWW / "pt" / r / "index.html").exists(), r)

class T3Server(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        s = socket.socket(); s.bind(("127.0.0.1", 0)); cls.port = s.getsockname()[1]; s.close()
        cls.msgs = ROOT / "data-local/messages.jsonl"; cls.before = cls.msgs.read_text() if cls.msgs.exists() else None
        cls.proc = subprocess.Popen([sys.executable, str(ROOT / "tools/serve.py"), "--port", str(cls.port)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        for _ in range(50):
            try: urllib.request.urlopen("http://127.0.0.1:%d/" % cls.port, timeout=1); break
            except Exception: time.sleep(.2)
    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate(); cls.proc.wait()
        if cls.before is None and cls.msgs.exists(): cls.msgs.unlink()
        elif cls.before is not None: cls.msgs.write_text(cls.before)
    def post(self, data):
        req = urllib.request.Request("http://127.0.0.1:%d/api/contact" % self.port, data=urllib.parse.urlencode(data).encode(), method="POST")
        try: return urllib.request.urlopen(req, timeout=5).status
        except urllib.error.HTTPError as e: return e.code
    def test_pages_served(self):
        for path in ("/", "/pt/family-tree/", "/ancestors/leonidas-bryan/", "/documents/", "/robots.txt", "/admin/"):
            self.assertEqual(urllib.request.urlopen("http://127.0.0.1:%d%s" % (self.port, path), timeout=5).status, 200, path)
    def test_contact(self):
        import urllib.parse
        ok = {"form-name": "contact", "name": "Teste", "email": "teste@example.com", "message": "Olá", "consent": "on"}
        self.assertEqual(self.post(ok), 200)
        self.assertEqual(self.post({**ok, "email": "nope"}), 400)
        self.assertEqual(self.post({**ok, "bot-field": "x"}), 400)
        self.assertEqual(self.post({k: v for k, v in ok.items() if k != "consent"}), 400)
        self.assertIn("teste@example.com", self.msgs.read_text())

class T4V13(unittest.TestCase):
    """v1.3: Rachel's round-2 corrections + imagined-scene illustration."""
    @classmethod
    def setUpClass(cls): build()
    def test_abjuration_age_is_36(self):
        txt = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "content").glob("*.json"))
        self.assertNotRegex(txt, r"\b33 (anos|years)")
        self.assertRegex(txt, r"36 (anos|years|, which)|age as 36")
        self.assertIn("trinta e seis", (ROOT / "content/sources.json").read_text(encoding="utf-8"))
    def test_pinheiro_not_witness_and_1887_homonym_unlinked(self):
        for src in json.loads((ROOT / "content/sources.json").read_text(encoding="utf-8")):
            if src["id"] == "src-abjuration-1876": self.assertNotIn("Pinheiro", json.dumps(src, ensure_ascii=False))
        site = "".join(p.read_text(encoding="utf-8") for p in WWW.rglob("*.html"))
        self.assertNotIn("Pinheiro", site); self.assertNotIn("1878", site)
    def test_illustration_present_credited_and_not_a_photo(self):
        il = json.loads((ROOT / "content/illustrations.json").read_text(encoding="utf-8"))["moinho"]
        self.assertTrue((ROOT / il["image"]).stat().st_size < 400_000)
        for lang, pre, credit in (("en", "", "Illustration \u2014 imagined scene"), ("pt", "pt/", "Ilustra\u00e7\u00e3o \u2014 cena imaginada")):
            for route in ("the-story", "ancestors/leonidas-bryan", "ancestors/guilherme-bryan-1877"):
                h = (WWW / (pre + route) / "index.html").read_text(encoding="utf-8")
                fig = re.search(r'<figure class="illus">.*?</figure>', h, re.S)
                self.assertTrue(fig, route); fig = fig.group(0)
                self.assertIn(credit, fig); self.assertIn(il["alt"][lang].replace("\u2014", "\u2014"), fig.replace("&#x27;", "'"))
                self.assertEqual(fig.count("<button"), 1)
                self.assertIn("src-mark--trad", fig)
    def test_galvao_not_added_as_fact(self):
        self.assertNotIn("Galv\u00e3o", "".join(p.read_text(encoding="utf-8") for p in (ROOT / "content").glob("people.json")))

class T5Cartas(unittest.TestCase):
    """Cartas / Letters section (Natasha's proposal, defaults pending Daniel's confirmation)."""
    @classmethod
    def setUpClass(cls):
        build(); sys.path.insert(0, str(ROOT / "tools")); import importlib, build as B; cls.B = importlib.reload(B)
    def page(self, p): return (WWW / p / "index.html").read_text(encoding="utf-8")
    def test_pages_exist_pt_en(self):
        for pre in ("", "pt/"):
            self.assertIn("cartas--trad-purple", self.page(pre + "letters"))
            for slug in ("o-inventor-e-o-moinho", "a-guerra-e-o-mar", "27-de-junho-de-1876", "fotos-que-voltaram-a-vida"):
                self.assertTrue((WWW / pre / "letters" / slug / "index.html").exists(), pre + slug)
            self.assertFalse((WWW / pre / "letters" / "a-carta-para-casa").exists())   # "em breve": card only, no page
    def test_default_1_trad_seal_is_purple(self):
        css = (ROOT / "css/cartas.css").read_text(encoding="utf-8")
        self.assertRegex(css, r"\.selo--trad\{color:#4a2a52;border-color:#5d3866")
        self.assertIn("selo--trad", self.page("pt/letters/o-inventor-e-o-moinho"))
        self.assertEqual(json.loads((ROOT / "content/cartas.json").read_text(encoding="utf-8"))["config"]["tradicao_cor"], "purple")
    def test_default_2_abjuration_card_uses_register_photo_not_scene05(self):
        card = re.search(r'<a class="card"[^>]*27-de-junho-de-1876.*?</a>', self.page("pt/letters"), re.S).group(0)
        self.assertIn("abjuracao-1876-reg13.webp", card); self.assertNotIn("cena05", card)
        self.assertTrue((ROOT / "assets/img/cartas/abjuracao-1876-reg13.webp").exists())
        hero = self.page("pt/letters/27-de-junho-de-1876"); self.assertIn("abjuracao-1876-reg13.webp", hero); self.assertNotIn("cena05", hero)
    def test_default_3_own_nav_item_separate_from_family_stories(self):
        for p in ("index.html", "the-story/index.html", "pt/the-story/index.html"):
            h = (WWW / p).read_text(encoding="utf-8"); top = re.search(r'<nav class="top__nav".*?</nav>', h, re.S).group(0)
            self.assertIn("letters/", top, p); self.assertNotIn("family-stories", top)
            self.assertRegex(h, r'href="[^"]*letters/"[^>]*>(Letters|Cartas)<')
        self.assertIn("family-stories", self.page("pt/family-stories") and (WWW / "pt/family-stories/index.html").read_text(encoding="utf-8"))
    def test_default_4_letter_date_is_front_matter_and_confirmed(self):
        md = (ROOT / "content/cartas/o-inventor-e-o-moinho.pt.md").read_text(encoding="utf-8")
        self.assertRegex(md, r'data_texto: "9 de dezembro de 2026"'); self.assertIn("data_provisoria: false", md)   # Daniel confirmed the publication date, 9 Dec 2026
        self.assertNotIn("Dezembro de 2026", (ROOT / "tools/build.py").read_text(encoding="utf-8"))
        self.assertIn("9 de dezembro de 2026", self.page("pt/letters/o-inventor-e-o-moinho")); self.assertIn("December 9, 2026", self.page("letters/o-inventor-e-o-moinho"))
    def test_flipping_each_default_is_one_config_value(self):
        B = self.B; old = dict(B.CCFG)
        try:
            B.CCFG["tradicao_cor"] = "blue"; self.assertIn("cartas--trad-blue", B.cartas_main("pt", 2, "", "letters"))
            B.CCFG["capa_abjuracao"] = "cena05"; self.assertIn("cena05_principal", B.p_cartas_list("pt", 2)); self.assertNotIn("reg13", B.p_cartas_list("pt", 2))
            B.CCFG["nav_separado"] = False
            top = re.search(r'<nav class="top__nav".*?</nav>', B.layout("pt", "the-story", 2, "t", "l", "b"), re.S).group(0); self.assertNotIn("letters/", top)
            self.assertIn('class="drawer__sub"', B.layout("pt", "the-story", 2, "t", "l", "b"))
        finally: B.CCFG.clear(); B.CCFG.update(old)
    def test_seals_discreet_and_illustrations_labelled(self):
        for pre, credit in (("pt/", "Ilustração — cena imaginada"), ("", "Illustration — imagined scene")):
            for slug in ("o-inventor-e-o-moinho", "a-guerra-e-o-mar", "27-de-junho-de-1876", "fotos-que-voltaram-a-vida"):
                h = self.page(pre + "letters/" + slug)
                for par in re.findall(r"<p[ >].*?</p>", h, re.S): self.assertLessEqual(par.count("<button"), 1, slug)
                self.assertIn("credit-badge", h)
            mo = self.page(pre + "letters/o-inventor-e-o-moinho"); self.assertIn(credit, mo)
            self.assertIn(credit, self.page(pre + "letters"))
    def test_no_unconfirmed_claims(self):
        site = "".join(p.read_text(encoding="utf-8") for p in (WWW / "pt/letters").rglob("*.html")) + "".join(p.read_text(encoding="utf-8") for p in (WWW / "letters").rglob("*.html"))
        self.assertNotIn("Mac Donnel", site); self.assertNotRegex(site, r"33 (anos|years)"); self.assertNotIn("Pinheiro", site)
        self.assertNotIn("Alabama = Campinas é fato", site)
    def test_sitemap_has_letters_and_noindex(self):
        sm = (WWW / "sitemap.xml").read_text(encoding="utf-8"); self.assertIn("/pt/letters/o-inventor-e-o-moinho/", sm)
        self.assertIn('name="robots" content="noindex', self.page("pt/letters/o-inventor-e-o-moinho"))
    def test_filters_and_counts(self):
        h = self.page("pt/letters"); self.assertIn('data-filter="videos"', h); self.assertRegex(h, r'data-filter="all"[^>]*>Todas <span class="n">10</span>')
        self.assertRegex(h, r'data-filter="podcasts"[^>]*>Podcasts <span class="n">3</span>')

class T10Podcasts(unittest.TestCase):
    """Podcast series inside Cartas: 'Além de Americana', episodes 1 and 2 (Daniel, 10-11/12/2026)."""
    @classmethod
    def setUpClass(cls): build()
    def rd(self, p): return (WWW / p).read_text(encoding="utf-8")
    def test_episode_page_pt_en(self):
        for pre, title, date in (("pt/", "O porto esquecido: Iguape e os americanos de 1867", "10 de dezembro de 2026"), ("", "The forgotten port: Iguape and the Americans of 1867", "December 10, 2026")):
            h = self.rd(pre + "letters/alem-de-americana-ep1/index.html")
            self.assertIn(title, h); self.assertIn(date, h)
            self.assertIn('class="ytlite" data-yt="9PatSLs5A3U"', h)
            self.assertIn('data-list="PLH64AxNt5FJ8"', h)
            self.assertIn("https://www.youtube.com/playlist?list=PLH64AxNt5FJ8", h)
            self.assertIn("https://youtu.be/9PatSLs5A3U", h)
            self.assertIn("https://muse.ai/podcasts/feed/1113062218552061/79c4ecb7-9fe0-4493-882b-6aa6f0410df6", h)
            self.assertNotRegex(h, r"<iframe[^>]+youtube")
            self.assertIn('name="robots" content="noindex', h)
            self.assertIn("alem-de-americana-ep1-capa-960.webp", h)
    def test_episode2_page_pt_en(self):
        for pre, title, date in (("pt/", "Os trilhos do café: ferrovias e companhias americanas no interior paulista", "11 de dezembro de 2026"), ("", "The coffee rails: railways and American companies in the São Paulo interior", "December 11, 2026")):
            h = self.rd(pre + "letters/alem-de-americana-ep2/index.html")
            self.assertIn(title, h); self.assertIn(date, h)
            self.assertIn('class="ytlite" data-yt="pltpfoZqS38"', h)
            self.assertIn('data-list="PLH64AxNt5FJ8"', h)
            self.assertIn("https://www.youtube.com/playlist?list=PLH64AxNt5FJ8", h)
            self.assertIn("https://youtu.be/pltpfoZqS38", h)
            self.assertIn("https://muse.ai/podcasts/feed/1113062218552061/79c4ecb7-9fe0-4493-882b-6aa6f0410df6", h)
            self.assertNotRegex(h, r"<iframe[^>]+youtube")
            self.assertIn('name="robots" content="noindex', h)
            self.assertIn("alem-de-americana-ep2-capa-960.webp", h)
    def test_filter_and_card(self):
        for pre, go in (("pt/", "Ouvir o episódio"), ("", "Listen to the episode")):
            h = self.rd(pre + "letters/index.html")
            self.assertRegex(h, r'data-filter="podcasts"[^>]*>Podcasts <span class="n">3</span>')
            card = re.search(r'<a class="card"[^>]*data-cat="podcasts".*?</a>', h, re.S).group(0)
            self.assertIn("letters/alem-de-americana-ep1/", card)
            self.assertIn(go, card)
            self.assertIn('<span class="play"', card)
    def test_playlist_player_is_lite(self):
        js = (ROOT / "js/ytlite.js").read_text(encoding="utf-8")
        self.assertIn("videoseries?list=", js)
        self.assertIn("youtube-nocookie.com/embed/", js)

class T6Documentary(unittest.TestCase):
    """Lite YouTube player (click-to-load), documentary letter, home documentary block."""
    @classmethod
    def setUpClass(cls): build()
    def rd(self, p): return (WWW / p).read_text(encoding="utf-8")
    def test_no_youtube_iframe_before_click_and_local_poster(self):
        for p in ("index.html", "pt/letters/o-documentario/index.html", "letters/o-documentario/index.html"):
            h = self.rd(p)
            self.assertNotRegex(h, r"<iframe[^>]+youtube", p)
            self.assertIn('class="ytlite" data-yt="zESyb6nIaMU"', h, p)
            self.assertIn('assets/img/video/documentario-capa-960.webp', h, p)
            self.assertNotIn("i.ytimg.com", h, p)
            self.assertIn("<noscript>", h, p); self.assertIn("https://youtu.be/zESyb6nIaMU", h, p)
            self.assertRegex(h, r'<button type="button" class="ytlite__btn" [^>]*aria-label="[^"]+"', p)
            self.assertIn("js/ytlite.js", h, p)
        js = (ROOT / "js/ytlite.js").read_text(encoding="utf-8")
        self.assertIn("https://www.youtube-nocookie.com/embed/", js); self.assertIn("autoplay=1", js)
    def test_documentary_letter_pt_en_dated_and_near_top(self):
        for pre, date in (("pt/", "9 de dezembro de 2026"), ("", "December 9, 2026")):
            h = self.rd(pre + "letters/o-documentario/index.html")
            self.assertIn(date, h); self.assertIn("From Tarboro to Campinas: The Genealogical History of the Bryan Family in Brazil", h)
            self.assertIn('name="robots" content="noindex', h)
        lst = self.rd("pt/letters/index.html")
        cards = re.findall(r'data-cat="([^"]+)"', lst)
        self.assertEqual(cards[0], "historias")           # featured stays "O inventor e o moinho"
        self.assertIn("letters/o-documentario/", lst)
        first_grid = lst[lst.index('id="cgrid"'):]
        self.assertIn("o-documentario", re.search(r'href="[^"]+"', first_grid).group(0))
    def test_home_block_pt_en_strings(self):
        home = json.loads((ROOT / "content/home.json").read_text(encoding="utf-8"))
        for l in ("en", "pt"):
            for k in ("doc.kicker", "doc.title", "doc.text", "doc.letter", "doc.youtube", "doc.play", "doc.noscript", "doc.alt"): self.assertTrue(home[l].get(k), l + k)
        self.assertIn('id="documentary"', self.rd("index.html"))
    def test_seal_levels_in_documentary_letter(self):
        h = self.rd("pt/letters/o-documentario/index.html")
        for par in re.findall(r"<p[ >].*?</p>", h, re.S): self.assertLessEqual(par.count("<button"), 1)

import urllib.parse  # noqa
if __name__ == "__main__": unittest.main()


class T7Cunhados(unittest.TestCase):
    """New letter "Três cunhados e uma guerra" + Rachel's site corrections (doc-csr-1862 secondary, no "Mac Dome")."""
    @classmethod
    def setUpClass(cls): build()
    def rd(self, p): return (WWW / p).read_text(encoding="utf-8")
    def art(self, h):
        return h[h.index('<article class="article">'):h.index("</article>")]
    def test_letter_pt_en(self):
        for pre, title, date in (("pt/", "Três cunhados e uma guerra", "9 de dezembro de 2026"), ("", "Three Brothers-in-Law and a War", "December 9, 2026")):
            h = self.rd(pre + "letters/tres-cunhados-e-uma-guerra/index.html")
            self.assertIn(title, h); self.assertIn(date, h)
            self.assertIn('name="robots" content="noindex', h)
            self.assertIn("casamento-nicholson-capa.webp", h)
            self.assertIn("letter-hero--documento-civil", h)
            self.assertNotIn("/workspace", h); self.assertNotIn("drive.google.com", h)
            self.assertNotRegex(h, "[✅🔵🟣⚪]")
            self.assertNotIn("[[seal", h)
    def test_one_seal_per_paragraph_and_inline_markup(self):
        for pre in ("pt/", ""):
            a = self.art(self.rd(pre + "letters/tres-cunhados-e-uma-guerra/index.html"))
            for par in re.findall(r"<p[^>]*>(.*?)</p>", a, flags=re.S):
                self.assertLessEqual(par.count('class="src-mark'), 1, par[:80])
            self.assertIn("<strong>Leonidas, 20 anos, lavrador</strong>" if pre else "<strong>", a)
            self.assertIn("<em>", a)
            marks = re.findall(r'class="src-mark src-mark--(\w+)"', a)
            self.assertEqual(marks.count("doc"), 27); self.assertEqual(marks.count("strong"), 9); self.assertEqual(marks.count("trad"), 0)
    def test_document_figures_labelled(self):
        for pre, obit in (("pt/", "recorte de jornal, título e data a identificar"), ("", "newspaper clipping, title and date to be identified")):
            a = self.art(self.rd(pre + "letters/tres-cunhados-e-uma-guerra/index.html"))
            figs = re.findall(r'<figure class="docfig.*?</figure>', a, flags=re.S)
            self.assertEqual(len(figs), 5)
            for f in figs: self.assertIn("docfig__credit", f)
            self.assertIn("censo-1860-perote-bryan-hill.webp", figs[0])
            self.assertIn("casamento-nicholson-bryan-bullock-1870-p47.webp", figs[1])
            self.assertIn("jornal-savannah-morning-news-1902-carraker.webp", figs[4])
            self.assertIn(obit, figs[2])
            for img in ("obituario-margaret-nicholson-completo.webp", "obituario-margaret-nicholson-nota-curta.webp"):
                self.assertIn(img, a); self.assertTrue((WWW / "assets/img/cartas" / img).exists())
    def test_sources_box_lists_f1_to_f30(self):
        boxes = {}
        for pre in ("pt/", ""):
            h = self.rd(pre + "letters/tres-cunhados-e-uma-guerra/index.html")
            box = h[h.index('<section class="sources"'):]
            nums = re.findall(r"\[F(\d+)\]", box)
            self.assertEqual(nums, [str(n) for n in range(1, 31)])   # F1–F30, no gap (renumbered by Rachel, 9/12/2026)
            boxes[pre] = nums
            self.assertIn('class="src-plain"', box)
            self.assertRegex(box, r'<a href="https://archive.org/details/wpafilesbullock01"')
    def test_listing_card(self):
        for pre, title in (("pt/", "Três cunhados e uma guerra"), ("", "Three Brothers-in-Law and a War")):
            h = self.rd(pre + "letters/index.html")
            self.assertIn("tres-cunhados-e-uma-guerra/", h); self.assertIn(title, h)
    def test_no_mac_dome_anywhere(self):
        for p in WWW.rglob("*.html"):
            self.assertNotRegex(p.read_text(encoding="utf-8"), r"\bDome\b", str(p))
        for pre in ("pt/", ""):
            self.assertRegex(self.rd(pre + "letters/27-de-junho-de-1876/index.html"), r"Mac Donnah")
    def test_csr_card_is_secondary_source(self):
        for pre, lab, title in (("pt/", "Fonte secundária", "Ficha compilada (pesquisa posterior), 1862–1863"), ("", "Secondary source", "Compiled card (later research), 1862–1863")):
            h = self.rd(pre + "documents/index.html")
            card = re.search(r'<article class="dcard"[^>]*id="doc-csr-1862">.*?</article>', h, flags=re.S).group(0)
            self.assertIn('data-level="secondary"', card)
            self.assertIn(lab, card); self.assertIn(title, card)
            self.assertNotIn("src-mark", card)
    def test_new_section_and_savannah_source(self):
        for pre, sec in (("pt/", "O que veio depois"), ("", "What came after")):
            a = self.art(self.rd(pre + "letters/tres-cunhados-e-uma-guerra/index.html"))
            self.assertIn("<h2>%s</h2>" % sec, a)
            self.assertIn('href="https://gahistoricnewspapers.galileo.usg.edu/lccn/sn89053684/1902-04-01/ed-1/seq-5/"', a)
        for pre in ("pt/", ""):
            h = self.rd(pre + "documents/index.html")
            verso = re.search(r'<article class="dcard"[^>]*id="doc-csr-1862-verso">.*?</article>', h, flags=re.S).group(0)
            self.assertIn('data-level="doc"', verso)


class T8ContactSocial(unittest.TestCase):
    """Contact email + social links (Daniel, 9/12/2026): footer everywhere with a compact email and one "X / Redes" menu; no box above the forms."""
    MAIL = "mailto:daniel.braym@gmail.com"
    X = '<a href="https://x.com/_aletterhome" rel="noopener">@_aletterhome</a>'
    IG = '<a href="https://www.instagram.com/_aletterhome/" rel="noopener">@_aletterhome</a>'
    def rd(self, p): return (WWW / p).read_text(encoding="utf-8")
    def pages(self):
        return [p for p in WWW.rglob("*.html") if p.name != "404.html" and "pt/index.html" != str(p.relative_to(WWW))]
    def test_footer_everywhere(self):
        for p in self.pages():
            h = p.read_text(encoding="utf-8")
            foot = re.search(r"<footer.*?</footer>", h, flags=re.S)
            self.assertIsNotNone(foot, str(p))
            f = foot.group(0)
            self.assertIn(self.MAIL, f, str(p)); self.assertIn(self.X, f, str(p)); self.assertIn(self.IG, f, str(p))
            self.assertIn('<span class="soc__net">Facebook</span> <span class="soc__plain">A Letter Home</span>', f, str(p))
            self.assertNotIn("facebook.com", f, str(p))
    def test_footer_social_is_one_details_menu(self):
        for p in self.pages():
            f = re.search(r"<footer.*?</footer>", p.read_text(encoding="utf-8"), flags=re.S).group(0)
            self.assertEqual(f.count('<details class="socmenu">'), 1, str(p))
            self.assertNotIn("foot__soc-list", f, str(p))
            self.assertIn("js/socmenu.js", p.read_text(encoding="utf-8"), str(p))
        self.assertIn('<span>X / Redes</span>', self.rd("pt/contact/index.html"))
        self.assertIn('<span>X / Social</span>', self.rd("contact/index.html"))
        self.assertIn('data-i18n="foot.social">X / Social</span>', self.rd("index.html"))
    def test_no_contact_box_above_forms(self):
        for pre in ("pt/", ""):
            for route in ("contact", "services"):
                main = re.search(r"<main.*?</main>", self.rd(pre + route + "/index.html"), flags=re.S).group(0)
                self.assertNotIn("contact-direct", main)
                self.assertNotIn("socmenu", main)
    def test_no_contact_placeholders_left(self):
        for p in WWW.rglob("*.html"):
            h = p.read_text(encoding="utf-8")
            self.assertNotIn("PLACEHOLDER@aletterhomegen", h, str(p))
            self.assertNotIn("X / redes", h, str(p)); self.assertNotIn("X / social", h, str(p))
            self.assertNotIn('href="#"', h, str(p))
    def test_footer_labels_pt_en(self):
        self.assertIn('<span class="soc__net">E-mail</span>', self.rd("pt/contact/index.html"))
        self.assertIn('data-i18n="foot.email">Email</span>', self.rd("index.html"))

class T9AppsScriptForm(unittest.TestCase):
    """Forms post natively to Daniel's Apps Script Web App and redirect to the site's thank-you pages."""
    BASE = "https://danielbraym.github.io/a-letter-home/"
    def rd(self, p): return (WWW / p).read_text(encoding="utf-8")
    def forms(self):
        out = {}
        for pre in ("pt/", ""):
            for route in ("contact", "services", "are-you-a-bryan"):
                h = self.rd(pre + route + "/index.html")
                out[pre + route] = re.search(r'<form class="cform".*?</form>', h, flags=re.S).group(0)
        return out
    def test_action_and_hidden_fields(self):
        for k, f in self.forms().items():
            self.assertIn('method="POST" action="https://script.google.com/macros/s/AKfycbwgMgayIf1AtDcFWgJdlWP-5GZfHAmR93WssUEku45g_ZHaZVf_rk7B2YQe_CgU_UP-Fw/exec"', f, k)
            self.assertIn('name="_honey"', f, k)
            subj = "A Letter Home: nova mensagem do site" if k.startswith("pt/") else "A Letter Home: new message from the site"
            self.assertIn('<input type="hidden" name="_subject" value="%s">' % subj, f, k)
            nxt = "pt/obrigado/" if k.startswith("pt/") else "thank-you/"
            self.assertRegex(f, r'<input type="hidden" name="_next" value="https://[^"]+/%s">' % re.escape(nxt), k)
            for fld in ('name="name"', 'name="email"', 'name="message"'): self.assertIn(fld, f, k)
            self.assertNotIn("_template", f, k)   # FormSubmit-only field, dropped with the Apps Script endpoint
    def test_no_js_interception_or_mailto_fallback(self):
        self.assertNotIn("cform", (ROOT / "js" / "pages.js").read_text(encoding="utf-8"))
        for k, f in self.forms().items():
            self.assertNotIn("data-mailto", f, k); self.assertNotIn("cform__fail", f, k); self.assertNotIn("noscript", f, k)
    def test_thank_you_pages(self):
        for p, title, other in (("thank-you/index.html", "Thank you", "pt/obrigado/"), ("pt/obrigado/index.html", "Obrigado", "thank-you/")):
            h = self.rd(p)
            self.assertIn("<h1 class=\"page__title\">%s</h1>" % title, h)
            self.assertIn('name="robots" content="noindex', h)
            self.assertIn(other + '"', h)
