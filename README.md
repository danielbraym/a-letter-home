# A Letter Home · home front-end v2 (front-end only, not published)

Static parallax home for **aletterhomegen.com**. No build step, no backend: open `index.html`
(or serve the folder: `python3 -m http.server 8765` → http://localhost:8765).

## Structure
- `index.html`: the 7 scenes (I Opening · II North Carolina · III Alabama & the War · IV The Crossing · V Campinas 1876 · V½ bridge "The workshop, 1909" (not in the rail) · VI From Bryan to Braym · VII Closing), header, chapter rail, drawer menu with all 9 sections, seal popover, Leonildo mini card.
- `css/v2.css`: v2 overrides on top of `style.css` (second beats, scene 6 print, seals hit area, contrast, mobile framing).
- `css/style.css`: all styles (paper/letter look, wax seals, parallax layers, mobile ≤900px, `prefers-reduced-motion`).
- `js/content.js`: **all copy, EN + PT** (from `home-storytelling-v1.1.md`, validated by Rachel) and the "How do we know this?" texts (`ALH_SEALS`, sources are placeholders for Rachel).
  Seals inside text: `[[seal:doc|strong|trad:id]]` → 🟢 documented / 🔵 strong evidence / 🟣 family tradition.
- `js/main.js`: language toggle (EN default, `?lang=pt`, remembered), parallax (`--p` scene progress), envelope opening, ship route, Bryan → Bryam → Brayn → Braym morph (order validated by Rachel, v1.1), popover, drawer.
- `assets/img/cenas/`: Natasha's scene art (web size) + `manifest.js` (generated).
- `assets/img/placeholders/`: SVG stand-ins used when a scene has no art (`tools/make_placeholders.py`).
- `assets/img/fotos/`: restored photos ("restauração artística"), shown as photo cards only in scenes without art.
- `assets/fonts/`: self-hosted OFL fonts (Cormorant, EB Garamond, Pinyon Script, IM Fell SC, Special Elite).
- `previews/`: screenshots (v1 and `v2_*`). `python3 tools/shots.py [port] [chrome]` re-shoots them and reports console errors/4xx (serve the folder first).
- All section links are `#` placeholders.

## Swapping / adding scene images
1. Put files in `/workspace/genealogia-bryan/site/cenas/` named `cenaNN_fundo.jpg`, `cenaNN_meio.png`, `cenaNN_figura.png`, `cenaNN_principal.jpg` (NN = 01..07).
2. Run `python3 tools/sync-cenas.py` → WebP at 828/1280/1920 px (`<key>-<w>.webp`, served with `srcset`) into `assets/img/cenas/` and rewrites `manifest.js`.
   A corrupt file prints a WARNING; if `_work/LNN_<layer>.png` exists it is used instead (same colour grade as Natasha's `final.py`); otherwise the script exits 1.
   Layers that exist only in `_work/` (today: cena04_meio, cena05_figura, cena06_meio, cena06_figura) are picked up from there.
3. Reload. Rules per scene: if a `figura` OR `meio` exists → layers `fundo` (slow) + `meio` + `figura` (fast), always 100% opaque and unscaled;
   if not → `principal` is used as the single back layer. A scene with any art hides its placeholder SVGs and stand-in photo cards and shows the credit "composição artística".
   Framing per scene: CSS var `--op` (object-position) in `style.css`, e.g. `#s3{--op:62% 40%}`.

## v3 (01/12/2026)
- **Opening (`#s1.scene--open`)**: 3 full frames from `cenas/abertura/` (`abertura_01_mesa` cold table → `abertura_02_escrevendo` the light comes on and the narrator writes → `abertura_03_jornal` newspapers), pinned ~280vh, scroll-driven crossfades (`--f2`, `--f3`), slow Ken Burns (scale 1→1.08) + soft parallax, light gold dust (CSS, `mix-blend-mode:screen`). Title, then Rachel's letter (🔵 `petition`) on the wall side; the letter leaves before frame 3 so the newspapers show.
  Frames are WebP 828/1280/1920 via `tools/sync-cenas.py` (it now also reads `cenas/abertura/`; sources were already ≥1920px, so no upscale was needed; the LANCZOS+unsharp fallback only kicks in below 1920px).
- **Transitions (`css/v3.css`, `TX` table in `js/main.js`)**: on desktop each scene overlaps the previous by 50vh (`margin-top:-50vh`; own pinned time is preserved). While the next scene rises, its layers arrive at different depths (`--ein`: fundo lags, meio, figura leads), and 3–6 graphic pieces of the next scene (newspaper sheets, letters, service card, registry page, route map, restored photos, wax seals, a light wipe) fly in faster and fade as it settles. The outgoing scene's text lifts, its figura sinks (`--xout`) and a vignette closes. Phones: 3 pieces, no overlap. Reduced motion: no pieces, no movement; the opening only crossfades.
  Edit the pieces in `TX` (`[type, left vw, top vh, width vw, lead speed, rotation]`).

## Backend v1 (1/12/2026) — site estático gerado, custo zero

**Arquitetura:** conteúdo em JSON versionado (`content/`) → gerador em Python puro (`tools/build.py`, sem dependências) → site estático em `www/` (pronto para qualquer host estático grátis). Nada foi publicado.

| Arquivo | O que guarda |
|---|---|
| `content/home.json` | textos da home EN/PT (migrados do antigo `js/content.js`) |
| `content/seals.json` | selos da home (`ALH_SEALS`): nível doc/strong/trad + ids de fontes |
| `content/sources.json` | fontes: citação, repositório, URL, status `placeholder`/`draft`/`tradition`/`confirmed` |
| `content/people.json` | pessoas: pais, cônjuges, nascimento/morte com selo e fontes, fatos EN/PT, foto |
| `content/documents.json` | documentos: data, tipo, selo, fontes, pessoas, imagem |
| `content/events.json` | linha do tempo: data, lugar, selo, fontes, pessoas |
| `content/pages.json` | textos fixos das páginas internas EN/PT |
| `content/site.json` | domínio, `noindex` (true até o lançamento), e-mail e endpoint do formulário |

`js/content.js` e `js/sources.js` são **gerados**; não editar à mão.

**Rodar local:**
```
python3 tools/serve.py          # gera o site e abre em http://127.0.0.1:8765/  (admin local: /admin/)
python3 tools/build.py          # só gera www/
python3 tools/validate.py       # checa o conteúdo
python3 -m unittest discover -s tests -v
```

**Páginas geradas (EN em `/<rota>/`, PT em `/pt/<rota>/`):** the-story, family-tree, ancestors (+ 1 página por pessoa), documents (filtro por selo + registro dos selos + lista de fontes), timeline, family-stories, are-you-a-bryan, services, about, contact. Também `data/tree.ged` (GEDCOM 5.5.1, sem dados de vivos), `data/tree.json`, `sitemap.xml`, `robots.txt` (Disallow enquanto `noindex`), `_headers` (X-Robots-Tag noindex), `404.html`.

**Formulário (desde 9/12/2026):** os formulários de Contato, Serviços e "Você é um Bryan?" são enviados por POST nativo para o FormSubmit (`https://formsubmit.co/daniel.braym@gmail.com`), que entrega em `content/site.json → contact_email`. Campos ocultos: `_subject`, `_template=table`, `_next` (página de agradecimento do site: `/thank-you/` EN, `/pt/obrigado/` PT, URL absoluta com o sub-caminho) e o honeypot `_honey`. O reCAPTCHA do FormSubmit fica ligado (padrão). O `js/pages.js` não intercepta mais o envio. O endereço precisa ser ativado uma vez pelo link do e-mail de ativação do FormSubmit.

**Fontes da Rachel:** quando `genealogia-bryan/site/fontes-selos-v1.md` existir, atualizar `content/sources.json` (trocar `status` para `confirmed` e a `citation`). O build avisa quantas fontes ainda são placeholder/rascunho. Regra testada: o selo da ponte Alabama = Campinas (`petition`) precisa continuar `strong`.

**Imagens de documentos:** `python3 tools/import_docs.py <scan.jpg> <slug>`.

## v1.3 (3 Dec 2026) — candidate, local only
- New illustration "Leonidas ensina Guilherme a consertar o moinho" (`content/illustrations.json`, `assets/img/ilustracoes/`), shown on the chapter V of The Story and on the Leonidas and Guilherme pages, always with the credit "Ilustração — cena imaginada" and a single discreet tradition seal.
- Rachel's round 2: abjuration age is 36 (born 28/6/1839–27/6/1840), no longer 33. Pinheiro (margin annotation, 1881), the 1887 baptisms and Antonio Galvão de Campos Bueno (hypothesis only) are NOT in the site text.
- `tools/shots_v13.py` takes the previews. Nothing was published or deployed.

## GitHub Pages (Dec 2026)
- Live (pre-launch, `noindex`): https://danielbraym.github.io/a-letter-home/ — deployed by `.github/workflows/pages.yml` on every push to `main` (validate → tests → build → sub-path crawl → Pages).
- `ALH_BASE_URL=https://danielbraym.github.io/a-letter-home python3 tools/build.py` sets canonical/sitemap/404 for the sub-path; without it the build uses `content/site.json` `base_url` (custom domain). `python3 tools/check_subpath.py` crawls `www/` under `/a-letter-home/`.
- Contact form: sent by FormSubmit to daniel.braym@gmail.com (activation by Daniel pending). Not used on Pages: `_headers`, `netlify.toml`, `functions/`. Search engines are told to stay away (`robots.txt` Disallow + noindex meta) until launch.

## Cartas / Letters (Dec 2026, branch `cartas`, NOT published)
- New section at `/letters/` (EN "Letters") and `/pt/letters/` (PT "Cartas"), from Natasha's proposal (`genealogia-bryan/site/proposta-cartas/`). Own item in the top bar and menu.
- One letter = two Markdown files with front-matter: `content/cartas/<slug>.pt.md` (+ `<slug>.en.md`). Fields: `titulo, chamada, subtitulo, categoria (historias|videos|fotos-restauradas|achados), data_texto, data_provisoria, leitura, capa, destaque, status (publicado|em-breve), ordem, selo, selo_nota, video (YouTube/Vimeo link), video_capa`. Body: paragraphs, `> pull quote`, `[[seal:level:id]]` at the end of a paragraph (the site's discreet dot, one per paragraph), and a `:::fontes` block (`level | text | note` per line).
- `content/cartas.json`: categories, cover images (`imagens`), credits, UI strings and `config` with the four defaults pending Daniel — flip with one value each:
  `tradicao_cor` (`purple` | `blue`), `capa_abjuracao` (`reg13` | `cena05`), `nav_separado` (`true` | `false`); the letter date is the `data_texto` / `data_provisoria` front-matter field (set to the publication date, "9 de dezembro de 2026" / "December 9, 2026", confirmed by Daniel).
- Imagined scenes always carry the credit "Ilustração — cena imaginada" (checked by `tools/validate.py` and the tests).
- `tools/shots_cartas.py` takes the previews.
