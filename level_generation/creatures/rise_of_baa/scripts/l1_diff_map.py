#!/usr/bin/env python3
"""Lane L1, 2026-12-11: side by side: the Codex return, the render over grey, and where they differ (red > 25) with the
shell outline (ID mask) in cyan.

    l1_diff_map.py <out.png> <render rgba> <id mask> <return rgb> [scale]
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

out = sys.argv[1]
base = np.asarray(Image.open(sys.argv[2]).convert("RGBA")).astype(np.float32)
idm = np.asarray(Image.open(sys.argv[3]).convert("RGBA"))
r = np.asarray(Image.open(sys.argv[4]).convert("RGB")).astype(np.float32)
scale = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
a = base[..., 3:4] / 255.0
flat = base[..., :3] * a + 128.0 * (1 - a)
shell = (idm[..., :3].max(-1) > 128) & (idm[..., 3] > 0)
edge = shell & ~ndimage.binary_erosion(shell, iterations=2)
d = np.abs(r - flat).max(-1) > 25
m = flat * 0.4
m[d] = (255, 40, 40)
m[edge] = (0, 255, 255)
tiles = [Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)) for x in (r, flat, m)]
W, H = tiles[0].size
w, h = round(W * scale), round(H * scale)
sheet = Image.new("RGB", (3 * w + 12, h), (20, 20, 20))
for i, t in enumerate(tiles):
    sheet.paste(t.resize((w, h), Image.LANCZOS), (i * (w + 6), 0))
sheet.save(out)
print(out, sheet.size)
