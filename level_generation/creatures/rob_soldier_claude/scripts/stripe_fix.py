"""Tier C trouser stripe fix on the 4K Meshy paint (before the single downsample; orchestrator 2026-12-10: texture edit
before a second draw). The passed masters disagree on where the stripe runs (front view: on the front of the leg near
its outer edge; side view: down the middle of the side), and Meshy painted both: two bands per leg, at about +10 and
+43 degrees round the leg from straight out to the side (scripts/stripe_bands.py), the second with a jagged,
smeared edge. This repaints both as red cloth and paints one clean stripe between them.

Per leg (trouser triangles: dominant joint on that leg's thigh or calf, Skirt_* excluded), per 2 cm height slice, each
texel's angle round the slice centre is measured in 3D. Texels within CLEAR of the old bands get red cloth: the slice's
median cloth colour (from texels away from the bands) plus the fine weave of the paint at the same height and radius
120 deg further round (high-pass of the paint, nearest texel in 3D). Then a stripe of half-width HALF at THETA_C, with
SOFT degrees of edge, takes the old clean band's median colour with the same weave. Boot leather (hue 8-45, value <= 0.6, in connected patches of MIN_LEATHER texels), anything under Y_LO and the waist
under the belt (y > Y_HI) are untouched.
Usage: stripe_fix.py <in 4K png> <out 4K png> [theta_c deg] [half width deg] [clear lo clear hi deg]
(A/B: their paints scatter stripes over -65..+45 deg, stripe_bands.py; cleared -179..52 (the back and inner side too: red flecks), the cloth colour from the front-inner quarter, the stripe at C's 24)"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
IN, OUT = sys.argv[1], sys.argv[2]
THETA_C = float(sys.argv[3]) if len(sys.argv) > 3 else 24.0
HALF = float(sys.argv[4]) if len(sys.argv) > 4 else 9.0
SOFT = 2.0
CLEAR = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 else (-14.0, 66.0)   # A/B: -179 52
MIN_LEATHER = 4000         # texels (4K) in a connected leather patch to count as boot
Y_LO, Y_HI = 0.215, 0.86   # boot top at about 0.22 (stripe_cuff_probe.py); leather texels are skipped

lay = np.load(HERE / 'work' / 'uv_rob1.npz')
d0 = np.load(HERE / 'work' / 'lod0_before.npz')
jn = [str(x) for x in d0['joint_names']]
img = np.asarray(Image.open(IN).convert('RGB')).astype(np.float32)
S = img.shape[0]
r = np.load(HERE / 'work' / f'raster{S}.npz')
tri_id, bary = r['tri_id'], r['bary']
cov = tri_id >= 0
P = np.zeros(cov.shape + (3,), np.float32)
P[cov] = (lay['xyz'][tri_id[cov]] * bary[cov][:, :, None]).sum(1)

# dominant joint per triangle (summed vertex weights); layout triangles are the dump's triangles in order
assert np.array_equal(lay['tri'], d0['tri'])
wsum = np.zeros((len(d0['tri']), len(jn)))
for c in range(3):
    v = d0['tri'][:, c]
    for k in range(4):
        np.add.at(wsum, (np.arange(len(v)), d0['joints'][v, k]), d0['weights'][v, k])
dom = np.array([jn[j] for j in wsum.argmax(1)])
leg_of_tri = np.zeros(len(dom), np.int8)
for side, s in (('L', 1), ('R', -1)):
    leg_of_tri[np.isin(dom, [f'Bip01 {side} Thigh', f'Bip01 {side} Calf', f'Bip01 {side} Thigh_H',
                             f'Bip01 {side} Calf_H'])] = s
leg = np.zeros(cov.shape, np.int8)
leg[cov] = leg_of_tri[tri_id[cov]]
band_y = cov & (P[..., 1] > Y_LO) & (P[..., 1] < Y_HI)

hsv = np.asarray(Image.fromarray(img.astype(np.uint8)).convert('HSV'), np.float32)
H, Sa, V = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
stripe_px = (H >= 18) & (H <= 50) & (Sa > 0.5) & (V > 0.45)
# boot leather: large connected patches only; small leather-coloured specks above the boot tops are paint flecks
# (A/B: orange-pink streaks on the calf backs) and are repainted with the cloth
leather_px = cov & (H >= 8) & (H <= 45) & (V <= 0.6)
lab, nlab = ndimage.label(leather_px, np.ones((3, 3)))
big = np.zeros(nlab + 1, bool)
big[1:] = np.bincount(lab.ravel(), minlength=nlab + 1)[1:] >= MIN_LEATHER
leather_px = big[lab]
blur = np.stack([ndimage.gaussian_filter(img[..., c], 1.2) for c in range(3)], -1)
weave = 0.8 * (img - blur)                           # fine cloth weave only (larger detail tiles visibly)
out = img.copy()
report = {}
for s in (1, -1):
    L = band_y & (leg == s)
    ys, xs = np.nonzero(L)
    p = P[ys, xs]
    # leg centre and its cloth colour as smooth functions of height
    yb = np.arange(Y_LO, Y_HI + 1e-6, 0.005)
    cen = np.full((len(yb), 3), np.nan)
    for i, y0 in enumerate(yb):
        sl = np.abs(p[:, 1] - y0) < 0.01
        if sl.sum() >= 50:
            cen[i] = p[sl].mean(0)
    ok = ~np.isnan(cen[:, 0])
    for k in (0, 2):
        cen[:, k] = np.interp(yb, yb[ok], cen[ok, k])
        cen[:, k] = ndimage.gaussian_filter1d(cen[:, k], 3, mode='nearest')
    cx = np.interp(p[:, 1], yb, cen[:, 0])
    cz = np.interp(p[:, 1], yb, cen[:, 2])
    theta = np.degrees(np.arctan2(p[:, 2] - cz, (p[:, 0] - cx) * s))
    leather = leather_px[ys, xs]                                            # boot tops keep their paint
    in_band = (theta > CLEAR[0]) & (theta < CLEAR[1]) & ~leather
    cloth = ~in_band & ~stripe_px[ys, xs] & ~leather
    base_b = np.full((len(yb), 3), np.nan)
    for i, y0 in enumerate(yb):
        sl = cloth & (np.abs(p[:, 1] - y0) < 0.015)
        if sl.sum() >= 30:
            base_b[i] = np.median(img[ys[sl], xs[sl]], axis=0)
    okb = ~np.isnan(base_b[:, 0])
    base = np.stack([np.interp(p[:, 1], yb[okb], ndimage.gaussian_filter1d(
        np.interp(yb, yb[okb], base_b[okb, c]), 4, mode='nearest')) for c in range(3)], -1)
    # weave: a 128-texel patch of clean cloth on this leg, tiled in texture space
    clean = np.zeros(cov.shape, bool)
    clean[ys[cloth], xs[cloth]] = True
    frac = ndimage.uniform_filter(clean.astype(np.float32), 128)
    cy, cx_ = np.unravel_index(np.argmax(frac), frac.shape)
    patch = weave[cy - 64:cy + 64, cx_ - 64:cx_ + 64]
    my, mx = ys % 256, xs % 256                      # mirrored tiling: no seams at the patch edges
    w = patch[np.where(my < 128, my, 255 - my), np.where(mx < 128, mx, 255 - mx)]
    clean_band = stripe_px[ys, xs] & (theta > -8) & (theta < 24)
    stripe_col = np.median(img[ys[clean_band], xs[clean_band]], axis=0)
    alpha = np.clip((HALF + SOFT / 2 - np.abs(theta - THETA_C)) / SOFT, 0, 1)[:, None]
    lum = w.mean(1, keepdims=True)
    new_rgb = (base + w) * (1 - alpha) + (stripe_col + lum * 1.2) * alpha
    # ease the repaint into the untouched paint over the last 3 deg of the cleared range
    edge = np.clip(np.minimum(theta - CLEAR[0], CLEAR[1] - theta) / 3.0, 0, 1)[:, None]
    sel = np.nonzero(in_band)[0]
    out[ys[sel], xs[sel]] = (new_rgb * edge + img[ys, xs] * (1 - edge))[sel]
    report['left' if s > 0 else 'right'] = {'texels repainted': int(len(sel)), 'stripe colour': stripe_col.round(1).tolist(),
                                            'weave patch at': [int(cx_), int(cy)], 'clean share': round(float(frac.max()), 3)}
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT)
print(report)
print('WROTE', OUT)
