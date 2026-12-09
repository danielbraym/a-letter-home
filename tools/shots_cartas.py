"""Cartas previews (PT): listing + open letter, desktop 1440 and mobile 390 (full page)."""
import asyncio, sys
from playwright.async_api import async_playwright
B = "http://127.0.0.1:8812/"; OUT = "previews/cartas/"
PAGES = (("lista", "pt/letters/"), ("carta-moinho", "pt/letters/o-inventor-e-o-moinho/"), ("carta-abjuracao", "pt/letters/27-de-junho-de-1876/"), ("lista-en", "letters/"))
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for tag, vp in (("desktop-1440", {"width": 1440, "height": 900}), ("mobile-390", {"width": 390, "height": 844})):
            ctx = await br.new_context(viewport=vp, device_scale_factor=1); pg = await ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            for name, url in PAGES:
                await pg.goto(B + url, wait_until="networkidle"); await pg.wait_for_timeout(500)
                await pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')")
                await pg.evaluate("window.scrollTo(0,document.body.scrollHeight)"); await pg.wait_for_timeout(600); await pg.evaluate("window.scrollTo(0,0)"); await pg.wait_for_timeout(400)
                ok = await pg.evaluate("document.documentElement.scrollWidth<=innerWidth")
                await pg.screenshot(path=f"{OUT}{name}_{tag}.png", full_page=True); print(name, tag, "no-hscroll:", ok)
            print(tag, "errors", errs); await ctx.close()
        await br.close()
asyncio.run(main())
