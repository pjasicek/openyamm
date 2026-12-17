"""Lane L1: glaive gate sheet. Row 1: Maestro's frames and the enlarged head crops; row 2: 00 and 01; row 3: 02, 03,
04. Every image is scaled to its row's height, with its file name.
    l1_glaive_sheet.py <out.png> <native sheet> <head crops> <00> <01> <02> <03> <04>
"""
import sys

from PIL import Image, ImageDraw

out, nat, crops, v0, v1, v2, v3, v4 = sys.argv[1:9]
rows = [([nat, crops], 420), ([v0, v1], 520), ([v2, v3, v4], 380)]
tiles_rows = []
for paths, h in rows:
    tiles = []
    for p in paths:
        im = Image.open(p).convert("RGBA")
        bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
        bg.alpha_composite(im)
        t = bg.resize((round(im.width * h / im.height), h), Image.LANCZOS).convert("RGB")
        ImageDraw.Draw(t).text((6, 4), p.split("/")[-1], fill=(255, 255, 0))
        tiles.append(t)
    tiles_rows.append(tiles)
W = max(sum(t.width for t in r) + 8 * (len(r) - 1) for r in tiles_rows)
H = sum(r[0].height for r in tiles_rows) + 8 * (len(tiles_rows) - 1)
sheet = Image.new("RGB", (W, H), (40, 40, 40))
y = 0
for r in tiles_rows:
    x = 0
    for t in r:
        sheet.paste(t, (x, y))
        x += t.width + 8
    y += r[0].height + 8
sheet.save(out)
print(out, sheet.size)
