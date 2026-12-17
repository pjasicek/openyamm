"""Which head_tris face is front-most at a pixel of head_tex_preview.py's front view. Args: <tier> <px> <py> [yaw]"""
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parents[2]
T, px, py = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); yaw = float(sys.argv[4]) if len(sys.argv) > 4 else 0
D = np.load(HERE / f'work/head_tris_{T}.npz'); P, HD, PT = D['p'], D['head'].astype(bool), D['part']
ctr = P[HD].reshape(-1, 3).mean(0); near = np.linalg.norm(P.mean(1) - ctr, axis=1) < 0.25
S, half = 900, 0.17; a = np.radians(yaw)
d = np.array([np.sin(a), -np.cos(a), 0.0]); r = np.array([np.cos(a), np.sin(a), 0.0]); u = np.array([0, 0, 1.0])
best = None
for k in np.where(near)[0]:
    Q = P[k] - ctr; sx = (Q @ r / half + 1) * S / 2; sy = (1 - Q @ u / half) * S / 2; zz = Q @ d
    (ax, bx, cx), (ay, by, cy) = sx, sy
    den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(den) < 1e-12: continue
    l0 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / den; l1 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / den
    l2 = 1 - l0 - l1
    if min(l0, l1, l2) < 0: continue
    z = l0 * zz[0] + l1 * zz[1] + l2 * zz[2]
    if best is None or z > best[0]: best = (z, k)
k = best[1]
print('FACE', k, 'part', int(PT[k]), 'head', bool(HD[k]), 'centroid', P[k].mean(0).round(4).tolist(), 'normal-ish',
      np.round(np.cross(P[k][1] - P[k][0], P[k][2] - P[k][0]) / (np.linalg.norm(np.cross(P[k][1] - P[k][0], P[k][2] - P[k][0])) + 1e-12), 2).tolist())
