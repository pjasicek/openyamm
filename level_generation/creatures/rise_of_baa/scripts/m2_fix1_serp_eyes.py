#!/usr/bin/env python3
"""Lane M2, 2026-12-12: serpentfly tier A eyes repainted bright emerald green (orchestrator's touch-up after review
round 1: Maestro's strongest feature). The eye circles are read by hand from grid crops (centre x, y, radius just
inside the rim ring, and an x limit where the head or neck covers a far eye); inside a circle the eyeball is the dark glossy pixels plus their white highlight, so head scales
that cover a far eye are left alone. Alpha is never touched. The first run keeps each view as raw/prefix1/<view> and
every run starts from it.

    m2_fix1_serp_eyes.py [--masks]
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

M = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_serpentfly_claude/references_hd")
W = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_m2/fix1_masks")
EYES = {
    "00_three_quarter.png": [(1009, 443, 30, None, None), (1081, 432, 27, 1064, None)],
    "01_front.png": [(725, 306, 25, None, None), (812, 306, 25, None, None)],
    "02_back.png": [(726, 302, 27, None, 741), (811, 302, 27, 796, None)],
    "03_left.png": [(410, 329, 33, None, None)],
    "04_right.png": [(1153, 384, 31, None, None)],
}
DARK = np.array([6.0, 70.0, 34.0])
MID = np.array([20.0, 185.0, 85.0])
BRIGHT = np.array([120.0, 255.0, 150.0])
masks_only = "--masks" in sys.argv


def lum(px):
    return px[..., 0] * 0.299 + px[..., 1] * 0.587 + px[..., 2] * 0.114


for v, circles in EYES.items():
    keep = M / "raw/prefix1" / v
    a = np.asarray(Image.open(keep if keep.exists() else M / v).convert("RGBA")).astype(np.float32)
    px = a[..., :3]
    l = lum(px)
    sat = px.max(-1) - px.min(-1)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    out = px.copy()
    allm = np.zeros(l.shape, bool)
    for cx, cy, r, xmin, xmax in circles:
        d = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2) / r
        circ = d <= 1.0
        if xmin is not None:
            circ &= xx >= xmin
        if xmax is not None:
            circ &= xx <= xmax
        greenish = px[..., 1] >= px[..., 0] - 4
        ball = circ & (((l < 75) & greenish) | ((l > 150) & (sat < 70)))
        ball = ndimage.binary_closing(ball, iterations=2) & circ
        ball = ndimage.binary_fill_holes(ball) & circ
        lab, n = ndimage.label(ball)
        if n > 1:
            sizes = ndimage.sum(ball, lab, range(1, n + 1))
            ball = lab == (1 + int(np.argmax(sizes)))
        allm |= ball
        sel = ball & (l < 150)
        lo, hi = np.percentile(l[sel], 5), np.percentile(l[sel], 97)
        t = np.clip((l - lo) / max(1.0, hi - lo), 0, 1)[..., None]
        # sphere shading: the ball is brighter toward the centre-top, darker at the rim
        shade = np.clip(1.0 - 0.5 * np.clip((d - 0.45) / 0.55, 0, 1), 0, 1)[..., None]
        col = DARK * (1 - t) + MID * t
        col = col * (0.55 + 0.6 * shade)
        col = np.where(t > 0.75, col + (BRIGHT - col) * ((t - 0.75) / 0.25) * 0.6, col)
        white = np.clip((l - 150) / 60.0, 0, 1)[..., None] * (sat < 70)[..., None]
        col = col * (1 - white) + px * white
        w = np.clip(ndimage.gaussian_filter(ball.astype(np.float32), 0.8), 0, 1)[..., None]
        out = out * (1 - w) + col * w
    if masks_only:
        W.mkdir(parents=True, exist_ok=True)
        Image.fromarray((allm * 255).astype(np.uint8)).save(W / f"serp_a_eyes_{v}")
        print(v, int(allm.sum()))
        continue
    if not keep.exists():
        keep.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(M / v, keep)
    res = a.copy()
    res[..., :3] = np.clip(out, 0, 255)
    res[res[..., 3] == 0, :3] = 0
    tmp = M / (v + ".tmp.png")
    Image.fromarray(res.round().astype(np.uint8), "RGBA").save(tmp)
    tmp.replace(M / v)
    print(v, "eyes", int(allm.sum()), "px")
