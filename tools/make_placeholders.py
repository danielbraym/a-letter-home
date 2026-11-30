"""Generates the tasteful SVG stand-ins for each scene layer (fundo / meio / figura).
Re-run: python3 tools/make_placeholders.py   (outputs assets/img/placeholders/*.svg)"""
import math, random, os
random.seed(7)
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "img", "placeholders")
W, H = 1920, 1200
def svg(body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">'
            f'<defs>{defs}<filter id="g"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/>'
            f'<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .09 0"/></filter></defs>{body}</svg>')
def grain(): return f'<rect width="{W}" height="{H}" filter="url(#g)"/>'
def sky(id_, stops):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'
def wave_path(y, amp, freq, phase, close=True, step=16):
    pts = [f"M0 {y}"]
    for x in range(0, W + step, step):
        yy = y + amp * math.sin(x / W * freq * 2 * math.pi + phase) + amp * .35 * math.sin(x / W * freq * 5.3 + phase * 2)
        pts.append(f"L{x} {yy:.1f}")
    if close: pts.append(f"L{W} {H} L0 {H} Z")
    return " ".join(pts)
def hills(y, amp, n, seed):
    r = random.Random(seed); pts = [f"M0 {H} L0 {y}"]
    xs = sorted(r.uniform(0, W) for _ in range(n)) + [W]
    px, py = 0, y
    for x in xs:
        ny = y + r.uniform(-amp, amp)
        cx = (px + x) / 2
        pts.append(f"Q{cx:.0f} {py - amp * .6:.0f} {x:.0f} {ny:.0f}"); px, py = x, ny
    pts.append(f"L{W} {H} Z"); return " ".join(pts)
def write(name, s):
    with open(os.path.join(OUT, name), "w") as f: f.write(s)

# 01 · night sea
write("cena01_fundo.svg", svg(
    f'<rect width="{W}" height="{H}" fill="url(#s)"/><circle cx="1380" cy="330" r="260" fill="url(#m)"/>'
    f'<circle cx="1380" cy="330" r="62" fill="#efe1c2" opacity=".85"/>' + grain(),
    sky("s", [(0, "#0f1418"), (.55, "#1e2a2f"), (1, "#3a3a33")]) +
    '<radialGradient id="m"><stop offset="0" stop-color="#e9d5ad" stop-opacity=".45"/><stop offset="1" stop-color="#e9d5ad" stop-opacity="0"/></radialGradient>'))
write("cena01_meio.svg", svg("".join(
    f'<path d="{wave_path(720 + i * 70, 10 + i * 4, 3 + i, i)}" fill="#{c}" opacity=".9"/>'
    for i, c in enumerate(["1d272b", "182125", "131a1d", "0e1416"])) +
    '<path d="M1180 712 L1580 712" stroke="#e9d5ad" stroke-width="3" opacity=".35"/>'))
write("cena01_figura.svg", svg(f'<path d="{wave_path(1040, 22, 2, 1.3)}" fill="#0a0f11"/>'))

# 02 · North Carolina: rivers & cotton fields at dawn
write("cena02_fundo.svg", svg(
    f'<rect width="{W}" height="{H}" fill="url(#s)"/><circle cx="560" cy="560" r="420" fill="url(#sun)"/>' + grain(),
    sky("s", [(0, "#c9b28a"), (.6, "#e6d3ad"), (1, "#d8c49c")]) +
    '<radialGradient id="sun"><stop offset="0" stop-color="#fff3d6" stop-opacity=".9"/><stop offset="1" stop-color="#fff3d6" stop-opacity="0"/></radialGradient>'))
write("cena02_meio.svg", svg(
    f'<path d="{hills(640, 60, 6, 2)}" fill="#a8916a" opacity=".55"/>'
    f'<path d="{hills(720, 50, 7, 3)}" fill="#8b7552" opacity=".75"/>'
    '<path d="M0 900 C 400 820, 700 980, 1000 880 S 1600 760, 1920 840 L1920 920 C 1600 840, 1300 990, 1000 950 S 400 900, 0 980 Z" fill="#e8dcc0" opacity=".8"/>'))
rows = []
for r_ in range(9):
    y = 960 + r_ * 34; s = 4 + r_ * 1.6
    for x in range(-40, W + 40, int(26 + r_ * 6)):
        jx = x + random.uniform(-6, 6)
        rows.append(f'<circle cx="{jx:.0f}" cy="{y + random.uniform(-4, 4):.0f}" r="{s:.1f}" fill="#f6efe0"/>')
write("cena02_figura.svg", svg(f'<path d="{hills(940, 18, 8, 9)}" fill="#5b4a33"/>' + "".join(rows)))

# 03 · old map / war
lines = "".join(f'<path d="{wave_path(140 + i * 46, 18 + (i % 5) * 6, 1 + (i % 3), i * .7, close=False)}" stroke="#6b5233" stroke-width="1.2" fill="none" opacity=".35"/>' for i, _ in enumerate(range(22)))
grid = "".join(f'<path d="M{x} 0 V{H}" stroke="#6b5233" stroke-width=".8" opacity=".18"/>' for x in range(0, W, 160)) + \
       "".join(f'<path d="M0 {y} H{W}" stroke="#6b5233" stroke-width=".8" opacity=".18"/>' for y in range(0, H, 160))
write("cena03_fundo.svg", svg(f'<rect width="{W}" height="{H}" fill="#d9c7a3"/>{grid}{lines}<rect width="{W}" height="{H}" fill="url(#v)"/>' + grain(),
    '<radialGradient id="v" cx=".5" cy=".5" r=".75"><stop offset=".5" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#2a1d10" stop-opacity=".75"/></radialGradient>'))
rose = '<g transform="translate(1640 260)" stroke="#5a4128" fill="none" opacity=".55"><circle r="110"/><circle r="92" stroke-dasharray="3 6"/>' + \
       "".join(f'<path d="M0 0 L{math.cos(a) * 120:.0f} {math.sin(a) * 120:.0f}"/>' for a in [i * math.pi / 8 for i in range(16)]) + \
       '<path d="M0 -130 L14 0 L0 130 L-14 0 Z" fill="#5a4128" opacity=".6"/></g>'
write("cena03_meio.svg", svg(rose + '<path d="M120 1000 C 500 860, 820 1080, 1260 900 S 1800 820, 1900 760" stroke="#7b2321" stroke-width="3" stroke-dasharray="14 10" fill="none" opacity=".45"/>'))
write("cena03_figura.svg", svg(f'<path d="{hills(1080, 30, 9, 11)}" fill="#2a1f14" opacity=".55"/>'))

# 04 · the crossing: dusk sea + ship
write("cena04_fundo.svg", svg(f'<rect width="{W}" height="{H}" fill="url(#s)"/><circle cx="1500" cy="640" r="520" fill="url(#sun)"/>' + grain(),
    sky("s", [(0, "#2b2a2c"), (.45, "#6e5a48"), (.62, "#c49a6a"), (1, "#3b3430")]) +
    '<radialGradient id="sun"><stop offset="0" stop-color="#f2cf97" stop-opacity=".7"/><stop offset="1" stop-color="#f2cf97" stop-opacity="0"/></radialGradient>'))
write("cena04_meio.svg", svg("".join(f'<path d="{wave_path(700 + i * 80, 8 + i * 5, 2 + i, i * 1.7)}" fill="#{c}"/>' for i, c in enumerate(["4a4038", "3a322c", "2c2622", "1f1b18"]))))
write("cena04_figura.svg", svg(f'<path d="{wave_path(1060, 26, 1.5, .4)}" fill="#151210"/>'))

# 05 · Campinas: Matriz silhouette
church = ('<g fill="#4a3a2a" opacity=".85" transform="translate(1150 380)">'
          '<rect x="-60" y="0" width="120" height="420"/><path d="M-60 0 L0 -150 L60 0 Z"/><rect x="-6" y="-210" width="12" height="70"/><rect x="-26" y="-190" width="52" height="10"/>'
          '<rect x="-300" y="200" width="600" height="220"/><path d="M-300 200 Q0 120 300 200 Z"/>'
          '<rect x="-30" y="60" width="60" height="90" rx="30" fill="#e8d6b4" opacity=".5"/><rect x="-40" y="300" width="80" height="120" rx="40" fill="#2d2318"/></g>')
write("cena05_fundo.svg", svg(f'<rect width="{W}" height="{H}" fill="url(#s)"/>' + grain(), sky("s", [(0, "#b99f78"), (.7, "#e9d7b3"), (1, "#d9c29b")])))
write("cena05_meio.svg", svg(f'<path d="{hills(760, 30, 6, 21)}" fill="#8a7454" opacity=".6"/>' + church + f'<path d="{hills(820, 16, 10, 22)}" fill="#6d5a40"/>'))
leaves = "".join(f'<ellipse cx="{x}" cy="{y}" rx="70" ry="24" fill="#2f3a24" transform="rotate({a} {x} {y})" opacity=".9"/>' for x, y, a in [(80, 1020, -20), (190, 980, 15), (300, 1050, -30), (1760, 1000, 25), (1860, 1060, -15), (1660, 1080, 10)])
cherries = "".join(f'<circle cx="{x}" cy="{y}" r="11" fill="#7b2321"/>' for x, y in [(240, 1040), (262, 1052), (250, 1066), (1720, 1050), (1742, 1040)])
write("cena05_figura.svg", svg(leaves + cherries))

# 06 · cafezal at golden hour
write("cena06_fundo.svg", svg(f'<rect width="{W}" height="{H}" fill="url(#s)"/><circle cx="960" cy="560" r="600" fill="url(#sun)"/>' + grain(),
    sky("s", [(0, "#8f7656"), (.55, "#e3c48f"), (1, "#b4956a")]) +
    '<radialGradient id="sun"><stop offset="0" stop-color="#fff0cc" stop-opacity=".8"/><stop offset="1" stop-color="#fff0cc" stop-opacity="0"/></radialGradient>'))
rowpaths = "".join(f'<path d="M{960 - (i + 1) * 300} {H} Q 960 {700 + i * 4} {960 + (i - 4) * 10} 640" stroke="#4d4a2c" stroke-width="{10 + i * 3}" fill="none" stroke-linecap="round" opacity=".5"/>' for i in range(-6, 7))
write("cena06_meio.svg", svg(f'<path d="{hills(660, 20, 6, 31)}" fill="#6e6440" opacity=".6"/>' + rowpaths))
write("cena06_figura.svg", svg("".join(f'<ellipse cx="{x}" cy="{y}" rx="90" ry="28" fill="#2b321e" transform="rotate({a} {x} {y})"/>' for x, y, a in [(60, 1080, -25), (200, 1130, 10), (1720, 1090, 20), (1870, 1140, -10)])))

# 07 · morning light on paper
write("cena07_fundo.svg", svg(f'<rect width="{W}" height="{H}" fill="url(#s)"/><circle cx="960" cy="300" r="700" fill="url(#sun)"/>' + grain(),
    sky("s", [(0, "#efe4cf"), (1, "#d9c6a2")]) +
    '<radialGradient id="sun"><stop offset="0" stop-color="#fffaf0" stop-opacity=".9"/><stop offset="1" stop-color="#fffaf0" stop-opacity="0"/></radialGradient>'))
write("cena07_meio.svg", svg(f'<path d="{hills(900, 40, 6, 41)}" fill="#c2ab84" opacity=".5"/>'))
write("cena07_figura.svg", svg(f'<path d="{hills(1060, 20, 8, 42)}" fill="#a88f68" opacity=".45"/>'))
print("ok")
