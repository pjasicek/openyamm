#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (plate woman N head_v8): fits one Codex return (painted over a v7 head render on flat grey 128)
back onto the render.

1. The return is scaled to the render's canvas; its figure is what differs from the grey 128 background (smoothed,
   holes filled, the biggest parts kept), written as raw/rgba_<view>.png.
2. l1_exec_head_warp.py: an optional per-axis scale and shift by alpha IoU (--prealign), then a thin-plate spline from
   the outline pairs, onto the render's alpha -> raw/warp_<view>.png (+ debug).
3. Conform: alpha = the render's alpha exactly; render pixels the warped paint does not cover take the nearest warped
   pixel mirrored across the edge (thin rims only).

    l1_plate_n_v8_finish.py <tier dir> <view> <codex return png> [--no-prealign] [--maxd 30] [--pairs "..."]
                            [--anchor-boxes "..."]
Writes <tier dir>/<view>.png and prints the warp's numbers.
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

S = Path(__file__).resolve().parent

ap = argparse.ArgumentParser()
ap.add_argument("tier_dir")
ap.add_argument("view")
ap.add_argument("ret")
ap.add_argument("--no-prealign", action="store_true")
ap.add_argument("--maxd", default="30")
ap.add_argument("--pairs", default="")
ap.add_argument("--anchor-boxes", default="")
a = ap.parse_args()
D = Path(a.tier_dir)
base_p = D / "base_views" / f"{a.view}.png"
base = np.asarray(Image.open(base_p).convert("RGBA")).astype(np.float32)
H, W = base.shape[:2]
ret = Image.open(a.ret).convert("RGB")
if ret.size != (W, H):
    print(f"   return {ret.size} -> {W}x{H}")
    ret = ret.resize((W, H), Image.LANCZOS)
r = np.asarray(ret).astype(np.float32)
diff = ndimage.gaussian_filter(np.abs(r - 128.0).max(-1), 1.5)
fig = diff > 9
fig = ndimage.binary_closing(fig, iterations=3)
fig = ndimage.binary_fill_holes(fig)
# parts Codex left unpainted (flat grey inside a traced outline line) are not paint; the thin traced line goes with
# the opening
fig &= ~ndimage.binary_opening(np.abs(r - 128.0).max(-1) <= 4, iterations=2)
fig = ndimage.binary_opening(fig, iterations=3)
lab, n = ndimage.label(fig)
if n:
    sizes = ndimage.sum(fig, lab, range(1, n + 1))
    fig = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s >= 0.02 * sizes.max()])
# the return's edge carries a pale halo (anti-aliasing onto the grey, sharpening): drop a 3 px rim before the warp; it is
# refilled from inside afterwards
fig = ndimage.binary_erosion(fig, iterations=3)
rgba = np.concatenate([r, (fig * 255.0)[..., None]], -1).astype(np.uint8)
rgba[~fig] = 0
raw = D / "raw"
raw.mkdir(exist_ok=True)
Image.fromarray(rgba).save(raw / f"rgba_{a.view}.png")
cmd = [sys.executable, str(S / "l1_exec_head_warp.py"), "--src", str(raw / f"rgba_{a.view}.png"), "--base",
       str(base_p), "--out", str(raw / f"warp_{a.view}.png"), "--debug", str(raw / f"warpdbg_{a.view}.png"),
       "--maxd", a.maxd, "--step", "8"]
if not a.no_prealign:
    cmd.append("--prealign")
if a.pairs:
    cmd += ["--pairs", a.pairs]
if a.anchor_boxes:
    cmd += ["--anchor-boxes", a.anchor_boxes]
subprocess.run(cmd, check=True)
w = np.asarray(Image.open(raw / f"warp_{a.view}.png").convert("RGBA")).astype(np.float32)
ba = base[..., 3] > 127
good = ndimage.binary_erosion(w[..., 3] > 200, iterations=2)
need = (base[..., 3] > 0) & ~good
out = w[..., :3].copy()
if need.any():
    _, (iy, ix) = ndimage.distance_transform_edt(~good, return_indices=True)
    ys, xs = np.nonzero(need)
    qy, qx = iy[ys, xs], ix[ys, xs]
    done = np.zeros(ys.shape, bool)
    for f in (1.0, 0.5, 0.0):
        sy = np.clip(np.round(qy + f * (qy - ys)), 0, H - 1).astype(int)
        sx = np.clip(np.round(qx + f * (qx - xs)), 0, W - 1).astype(int)
        ok = ~done & good[sy, sx]
        out[ys[ok], xs[ok]] = w[sy[ok], sx[ok], :3]
        done |= ok
res = np.concatenate([np.clip(np.round(out), 0, 255), base[..., 3:4]], -1).astype(np.uint8)
res[base[..., 3] == 0] = 0
Image.fromarray(res).save(D / f"{a.view}.png")
print(f"{D / (a.view + '.png')}: rim refilled {int(need.sum())} px (render alpha {int(ba.sum())} px)")
