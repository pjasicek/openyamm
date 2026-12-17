#!/usr/bin/env python3
"""The Succubus's lyre horns as a 3D centreline and radius per horn, read from the gated masters (a V of the witch,
whose masters share the outline below the horns), in the witch's camera space (rest, lifted onto the floor; Blender
axes: front -y, up z; rob_witch_claude/references_hd/head/base_views/cameras.json).

Front view 01 (scale from the witch's 01 figure: 589 px per metre, centre column 511.5, feet row 1316): per row the
two horn runs above the hair give x and the radius. Side view 04 (faces image right; drawn larger, so its own vertical
scale from the witch's 04 figure, and a depth scale DEPTH_PX per metre about the face's front at z 1.80): the near
horn's run gives y above the hair; lower, where the horn enters the hair, the band's front edge less the radius. The
coordinator's note: in the side views the roots sit a little behind the front view's placement, so the root is put at
the scalp from the front view (x) and the y curve is shifted to meet the scalp there (ROOT_Y).
Writes work/horn_curve.json: {"right": [[x, y, z, r], ...], "left": [...]} (her right horn at -x in Blender space,
front -y: image left in the front view is her right), plus review/horn_fit_<view>.png overlays.
Args: none"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
WI = HERE.parent / 'rob_witch_claude' / 'references_hd'
REF = HERE / 'references_hd'
S1, C1, F1 = (1316 - 202) / 1.8908, 511.5, 1316
S4, F4 = (1382 - 179) / 1.8908, 1382
DEPTH_PX, FRONT_PX, FRONT_Y = 760.0, 571.0, -0.012     # side view: px per metre in depth, face front px at z 1.80
ROOT_Z, ROOT_X, ROOT_Y = 1.862, 0.042, 0.045            # root centre at the scalp (temple, above the hairline)


def runs(row):
    xs = np.nonzero(row)[0]
    if not len(xs): return []
    parts = np.split(xs, np.nonzero(np.diff(xs) > 1)[0] + 1)
    return [(int(p.min()), int(p.max())) for p in parts if len(p) > 2]


f = np.asarray(Image.open(REF / '01_front.png').convert('RGBA'))[..., 3] > 127
s = np.asarray(Image.open(REF / '04_right.png').convert('RGBA'))[..., 3] > 127
front = []   # (z, x_right_centre, radius) from the image-left horn
for r in range(60, 260):
    rr = runs(f[r])
    if len(rr) != 2: continue
    (a0, a1), (b0, b1) = rr
    if a1 > C1 or b0 < C1: continue
    z = (F1 - r) / S1
    xl = ((a0 + a1) / 2 - C1) / S1; xr = ((b0 + b1) / 2 - C1) / S1
    front.append((z, -(xl - xr) / 2 * -1 if False else (abs(xl) + abs(xr)) / 2, ((a1 - a0) + (b1 - b0)) / 4 / S1))
front = np.array(front)
side = []    # (z, y) near horn (the run nearer the back of the image, larger depth) where two runs exist, else band front
for r in range(50, 230):
    rr = runs(s[r])
    if not rr: continue
    z = (F4 - r) / S4
    if len(rr) >= 2:
        c = (rr[0][0] + rr[0][1]) / 2
    else:
        rad = np.interp(z, front[::-1, 0], front[::-1, 2]) * DEPTH_PX
        c = rr[0][1] - rad
    side.append((z, (FRONT_PX - c) / DEPTH_PX + FRONT_Y))
side = np.array(side)
zmax = front[:, 0].max()
zs = np.linspace(ROOT_Z, zmax, 40)
x = np.interp(zs, front[::-1, 0], front[::-1, 1])
rad = np.interp(zs, front[::-1, 0], front[::-1, 2])
y = np.interp(zs, side[::-1, 0], side[::-1, 1])
# below the hair the front view shows no separate horn: from the root to the first measured row, x and r blend in
z_lo = front[:, 0].min()
t = np.clip((zs - ROOT_Z) / (z_lo - ROOT_Z), 0, 1); e = t * t * (3 - 2 * t)
x = ROOT_X * (1 - e) + x * e
rad = np.where(zs < z_lo, np.interp(z_lo, front[::-1, 0], front[::-1, 2]) * (1.15 - 0.15 * e), rad)
y = y + (ROOT_Y - y[0]) * (1 - np.clip((zs - ROOT_Z) / 0.12, 0, 1))
rad = np.maximum(rad, 0.004)
rad[-3:] = np.minimum(rad[-3:], [0.006, 0.004, 0.002])
right = np.stack([-x, y, zs, rad], 1)
left = right * np.array([-1, 1, 1, 1])
out = {'right': right.round(5).tolist(), 'left': left.round(5).tolist(),
       'front_rows': len(front), 'side_rows': len(side)}
(HERE / 'work').mkdir(exist_ok=True)
json.dump(out, open(HERE / 'work' / 'horn_curve.json', 'w'), indent=1)
print('HORN z %.3f-%.3f, x max %.3f, y %.3f..%.3f, r %.3f..%.3f' % (zs[0], zs[-1], x.max(), y.min(), y.max(),
                                                                    rad.min(), rad.max()))
# overlays: the centreline and radius drawn over the masters
rev = HERE / 'review'; rev.mkdir(exist_ok=True)
for view, img, px in (('01_front', REF / '01_front.png', lambda p: ((p[0] * S1 + C1), F1 - p[2] * S1)),
                      ('04_right', REF / '04_right.png', lambda p: (FRONT_PX - (p[1] - FRONT_Y) * DEPTH_PX, F4 - p[2] * S4))):
    im = Image.open(img).convert('RGBA'); bg = Image.new('RGBA', im.size, (128, 128, 128, 255)); bg.alpha_composite(im)
    a = np.asarray(bg).copy()
    for horn in (right, left):
        for p in horn:
            cx, cy = px(p); rr = max(1, int(p[3] * (S1 if view == '01_front' else DEPTH_PX)))
            yy, xx = np.ogrid[-rr:rr + 1, -rr:rr + 1]; m = xx * xx + yy * yy <= rr * rr
            y0, x0 = int(cy) - rr, int(cx) - rr
            sub = a[max(y0, 0):y0 + 2 * rr + 1, max(x0, 0):x0 + 2 * rr + 1]
            mm = m[max(-y0, 0):max(-y0, 0) + sub.shape[0], max(-x0, 0):max(-x0, 0) + sub.shape[1]]
            sub[mm] = (sub[mm] * 0.5 + np.array([255, 60, 60, 255]) * 0.5).astype(np.uint8)
    Image.fromarray(a).crop((250, 20, 780, 420)).save(rev / f'horn_fit_{view}.png')
