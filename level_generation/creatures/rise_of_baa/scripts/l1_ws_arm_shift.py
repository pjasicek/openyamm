#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (coordinator, water spirit reviews r1-r3): in the side views the near arm is drawn 25-40 px
behind the gorgon base's arm, and the conform below 0.47 cut it at the elbow (y ~478). Before the conform re-runs,
the drawn arm is moved onto the base arm: the arm inside a polygon drawn by Claude is lifted off its unconformed view
(raw/preconform/<view>), shifted forward by dx(y) (linear between keys, so no break) and pasted back over the body;
the place it leaves becomes transparent (inside the base outline the conform fills it, behind the back the keep
polygon keeps it empty). The first run saves the unconformed view as raw/preconform_orig/<view>, the source of
every re-run.

    l1_ws_arm_shift.py <tier dir> <view> "<poly x,y;...>" "<keys y:dx;y:dx;...>"
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

tier, view, poly_s, keys_s = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
orig = tier / "raw/preconform_orig" / view
orig.parent.mkdir(parents=True, exist_ok=True)
if not orig.exists():
    shutil.copy2(tier / "raw/preconform" / view, orig)
im = np.asarray(Image.open(orig).convert("RGBA")).astype(np.float32)
h, w = im.shape[:2]
poly = [tuple(map(float, p.split(","))) for p in poly_s.split(";")]
keys = sorted(tuple(map(float, k.split(":"))) for k in keys_s.split(";"))
ky, kd = np.array([k[0] for k in keys]), np.array([k[1] for k in keys])

pm = Image.new("L", (w, h), 0)
ImageDraw.Draw(pm).polygon(poly, fill=255)
arm = np.asarray(pm.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255.0
pw = arm.copy()
arm = pw * im[..., 3] / 255.0

# premultiplied arm layer, shifted per row by dx(y) (sampled at x - dx)
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
dx = np.interp(yy[:, 0], ky, kd, left=0.0, right=0.0).astype(np.float32)
sx = xx - dx[:, None]
layer = np.dstack([im[..., :3] * arm[..., None], arm])
shifted = np.dstack([ndimage.map_coordinates(layer[..., c], [yy, sx], order=1, mode="constant") for c in range(4)])

# the body without the arm, then the shifted arm over it
base_a = im[..., 3] / 255.0 * (1 - pw)
base_rgb = im[..., :3] * base_a[..., None]
a_out = shifted[..., 3] + base_a * (1 - shifted[..., 3])
rgb_pm = shifted[..., :3] + base_rgb * (1 - shifted[..., 3:4])
rgb = np.where(a_out[..., None] > 1e-4, rgb_pm / np.maximum(a_out[..., None], 1e-4), 0)
out = np.dstack([np.clip(rgb, 0, 255), np.clip(a_out * 255, 0, 255)]).round().astype(np.uint8)
out[out[..., 3] < 8] = 0
# drop specks (stray alpha islands under 200 px) the drawn view had in the open
lab, n = ndimage.label(out[..., 3] > 0)
if n > 1:
    sizes = ndimage.sum(np.ones(lab.shape), lab, range(1, n + 1))
    out[np.isin(lab, 1 + np.where(sizes < 200)[0])] = 0
Image.fromarray(out).save(tier / "raw/preconform" / view)
print(f"{tier.name}/{view}: arm {int((arm > 0.5).sum())} px shifted, dx keys {keys}")
