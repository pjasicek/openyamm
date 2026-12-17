#!/usr/bin/env python3
"""Lane L1, 2026-12-11: one sheet of native sprite frames, each scaled up (nearest) on grey 128, for reading a prop or
a face.

    l1_native_frames.py <out.png> <scale> <frame.png>...
"""
import sys

from PIL import Image

out, scale, files = sys.argv[1], float(sys.argv[2]), sys.argv[3:]
ims = []
for f in files:
    im = Image.open(f).convert("RGBA")
    bb = im.getbbox()
    im = im.crop(bb) if bb else im
    ims.append(im.resize((int(im.width * scale), int(im.height * scale)), Image.NEAREST))
w = sum(i.width for i in ims) + 10 * (len(ims) + 1)
h = max(i.height for i in ims) + 20
sheet = Image.new("RGBA", (w, h), (128, 128, 128, 255))
x = 10
for im in ims:
    sheet.alpha_composite(im, (x, 10))
    x += im.width + 10
sheet.save(out)
print(out, sheet.size)
