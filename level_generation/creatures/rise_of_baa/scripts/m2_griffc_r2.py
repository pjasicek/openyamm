#!/usr/bin/env python3
"""Lane M2, 2026-12-12: griffin tier C review round 2 (identity). The head and neck (polygon per view, read from grid
crops) take Codex's edit (raw/fix_edit/<view>: Maestro's steel helm, gold-tipped ear guards, silver neck guard over a
white bib), aligned by the best integer shift and used only where the edit itself covers the figure (its alpha >= 200,
eroded 2 px). Then the yellow front legs (outside the head polygon, so the beak stays yellow) are pulled towards
Maestro's cream. Alpha is never touched. The first run keeps each view as raw/prer2/<view>; re-runs start from it.

    m2_griffc_r2.py [--legs-only]
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

M = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_griffin_claude/references_hd/tier_c")
HEAD = {
    "00_three_quarter.png": [(475, 265), (730, 265), (745, 450), (750, 605), (560, 612), (482, 560), (475, 450)],
    "01_front.png": [(648, 240), (892, 240), (897, 400), (892, 592), (648, 592), (643, 400)],
    "02_back.png": [(680, 195), (840, 195), (846, 330), (832, 422), (690, 422), (674, 330)],
    "03_left.png": [(212, 298), (500, 298), (520, 420), (540, 520), (560, 602), (360, 604), (238, 562), (212, 450)],
    "04_right.png": [(1112, 290), (1300, 290), (1412, 420), (1412, 562), (1300, 622), (1130, 642), (1112, 500)],
}
CREAM = np.array([236.0, 222.0, 160.0])
legs_only = "--legs-only" in sys.argv


def lum(px):
    return px[..., 0] * 0.299 + px[..., 1] * 0.587 + px[..., 2] * 0.114


def feather(m, s=1.5):
    return np.clip(ndimage.gaussian_filter(m.astype(np.float32), s), 0, 1)


def align(v, e, region):
    ys, xs = np.where(region)
    ctx = np.zeros(region.shape, bool)
    ctx[max(0, ys.min() - 60):ys.max() + 60, max(0, xs.min() - 60):xs.max() + 60] = True
    ctx &= ~ndimage.binary_dilation(region, iterations=4)
    ctx &= (v[..., 3] >= 128) & (e[..., 3] >= 128)
    cy, cx = np.where(ctx)
    pick = np.arange(0, len(cy), 5)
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


for v, poly in HEAD.items():
    keep = M / "raw/prer2" / v
    a = np.asarray(Image.open(keep if keep.exists() else M / v).convert("RGBA")).astype(np.float32)
    im = Image.new("L", (a.shape[1], a.shape[0]), 0)
    ImageDraw.Draw(im).polygon(poly, fill=255)
    head = np.asarray(im) > 0
    out = a[..., :3].copy()
    msg = ""
    if not legs_only:
        e = np.asarray(Image.open(M / "raw/fix_edit" / v).convert("RGBA").resize(
            (a.shape[1], a.shape[0]), Image.LANCZOS)).astype(np.float32)
        sh, dy, dx, err = align(a, e, head)
        cover = ndimage.binary_erosion(sh[..., 3] >= 200, iterations=2)
        # the base's thin ear tufts and crown feathers reach where the edit's wider guards do not: those pixels take
        # the nearest covered edit pixel inside the head, so no white feather fringe is left around the steel
        src = cover & head
        _, (iy, ix) = ndimage.distance_transform_edt(~src, return_indices=True)
        fill = sh[iy, ix, :3]
        fill = np.where(src[..., None], sh[..., :3], ndimage.uniform_filter(fill, size=(3, 3, 1)))
        w = feather(ndimage.binary_erosion(head, iterations=2), 2.0)[..., None]
        out = out * (1 - w) + fill * w
        # gold ear-guard tips: each of the edit's gold tips (a connected gold blob) gilds the top of the base tuft
        # under it to the same length, keeping the steel's shading
        er, eg, eb = sh[..., 0], sh[..., 1], sh[..., 2]
        gold = head & cover & (er > 150) & (eg > 0.62 * er) & (eb < 0.55 * eg)
        lab, n = ndimage.label(ndimage.binary_opening(gold, iterations=1))
        base_a = a[..., 3] >= 128
        gilt = np.zeros(head.shape, bool)
        for k in range(1, n + 1):
            ys, xs = np.where(lab == k)
            if len(ys) < 60 or ys.mean() > np.where(head)[0].min() + 140:
                continue
            length = ys.max() - ys.min() + 1
            x0, x1 = xs.min() - 12, xs.max() + 12
            cols = base_a[:, x0:x1] & head[:, x0:x1]
            top = np.where(cols.any(1))[0].min()
            g = np.zeros(head.shape, bool)
            g[top:top + length, x0:x1] = cols[top:top + length]
            gilt |= g
        if gilt.any():
            gp = sh[gold, :3]
            gmean = gp.mean(0)
            l = lum(out)
            tgt = gmean / lum(gmean[None])[0] * np.clip(l * 1.05, 0, 255)[..., None]
            wg = feather(gilt, 1.0)[..., None]
            out = out * (1 - wg) + tgt * wg
        msg = (f"edit shift dy {dy} dx {dx} context err {err:.1f}, head {int(src.sum())} px, "
               f"filled {int((head & base_a & ~src).sum())} px, gilt {int(gilt.sum())} px; ")
    # front legs: golden yellow -> Maestro's cream, keeping each pixel's brightness
    r, g, b = out[..., 0], out[..., 1], out[..., 2]
    yellow = (a[..., 3] >= 1) & ~ndimage.binary_dilation(head, iterations=3) & (r > 120) & (g > 0.72 * r) \
        & (b < 0.62 * g) & (r - b > 70)
    yellow = ndimage.binary_closing(yellow, iterations=1)
    l = lum(out)
    tgt = (CREAM / lum(CREAM[None])[0]) * np.clip(l * 1.08, 0, 255)[..., None]
    sat = np.clip((r - b - 70) / 50.0, 0, 1)
    wl = (feather(yellow, 0.8) * sat * 0.85)[..., None]
    out = out * (1 - wl) + tgt * wl
    msg += f"legs {int(yellow.sum())} px"
    if not keep.exists():
        keep.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(M / v, keep)
    res = a.copy()
    res[..., :3] = np.clip(out, 0, 255)
    res[res[..., 3] == 0, :3] = 0
    tmp = M / (v + ".tmp.png")
    Image.fromarray(res.round().astype(np.uint8), "RGBA").save(tmp)
    tmp.replace(M / v)
    print(v, msg)
