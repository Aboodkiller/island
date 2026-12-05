"""Renders installer/logo.svg's art into the installer's icon and pictures (and the phone remote's deck-icon.png).
Needs: pip install playwright pillow && playwright install chromium.  Run: python installer/render_art.py"""
import asyncio, io, json, os, sys
from PIL import Image
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ART = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else {"icon": open(os.path.join(HERE, "logo.svg")).read()}


async def shot(pg, svg, w, h, alpha=True):
    svg = svg.replace("<svg ", f'<svg width="{w}" height="{h}" ', 1)
    await pg.set_viewport_size({"width": w, "height": h})
    await pg.set_content(f'<html><body style="margin:0;background:transparent">{svg}</body></html>')
    png = await pg.screenshot(omit_background=alpha, clip={"x": 0, "y": 0, "width": w, "height": h})
    return Image.open(io.BytesIO(png)).convert("RGBA")


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(device_scale_factor=1)
        sizes = [16, 20, 24, 32, 40, 48, 64, 96, 128, 256]
        ims = [await shot(pg, ART["icon"], s, s) for s in sizes]
        ims[-1].save(os.path.join(HERE, "island.ico"), sizes=[(s, s) for s in sizes], append_images=ims[:-1])
        for f in (1, 1.5, 2, 2.5):
            if "wizard" in ART:
                (await shot(pg, ART["wizard"], round(164 * f), round(314 * f), False)).convert("RGB").save(
                    os.path.join(HERE, f"wizard-{int(f * 100)}.bmp"))
            s = round(58 * f)
            ic = await shot(pg, ART["icon"], s, s)
            ic.save(os.path.join(HERE, f"small-{int(f * 100)}.png"))
            bg = Image.new("RGB", (s, s), (255, 255, 255))
            bg.paste(ic, (0, 0), ic)
            bg.save(os.path.join(HERE, f"small-{int(f * 100)}.bmp"))
        if "full" in ART:
            (await shot(pg, ART["full"], 512, 512, False)).convert("RGB").save(os.path.join(ROOT, "deck-icon.png"), optimize=True)
        await b.close()
    print("art ok")

asyncio.run(main())
