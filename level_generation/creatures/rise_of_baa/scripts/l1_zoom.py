#!/usr/bin/env python3
"""Lane L1 helper: enlarge a few native stand frames (for my own reading only, never a Codex/Meshy input).

    python3 l1_zoom.py <out.png> <scale> <frame.png> [<frame.png> ...]
"""
import sys
from PIL import Image

out, scale, frames = sys.argv[1], float(sys.argv[2]), sys.argv[3:]
ims = [Image.open(f).convert("RGBA") for f in frames]
ims = [im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS) for im in ims]
w = sum(im.width for im in ims) + 10 * (len(ims) - 1)
h = max(im.height for im in ims)
sheet = Image.new("RGBA", (w, h), (128, 128, 128, 255))
x = 0
for im in ims:
    sheet.alpha_composite(im, (x, 0))
    x += im.width + 10
sheet.convert("RGB").save(out)
print(out, sheet.size)
