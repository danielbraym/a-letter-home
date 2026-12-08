"""v1.1: seal panel height check (petition, william) at 1440 and 390, inner page, mini-card seals. Needs serve.py on :8812."""
import asyncio
from playwright.async_api import async_playwright
B = "http://127.0.0.1:8812/"
async def openseal(pg, sid):
    await pg.evaluate("s=>{const b=document.querySelector('button.seal[data-seal='+s+']');b.scrollIntoView({block:'center',behavior:'instant'});}", sid)
    await pg.wait_for_timeout(700)
    await pg.evaluate("s=>document.querySelector('button.seal[data-seal='+s+']').click()", sid); await pg.wait_for_timeout(400)
    return await pg.evaluate("()=>{const p=document.getElementById('pop'),r=p.getBoundingClientRect(),sc=p.querySelector('.pop__scroll');return {h:Math.round(r.height),top:Math.round(r.top),bottom:Math.round(r.bottom),vh:innerHeight,scrollH:sc.scrollHeight,items:[...p.querySelectorAll('.pop__srcs summary')].map(x=>x.textContent)}}")
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path="/usr/bin/google-chrome"); errs = []
        for name, vp, mob in (("d1440", {"width": 1440, "height": 900}, False), ("m390", {"width": 390, "height": 844}, True)):
            ctx = await br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob); pg = await ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(B + "index.html?lang=pt"); await pg.wait_for_timeout(1200)
            for sid in ("petition", "william"):
                info = await openseal(pg, sid); print(name, sid, info)
                if sid == "petition":
                    await pg.screenshot(path="previews/v1-1_%s_painel_selo_petition.png" % name)
                    await pg.locator("#pop .pop__srcs summary").first.click(); await pg.wait_for_timeout(250)
                    await pg.screenshot(path="previews/v1-1_%s_painel_selo_petition_expandido.png" % name)
                await pg.keyboard.press("Escape"); await pg.wait_for_timeout(200)
            # inner page
            await pg.goto(B + "pt/documents/"); await pg.wait_for_timeout(500)
            await pg.evaluate("()=>{const b=document.querySelector('#seal-petition button.seal');b.scrollIntoView({block:'center',behavior:'instant'});b.click()}"); await pg.wait_for_timeout(400)
            print(name, "inner", await pg.evaluate("()=>{const r=document.getElementById('pop').getBoundingClientRect();return [Math.round(r.height),Math.round(r.top),Math.round(r.bottom),innerHeight]}"))
            await ctx.close()
        # mini card seal opens on top of the mini card
        ctx = await br.new_context(viewport={"width": 1440, "height": 900}); pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(B + "index.html?lang=pt"); await pg.wait_for_timeout(1000)
        await pg.evaluate("()=>{const b=document.querySelector('.thread__btn');b.scrollIntoView({block:'center',behavior:'instant'});}"); await pg.wait_for_timeout(700)
        await pg.evaluate("()=>document.querySelector('.thread__btn').click()"); await pg.wait_for_timeout(400)
        print("mini visible before seal:", await pg.locator("#mini").is_visible())
        await pg.evaluate("()=>document.querySelector('#mini button.seal').click()"); await pg.wait_for_timeout(400)
        print("mini open:", await pg.locator("#mini").is_visible(), "pop open:", await pg.locator("#pop").is_visible(), "fact:", (await pg.locator("#pop .pop__fact").inner_text())[:80])
        await pg.screenshot(path="previews/v1-1_d1440_minicard_selo.png")
        await pg.keyboard.press("Escape"); await pg.wait_for_timeout(200)
        print("after Esc -> mini still open:", await pg.locator("#mini").is_visible(), "pop:", await pg.locator("#pop").is_visible())
        print("errors:", errs); await br.close()
asyncio.run(main())
