"""Screenshots + console check. Usage: python3 tools/shots.py [port] [chrome_path]
Serve first:  python3 -m http.server 8765   (from the site folder). Output: previews/v2_*.png"""
import asyncio, sys
from playwright.async_api import async_playwright
PORT = sys.argv[1] if len(sys.argv) > 1 else "8765"
CHROME = sys.argv[2] if len(sys.argv) > 2 else "/usr/bin/google-chrome"
URL = f"http://localhost:{PORT}/index.html"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        errs = []
        async def shoot(w, h, targets, lang="en", mobile=False, rm=False):
            ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2 if mobile else 1,
                                      is_mobile=mobile, has_touch=mobile, reduced_motion="reduce" if rm else "no-preference")
            pg = await ctx.new_page()
            pg.on("console", lambda m: errs.append(f"[{w}] console.{m.type}: {m.text}") if m.type in ("error", "warning") else None)
            pg.on("pageerror", lambda e: errs.append(f"[{w}] pageerror: {e}"))
            pg.on("requestfailed", lambda r: errs.append(f"[{w}] reqfail: {r.url}"))
            pg.on("response", lambda r: errs.append(f"[{w}] HTTP {r.status}: {r.url}") if r.status >= 400 else None)
            await pg.goto(URL + "?lang=" + lang, wait_until="networkidle"); await pg.wait_for_timeout(500)
            for name, sel, frac, act in targets:
                y = await pg.evaluate("([s,f])=>{const e=document.querySelector(s);return e.offsetTop+Math.max(0,e.offsetHeight-innerHeight)*f}", [sel, frac])
                await pg.evaluate(f"window.scrollTo({{top:{y},behavior:'instant'}})"); await pg.wait_for_timeout(1400)
                if act: await pg.click(act); await pg.wait_for_timeout(500)
                await pg.screenshot(path=f"previews/v2_{name}.png")
                if act: await pg.keyboard.press("Escape")
            await ctx.close()
        await shoot(1440, 900, [("d1440_s1", "#s1", 0, None), ("d1440_s1-carta", "#s1", .8, None), ("d1440_s2", "#s2", .7, None),
            ("d1440_s3_rosto", "#s3", .3, "#s3 .ph-note button.seal"), ("d1440_s3_ficha", "#s3", .85, None), ("d1440_s4", "#s4", .55, None),
            ("d1440_s5", "#s5", .3, None), ("d1440_s5_livro", "#s5", .85, None), ("d1440_s5b_oficina", "#s5b", .5, None),
            ("d1440_s6_familia", "#s6", .12, None), ("d1440_s6_carta", "#s6", .8, None), ("d1440_s6_mini", "#s6", .8, "#s6 .thread__btn"),
            ("d1440_s7", "#s7", .6, None)])
        await shoot(1440, 900, [("d1440_pt_s1-carta", "#s1", .8, "#s1 .letter button.seal")], lang="pt")
        await shoot(390, 844, [("m390_s1", "#s1", 0, None), ("m390_s3", "#s3", .25, None), ("m390_s4", "#s4", .5, None), ("m390_s5", "#s5", .2, None),
            ("m390_s6", "#s6", .15, None), ("m390_s6_carta", "#s6", .55, None)], lang="pt", mobile=True)
        await shoot(1440, 900, [("d1440_RM_s6", "#s6", 0, None)], lang="pt", rm=True)
        # seal hit area on mobile
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True); pg = await ctx.new_page()
        await pg.goto(URL, wait_until="networkidle")
        sz = await pg.evaluate("""()=>{const b=document.querySelector('#s2 button.seal');const r=b.getBoundingClientRect();const cs=getComputedStyle(b,'::before');return [r.width,r.height,cs.top]}""")
        print("mobile seal box/::before inset:", sz)
        await ctx.close(); await b.close()
        print("\n".join(errs) or "NO CONSOLE ERRORS / NO 4xx")
asyncio.run(main())
