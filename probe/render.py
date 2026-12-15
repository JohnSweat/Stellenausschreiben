"""Seiten mit Playwright (headless Chromium) rendern und HTML sichern."""
import sys, os, asyncio
from playwright.async_api import async_playwright
NAMES = sys.argv[3].split(",")
async def main():
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    urls = dict(l.rstrip("\n").split("\t") for l in open(sys.argv[1]) if l.strip())
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(locale="de-AT", timezone_id="Europe/Vienna")
        for n in NAMES:
            pg = await ctx.new_page()
            try:
                r = await pg.goto(urls[n], wait_until="domcontentloaded", timeout=60000)
                await pg.wait_for_timeout(8000)
                open(f"{out}/{n}.html", "w").write(f"<!-- status {r.status if r else '?'} -->\n" + (await pg.content()))
                open(f"{out}/{n}.txt", "w").write(await pg.inner_text("body"))
            except Exception as e:
                open(f"{out}/{n}.err", "w").write(repr(e))
            await pg.close()
        await b.close()
asyncio.run(main())
