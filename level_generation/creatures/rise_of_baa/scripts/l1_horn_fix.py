#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (Executioner head masters): after the warp, make the paint's horn agree with the render's
horn inside given boxes. Where the render is horn and the paint is not (a flame tongue or skin over the horn end),
the paint takes horn texture; where the paint is horn and the render is hair or skin, it takes the paint's own
hair or skin. Fill by reflection: pixel p takes the paint at 2n - p, n being the nearest paint pixel of the wanted
class (n itself if the reflection is not of that class), so the texture continues instead of smearing. Alpha is
kept. The changed pixels are written to <dir>/raw/warp_debug/<view>_hornfix_mask.png.

    l1_horn_fix.py <master.png> <render.png> "<x0,y0,x1,y1;...>"      (in place)
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

from l1_exec_head_warp import horn_mask


def classes(a, horn):
    r, g, b = (a[..., i].astype(np.float32) for i in range(3))
    lum = (r + g + b) / 3
    dark = (lum < 62) & ~horn
    skin = ~horn & ~dark
    return dark, skin


path, render = sys.argv[1], sys.argv[2]
boxes = [tuple(int(v) for v in s.split(",")) for s in sys.argv[3].split(";") if s.strip()]
m = np.asarray(Image.open(path).convert("RGBA")).copy()
b = np.asarray(Image.open(render).convert("RGBA"))
H, W = m.shape[:2]
inbox = np.zeros((H, W), bool)
for x0, y0, x1, y1 in boxes:
    inbox[y0:y1, x0:x1] = True
opaque = (m[..., 3] > 127) & (b[..., 3] > 127)
hm, hb = horn_mask(m), horn_mask(b)
dm, sm = classes(m, hm)
db, sb = classes(b, hb)
out = m.copy()
changed = np.zeros((H, W), bool)
yy, xx = np.mgrid[0:H, 0:W]
for want_render, have_paint, name in ((hb & ~hm, hm, "horn"), (~hb & hm & db, dm & ~hm, "hair"),
                                      (~hb & hm & sb, sm & ~hm, "skin")):
    target = want_render & inbox & opaque
    target = ndimage.binary_opening(target, iterations=1)
    if not target.any():
        print(f"  {name}: 0 px")
        continue
    src = have_paint & (m[..., 3] > 127) & ~target
    _, (iy, ix) = ndimage.distance_transform_edt(~src, return_indices=True)
    ry = np.clip(2 * iy - yy, 0, H - 1)
    rx = np.clip(2 * ix - xx, 0, W - 1)
    use_r = src[ry, rx]
    sy = np.where(use_r, ry, iy)
    sx = np.where(use_r, rx, ix)
    # each connected piece first tries one shift of a whole patch (coherent texture): the smallest shift on rings of
    # 16 directions whose source lies in the wanted class for at least 85 % of the piece; reflection is the fallback
    lab, n = ndimage.label(target)
    shifted = 0
    for i in range(1, n + 1):
        piece = lab == i
        py, px = np.nonzero(piece)
        best = None
        for rad in (16, 24, 32, 44, 56, 70, 85):
            for k in range(16):
                ang = 2 * np.pi * k / 16
                oy, ox = int(round(rad * np.sin(ang))), int(round(rad * np.cos(ang)))
                qy, qx = py + oy, px + ox
                ok = (qy >= 0) & (qy < H) & (qx >= 0) & (qx < W)
                ok[ok] = src[qy[ok], qx[ok]]
                if ok.mean() >= 0.85 and (best is None or ok.mean() > best[0]):
                    best = (ok.mean(), oy, ox)
            if best is not None:
                break
        if best is not None:
            _, oy, ox = best
            qy, qx = np.clip(py + oy, 0, H - 1), np.clip(px + ox, 0, W - 1)
            good = src[qy, qx]
            sy[py[good], px[good]] = qy[good]
            sx[py[good], px[good]] = qx[good]
            shifted += int(good.sum())
    out[target, :3] = m[sy[target], sx[target], :3]
    changed |= target
    print(f"  {name}: {int(target.sum())} px ({shifted} by patch shift)")
# inside the filled region a 5 px median removes specks and patch corners; then a 1 px blur of its rim
med = np.stack([ndimage.median_filter(out[..., c], 5) for c in range(3)], -1)
out[changed & opaque, :3] = med[changed & opaque]
rim = ndimage.binary_dilation(changed, iterations=1) & ~ndimage.binary_erosion(changed, iterations=1)
soft = np.stack([ndimage.uniform_filter(out[..., c].astype(np.float32), 3) for c in range(3)], -1)
out[rim & opaque, :3] = np.round(soft[rim & opaque]).astype(np.uint8)
Image.fromarray(out).save(path)
dbg = os.path.join(os.path.dirname(path), "raw", "warp_debug", os.path.basename(path)[:-4] + "_hornfix_mask.png")
Image.fromarray((changed * 255).astype(np.uint8)).save(dbg)
print(f"{path}: horn fix {int(changed.sum())} px")
