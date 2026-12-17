"""Maestro's orange-glowing eye slit, lost in the Meshy paint: the front master's orange pixels projected onto the visible
front of the helmet (Standing pose at 0 s, master_projection.py fit; per master pixel only the front-most texels within
DEPTH metres), feathered into the graded paint. Writes textures/rob_<t>_fixed.png (finalize_maps.py takes it) and
review/plan/eye_slit_<t>.png (the changed texels).

Usage (project folder, after compose_tier.py and an export of the current layout): eye_slit.py <tier> [min y 1.5] [DY 0]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import master_projection as MP  # noqa: E402

CFG = json.load(open(HERE / 'rob.json'))
tier = sys.argv[1]
YMIN = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
DY = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0      # metres: the mesh's slit sits DY below the master's
DEPTH = 0.015
S = 2048
r = np.load(HERE / 'work' / f'raster{S}.npz')
tid, bary = r['tri_id'], r['bary']
cov = tid >= 0
posed = MP.body()                                 # (T, 3, 3) Standing at 0 s
face = MP.facing(posed)
MP.FACE[0] = face
tn = np.cross(posed[:, 1] - posed[:, 0], posed[:, 2] - posed[:, 0])
tn /= np.maximum(np.linalg.norm(tn, axis=1, keepdims=True), 1e-12)
P = (posed[tid[cov]] * bary[cov][:, :, None]).sum(1)
N = tn[tid[cov]]
m = np.asarray(Image.open(HERE / CFG['tiers'][tier] / '01_front.png').convert('RGBA'), np.float64)
fp = MP.fit(m[..., 3], posed, 'front')
px, py = MP.project(P + np.array([0.0, DY, 0.0]), 'front', fp, face)
ix, iy = np.round(px).astype(int), np.round(py).astype(int)
ok = (P[:, 1] > YMIN) & (N[:, 2] * face > 0.2) & (ix >= 0) & (iy >= 0) & (ix < m.shape[1]) & (iy < m.shape[0])
z = P[:, 2] * face
zbuf = np.full(m.shape[:2], -1e9)
np.maximum.at(zbuf, (iy[ok], ix[ok]), z[ok])
vis = ok.copy()
vis[ok] = z[ok] >= zbuf[iy[ok], ix[ok]] - DEPTH
rgb = m[iy.clip(0, m.shape[0] - 1), ix.clip(0, m.shape[1] - 1), :3] / 255
hsv = np.asarray(Image.fromarray((rgb[None] * 255).astype(np.uint8)).convert('HSV'), np.float64)[0] / 255
orange = vis & (hsv[:, 0] * 360 >= 8) & (hsv[:, 0] * 360 <= 45) & (hsv[:, 1] > 0.5) & (hsv[:, 2] > 0.45)
w = np.zeros((S, S))
w[cov] = orange
w = np.clip(ndimage.gaussian_filter(w, 1.0) * 1.5, 0, 1) * cov
target = np.zeros((S, S, 3))
target[cov] = rgb
target = ndimage.median_filter(target, size=(3, 3, 1))
src = HERE / 'textures' / f'rob_{tier}_steel.png'          # grade_steel.py output, when present
if not src.exists():
    src = HERE / 'textures' / f'rob_{tier}_raw_graded.png'
col = np.asarray(Image.open(src).convert('RGB'), np.float64) / 255
glow = np.clip(target * 1.4 + np.array([0.08, 0.03, 0.0]), 0, 1)   # brighter orange than the master: it is small
out = col * (1 - w[..., None]) + glow * w[..., None]
Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(HERE / 'textures' / f'rob_{tier}_fixed.png')
Image.fromarray((w * 255).astype(np.uint8)).save(HERE / 'review' / 'plan' / f'eye_slit_{tier}.png')
print('EYE_SLIT', tier, 'texels', int((w > 0.5).sum()), 'front-visible head texels', int(vis.sum()))
