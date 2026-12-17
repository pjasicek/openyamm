#!/usr/bin/env python3
"""Lane L1: a before/after crop sheet. Each region is one row: label, the crop of the before image and of the after
image side by side at full size (scaled down only if the crop is taller than --max-h), over grey 128.

    l1_before_after.py <out.png> [--max-h 700] "label|before.png|after.png|x0,y0,x1,y1" ...
"""
import argparse

from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("rows", nargs="+")
ap.add_argument("--max-h", type=int, default=700)
a = ap.parse_args()
tiles = []
for r in a.rows:
    label, before, after, box = r.split("|")
    x0, y0, x1, y1 = (int(v) for v in box.split(","))
    s = min(1.0, a.max_h / (y1 - y0))
    pair = []
    for p in (before, after):
        im = Image.open(p).convert("RGBA").crop((x0, y0, x1, y1))
        if s < 1:
            im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
        bg.alpha_composite(im)
        pair.append(bg)
    w = pair[0].width * 2 + 12
    h = pair[0].height + 26
    t = Image.new("RGBA", (w, h), (40, 40, 40, 255))
    t.paste(pair[0], (0, 26))
    t.paste(pair[1], (pair[0].width + 12, 26))
    ImageDraw.Draw(t).text((4, 6), f"{label}  (left: before, right: after; box {box}, scale {s:.2f})",
                           fill=(255, 255, 0, 255))
    tiles.append(t)
W = max(t.width for t in tiles)
H = sum(t.height for t in tiles) + 8 * (len(tiles) - 1)
sheet = Image.new("RGB", (W, H), (20, 20, 20))
y = 0
for t in tiles:
    sheet.paste(t.convert("RGB"), (0, y))
    y += t.height + 8
sheet.save(a.out)
print(a.out, sheet.size)
