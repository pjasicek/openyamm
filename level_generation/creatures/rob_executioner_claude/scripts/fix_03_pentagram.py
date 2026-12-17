#!/usr/bin/env python3
"""After prep_ex.py: 03's flipped pentagram (an edge-on ellipse cut by the chest silhouette) keeps a doubled ring.
04's flip came out clean, and 04 mirrored sees the same side of the chest within a few pixels, so 03's emblem is
replaced by 04's corrected one mirrored: inside 03's chest window, the union of both views' gold pixels (dilated
3 px) takes the mirrored 04 pixels (shifted by the best match of the surrounding scales), feathered 2 px; only where
both are opaque. Args: <uploads dir> (rewrites 03_left.png; keeps 03_left_prepex.png) <sheet png>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps, ImageFilter
U = Path(sys.argv[1]); SHEET = sys.argv[2]
src = U / '03_left_prepex.png'
if not src.exists():
    Image.open(U / '03_left.png').save(src)
a = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32)
m = np.asarray(ImageOps.mirror(Image.open(U / '04_right.png').convert('RGBA'))).astype(np.float32)
x0, y0, x1, y1 = 355, 480, 455, 655


def gold(img):
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    return (r > 110) & (g > 80) & (r - b > 55) & (g - b > 25) & (img[..., 3] > 200)


best = None
win = (slice(y0, y1), slice(x0, x1))
ga = gold(a[win])
for dy in range(-6, 7):
    for dx in range(-8, 9):
        mm = np.roll(np.roll(m, dy, 0), dx, 1)[win]
        ok = (~ga) & (~gold(mm)) & (a[win][..., 3] > 200) & (mm[..., 3] > 200)
        if ok.sum() < 500:
            continue
        e = np.abs(a[win][..., :3] - mm[..., :3]).mean(-1)[ok].mean()
        if best is None or e < best[0]:
            best = (e, dy, dx)
e, dy, dx = best
mm = np.roll(np.roll(m, dy, 0), dx, 1)
region = np.zeros(a.shape[:2], bool)
region[win] = ga | gold(mm[win])
reg = np.asarray(Image.fromarray(region.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(7)))
w = np.asarray(Image.fromarray(reg).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32) / 255
w *= (a[..., 3] > 200) & (mm[..., 3] > 200)
out = a.copy()
out[..., :3] = a[..., :3] * (1 - w[..., None]) + mm[..., :3] * w[..., None]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA').save(U / '03_left.png')
print('FIX03 shift', dy, dx, 'scale match error', round(float(e), 1), 'replaced px', int((w > 0.5).sum()))
crop = lambda img: Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).crop((x0, y0, x1, y1)).resize(((x1 - x0) * 4, (y1 - y0) * 4), Image.NEAREST)
sh = Image.new('RGBA', ((x1 - x0) * 12 + 20, (y1 - y0) * 4), (40, 40, 40, 255))
for i, im in enumerate((a, mm, out)):
    sh.paste(crop(im), (i * ((x1 - x0) * 4 + 10), 0))
sh.save(SHEET)
