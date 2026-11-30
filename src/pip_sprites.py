import asyncio, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import pip as P0  # noqa  (régénère la fiche, inoffensif)
OUT = Path(__file__).parent.parent / "assets" / "pip"
JOBS = [("front", e) for e in ("neutral", "happy", "panic", "sad", "smug", "sleepy")] + [("side", e) for e in ("neutral", "panic", "happy")]
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 720, "height": 860})
        for v, e in JOBS:
            fig = re.sub(r'<ellipse cx="200" cy="478"[^>]*/>', "", P0.fig(v, e))
            await pg.set_content(f'<body style="margin:0;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" viewBox="20 60 360 430" width="720" height="860">{fig}</svg></body>')
            await pg.screenshot(path=str(OUT / f"pip_{v}_{e}.png"), omit_background=True)
        await b.close()
asyncio.run(main())
