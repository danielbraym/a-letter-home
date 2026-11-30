# A Letter Home · home front-end v1 (front-end only, not published)

Static parallax home for **aletterhomegen.com**. No build step, no backend: open `index.html`
(or serve the folder: `python3 -m http.server 8765` → http://localhost:8765).

## Structure
- `index.html`: the 7 scenes (I Opening · II North Carolina · III Alabama & the War · IV The Crossing · V Campinas 1876 · VI From Bryan to Braym · VII Closing), header, chapter rail, drawer menu with all 9 sections, seal popover.
- `css/style.css`: all styles (paper/letter look, wax seals, parallax layers, mobile ≤900px, `prefers-reduced-motion`).
- `js/content.js`: **all copy, EN + PT** (from `home-storytelling-v1.md` / `home-capitulos-v2.md`) and the "How do we know this?" texts (`ALH_SEALS`, sources are placeholders for Rachel).
  Seals inside text: `[[seal:doc|strong|trad:id]]` → 🟢 documented / 🔵 strong evidence / 🟣 family tradition.
- `js/main.js`: language toggle (EN default, `?lang=pt`, remembered), parallax (`--p` scene progress), envelope opening, ship route, Bryan→Bryam→Brayn→Braym morph, popover, drawer.
- `assets/img/cenas/`: Natasha's scene art (web size) + `manifest.js` (generated).
- `assets/img/placeholders/`: SVG stand-ins used when a scene has no art (`tools/make_placeholders.py`).
- `assets/img/fotos/`: restored photos ("restauração artística"), shown as photo cards only in scenes without art.
- `assets/fonts/`: self-hosted OFL fonts (Cormorant, EB Garamond, Pinyon Script, IM Fell SC, Special Elite).
- `previews/`: screenshots. `tools/shots.py` re-shoots them (needs the local server on :8765).
- All section links are `#` placeholders.

## Swapping / adding scene images
1. Put files in `/workspace/genealogia-bryan/site/cenas/` named `cenaNN_fundo.jpg`, `cenaNN_meio.png`, `cenaNN_figura.png`, `cenaNN_principal.jpg` (NN = 01..07).
2. Run `python3 tools/sync-cenas.py` → resizes to 1920px (jpg; transparent png → webp) into `assets/img/cenas/` and rewrites `manifest.js`.
3. Reload. Rules per scene: if a `figura` exists → layers `fundo` (slow) + `meio` + `figura` (fast);
   if not → `principal` is used as the single back layer. A scene with any art hides its placeholder SVGs and stand-in photo cards and shows the credit "composição artística".
   Framing per scene: CSS var `--op` (object-position) in `style.css`, e.g. `#s3{--op:62% 40%}`.
