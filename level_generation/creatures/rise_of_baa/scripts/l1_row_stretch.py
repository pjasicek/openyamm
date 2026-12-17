#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (coordinator item 6, prophet review): in a side view the face, collar and mantle front lie
20-49 px behind the base mask's profile. Each row between y0 and y1 is stretched horizontally so its front edge (the
outermost opaque x on the facing side, inside a column window) lands on the base master's front edge in the same row,
with the part behind the anchor x fixed (piecewise-linear: anchor -> anchor, front -> base front). The per-row moves
are smoothed over rows (Gaussian, SMOOTH rows) and faded in and out over FADE rows at the band's ends, never
negative. Alpha moves with the paint. The previous view goes to raw/pre_stretch/<view>.

    l1_row_stretch.py <view.png> <base view.png> <right|left> <anchor x> <y0> <y1> <x0,x1 window>
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

SMOOTH, FADE = 6.0, 20
v, bp, side = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
anchor, y0, y1 = (int(x) for x in sys.argv[4:7])
wx0, wx1 = (int(x) for x in sys.argv[7].split(","))
keep = v.parent / "raw/pre_stretch" / v.name
keep.parent.mkdir(parents=True, exist_ok=True)
if not keep.exists():
    shutil.copy2(v, keep)
im = np.asarray(Image.open(keep).convert("RGBA")).astype(np.float32)
ba = np.asarray(Image.open(bp).convert("RGBA"))[..., 3] > 127
h, w = im.shape[:2]


def front(mask_row):
    xs = np.where(mask_row[wx0:wx1])[0] + wx0
    if not len(xs):
        return None
    return xs[-1] if side == "right" else xs[0]


moves = np.zeros(h, np.float32)
fronts = {}
for y in range(y0, y1):
    e, t = front(im[y, :, 3] > 127), front(ba[y])
    if e is None or t is None:
        continue
    fronts[y] = e
    moves[y] = max(0.0, (t - e) if side == "right" else (e - t))
moves = ndimage.gaussian_filter1d(moves, SMOOTH)
ramp = np.ones(h, np.float32)
ys = np.arange(h)
ramp = np.clip(np.minimum(ys - y0, y1 - ys) / FADE, 0, 1)
moves *= ramp
out = im.copy()
xs = np.arange(w, dtype=np.float32)
for y in range(y0, y1):
    if y not in fronts or moves[y] < 0.3:
        continue
    e = fronts[y]
    if side == "right":
        dst = np.array([0, anchor, e + moves[y], w - 1], np.float32)
        src = np.array([0, anchor, e, w - 1], np.float32)
    else:
        dst = np.array([0, e - moves[y], anchor, w - 1], np.float32)
        src = np.array([0, e, anchor, w - 1], np.float32)
    sx = np.interp(xs, dst, src)
    for c in range(4):
        out[y, :, c] = np.interp(sx, xs, im[y, :, c])
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(v)
print(f"{v.name}: rows {y0}-{y1} front moved onto the base, largest {moves.max():.1f} px (row {int(moves.argmax())})")
