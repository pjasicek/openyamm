#!/usr/bin/env python3
"""Lane L6: where the light, low-saturation texels (sclera candidates) of a head texture are: their count, value, and
connected blobs with bounding boxes; writes a x4 crop of every blob of at least 20 texels side by side.
Usage: l6_white_find.py <family> <tier> <out png> [sat max 0.2] [value min 0.5] [texture name]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

CREATURES = Path(__file__).resolve().parents[2]
fam, tier, out = sys.argv[1], sys.argv[2], sys.argv[3]
smax = float(sys.argv[4]) if len(sys.argv) > 4 else 0.2
vmin = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
name = sys.argv[6] if len(sys.argv) > 6 else f'rob_head_{tier}_raw_graded.png'
P = CREATURES / f'rob_{fam}_claude'
img = np.asarray(Image.open(P / 'textures' / name).convert('RGB'))
col = img.astype(np.float64) / 255
tid = np.load(P / 'work' / 'head1_raster1024.npz')['tri_id']
mx, mn = col.max(-1), col.min(-1)
sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
w = (sat < smax) & (mx >= vmin) & (tid >= 0)
lab, n = ndimage.label(ndimage.binary_dilation(w, iterations=3))
print(fam, tier, 'white texels', int(w.sum()), 'mean value', round(float(mx[w].mean()), 3) if w.any() else '-')
crops = []
for i, sl in enumerate(ndimage.find_objects(lab)):
    cnt = int((w & (lab == i + 1)).sum())
    if cnt < 20:
        continue
    ys, xs = sl
    sel = w & (lab == i + 1)
    print(f'blob {i + 1}: texels {cnt} box x {xs.start}-{xs.stop} y {ys.start}-{ys.stop} value {mx[sel].mean():.3f} '
          f'rgb {(col[sel].mean(0) * 255).round().tolist()}')
    y0, y1 = max(ys.start - 12, 0), min(ys.stop + 12, 1024)
    x0, x1 = max(xs.start - 12, 0), min(xs.stop + 12, 1024)
    crops.append(Image.fromarray(img[y0:y1, x0:x1]).resize(((x1 - x0) * 4, (y1 - y0) * 4), Image.NEAREST))
if crops:
    W = sum(c.width for c in crops) + 8 * len(crops)
    H = max(c.height for c in crops)
    sheet = Image.new('RGB', (W, H), (40, 40, 40))
    x = 0
    for c in crops:
        sheet.paste(c, (x, 0))
        x += c.width + 8
    sheet.save(out)
    print('WROTE', out)
