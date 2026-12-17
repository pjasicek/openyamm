"""Remove a stray painted colour from a body region by nearest-texel fill: texels whose bind-pose position lies in a box
and whose colour matches a hue/saturation window take the colour of the nearest texel in the box that does not match
(UV-space nearest within the same chart set). E.g. tier B's red lips Meshy painted on the closed helm's visor.
Reads textures/rob_<t>_fixed.png if present, else rob_<t>_steel.png, else rob_<t>_raw_graded.png; writes
textures/rob_<t>_fixed.png and review/plan/fill_<t>_<name>.png (changed texels).
Usage (project folder): texel_fill.py <tier> <name> --box x0 x1 y0 y1 z0 z1 --hue lo hi [--hue lo hi] [--sat lo] [--dark v]"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
CFG = json.load(open(HERE / 'rob.json'))
ap = argparse.ArgumentParser()
ap.add_argument('tier')
ap.add_argument('name')
ap.add_argument('--box', nargs=6, type=float, required=True)
ap.add_argument('--hue', nargs=2, type=float, action='append', required=True)
ap.add_argument('--sat', type=float, default=0.3)
ap.add_argument('--dark', type=float, default=-1, help='also fill texels darker than this value (0-1), e.g. a painted mouth')
a = ap.parse_args()
T = HERE / 'textures'
src = next(p for p in (T / f'rob_{a.tier}_fixed.png', T / f'rob_{a.tier}_steel.png', T / f'rob_{a.tier}_raw_graded.png')
           if p.exists())
col = np.asarray(Image.open(src).convert('RGB')).copy()
S = col.shape[0]
r = np.load(HERE / 'work' / f'raster{S}.npz')
tid, bary = r['tri_id'], r['bary']
lay = np.load(HERE / CFG['layout'])
xyz = lay['xyz']
cov = tid >= 0
P = np.zeros((S, S, 3))
P[cov] = (xyz[tid[cov]] * bary[cov][:, :, None]).sum(1)
x0, x1, y0, y1, z0, z1 = a.box
inbox = cov & (P[..., 0] >= x0) & (P[..., 0] <= x1) & (P[..., 1] >= y0) & (P[..., 1] <= y1) & \
    (P[..., 2] >= z0) & (P[..., 2] <= z1)
hsv = np.asarray(Image.fromarray(col).convert('HSV'), np.float64)
hue, sat = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255
match = np.zeros_like(inbox)
for lo, hi in a.hue:
    match |= (hue >= lo) & (hue <= hi) if lo <= hi else (hue >= lo) | (hue <= hi)
bad = ndimage.binary_dilation(inbox & ((match & (sat >= a.sat)) | (hsv[..., 2] / 255 < a.dark)), iterations=2) & inbox
good = inbox & ~ndimage.binary_dilation(bad, iterations=1)
_, (iy, ix) = ndimage.distance_transform_edt(~good, return_indices=True)
col[bad] = col[iy[bad], ix[bad]]
Image.fromarray(col).save(T / f'rob_{a.tier}_fixed.png')
Image.fromarray((bad * 255).astype(np.uint8)).save(HERE / 'review' / 'plan' / f'fill_{a.tier}_{a.name}.png')
print('FILL', a.tier, a.name, 'from', src.name, 'texels', int(bad.sum()), 'box texels', int(inbox.sum()))
