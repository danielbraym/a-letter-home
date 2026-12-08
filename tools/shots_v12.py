"""v1.2 discreet seals: 3 required previews + measurements."""
import asyncio
from playwright.async_api import async_playwright
B = "http://127.0.0.1:8812/"
OUT = "previews/"

async def measure(pg, sel):
    return await pg.evaluate("""sel => {
      const b = document.querySelector(sel);
      if (!b) return null;
      const r = b.getBoundingClientRect();
      const cs = getComputedStyle(b, '::before');
      const hit = b.getBoundingClientRect(); // includes? no, ::after is not in getBoundingClientRect of the element (usually not)
      // measure ::after by clicking offset? report box + computed
      return {
        aria: b.getAttribute('aria-label'),
        cls: b.className,
        seals: b.dataset.seals,
        w: Math.round(r.width*10)/10, h: Math.round(r.height*10)/10,
        marks: [...document.querySelectorAll(sel === 'p.letter__body .src-mark, .letter__body .src-mark' ? '.letter__body .src-mark' : sel)].length
      };
    }""", sel)

async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        errs = []
        ctx = await br.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        pg = await ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(B + "index.html?lang=pt")
        await pg.wait_for_timeout(800)
        # scroll to the opening letter
        await pg.evaluate("document.getElementById('s1-letter').scrollIntoView({block:'center',behavior:'instant'})")
        await pg.wait_for_timeout(400)
        # hide leftover opening art overlapping? letter should be in view
        legend = await pg.locator(".legend").count()
        visible_legend = await pg.locator(".legend").is_visible() if legend else False
        marks = await pg.locator("#s1-letter .src-mark").count()
        print("s1 legend visible:", visible_legend, "marks:", marks)
        print("s1 mark:", await pg.evaluate("""() => {
          const b = document.querySelector('#s1-letter .src-mark');
          const r = b.getBoundingClientRect();
          const before = getComputedStyle(b, '::before');
          return {aria:b.getAttribute('aria-label'), seals:b.dataset.seals, box:[+r.width.toFixed(1),+r.height.toFixed(1)],
                  before:[before.width, before.height, before.opacity, before.backgroundColor]};
        }"""))
        await pg.screenshot(path=OUT + "v1-2_d1440_abertura.png")

        # scene 5 letter
        await pg.evaluate("document.querySelector('#s5 .letter__body').scrollIntoView({block:'center',behavior:'instant'})")
        await pg.wait_for_timeout(500)
        info = await pg.evaluate("""() => {
          const p = document.querySelector('#s5 .letter__body');
          const marks = [...p.querySelectorAll('.src-mark')];
          const b = marks[0]; b.scrollIntoView({block:'center',behavior:'instant'});
          const r = b.getBoundingClientRect();
          return {count: marks.length, seals: b.dataset.seals, aria: b.getAttribute('aria-label'),
                  box:[+r.width.toFixed(1), +r.height.toFixed(1)]};
        }""")
        print("s5 marks:", info)
        await pg.click("#s5 .letter__body .src-mark")
        await pg.wait_for_timeout(400)
        pop = await pg.locator("#pop .pop__fact").inner_text()
        print("s5 panel facts (len, has both):", len(pop), "marriage" in pop.lower() or "casou" in pop.lower() or "Casou" in pop or "casou-se" in pop.lower(), "|", pop[:240].replace("\n"," / "))
        await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(200)
        await pg.screenshot(path=OUT + "v1-2_d1440_cena5.png")

        # footer know link
        print("footer know:", await pg.locator("footer .foot__know a").get_attribute("href"), await pg.locator("footer .foot__know a").inner_text())

        # caption credit
        cap = await pg.evaluate("""() => {
          const b = document.querySelector('figcaption .src-mark--credit');
          return {text:b.textContent, aria:b.getAttribute('aria-label'), seals:b.dataset.seals};
        }""")
        print("caption credit:", cap)

        await ctx.close()

        # mobile person page
        m = await br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True)
        mp = await m.new_page(); mp.on("pageerror", lambda e: errs.append(str(e)))
        await mp.goto(B + "pt/ancestors/leonidas-bryan/")
        await mp.wait_for_timeout(600)
        n = await mp.locator(".facts .src-mark, .life .src-mark").count()
        print("person marks:", n, "page title:", await mp.locator("h1").inner_text())
        # first fact mark size
        print("person mark:", await mp.evaluate("""() => {
          const b = document.querySelector('.facts .src-mark, .life .src-mark');
          if(!b) return null;
          const r = b.getBoundingClientRect();
          return {aria:b.getAttribute('aria-label'), box:[+r.width.toFixed(1),+r.height.toFixed(1)], seals:b.dataset.seals, src:b.dataset.src};
        }"""))
        await mp.screenshot(path=OUT + "v1-2_m390_leonidas.png", full_page=False)
        print("errors:", errs)
        await br.close()

asyncio.run(main())
