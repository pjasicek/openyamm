#!/usr/bin/env python3
"""Lane M2, 2026-12-12: serpentfly tier C touch-ups after review round 1 (orchestrator): no orange speckles or lines
across the back, one row of orange-red dorsal points along the spine as Maestro shows, softer specular highlights on
the belly scales. Alpha is never touched. The first run keeps each view as raw/prefix1/<view>; every run starts
from it.

1. The body (polygon per view, read from grid crops: no head, no wings) takes Codex's fix edit
   (raw/fix_edit/<view>: the dorsal row painted, most speckles gone), aligned by the best integer shift, only where
   the edit itself covers the body (its own alpha >= 200, eroded 2 px), so the base outline keeps the master's paint.
2. Orange flecks left in the body (orange-yellow, not the red points) take the local scale colour (normalized blur
   of the non-fleck pixels).
3. Hard white highlights in the body (bright, low saturation) are compressed above a knee towards the local colour.

    m2_fix1_serpc.py [--masks]
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

M = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_serpentfly_claude/references_hd/tier_c")
W = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_m2/fix1_masks")
BODY = {
    "00_three_quarter.png": [(380, 340), (790, 336), (830, 330), (845, 312), (960, 300), (975, 330), (960, 380),
                             (945, 470), (945, 560), (1100, 600), (1100, 1024), (380, 1024)],
    "01_front.png": [(705, 436), (815, 436), (815, 1024), (705, 1024)],
    "02_back.png": [(738, 305), (803, 305), (812, 330), (812, 1024), (728, 1024), (728, 330)],
    "03_left.png": [(450, 250), (640, 260), (705, 282), (760, 302), (800, 330), (820, 450), (1150, 780),
                    (1150, 1000), (450, 1000)],
    "04_right.png": [(380, 340), (790, 330), (850, 305), (895, 292), (905, 282), (1000, 280), (1070, 300),
                     (1085, 330), (1060, 420), (1040, 450), (1040, 520), (1100, 560), (1100, 1024), (380, 1024)],
}
masks_only = "--masks" in sys.argv


def lum(px):
    return px[..., 0] * 0.299 + px[..., 1] * 0.587 + px[..., 2] * 0.114


def feather(m, s=1.5):
    return np.clip(ndimage.gaussian_filter(m.astype(np.float32), s), 0, 1)


def align(v, e, region):
    ys, xs = np.where(region)
    ctx = np.zeros(region.shape, bool)
    ctx[ys.min():ys.max(), xs.min():xs.max()] = True
    ctx &= (v[..., 3] >= 128) & (e[..., 3] >= 128)
    cy, cx = np.where(ctx)
    pick = np.arange(0, len(cy), 7)
    cy, cx = cy[pick], cx[pick]
    best = None
    for dy in range(-12, 13):
        for dx in range(-12, 13):
            sy, sx = cy - dy, cx - dx
            ok = (sy >= 0) & (sy < v.shape[0]) & (sx >= 0) & (sx < v.shape[1])
            # outline agreement: the edit's alpha against the view's
            err = np.abs(e[sy[ok], sx[ok], 3] - v[cy[ok], cx[ok], 3]).mean()
            if best is None or err < best[0]:
                best = (err, dy, dx)
    err, dy, dx = best
    H, Wd = v.shape[:2]
    sh = np.zeros_like(e)
    sh[max(0, dy):H + min(0, dy), max(0, dx):Wd + min(0, dx)] = \
        e[max(0, -dy):H - max(0, dy), max(0, -dx):Wd - max(0, dx)]
    return sh, dy, dx, err


for v, poly in BODY.items():
    keep = M / "raw/prefix1" / v
    a = np.asarray(Image.open(keep if keep.exists() else M / v).convert("RGBA")).astype(np.float32)
    al = a[..., 3] >= 128
    im = Image.new("L", (a.shape[1], a.shape[0]), 0)
    ImageDraw.Draw(im).polygon(poly, fill=255)
    body = (np.asarray(im) > 0) & al
    e = np.asarray(Image.open(M / "raw/fix_edit" / v).convert("RGBA").resize(
        (a.shape[1], a.shape[0]), Image.LANCZOS)).astype(np.float32)
    sh, dy, dx, err = align(a, e, body)
    cover = ndimage.binary_erosion(sh[..., 3] >= 200, iterations=2)
    use = body & cover
    w = (feather(ndimage.binary_erosion(np.asarray(im) > 0, iterations=2), 2.0) * feather(cover, 1.0))[..., None]
    out = a[..., :3] * (1 - w) + sh[..., :3] * w
    # 2. orange flecks (not the red dorsal points)
    r, g, b = out[..., 0], out[..., 1], out[..., 2]
    fleck = body & (r > 140) & (g > 85) & (r > g + 20) & (b < 0.6 * g) & (r - b > 90)
    fleck = ndimage.binary_dilation(fleck, iterations=1) & body
    good = (body & ~fleck).astype(np.float32)
    num = np.stack([ndimage.gaussian_filter(out[..., c] * good, 3.0) for c in range(3)], -1)
    den = ndimage.gaussian_filter(good, 3.0)[..., None]
    local = num / np.maximum(den, 1e-3)
    wf = feather(fleck, 0.8)[..., None]
    out = out * (1 - wf) + local * wf
    # 3. hard highlights
    l = lum(out)
    sat = out.max(-1) - out.min(-1)
    knee = 175.0
    hi = body & (l > knee) & (sat < 110)
    num = np.stack([ndimage.gaussian_filter(out[..., c] * (body & ~hi), 4.0) for c in range(3)], -1)
    den = ndimage.gaussian_filter((body & ~hi).astype(np.float32), 4.0)[..., None]
    base_c = num / np.maximum(den, 1e-3)
    tl = knee + (l - knee) * 0.35
    soft = base_c * (tl / np.maximum(lum(base_c), 1.0))[..., None]
    t = np.clip((l - knee) / 50.0, 0, 1)[..., None] * feather(hi, 0.8)[..., None]
    out = out * (1 - 0.7 * t) + np.clip(soft, 0, 255) * 0.7 * t
    print(f"{v}: edit shift dy {dy} dx {dx} outline err {err:.1f}, edit px {int(use.sum())}, flecks "
          f"{int(fleck.sum())}, highlights {int(hi.sum())}")
    if masks_only:
        W.mkdir(parents=True, exist_ok=True)
        for k, m in {"body": body, "use": use, "fleck": fleck, "hi": hi}.items():
            Image.fromarray((m * 255).astype(np.uint8)).save(W / f"serp_c_{k}_{v}")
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
