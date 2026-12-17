#!/usr/bin/env python3
"""Lane L1 helper: stack several Maestro standing_views.png sheets over grey, each scaled to a common width.

    l1_stack_natives.py <out.png> <width> <set> [<set> ...]
"""
import sys

from PIL import Image

N = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native"
out, width = sys.argv[1], int(sys.argv[2])
tiles = []
for s in sys.argv[3:]:
    im = Image.open(f"{N}/{s}/standing_views.png").convert("RGBA")
    h = round(im.height * width / im.width)
    tiles.append(im.resize((width, h), Image.LANCZOS))
canvas = Image.new("RGBA", (width, sum(t.height + 8 for t in tiles)), (128, 128, 128, 255))
y = 0
for t in tiles:
    canvas.alpha_composite(t, (0, y))
    y += t.height + 8
canvas.save(out)
print(out, canvas.size)
