#!/usr/bin/env python3
"""Lane M2, 2026-12-12: earth elemental tier C (Magma) touch-up after review: broad molten patches on the chest,
belly, thighs and back. Codex's edit per view (raw/fix_edit/<view>, m2_earthc_lava_codex.sh) is aligned by the best
integer shift and composited inside hand-read body polygons (chest, belly, back, upper thighs; never the head with its
glowing eyes, the arms, fists, lower legs or feet), only where the edit covers the figure (its alpha >= 200, eroded
2 px), with a feathered edge. Alpha is never touched. The first run keeps each view as raw/prelava/<view>; re-runs
start from it.

    m2_earthc_lava.py
"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

M = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_earth_elemental_claude/references_hd/tier_c")
# (polygons to take, polygons to leave) per view, canvas coordinates of the 1024 x 1536 masters
REGIONS = {
    "00_three_quarter.png": (
        [[(260, 300), (440, 250), (470, 320), (600, 330), (700, 300), (735, 380), (720, 600), (690, 750),
          (660, 1150), (300, 1150), (290, 950), (265, 700), (250, 450)]],
        [[(420, 30), (680, 30), (680, 340), (560, 350), (440, 300)]]),
    "01_front.png": (
        [[(230, 300), (420, 260), (440, 300), (580, 300), (600, 260), (780, 310), (790, 550), (770, 750),
          (760, 1150), (220, 1150), (225, 750), (215, 550)]],
        [[(390, 30), (610, 30), (610, 310), (390, 310)]]),
    "02_back.png": (
        [[(220, 260), (420, 230), (580, 230), (780, 260), (800, 500), (770, 700), (760, 1150), (230, 1150),
          (230, 700), (200, 500)]],
        [[(400, 30), (600, 30), (600, 230), (400, 230)]]),
    "03_left.png": (
        [[(350, 330), (540, 300), (540, 780), (400, 760), (360, 560)],
         [(690, 300), (770, 330), (770, 980), (640, 980), (650, 700)],
         [(420, 980), (760, 960), (740, 1150), (440, 1150)]],
        [[(320, 30), (780, 30), (780, 300), (320, 320)]]),
    "04_right.png": (
        [[(300, 320), (520, 290), (550, 640), (560, 1000), (330, 1000)],
         [(580, 300), (760, 330), (760, 520), (600, 540)],
         [(320, 980), (680, 960), (660, 1150), (340, 1150)]],
        [[(480, 30), (800, 30), (800, 370), (480, 300)]]),
}


def poly_mask(shape, polys):
    im = Image.new("L", (shape[1], shape[0]), 0)
    d = ImageDraw.Draw(im)
    for p in polys:
        d.polygon(p, fill=255)
    return np.asarray(im) > 0


def align(v, e, region):
    ctx = (v[..., 3] >= 128) & (e[..., 3] >= 128) & ~ndimage.binary_dilation(region, iterations=4)
    cy, cx = np.where(ctx)
    pick = np.arange(0, len(cy), 7)
    cy, cx = cy[pick], cx[pick]
    best = None
    for dy in range(-12, 13):
        for dx in range(-12, 13):
            sy, sx = cy - dy, cx - dx
            ok = (sy >= 0) & (sy < v.shape[0]) & (sx >= 0) & (sx < v.shape[1])
            err = np.abs(e[sy[ok], sx[ok], :3] - v[cy[ok], cx[ok], :3]).mean()
            if best is None or err < best[0]:
                best = (err, dy, dx)
    err, dy, dx = best
    H, W = v.shape[:2]
    sh = np.zeros_like(e)
    sh[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = \
        e[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]
    return sh, dy, dx, err


for v, (take, leave) in REGIONS.items():
    keep = M / "raw/prelava" / v
    a = np.asarray(Image.open(keep if keep.exists() else M / v).convert("RGBA")).astype(np.float32)
    region = poly_mask(a.shape, take) & ~ndimage.binary_dilation(poly_mask(a.shape, leave), iterations=8)
    e = np.asarray(Image.open(M / "raw/fix_edit" / v).convert("RGBA").resize(
        (a.shape[1], a.shape[0]), Image.LANCZOS)).astype(np.float32)
    sh, dy, dx, err = align(a, e, region)
    cover = ndimage.binary_erosion(sh[..., 3] >= 200, iterations=2)
    w = np.clip(ndimage.gaussian_filter((region & cover).astype(np.float32), 6.0), 0, 1)
    w = (w * (a[..., 3] >= 1))[..., None]
    out = a.copy()
    out[..., :3] = a[..., :3] * (1 - w) + sh[..., :3] * w
    out[out[..., 3] == 0, :3] = 0
    if not keep.exists():
        keep.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(M / v, keep)
    tmp = M / (v + ".tmp.png")
    Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8), "RGBA").save(tmp)
    tmp.replace(M / v)
    print(f"{v}: edit shift dy {dy} dx {dx} context err {err:.1f}, region {int((region & cover).sum())} px")
