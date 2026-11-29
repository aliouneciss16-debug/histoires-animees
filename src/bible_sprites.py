"""Exporte les sprites PNG transparents depuis le rig de la bible (même personnage = mêmes couleurs partout)."""
import asyncio, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import bible as B
OUT = Path(__file__).parent.parent / "assets" / "zigzag2"
JOBS = [("kofi", "front", e) for e in ("neutral", "happy", "smug", "scared", "surprised")] + [("kofi", "side", e) for e in ("neutral", "smug", "scared", "happy")] + \
       [("ama", "front", e) for e in ("neutral", "surprised", "angry")]
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 800, "height": 1680})
        for k, v, e in JOBS:
            fig = re.sub(r'<ellipse cx="200" cy="862"[^>]*/>', "", B.figure(k, v, e))
            await pg.set_content(f'<body style="margin:0;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 40 400 840" width="800" height="1680">{fig}</svg></body>')
            await pg.screenshot(path=str(OUT / f"{k}_{v}_{e}.png"), omit_background=True)
        await b.close()
asyncio.run(main())
