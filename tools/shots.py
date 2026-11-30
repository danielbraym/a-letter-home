import asyncio, sys
from playwright.async_api import async_playwright
URL="http://localhost:8765/index.html"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        errs=[]
        async def shoot(w,h,name_targets,lang="en",mobile=False):
            ctx = await b.new_context(viewport={"width":w,"height":h}, device_scale_factor=1 if not mobile else 2, is_mobile=mobile, has_touch=mobile)
            pg = await ctx.new_page()
            pg.on("console", lambda m: errs.append(f"[{w}] console.{m.type}: {m.text}") if m.type in ("error","warning") else None)
            pg.on("pageerror", lambda e: errs.append(f"[{w}] pageerror: {e}"))
            pg.on("requestfailed", lambda r: errs.append(f"[{w}] reqfail: {r.url}"))
            await pg.goto(URL+("?lang="+lang), wait_until="networkidle")
            await pg.wait_for_timeout(600)
            for name, sel, frac in name_targets:
                y = await pg.evaluate("""([sel,frac])=>{const s=document.querySelector(sel);const st=getComputedStyle(s.firstElementChild).position==='sticky'&&s.offsetHeight>innerHeight*1.05;
                  return st? s.offsetTop+(s.offsetHeight-innerHeight)*frac : s.offsetTop+ (s.offsetHeight-innerHeight)*frac }""",[sel,frac])
                await pg.evaluate(f"window.scrollTo({{top:{y},behavior:'instant'}})")
                await pg.wait_for_timeout(1500)
                await pg.screenshot(path=f"previews/{name}.png")
            await ctx.close()
        D=[(f"desktop-1440_cena{i}", f"#s{i}", f) for i,f in [(1,0),(2,.5),(3,.5),(4,.5),(5,.5),(6,.55),(7,.6)]]
        D.insert(1,("desktop-1440_cena1-carta","#s1",.8))
        await shoot(1440,900,D)
        await shoot(1440,900,[("desktop-1440_cena5_PT","#s5",.5)],lang="pt")
        await shoot(390,844,[("mobile-390_cena1","#s1",0),("mobile-390_cena1-carta","#s1",.8),("mobile-390_cena3","#s3",.35),("mobile-390_cena7","#s7",.3)],mobile=True)
        # popover check
        ctx = await b.new_context(viewport={"width":1440,"height":900}); pg=await ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(f"pop pageerror: {e}"))
        await pg.goto(URL, wait_until="networkidle")
        y = await pg.evaluate("document.querySelector('#s4').offsetTop+(document.querySelector('#s4').offsetHeight-innerHeight)*.5")
        await pg.evaluate(f"scrollTo(0,{y})"); await pg.wait_for_timeout(1500)
        await pg.click("#s4 button.seal"); await pg.wait_for_timeout(500)
        await pg.screenshot(path="previews/desktop-1440_popover-selo.png")
        await ctx.close()
        await b.close()
        print("\n".join(errs) or "NO CONSOLE ERRORS")
asyncio.run(main())
