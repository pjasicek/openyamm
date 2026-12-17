#!/usr/bin/env python3
"""Region-mask channels inside a UV box: mean weight per channel and the share of texels over 0.5, plus a sheet of
the channels (R, G, B, A as grey) for reading. Usage: mask_at.py <mask png> <x0,y0,x1,y1 fractions> <out png>"""
import sys
import numpy as np
from PIL import Image
m = np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype(float) / 255
b = [float(v) for v in sys.argv[2].split(',')]
H, W = m.shape[:2]
c = m[int(b[1] * H):int(b[3] * H), int(b[0] * W):int(b[2] * W)]
for k, name in enumerate('RGBA'):
    print(name, 'mean %.3f  >0.5 %.1f %%' % (c[..., k].mean(), (c[..., k] > 0.5).mean() * 100))
tiles = [Image.fromarray((c[..., k] * 255).astype(np.uint8)).convert('RGB') for k in range(4)]
w, h = tiles[0].size
sheet = Image.new('RGB', (w * 4 + 24, h), (255, 0, 255))
for k, t in enumerate(tiles):
    sheet.paste(t, (k * (w + 8), 0))
sheet.save(sys.argv[3])
