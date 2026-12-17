#!/usr/bin/env python3
"""Lane L1, 2026-12-11: Codex closed the outlaw A cloak in 04 with a green star-marked panel the tier does not have.
Recolour that panel as the charcoal cloak: inside the polygon, green pixels take the cloak's colour at their own
lightness (lightness matched to the charcoal cloak's mean and spread), and the dark star marks are evened out to the
local median first.

    l1_cloak_grey.py <edit.png> <out.png> "x,y;x,y;..."
"""
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

src, dst, poly = sys.argv[1], sys.argv[2], sys.argv[3]
im = np.asarray(Image.open(src).convert("RGBA")).astype(np.float32)
pts = [tuple(int(v) for v in p.split(",")) for p in poly.split(";")]
pm = Image.new("L", (im.shape[1], im.shape[0]), 0)
ImageDraw.Draw(pm).polygon(pts, fill=255)
inside = (np.asarray(pm) > 0) & (im[..., 3] > 128)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
green = inside & ((r + g) / 2 - b > 9) & (g >= r - 3)
green = ndimage.binary_closing(green, iterations=3) & inside
cloak = inside & ~green & (np.abs(r - g) < 6) & (np.abs(g - b) < 6) & (r < 110)
L = im[..., :3].mean(axis=2)
med = ndimage.median_filter(L, size=41)
marks = green & (L < med - 7)
marks = ndimage.binary_dilation(ndimage.binary_opening(marks), iterations=5) & green
L2 = np.where(marks, med + ndimage.gaussian_filter(L - med, 1.0) * 0.2, L)
gm, gs = L2[green].mean(), L2[green].std()
cm, cs = L[cloak].mean(), L[cloak].std()
Ln = (L2 - gm) / max(gs, 1e-3) * cs + cm
tint = im[..., :3][cloak].mean(axis=0) / max(cm, 1e-3)
out = im.copy()
out[..., :3] = np.where(green[..., None], Ln[..., None] * tint, im[..., :3])
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(dst)
print(f"green {int(green.sum())} px, marks {int(marks.sum())} px, cloak ref {int(cloak.sum())} px, mean {cm:.1f}")
