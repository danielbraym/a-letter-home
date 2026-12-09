"""Live GitHub Pages screenshots (desktop 1440) + image/JS check."""
import asyncio, sys
from playwright.async_api import async_playwright
B="https://danielbraym.github.io/a-letter-home/"; OUT="previews/pages-live/"
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        ctx=await br.new_context(viewport={"width":1440,"height":900}); pg=await ctx.new_page()
        errs=[]; bad=[]
        pg.on("pageerror",lambda e:errs.append(str(e))); pg.on("response",lambda r: bad.append((r.status,r.url)) if r.status>=400 else None)
        await pg.goto(B+"?lang=pt",wait_until="networkidle"); await pg.wait_for_timeout(1500)
        await pg.evaluate("window.scrollTo(0,650)"); await pg.wait_for_timeout(1200)
        await pg.screenshot(path=OUT+"home-pt_desktop-1440.png")
        await pg.goto(B+"pt/ancestors/leonidas-bryan/",wait_until="networkidle")
        await pg.evaluate("document.querySelector('.illus').scrollIntoView({block:'center',behavior:'instant'})"); await pg.wait_for_timeout(1000)
        await pg.screenshot(path=OUT+"leonidas-pt_desktop-1440.png")
        # language switch EN
        await pg.click("a[hreflang=en]"); await pg.wait_for_load_state("networkidle"); print("EN switch ->",pg.url)
        await pg.goto(B+"the-story/",wait_until="networkidle"); await pg.click("a[hreflang=pt]"); await pg.wait_for_load_state("networkidle"); print("PT switch ->",pg.url)
        print("js errors:",errs); print("failed responses:",bad); await br.close()
asyncio.run(main())
