#!/usr/bin/env python3
"""Lane L6 grip fixes: grip_sheet's wrap of one finger in detail at a clip time (review-viewer GLB): per segment
(dominant joint) the vertex count, radial distance to the gate's handle axis (min/median/max, mm), how many are within
WRAP_R, and their angle range round the axis (deg, 0 = across the palm normal's e1).
Usage: l6_wrap_detail.py <viewer glb> <hand> <prop> <finger prefix> <finger index> <clip> <t>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l6_grip_measure import GripMeasure, REACH, BARY  # noqa: E402

glb, hand, prop, finger, fi, clip, t = sys.argv[1:8]
gm = GripMeasure(glb, hand=hand, prop=prop, finger=finger)
P, W = gm.posed(clip, float(t))
row = gm.measure(P, W)
print('row', row)
H = W[gm.m.joints[gm.hand_j]]
hc = P[gm.is_hand].mean(0)
fist = P[gm.is_hand | gm.is_finger].mean(0)
qs = (P[gm.PROP_TRI][:, None, :, :] * BARY[None, :, :, None]).sum(2).reshape(-1, 3)
q = qs[np.linalg.norm(qs - fist, axis=1) < REACH]
qc = q.mean(0)
q_all = P[gm.is_prop]
u = np.linalg.svd(q_all - q_all.mean(0))[2][0]
p = H[:3, :3] @ gm.p_local
p -= u * p.dot(u)
p /= np.linalg.norm(p)
closest = qc + u * (hc - qc).dot(u)
e1 = np.cross(u, p)
e1 /= np.linalg.norm(e1)
e2 = np.cross(u, e1)
ids = gm.fing[int(fi)]
for nm in sorted(set(gm.dname[ids])):
    k = ids[gm.dname[ids] == nm]
    X = P[k] - closest
    r = np.linalg.norm(X - np.outer(X @ u, u), axis=1)
    ang = np.degrees(np.arctan2(X @ e2, X @ e1)) % 360
    w = r < 0.035
    print(f'{nm:16s} n {len(k):3d} r mm min {r.min() * 1000:5.1f} med {np.median(r) * 1000:5.1f} max {r.max() * 1000:5.1f}'
          f' within {int(w.sum()):3d} angles {np.sort(ang[w]).round(0)[::max(1, int(w.sum()) // 12)].tolist() if w.any() else []}'
          f' axial mm {np.round([(X @ u).min() * 1000, (X @ u).max() * 1000], 1).tolist()}')
