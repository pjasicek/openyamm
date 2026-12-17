#!/usr/bin/env python3
"""Executioner vs devil skin after a trimmed similarity ICP (as warp_ad.py step 1): per body region the signed distance
to the devil's skin (outside +, by the devil's vertex normals estimated from the nearest neighbours' centroid) and the
offset of the limb slice centres (wrists, elbows, knees, ankles) — how much is build (thickness) and how much is pose.
Args: <ex npz> <devil npz>"""
import sys
import numpy as np
from scipy.spatial import cKDTree
a, b = np.load(sys.argv[1]), np.load(sys.argv[2])
A = a['P']; B = b['P'][b['vp'] == 1]
S = A[a['vp'] == 1]
kd = cKDTree(B)
R = np.eye(3); s = 1.0; t = np.zeros(3)
import os
for it in range(0 if os.environ.get("NOICP") else 40):
    Y = S @ (s * R).T + t
    d, nn = kd.query(Y); keep = d <= np.quantile(d, 0.7)
    A_, B_ = S[keep], B[nn[keep]]
    ma, mb = A_.mean(0), B_.mean(0); A0, B0 = A_ - ma, B_ - mb
    U, Sg, Vt = np.linalg.svd(B0.T @ A0); D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))])
    R = U @ D @ Vt; s = float((Sg * np.diag(D)).sum() / (A0 ** 2).sum()); t = mb - s * R @ ma
X = S @ (s * R).T + t
print('ICP scale %.4f rot %.2f deg' % (s, np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)))))
d, nn = kd.query(X)
_, nb = kd.query(B, 12); cen = B[nb].mean(1)
nrm = B - cen; nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
sd = np.einsum('ij,ij->i', X - B[nn], nrm[nn])
regions = {
    'head': lambda P: P[:, 2] > 0.5,
    'torso': lambda P: (P[:, 2] > -0.2) & (P[:, 2] <= 0.5) & (np.abs(P[:, 0]) < 0.22),
    'upper arm': lambda P: (np.abs(P[:, 0]) >= 0.22) & (P[:, 2] > 0.05),
    'forearm': lambda P: (np.abs(P[:, 0]) >= 0.3) & (P[:, 2] <= 0.05) & (P[:, 2] > -0.25),
    'hand': lambda P: (np.abs(P[:, 0]) >= 0.4) & (P[:, 2] <= -0.25),
    'thigh': lambda P: (P[:, 2] <= -0.2) & (P[:, 2] > -0.7) & (np.abs(P[:, 0]) < 0.3),
    'shin': lambda P: (P[:, 2] <= -0.7) & (P[:, 2] > -1.2),
    'foot': lambda P: P[:, 2] <= -1.2,
}
for k, f in regions.items():
    m = f(X)
    if m.sum() == 0:
        continue
    print(f'{k:10s} n {m.sum():5d}  signed median {np.median(sd[m]) * 100:+.1f} cm  p10 {np.quantile(sd[m], 0.1) * 100:+.1f}  '
          f'p90 {np.quantile(sd[m], 0.9) * 100:+.1f}  |d| median {np.median(d[m]) * 100:.1f} cm')


def slice_centre(P, axis, lo, hi, side):
    m = (P[:, axis] > lo) & (P[:, axis] < hi) & (np.sign(P[:, 0]) == side)
    return P[m].mean(0) if m.sum() > 10 else None


for name, axis, lo, hi in (('wrist', 2, -0.26, -0.20), ('elbow', 2, 0.0, 0.06), ('knee', 2, -0.80, -0.74),
                           ('ankle', 2, -1.24, -1.18)):
    for side in (-1, 1):
        if name in ('wrist', 'elbow'):
            ca = slice_centre(X[np.abs(X[:, 0]) > 0.3], axis, lo, hi, side)
            cb = slice_centre(B[np.abs(B[:, 0]) > 0.3], axis, lo, hi, side)
        else:
            ca = slice_centre(X, axis, lo, hi, side); cb = slice_centre(B, axis, lo, hi, side)
        if ca is None or cb is None:
            print(name, side, 'no slice'); continue
        print(f'{name:6s} {side:+d} ex {np.round(ca, 3)} devil {np.round(cb, 3)} offset {np.round((ca - cb) * 100, 1)} cm')
