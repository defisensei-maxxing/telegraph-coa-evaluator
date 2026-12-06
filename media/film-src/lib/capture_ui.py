import json, sys, asyncio
sys.path.insert(0, "/home/claude/films/data")
from runs import *
from playwright.async_api import async_playwright
HTML = open("/home/claude/telegraph-coa-evaluator/app/index.html").read()
OUT = "/home/claude/films/ui/cuts"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 1100, "height": 1500}, device_scale_factor=2)
        async def route(r):
            u = r.request.url
            if u.endswith("/app/api/runs"): await r.fulfill(json=LOG)
            elif "/app" in u: await r.fulfill(body=HTML, content_type="text/html")
            else: await r.abort()
        await pg.route("**/*", route)
        await pg.goto("http://release.check/app"); await pg.wait_for_timeout(500)
        async def shot(sel, name):
            await pg.locator(sel).first.screenshot(path=f"{OUT}/{name}.png", omit_background=False)
        await pg.screenshot(path=f"{OUT}/page_empty.png")
        await shot("h1", "title"); await shot(".card >> nth=0", "input_empty")
        await shot("#runs", "runlog"); await shot("#go", "btn_go")
        for i, n in ((0, "ontime"), (1, "late")):
            await pg.click(f"[data-s='{i}']"); await shot(".card >> nth=0", f"input_{n}")
        await pg.fill("#c", DISAGREE_CONTRACT); await shot(".card >> nth=0", "input_laptops")
        await pg.evaluate("""()=>{document.getElementById('st').innerHTML='<span class="spin"></span> buying two audits on Telegraph… (up to ~2 min)';document.getElementById('go').disabled=true}""")
        await shot(".row:has(#go)", "row_buying")
        for name, run in (("hold", HOLD), ("release", RELEASE), ("disagree", DISAGREE)):
            await pg.evaluate("r=>show(r)", run); await pg.wait_for_timeout(150)
            await shot("#out .card >> nth=0", f"result_{name}")
            await shot("#out .decision", f"decision_{name}")
            cards = pg.locator("#out .grid > .card")
            await cards.nth(0).screenshot(path=f"{OUT}/audit_{name}_6204.png")
            await cards.nth(1).screenshot(path=f"{OUT}/audit_{name}_6351.png")
        await b.close()
asyncio.run(main())
