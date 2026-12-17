#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (reviews): mark an area of a master magenta for a Codex region repaint (l1_region_edit.sh
reads raw/conform_gaps_<view>). The area is the polygon, narrowed to the opaque pixels of the view and, with --base,
to the base master's pixels of one colour class there (a part the base shows that the master dropped or painted as
something else, e.g. a hip pouch: "brown" = warm hue, saturation > 0.25, value 35-170). Also writes the mask as
raw/mark_mask_<view> for the composite.

    l1_mark_region.py <view.png> "x,y;..." [--base <base view.png> --class brown|any] [--grow N] [--add-base-alpha]

--add-base-alpha also marks base-opaque pixels in the polygon that the master leaves transparent (and makes them
opaque magenta in the marked copy).
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument("view")
ap.add_argument("poly", nargs="+")
ap.add_argument("--base")
ap.add_argument("--cls", "--class", dest="cls", default="any")
ap.add_argument("--grow", type=int, default=1)
ap.add_argument("--add-base-alpha", action="store_true")
ap.add_argument("--only-missing", action="store_true", help="mark only base-opaque pixels the master leaves transparent")
a = ap.parse_args()

v = Path(a.view)
im = np.asarray(Image.open(v).convert("RGBA")).copy()
h, w = im.shape[:2]
pm = Image.new("L", (w, h), 0)
for s in a.poly:
    ImageDraw.Draw(pm).polygon([tuple(map(float, q.split(","))) for q in s.split(";")], fill=255)
inside = np.asarray(pm) > 0
op = im[..., 3] > 127
m = inside & op
if a.base:
    b = np.asarray(Image.open(a.base).convert("RGBA")).astype(np.float32)
    bo = b[..., 3] > 127
    if a.cls == "brown":
        rgb = b[..., :3]
        mx, mn = rgb.max(2), rgb.min(2)
        sat = (mx - mn) / np.maximum(mx, 1)
        cls = (rgb[..., 0] > rgb[..., 1]) & (rgb[..., 1] >= rgb[..., 2] - 4) & (sat > 0.25) & (mx > 35) & (mx < 170)
        cls = ndimage.binary_opening(cls, iterations=1)
        cls = ndimage.binary_fill_holes(ndimage.binary_closing(cls, iterations=2))
    elif a.cls == "halo":    # a bright saturated orange-yellow glow
        rgb = b[..., :3]
        mx, mn = rgb.max(2), rgb.min(2)
        cls = (rgb[..., 0] > 190) & (rgb[..., 1] > 90) & ((mx - mn) / np.maximum(mx, 1) > 0.35)
        cls = ndimage.binary_fill_holes(ndimage.binary_closing(cls, iterations=2))
    elif a.cls == "green":    # a green garment of the base (g above r and b)
        rgb = b[..., :3]
        cls = (rgb[..., 1] > rgb[..., 0] + 12) & (rgb[..., 1] > rgb[..., 2] + 4)
        cls = ndimage.binary_opening(cls, iterations=1)
        cls = ndimage.binary_fill_holes(ndimage.binary_closing(cls, iterations=3))
    else:
        cls = np.ones_like(bo)
    m = inside & bo & cls & (op | a.add_base_alpha)
    if a.only_missing:
        m = inside & bo & cls & ~op
        a.add_base_alpha = True
if a.grow:
    m = ndimage.binary_dilation(m, iterations=a.grow) & inside & (op | a.add_base_alpha)
im[m] = (255, 0, 255, 255)
d = v.parent / "raw"
d.mkdir(parents=True, exist_ok=True)
Image.fromarray(im).save(d / f"conform_gaps_{v.name}")
Image.fromarray((m * 255).astype(np.uint8)).save(d / f"mark_mask_{v.name}")
ys, xs = np.where(m)
print(f"{v.name}: {int(m.sum())} px marked" + (f", box {xs.min()},{ys.min()},{xs.max()},{ys.max()}" if m.any() else ""))
