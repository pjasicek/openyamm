#!/usr/bin/env python3
"""Lane L1, 2026-12-11: the top band of a Maestro standing_views.png over grey 128, enlarged (nearest).

    l1_native_band.py <out.png> <standing_views.png> <band height px> <scale>
"""
import sys

from PIL import Image

out, src = sys.argv[1:3]
band = int(sys.argv[3])
scale = int(sys.argv[4])
im = Image.open(src).convert("RGBA")
im = im.crop((0, 0, im.width, band))
bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
bg.alpha_composite(im)
bg.resize((im.width * scale, im.height * scale), Image.NEAREST).convert("RGB").save(out)
print(out)
