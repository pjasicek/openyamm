"""Full-res overlay crop. Usage: r3_zoom.py <master> <base_or_-> <x0> <y0> <x1> <y1> <scale> <out>
Master composited on grey; base outline in red, new-only tinted blue, base-only tinted red (when base given)."""
import sys

import numpy as np
from PIL import Image

master, base, x0, y0, x1, y1, sc, out = sys.argv[1:9]
x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
sc = float(sc)
a = np.array(Image.open(master).convert('RGBA')).astype(np.float32)
al = a[:, :, 3:4] / 255.0
comp = a[:, :, :3] * al + 128 * (1 - al)
if base != '-':
    b = np.array(Image.open(base).convert('RGBA'))
    m = a[:, :, 3] > 127
    bm = b[:, :, 3] > 127
    comp[m & ~bm] = comp[m & ~bm] * 0.5 + np.array([0, 80, 255]) * 0.5
    comp[~m & bm] = comp[~m & bm] * 0.5 + np.array([255, 40, 40]) * 0.5
    e = bm & ~(np.roll(bm, 1, 0) & np.roll(bm, -1, 0) & np.roll(bm, 1, 1) & np.roll(bm, -1, 1))
    comp[e] = [255, 0, 0]
img = Image.fromarray(comp.clip(0, 255).astype(np.uint8)).crop((x0, y0, x1, y1))
img = img.resize((int((x1 - x0) * sc), int((y1 - y0) * sc)), Image.LANCZOS if sc < 1 else Image.NEAREST)
img.save(out)
