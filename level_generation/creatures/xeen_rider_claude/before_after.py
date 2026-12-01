#!/usr/bin/env python3
"""Before/after sheet for the Ghost Rider (11263): Xeen's X29 Jouster frames (standing, attack), the bestiary capture
before (MM6 sheet ghost, level_generation/creatures/xeen_rider_claude/review/old_capture_11263.png) and after (output/xeen_site_monsters/11263.png).

    python3 level_generation/creatures/xeen_rider_claude/before_after.py
writes level_generation/creatures/xeen_rider_claude/review/before_after.jpg"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
SPRITES = ROOT / "reference/mm4_5_world_of_xeen/unpacked/sprites/xeen"
H = 520


def crop(im):
    im = im.convert("RGBA")
    box = im.getbbox()
    return im.crop(box) if box else im


def fit(im, h=H, nearest=False):
    s = h / im.height
    return im.resize((max(1, int(im.width * s)), h), Image.NEAREST if nearest else Image.LANCZOS)


panels = [("X29 Jouster (standing)", fit(crop(Image.open(SPRITES / "029.mon/frame_0000.png")), nearest=True)),
          ("X29 (attack)", fit(crop(Image.open(SPRITES / "029.att/frame_0003.png")), nearest=True)),
          ("before: mm6_gst gst_b", fit(crop(Image.open(ROOT / "level_generation/creatures/xeen_rider_claude/review/old_capture_11263.png")))),
          ("after: xeen_kni_ghost", fit(crop(Image.open(ROOT / "output/xeen_site_monsters/11263.png"))))]
width = sum(p.width for _, p in panels) + 20 * (len(panels) + 1)
sheet = Image.new("RGB", (width, H + 60), (30, 30, 34))
draw = ImageDraw.Draw(sheet)
x = 20
for label, im in panels:
    sheet.paste(im, (x, 40), im if im.mode == "RGBA" else None)
    draw.text((x, 12), label, fill=(255, 230, 120))
    x += im.width + 20
draw.text((20, H + 44), "Ghost Rider (Xeen Spirit D, 11263): D-243 fallback, the mounted X29 knight failed the DD-03 "
          "corridor gate", fill=(190, 210, 255))
out = ROOT / "level_generation/creatures/xeen_rider_claude/review/before_after.jpg"
sheet.save(out, quality=90)
print(out)
