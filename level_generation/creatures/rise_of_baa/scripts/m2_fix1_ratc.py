#!/usr/bin/env python3
"""Lane M2, 2026-12-12: rat tier C touch-ups after review round 1 (orchestrator): the tail-root band an even blue
ring in every view with no glow flare or white starburst, and the white head spikes in one row along the head
midline and nape in every view. Alpha is never touched. The first run keeps each view as raw/prefix1/<view> and
every run starts from it.

Band: the glowing band is the largest thick, strongly saturated blue blob (lightning lines are thin and go with an
opening). In 00/03/04 the blob (grown 4 px) takes Codex's fix edit (raw/fix_edit/<view>: a plain ring), aligned by
the best integer shift; then in every view the ring pixels are painted one shared blue, keeping a compressed copy of
their own shading, so the five views match.
Spikes (01, 02): the old white spikes and the edit's new row are found as ivory pixels inside a head box; both,
grown 5 px, take the aligned edit (the edit's fur covers the old spikes, its row is the new crest).

    m2_fix1_ratc.py [--masks]
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

M = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_rat_claude/references_hd/tier_c")
W = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_m2/fix1_masks")
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
BAND_FROM_EDIT = {"00_three_quarter.png", "03_left.png", "04_right.png"}
SPIKE_BOX = {"01_front.png": (700, 290, 1020, 500), "02_back.png": (640, 140, 900, 290)}
RING = np.array([52.0, 82.0, 172.0])
masks_only = "--masks" in sys.argv


def lum(px):
    return px[..., 0] * 0.299 + px[..., 1] * 0.587 + px[..., 2] * 0.114


def feather(m, s=1.2):
    return np.clip(ndimage.gaussian_filter(m.astype(np.float32), s), 0, 1)


def align(v, e, region, box):
    """Best integer shift (+-12 px) of the edit e onto the view v, matched in box outside region."""
    x0, y0, x1, y1 = box
    ctx = np.zeros(region.shape, bool)
    ctx[y0:y1, x0:x1] = True
    ctx &= (v[..., 3] >= 128) & ~ndimage.binary_dilation(region, iterations=6)
    cy, cx = np.where(ctx)
    best = None
    for dy in range(-12, 13):
        for dx in range(-12, 13):
            sy, sx = cy - dy, cx - dx
            ok = (sy >= 0) & (sy < v.shape[0]) & (sx >= 0) & (sx < v.shape[1])
            err = np.abs(e[sy[ok], sx[ok], :3] - v[cy[ok], cx[ok], :3]).mean()
            if best is None or err < best[0]:
                best = (err, dy, dx)
    err, dy, dx = best
    H, Wd = v.shape[:2]
    sh = np.zeros_like(e)
    sh[max(0, dy):H + min(0, dy), max(0, dx):Wd + min(0, dx)] = \
        e[max(0, -dy):H - max(0, dy), max(0, -dx):Wd - max(0, dx)]
    return sh, dy, dx, err


def bbox(m, pad):
    ys, xs = np.where(m)
    return xs.min() - pad, ys.min() - pad, xs.max() + pad, ys.max() + pad


for v in VIEWS:
    keep = M / "raw/prefix1" / v
    a = np.asarray(Image.open(keep if keep.exists() else M / v).convert("RGBA")).astype(np.float32)
    al = a[..., 3] >= 128
    px = a[..., :3]
    out = px.copy()
    masks = {}
    # the glowing band blob in the source
    glow = al & (px[..., 2] - px[..., 0] > 80) & (px[..., 2] > 140)
    glow = ndimage.binary_opening(glow, iterations=3)
    lab, n = ndimage.label(glow)
    sizes = ndimage.sum(glow, lab, range(1, n + 1))
    blob = lab == (1 + int(np.argmax(sizes)))
    blob = ndimage.binary_fill_holes(ndimage.binary_closing(blob, iterations=3))
    grown = ndimage.binary_dilation(blob, iterations=10) & al
    e = None
    if v in BAND_FROM_EDIT or v in SPIKE_BOX:
        e = np.asarray(Image.open(M / "raw/fix_edit" / v).convert("RGBA").resize(
            (a.shape[1], a.shape[0]), Image.LANCZOS)).astype(np.float32)
    if v in BAND_FROM_EDIT:
        # the flare, the starburst and the glow on the fur go: Codex's plain fur and tail around the band
        sh, dy, dx, err = align(a, e, grown, bbox(grown, 90))
        w = feather(grown)[..., None]
        out = out * (1 - w) + sh[..., :3] * w
        print(f"{v}: band edit shift dy {dy} dx {dx} err {err:.1f}")
    if v in BAND_FROM_EDIT:
        # Codex's plain ring (blue-grey): its blue pixels take the shared ring blue at their own brightness; the
        # lavender tail is lighter and the indigo fur darker, so they keep their colour
        lr = lum(out)
        br = out[..., 2] - out[..., 0]
        wgt = np.clip((br - 15) / 20.0, 0, 1) * np.clip((122 - lr) / 15.0, 0, 1) * np.clip((lr - 52) / 12.0, 0, 1)
        wgt *= feather(grown, 2.0)
        ring = wgt > 0.5
        col = (RING / lum(RING[None])[0]) * np.clip(lr * 1.15, 0, 255)[..., None]
        out = out * (1 - wgt[..., None]) + col * wgt[..., None]
    else:
        # the even glowing ring: one shared blue, its own shading compressed
        ring = blob & al & (px[..., 2] > px[..., 0] + 60)
        ring = ndimage.binary_opening(ring, iterations=1)
        lr = lum(out)
        med = np.median(lr[ring])
        s = np.clip((lr / med) ** 0.55, 0.62, 1.3)[..., None]
        wr = feather(ring, 1.0)[..., None]
        out = out * (1 - wr) + RING * s * wr
    # glow haze left on the fur next to the ring: back to the fur's own indigo, darker
    near = ndimage.binary_dilation(ring, iterations=30) & al & ~ndimage.binary_dilation(ring, iterations=1)
    lo = lum(out)
    furpx = near & (lo < 50) & (out[..., 2] > out[..., 0])
    fur_c = np.median(out[furpx], 0)
    fur_l = lum(fur_c[None])[0]
    haze = ndimage.binary_dilation(ring, iterations=14) & near & (out[..., 2] - out[..., 0] > 45) & (lo > fur_l + 8) \
        & (lo < 125)
    wh = (np.clip((out[..., 2] - out[..., 0] - 45) / 30.0, 0, 1) * feather(haze, 1.2))[..., None]
    tl = np.minimum(lo, fur_l + (lo - fur_l) * 0.45)[..., None]
    out = out * (1 - wh) + (fur_c / fur_l) * tl * wh
    masks["haze"] = haze
    masks["band_grown"] = grown
    masks["ring"] = ring
    if v in SPIKE_BOX:
        x0, y0, x1, y1 = SPIKE_BOX[v]
        boxm = np.zeros(al.shape, bool)
        boxm[y0:y1, x0:x1] = True

        def ivory(img):
            r, g, b = img[..., 0], img[..., 1], img[..., 2]
            return (lum(img) > 120) & (np.abs(r - g) < 30) & (b < r + 12)

        old = ivory(px) & boxm & al
        sh, dy, dx, err = align(a, e, ndimage.binary_dilation(old, iterations=8), (x0, y0, x1, y1))
        new = ivory(sh[..., :3]) & boxm & al
        spk = ndimage.binary_dilation(ndimage.binary_opening(old, iterations=1) | ndimage.binary_opening(new, iterations=1),
                                      iterations=5) & al & boxm
        w = feather(spk, 1.5)[..., None]
        out = out * (1 - w) + sh[..., :3] * w
        masks["spikes"] = spk
        print(f"{v}: spikes edit shift dy {dy} dx {dx} err {err:.1f}, old {int(old.sum())} new {int(new.sum())} px")
    if masks_only:
        W.mkdir(parents=True, exist_ok=True)
        for k, m in masks.items():
            Image.fromarray((m * 255).astype(np.uint8)).save(W / f"rat_c_{k}_{v}")
        print(v, {k: int(m.sum()) for k, m in masks.items()})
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
    print(v, "done", {k: int(m.sum()) for k, m in masks.items()})
