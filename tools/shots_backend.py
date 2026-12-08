"""Backend v1 screenshots + browser checks. Needs tools/serve.py running on :8812."""
import asyncio, sys
from playwright.async_api import async_playwright
B = "http://127.0.0.1:8812/"; OUT = "previews/"
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        errs = []
        ctx = await br.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
        await pg.goto(B + "pt/family-tree/"); await pg.wait_for_timeout(600)
        await pg.screenshot(path=OUT + "backend_pt_arvore.png", full_page=True)
        await pg.goto(B + "pt/ancestors/leonidas-bryan/"); await pg.wait_for_timeout(500)
        b = pg.locator("ul.facts button.seal").nth(1); await b.click(); await pg.wait_for_timeout(400)
        print("pop (bridge):", (await pg.locator("#pop").inner_text())[:400].replace("\n", " | "))
        await pg.screenshot(path=OUT + "backend_pt_leonidas_selo.png")
        await pg.goto(B + "documents/"); await pg.wait_for_timeout(500)
        await pg.click('.filters button[data-filter="doc"]'); await pg.wait_for_timeout(200)
        vis = await pg.locator("#dgrid .dcard:not([hidden])").count(); allc = await pg.locator("#dgrid .dcard").count()
        print("docs filter doc:", vis, "/", allc)
        await pg.click('.filters button[data-filter="all"]')
        await pg.screenshot(path=OUT + "backend_en_documentos.png")
        # form: local endpoint -> ok
        await pg.goto(B + "pt/are-you-a-bryan/")
        await pg.fill("input[name=name]", "Prima Teste"); await pg.fill("input[name=email]", "prima@example.com"); await pg.fill("input[name=branch]", "Guilherme")
        await pg.fill("textarea[name=message]", "Teste local"); await pg.check("input[name=consent]"); await pg.click("form button[type=submit]")
        await pg.wait_for_timeout(600); print("form ok visible:", await pg.locator(".cform__ok").is_visible())
        # form fallback: break endpoint
        await pg.evaluate("document.querySelector('form.cform').action='/nope-endpoint'")
        await pg.fill("input[name=name]", "X"); await pg.fill("input[name=email]", "x@example.com"); await pg.fill("textarea[name=message]", "y"); await pg.check("input[name=consent]")
        await pg.click("form button[type=submit]"); await pg.wait_for_timeout(600)
        print("fallback visible:", await pg.locator(".cform__fail").is_visible(), (await pg.get_attribute(".cform__mail", "href"))[:90])
        await pg.screenshot(path=OUT + "backend_pt_voce-e-um-bryan_fallback.png")
        # home: PT routes + popover sources
        await pg.goto(B + "index.html?lang=pt"); await pg.wait_for_timeout(800)
        print("home nav PT hrefs:", await pg.eval_on_selector_all(".top__nav a", "a=>a.map(x=>x.getAttribute('href'))"))
        await pg.evaluate("document.querySelector('button.seal[data-seal=petition]').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(500)
        await pg.evaluate("document.querySelector('button.seal[data-seal=petition]').click()"); await pg.wait_for_timeout(300)
        print("home pop:", (await pg.locator("#pop .pop__src").inner_text())[:300], "| more:", await pg.get_attribute("#pop .pop__more", "href"))
        m = await br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True)
        mp = await m.new_page(); mp.on("pageerror", lambda e: errs.append(str(e)))
        await mp.goto(B + "pt/family-tree/"); await mp.wait_for_timeout(500); await mp.screenshot(path=OUT + "backend_m390_pt_arvore.png")
        await mp.goto(B + "pt/timeline/"); await mp.wait_for_timeout(500); await mp.screenshot(path=OUT + "backend_m390_pt_linha-do-tempo.png")
        print("errors:", errs)
        await br.close()
asyncio.run(main())
