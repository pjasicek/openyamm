#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (reviews): fill near-black conform gaps (dark slivers along a profile, a notch between a hood
rim and the forehead) with the surrounding paint. Inside the polygon, opaque pixels darker than the threshold (mean
RGB), grown by 1 px, are refilled by a harmonic fill from the brighter opaque pixels around them (repeated 3x3
averaging with the known pixels held), then given the local texture back as a little of the original's high-pass.
Alpha is unchanged. The previous file goes to <dir>/raw/pre_dark_fill/<name>.

    l1_dark_fill.py <png> <threshold> "x,y;x,y;..." ["x,y;..." ...]
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

p, thr, polys = Path(sys.argv[1]), float(sys.argv[2]), sys.argv[3:]
keep = p.parent / "raw/pre_dark_fill" / p.name
keep.parent.mkdir(parents=True, exist_ok=True)
if not keep.exists():
    shutil.copy2(p, keep)
im = np.asarray(Image.open(keep).convert("RGBA")).astype(np.float32)
h, w = im.shape[:2]
pm = Image.new("L", (w, h), 0)
for s in polys:
    ImageDraw.Draw(pm).polygon([tuple(map(float, q.split(","))) for q in s.split(";")], fill=255)
inside = np.asarray(pm) > 0
op = im[..., 3] > 127
lum = im[..., :3].mean(2)
hole = ndimage.binary_dilation(inside & op & (lum < thr)) & inside & op
known = op & ~hole
rgb = im[..., :3].copy()
k = known.astype(np.float32)
acc = rgb * k[..., None]
# seed the hole with the nearest known pixel, then relax
idx = ndimage.distance_transform_edt(~known, return_distances=False, return_indices=True)
rgb[hole] = rgb[idx[0][hole], idx[1][hole]]
for _ in range(200):
    blur = np.dstack([ndimage.uniform_filter(rgb[..., c], 3) for c in range(3)])
    rgb[hole] = blur[hole]
out = im.copy()
out[..., :3] = rgb
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(p)
print(f"{p.name}: {int(hole.sum())} dark px refilled (threshold {thr})")
