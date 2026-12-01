#!/usr/bin/env python3
"""Paint X24's two narrow glowing yellow eyes into the head set's colour (textures/ninja_head_basecolor.png, before
grading) from work/eye_probe.json (eye_slit_probe.py): per eye, the visible slit = the front rays whose first hit is
head-set skin of the hood shell (the slit's tanned band; the hood peaks hide the eye pieces), painted as an almond (half width EYE_W, half height = 55 % of
the slit's height at that column) centred on the slit's own centre: a warm yellow core (#ffe23c) with an amber rim and
a dark vertical pupil, written into the texel under each ray (rays 0.5 mm apart). Run after compose_ninja.py
(which writes the ungraded colour) and before build_runtime.sh. Args: none"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
P = json.load(open(ROOT / 'work/eye_probe.json'))
path = ROOT / 'textures/ninja_head_basecolor.png'
img = np.asarray(Image.open(path).convert('RGB'), np.float64) / 255.0
N = img.shape[0]
EYE_W = 0.016
painted = 0
for side in ('R', 'L'):
    rays = [r for r in P['rays'] if r['side'] == side and r['head'] and r['garment'] == 0]
    vis = []
    for r in rays:
        x, y = int(r['u'] * N), int(r['v'] * N)
        if not (0 <= x < N and 0 <= y < N):
            continue
        c = img[y, x]; mx, mn = c.max(), c.min(); sat = (mx - mn) / max(mx, 1e-4)
        hue = np.degrees(np.arctan2(np.sqrt(3) * (c[1] - c[2]), 2 * c[0] - c[1] - c[2])) % 360
        if 5 < hue < 50 and sat > 0.2 and mx > 0.25:
            vis.append(r)
    if not vis:
        raise SystemExit(f'no visible slit for eye {side}')
    xs = np.array([r['x'] for r in vis]); zs = np.array([r['z'] for r in vis])
    cx = float(np.median(xs)); cz = float(np.median(zs))
    hz = (np.percentile(zs, 90) - np.percentile(zs, 10)) / 2
    hh = min(0.0055, max(0.0035, 0.55 * hz))   # narrow eyes (X24), at most 1.1 cm tall
    for r in vis:
        dx = (r['x'] - cx) / EYE_W; dz = (r['z'] - cz) / hh
        q = dx * dx + dz * dz
        if q > 1.0:
            continue
        col = np.array([1.0, 0.89, 0.24]) * (1 - 0.35 * q) + np.array([0.75, 0.42, 0.05]) * 0.35 * q
        if abs(r['x'] - cx) < 0.0022:
            col = np.array([0.12, 0.08, 0.02])
        x, y = r['u'] * N, r['v'] * N
        for yy in range(int(y), int(y) + 1):
            for xx in range(int(x), int(x) + 1):
                if 0 <= xx < N and 0 <= yy < N:
                    img[yy, xx] = col
        painted += 1
    print('EYE', side, 'centre x/z m', round(cx, 3), round(cz, 3), 'slit half-height cm', round(hz * 100, 2),
          'visible rays', len(vis))
Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path)
print('EYES painted rays', painted)
