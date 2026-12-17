"""Tiers A and B (tier argument): Meshy painted a dark round smudge beside the right eye (nose-bridge side). Find it as the large blob
of darker skin-hued texels in the face chart (hue 12-32, sat 0.28-0.52, value 0.15-VMAX, argument, 0.58 for B and 0.42 for A; a morphological opening keeps
the round blob and drops the eyelid's thin shading), and fill it from the nearest light skin texel. Reads and writes
textures/rob_<t>_fixed.png; mask review/plan/fill_<t>_smudge.png. Run before face_layers.py. Face chart box: x 1328-1542, y 1566-1760 at 2048."""
from pathlib import Path

import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
T = sys.argv[1]
VMAX = float(sys.argv[2]) if len(sys.argv) > 2 else 0.58     # A's smudge is darker than B's: a 0.42
OPEN = int(sys.argv[3]) if len(sys.argv) > 3 else 4     # opening iterations: a 3
p = HERE / 'textures' / f'rob_{T}_fixed.png'
full = np.asarray(Image.open(p).convert('RGB')).copy()
f = full.shape[0] // 2048
x0, x1, y0, y1 = 1328 * f, 1542 * f, 1566 * f, 1760 * f
crop = full[y0:y1, x0:x1]
hsv = np.asarray(Image.fromarray(crop).convert('HSV'), np.float64)
h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
dark = (h > 12) & (h < 32) & (s > 0.2) & (s < 0.52) & (v > 0.15) & (v < VMAX)
blob = ndimage.binary_opening(dark, iterations=OPEN * f)
lab, n = ndimage.label(blob)
sizes = ndimage.sum(blob, lab, range(1, n + 1))
# only blobs beside the eyes and on the nose bridge (bind pose |x| < 0.045 m, y 1.385-1.44 m): elsewhere the darker
# skin is Meshy's shading (cheeks, lips, temples)
import json
cfg = json.load(open(HERE / 'rob.json'))
r = np.load(HERE / 'work' / 'raster2048.npz')
tid, bary = r['tri_id'][y0 // f:y1 // f, x0 // f:x1 // f], r['bary'][y0 // f:y1 // f, x0 // f:x1 // f]
xyz = np.load(HERE / cfg['layout'])['xyz']
P = np.zeros(tid.shape + (3,))
P[tid >= 0] = (xyz[tid[tid >= 0]] * bary[tid >= 0][:, :, None]).sum(1)
P = np.repeat(np.repeat(P, f, 0), f, 1)
near = (np.abs(P[..., 0]) < 0.045) & (P[..., 1] > 1.385) & (P[..., 1] < 1.44)
keep = np.isin(lab, [k + 1 for k, sz in enumerate(sizes) if sz > 150 * f * f
                     and near[lab == k + 1].mean() > 0.6])
bad = ndimage.binary_dilation(keep, iterations=3 * f)
good = (h > 12) & (h < 32) & (v > 0.62) & ~bad
_, (iy, ix) = ndimage.distance_transform_edt(~good, return_indices=True)
crop[bad] = crop[iy[bad], ix[bad]]
crop[bad] = ndimage.gaussian_filter(crop.astype(np.float64), (1.5 * f, 1.5 * f, 0))[bad].astype(np.uint8)
full[y0:y1, x0:x1] = crop
Image.fromarray(full).save(p)
m = np.zeros(full.shape[:2], np.uint8)
m[y0:y1, x0:x1][bad] = 255
Image.fromarray(m).save(HERE / 'review' / 'plan' / f'fill_{T}_smudge.png')
# soften the filled patch into its surroundings (the nearest-texel fill leaves flat blocks)
a = full.astype(np.float64)
w = ndimage.gaussian_filter(ndimage.binary_dilation(m > 0, iterations=3).astype(float), 2.0)
b = ndimage.gaussian_filter(a, (3.5, 3.5, 0))
Image.fromarray((a * (1 - w[..., None]) + b * w[..., None]).round().astype(np.uint8)).save(p)
print('SMUDGE', T, 'blobs', len(np.unique(lab[keep])), 'texels', int(bad.sum()))
