#!/usr/bin/env python3
"""Lane L1: composite a Codex region edit back into a conformed master, inside one region only.

The edit is aligned first (integer shift within +-12 px that best matches the view outside the region, inside the
base silhouette), then blended in over the region (polygon, feathered 3 px). The view keeps its own alpha (the base
alpha after a conform). The previous view is kept as raw/precomposite/<view> on the first run, and re-runs start
from it. Prints the shift and the match error.

    l1_edit_composite.py [--alpha] <view.png> <edit.png> "x,y;x,y;..." ["x,y;..." ...]

--alpha also takes the edit's alpha inside the region: for a conform source (raw/preconform/<view>), which is then
conformed again, so the edit's own outline meets the base outline through the conform fill.
"""
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

args = sys.argv[1:]
use_alpha = "--alpha" in args
args = [x for x in args if x != "--alpha"]
view, edit, polys = Path(args[0]), Path(args[1]), args[2:]
# a conform source (raw/preconform/<view>) keeps its backup beside it
pre = (view.parent.parent / "precomposite_source" / view.name) if view.parent.name == "preconform" else \
    (view.parent / "raw" / "precomposite" / view.name)
pre.parent.mkdir(parents=True, exist_ok=True)
if not pre.exists():
    Image.open(view).save(pre)
v = np.array(Image.open(pre).convert("RGBA")).astype(np.float32)
e = np.array(Image.open(edit).convert("RGBA").resize((v.shape[1], v.shape[0]), Image.LANCZOS)).astype(np.float32)
im = Image.new("L", (v.shape[1], v.shape[0]), 0)
d = ImageDraw.Draw(im)
for p in polys:
    d.polygon([tuple(float(c) for c in q.split(",")) for q in p.split(";") if q.strip()], fill=255)
reg = np.array(im) > 0
ys, xs = np.where(reg)
y0, y1, x0, x1 = max(0, ys.min() - 80), min(v.shape[0], ys.max() + 80), max(0, xs.min() - 80), \
    min(v.shape[1], xs.max() + 80)
ctx = (v[..., 3] >= 128) & ~ndimage.binary_dilation(reg, iterations=4)
ctx[:y0] = False
ctx[y1:] = False
ctx[:, :x0] = False
ctx[:, x1:] = False
cy, cx = np.where(ctx)
best = None
for dy in range(-12, 13):
    for dx in range(-12, 13):
        sy, sx = cy - dy, cx - dx
        ok = (sy >= 0) & (sy < v.shape[0]) & (sx >= 0) & (sx < v.shape[1])
        err = np.abs(e[sy[ok], sx[ok], :3] - v[cy[ok], cx[ok], :3]).mean()
        if best is None or err < best[0]:
            best = (err, dy, dx)
err, dy, dx = best
sh = np.zeros_like(e)
H, W = v.shape[:2]
sh[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = e[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]
w = ndimage.gaussian_filter(reg.astype(np.float32), 1.5)
w = np.clip(w, 0, 1)[..., None]
out = v.copy()
out[..., :3] = v[..., :3] * (1 - w) + sh[..., :3] * w
if use_alpha:
    out[..., 3] = np.where(ndimage.binary_dilation(reg, iterations=2), sh[..., 3], v[..., 3])
out[out[..., 3] == 0, :3] = 0
tmp = view.with_suffix(".tmp.png")
Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA").save(tmp)
os.replace(tmp, view)
print(f"{view.name}: edit shift dy {dy} dx {dx}, context error {err:.1f}, region {int(reg.sum())} px")
