#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (item 15): the Ancient Vampire's 02_back and 04_right head masters as a recolour of the base
nosferatu views themselves (Codex redrew those two views larger, with the ears elsewhere, so their paint would land on
the wrong place of the base head). The base view keeps its alpha and shading; its sallow skin takes the pale ashen
skin of the accepted 03_left master by luminance quantiles (the same lightness rank gets the reference's median colour
at that rank). Kept as drawn: the eye disc, and in the mouth box the teeth (light, unsaturated) and the dark mouth.
In 04 the eye socket is darkened to Maestro's sunken grey-violet shadow.

    l1_vamp_recolour.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
G = C / "mm9_nosferatu_claude/references_head"
V = C / "rob_ancient_vampire_claude/references_hd/head"
JOBS = [("b_02_back_clean.png", "02_back.png", None, None),
        ("b_04_right_clean.png", "04_right.png", (895, 535, 20), (850, 725, 960, 835))]
BINS = 64


def hsv(rgb: np.ndarray):
    mx, mn = rgb.max(axis=-1), rgb.min(axis=-1)
    return mx, np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)


ref = np.asarray(Image.open(V / "03_left.png").convert("RGBA")).astype(np.float32)
rm = ref[..., 3] > 250
rm[:, :500] = False                       # the skull, ear and neck behind the face only
rgb_ref = ref[..., :3][rm]
lum_ref = rgb_ref.mean(axis=1)
order = np.argsort(lum_ref)
ramp = np.array([np.median(rgb_ref[order[int(i * len(order) / BINS):int((i + 1) * len(order) / BINS)]], axis=0)
                 for i in range(BINS)])
for src, dst, eye, mouth in JOBS:
    im = np.asarray(Image.open(G / src).convert("RGBA")).astype(np.float32)
    h, w = im.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    rgb = im[..., :3] / 255
    val, sat = hsv(rgb)
    keep = im[..., 3] == 0
    if eye:
        ex, ey, er = eye
        keep |= (xx - ex) ** 2 + (yy - ey) ** 2 < er ** 2
    if mouth:
        x0, y0, x1, y1 = mouth
        box = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
        keep |= box & (((val > 0.55) & (sat < 0.5)) | (val < 0.25))
    skin = ~keep
    lum = im[..., :3].mean(axis=2)
    ranks = np.zeros_like(lum)
    s_idx = np.argsort(lum[skin])
    r = np.empty(len(s_idx))
    r[s_idx] = np.arange(len(s_idx)) / max(len(s_idx) - 1, 1)
    ranks[skin] = r
    pos = ranks * (BINS - 1)
    lo = np.floor(pos).astype(int)
    hi = np.minimum(lo + 1, BINS - 1)
    f = (pos - lo)[..., None]
    new = ramp[lo] * (1 - f) + ramp[hi] * f
    out = im.copy()
    out[..., :3] = np.where(skin[..., None], new, im[..., :3])
    if eye:
        ex, ey, _ = eye
        d = ((xx - (ex - 10)) / 75.0) ** 2 + ((yy - (ey - 5)) / 48.0) ** 2
        k = np.clip(1.15 * (1 - d), 0, 1) ** 0.7 * skin
        socket = np.array([44, 36, 52], np.float32)
        out[..., :3] = out[..., :3] * (1 - 0.75 * k[..., None]) + socket * 0.75 * k[..., None]
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(V / dst)
    print(V / dst, f"skin {int(skin.sum())} px recoloured")
