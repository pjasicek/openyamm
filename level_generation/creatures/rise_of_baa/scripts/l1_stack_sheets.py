#!/usr/bin/env python3
"""Lane L1, 2026-12-11: stack review sheets into one, each scaled to a common width, on grey 128.

    l1_stack_sheets.py <out.png> <width> <sheet.png>...
"""
import sys

from PIL import Image

out, width, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = []
for f in files:
    im = Image.open(f).convert("RGBA")
    ims.append(im.resize((width, int(im.height * width / im.width)), Image.LANCZOS))
sheet = Image.new("RGBA", (width, sum(i.height for i in ims) + 12 * len(ims)), (128, 128, 128, 255))
y = 0
for im in ims:
    sheet.alpha_composite(im, (0, y))
    y += im.height + 12
sheet.save(out)
print(out, sheet.size)
