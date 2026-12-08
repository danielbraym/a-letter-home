"""v1.3 previews: where the imagined-scene illustration entered."""
import asyncio
from playwright.async_api import async_playwright
B="http://127.0.0.1:8812/"; OUT="previews/v1-3/"
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for tag,vp in (("desktop-1440",{"width":1440,"height":900}),("mobile-390",{"width":390,"height":844})):
            ctx=await br.new_context(viewport=vp,device_scale_factor=1)
            pg=await ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
            for name,url in (("leonidas-pt","pt/ancestors/leonidas-bryan/"),("historia-pt","pt/the-story/"),("guilherme-en","ancestors/guilherme-bryan-1877/")):
                if tag.startswith("mobile") and name=="guilherme-en": continue
                await pg.goto(B+url); await pg.wait_for_timeout(600)
                await pg.evaluate("document.querySelector('.illus').scrollIntoView({block:'center',behavior:'instant'})")
                await pg.wait_for_timeout(900)
                await pg.screenshot(path=f"{OUT}{name}_{tag}.png")
                print(name,tag,await pg.evaluate("[document.querySelector('.illus img').naturalWidth, document.documentElement.scrollWidth<=innerWidth]"))
            print(tag,"errors",errs); await ctx.close()
        await br.close()
asyncio.run(main())
