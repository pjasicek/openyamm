#!/usr/bin/env python3
"""Tier B belt: the passed masters draw a thin gold rope at the waist; Maestro's Berserker (xm1251) and the brief have a
belt of bronze plates (reviewers r1-r3, orchestrator note 2026-12-11). Repaints the rope as a band of riveted bronze
plates inside the figure (alpha never changes, asserted).

Per view: rope texels = gold hue 22-55 deg, saturation >= 0.30, value >= 0.30 in the waist rows (ROWS); per column the
rope's top and bottom rows (median-smoothed along x), the band = the rope widened to BAND px about its centre line.
Plates run along the band (arc length along x), PLATE px long with a dark 3 px seam, a lit upper rim, a shaded lower
rim and two rivets per plate; the original image's blurred luminance keeps the body's roundness on the band.

Usage: belt_plates.py <src dir> <out dir> [views...]   (default views 00_three_quarter 01_front 02_back 03_left 04_right)
Writes <out>/<view>.png and review/masters_prep/belt_<view>.png (before | after crop)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
src, out = Path(sys.argv[1]), Path(sys.argv[2])
views = sys.argv[3:] or ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
out.mkdir(parents=True, exist_ok=True)
ROWS = (0.44, 0.64)
BAND = 24          # px minimum band height (the rope is about 14-18 px)
MIN_RUN = 50       # px: shorter visible pieces of rope (skin highlights, hanging ends) are left alone
GROW = 4           # px added above and below the rope
PLATE = 30         # px plate length along the band
BRONZE = np.array([128, 88, 50], np.float64)
DARK = np.array([52, 34, 20], np.float64)


def hsv(rgb):
    return np.asarray(Image.fromarray(rgb.astype(np.uint8)).convert('HSV'), np.float64) / 255


for v in views:
    im = np.asarray(Image.open(src / f'{v}.png').convert('RGBA')).astype(np.float64)
    h, w = im.shape[:2]
    a = im[..., 3]
    hs = hsv(im[..., :3])
    H, S, V = hs[..., 0] * 360, hs[..., 1], hs[..., 2]
    rope = (H >= 22) & (H <= 55) & (S >= 0.30) & (V >= 0.30) & (a > 200)
    r0, r1 = int(ROWS[0] * h), int(ROWS[1] * h)
    rope[:r0] = False
    rope[r1:] = False
    rope = ndimage.binary_opening(rope, iterations=1)
    lab, n = ndimage.label(rope)
    if n == 0:
        print(v, 'no rope found')
        continue
    sizes = ndimage.sum(rope, lab, range(1, n + 1))
    keep = np.isin(lab, 1 + np.nonzero(sizes >= 0.15 * sizes.max())[0])
    cols = np.nonzero(keep.any(0))[0]
    x0, x1 = cols.min(), cols.max()
    cy = np.full(w, np.nan)
    for x in cols:
        ys = np.nonzero(keep[:, x])[0]
        cy[x] = np.median(ys)
    # the rope's centre line: median along x over the rope's own columns; pixels far off it (skin highlights, hanging
    # ends) are dropped; columns where the rope is hidden (hand, arm, flaps) stay unpainted
    xs = np.arange(w)
    good = ~np.isnan(cy)
    line = ndimage.median_filter(np.interp(xs, xs[good], cy[good]), 41)
    line = ndimage.uniform_filter1d(line, 15)
    yy, xx = np.mgrid[0:h, 0:w]
    keep &= np.abs(yy - line[None, :]) <= 14
    top = np.full(w, np.nan)
    bot = np.full(w, np.nan)
    for x in np.nonzero(keep.any(0))[0]:
        ys = np.nonzero(keep[:, x])[0]
        top[x], bot[x] = ys.min(), ys.max()
    vis = ~np.isnan(top)
    vis = ndimage.binary_closing(vis, iterations=2) & ndimage.binary_opening(vis, iterations=2)
    runs, nr = ndimage.label(vis)
    lens = ndimage.sum(vis, runs, range(1, nr + 1))
    print(v, 'column runs', [(int(np.nonzero(runs == k + 1)[0][0]), int(l)) for k, l in enumerate(lens)])
    vis = np.isin(runs, 1 + np.nonzero(lens >= MIN_RUN)[0])
    good = ~np.isnan(top)
    top = ndimage.uniform_filter1d(np.interp(xs, xs[good], top[good]), 7)
    bot = ndimage.uniform_filter1d(np.interp(xs, xs[good], bot[good]), 7)
    mid = (top + bot) / 2
    half = np.maximum((bot - top) / 2 + GROW, BAND / 2)
    cy = mid
    dy = np.gradient(cy)
    arc = np.cumsum(np.sqrt(1 + dy ** 2))
    off = yy - cy[None, :]
    band = (np.abs(off) <= half[None, :]) & vis[None, :] & (a > 200)
    hb = half[None, :]
    t = (off + hb) / (2 * hb)                          # 0 top .. 1 bottom
    s = arc[None, :].repeat(h, 0) % PLATE                # position along the plate
    col = np.broadcast_to(BRONZE, im.shape[:2] + (3,)).copy()
    shade = 1.0 + 0.35 * np.clip(0.25 - t, 0, 1) / 0.25 - 0.40 * np.clip(t - 0.75, 0, 1) / 0.25
    shade -= 0.10 * np.abs(s / PLATE - 0.5)             # slight dome per plate
    col *= shade[..., None]
    seam = (s < 3)
    col[seam] = DARK
    for frac in (0.3, 0.7):                              # rivets: two per plate, at the plate's middle
        d = np.sqrt((s - PLATE / 2) ** 2 + (t - frac) ** 2 * (2 * hb) ** 2)
        riv = d <= 2.0
        col[riv] = np.array([176, 142, 92])
        col[(d > 2.0) & (d <= 3.0)] *= 0.65
    rng = np.random.default_rng(7)
    grain = ndimage.gaussian_filter(rng.normal(0, 1, (h, w)), 1.2) * 0.10 + ndimage.gaussian_filter(rng.normal(0, 1, (h, w)), 4) * 0.25
    col *= (1 + grain)[..., None]
    rim = (np.abs(t - 0.0) < 0.07) | (np.abs(t - 1.0) < 0.07)
    col[rim] *= 0.55
    # body roundness from the original luminance (blurred, relative to its band mean)
    lum = ndimage.gaussian_filter(im[..., :3].mean(-1), 6)
    rel = np.clip(lum / max(lum[band].mean(), 1), 0.6, 1.3)
    col *= rel[..., None] ** 0.6
    # soft edge into the original (1 px)
    wgt = ndimage.gaussian_filter(band.astype(np.float64), 0.8)
    wgt[~(a > 0)] = 0
    res = im.copy()
    res[..., :3] = im[..., :3] * (1 - wgt[..., None]) + np.clip(col, 0, 255) * wgt[..., None]
    # rope left outside the band (short hidden-end pieces): toned to the plates' bronze, its own relief kept
    strict = (H >= 25) & (H <= 48) & (S >= 0.40) & (V >= 0.30) & (a > 0)
    rest = strict & ~band & (np.abs(yy - line[None, :]) <= 22)
    rest = ndimage.binary_opening(rest, iterations=1)
    rl = im[..., :3].mean(-1) / 255
    tone = BRONZE[None, None, :] * (0.55 + 0.9 * rl)[..., None]
    res[rest, :3] = tone[rest]
    print(v, 'rope px toned outside the band', int(rest.sum()))
    assert (res[..., 3] == im[..., 3]).all()
    Image.fromarray(res.round().astype(np.uint8)).save(out / f'{v}.png')
    ys = np.nonzero(band.any(1))[0]
    crop = (max(x0 - 40, 0), max(ys.min() - 60, 0), min(x1 + 40, w), min(ys.max() + 60, h))

    def flat(arr):
        bg = Image.new('RGBA', (w, h), (128, 128, 128, 255))
        bg.alpha_composite(Image.fromarray(arr.round().astype(np.uint8)))
        return bg.crop(crop).convert('RGB')
    b0, b1 = flat(im), flat(res)
    sheet = Image.new('RGB', (b0.width, b0.height * 2 + 4), (40, 40, 40))
    sheet.paste(b0, (0, 0))
    sheet.paste(b1, (0, b0.height + 4))
    k = 2
    sheet = sheet.resize((sheet.width * k, sheet.height * k), Image.Resampling.NEAREST)
    (HERE / 'review' / 'masters_prep').mkdir(parents=True, exist_ok=True)
    sheet.save(HERE / 'review' / 'masters_prep' / f'belt_{v}.png')
    print(v, 'rope px', int(keep.sum()), 'columns', int(x0), '-', int(x1), 'band px', int(band.sum()))
