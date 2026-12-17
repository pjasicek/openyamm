#!/usr/bin/env python3
"""Composite RGBA images over flat grey (to judge the alpha as Meshy sees it).

    on_grey.py <out.png> <in.png>... [--scale 0.5]
"""
import sys

from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith("--")]
scale = 0.5
if "--scale" in sys.argv:
    scale = float(sys.argv[sys.argv.index("--scale") + 1])
    args.remove(sys.argv[sys.argv.index("--scale") + 1])
out, ins = args[0], args[1:]
tiles = []
for p in ins:
    im = Image.open(p).convert("RGBA")
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    tiles.append(bg)
sheet = Image.new("RGB", (sum(t.width for t in tiles), max(t.height for t in tiles)), (60, 60, 60))
x = 0
for t in tiles:
    sheet.paste(t.convert("RGB"), (x, 0))
    x += t.width
sheet.save(out)
print(out, sheet.size)
