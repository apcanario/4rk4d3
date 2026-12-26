#!/usr/bin/env python3
"""Make every icon of the app from the one drawing, design/icon.svg (Pedro's choice, 26 December 2026).

Not part of the shipped runtime. Needs Pillow and Playwright (requirements.txt). Never change a made file by hand.
Two forms:
- square, the drawing as it is: the web icons "any", the Play icon, and the old launcher icon with its corners cut;
- round, smaller and in the middle, for a launcher that cuts a shape: the maskable web icon, the old round
  launcher icon and the adaptive icon. In the adaptive icon the 96 units take 88 of the 108 dp.
Run from anywhere: python3 tools/make-icons.py [target folder]     (default: the repo)
"""
import io
import pathlib
import re
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
DRAWING = (ROOT / "design" / "icon.svg").read_text()
GROUND = re.search(r'<rect [^>]*fill="(#\w+)"/>', DRAWING)[0]
MARK = re.search(r"<path .*?/><circle .*?/>", DRAWING)[0]
ROUND = f'<g transform="translate(48 48) scale(.8) translate(-48 -57)">{MARK}</g>'
FULL = "0 0 96 96"
SIDE = 96 * 108 / 88                                   # the 108 dp of an adaptive layer, in units of the drawing
LAYER = f"{48 - SIDE / 2} {48 - SIDE / 2} {SIDE} {SIDE}"
RES = "android-app/android/app/src/main/res"


def cut(shape, inside):
    return f'<clipPath id="cut">{shape}</clipPath><g clip-path="url(#cut)">{inside}</g>'


SQUARE = GROUND + MARK
CORNERS = cut('<rect width="96" height="96" rx="16"/>', SQUARE)
DISC = cut('<circle cx="48" cy="48" r="48"/>', GROUND + ROUND)
ONE_COLOUR = re.sub(r'fill="#\w+"', 'fill="#fff"', ROUND)

FILES = [  # path, side in pixels, view, what is drawn
    ("icons/icon-192.png", 192, FULL, SQUARE),
    ("icons/icon-512.png", 512, FULL, SQUARE),
    ("icons/icon-maskable-512.png", 512, FULL, GROUND + ROUND),
    ("docs/play/ic-play-512.png", 512, FULL, SQUARE),
    (f"{RES}/mipmap-xxxhdpi/ic_launcher_background.png", 432, FULL, GROUND),
    (f"{RES}/mipmap-xxxhdpi/ic_launcher_foreground.png", 432, LAYER, ROUND),
    (f"{RES}/mipmap-xxxhdpi/ic_launcher_monochrome.png", 432, LAYER, ONE_COLOUR),
]
for density, side in (("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)):
    FILES += [(f"{RES}/mipmap-{density}/ic_launcher.png", side, FULL, CORNERS),
              (f"{RES}/mipmap-{density}/ic_launcher_round.png", side, FULL, DISC)]


def main(target=ROOT):
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--disable-gpu"])
        page = browser.new_page()
        for path, side, view, inside in FILES:
            page.set_viewport_size({"width": side, "height": side})
            page.set_content(f'<style>body{{margin:0}}svg{{display:block}}</style><svg xmlns="http://www.w3.org/2000/svg" '
                             f'width="{side}" height="{side}" viewBox="{view}">{inside}</svg>')
            out = pathlib.Path(target) / path
            out.parent.mkdir(parents=True, exist_ok=True)
            shot = Image.open(io.BytesIO(page.screenshot(omit_background=True)))
            shot.convert("RGBA").save(out, optimize=True)  # 32 bit, as Google Play asks
        browser.close()
    print(f"wrote {len(FILES)} icons from design/icon.svg")


if __name__ == "__main__":
    main(*sys.argv[1:2])
