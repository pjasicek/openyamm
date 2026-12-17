#!/usr/bin/env python3
"""Lane L6 grip fixes: how far the prop's real centre line strays from grip_sheet's handle axis (the whole prop's
PCA axis) along the grip: per 5 mm slab along the axis (mm from the gate's 'closest' point), the centroid of the
prop's surface samples in the slab, its offset from the axis (mm, along e1 = u x p and -p = the back of the hand),
and the slab's mean radius about its own centroid. Review-viewer GLB at a clip time.
Usage: l6_axis_offset.py <viewer glb> <hand> <prop> <finger prefix> <clip> <t> [from mm] [to mm]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l6_grip_measure import GripMeasure, BARY, REACH  # noqa: E402

glb, hand, prop, finger, clip, t = sys.argv[1:7]
lo = float(sys.argv[7]) if len(sys.argv) > 7 else -60
hi = float(sys.argv[8]) if len(sys.argv) > 8 else 60
gm = GripMeasure(glb, hand=hand, prop=prop, finger=finger)
P, W = gm.posed(clip, float(t))
H = W[gm.m.joints[gm.hand_j]]
hc = P[gm.is_hand].mean(0)
fist = P[gm.is_hand | gm.is_finger].mean(0)
pts = (P[gm.PROP_TRI][:, None, :, :] * BARY[None, :, :, None]).sum(2).reshape(-1, 3)
q = pts[np.linalg.norm(pts - fist, axis=1) < REACH]
qc = q.mean(0)
q_all = P[gm.is_prop]
u = np.linalg.svd(q_all - q_all.mean(0))[2][0]
p = H[:3, :3] @ gm.p_local
p -= u * p.dot(u)
p /= np.linalg.norm(p)
closest = qc + u * (hc - qc).dot(u)
e1 = np.cross(u, p)
e1 /= np.linalg.norm(e1)
s = (pts - closest) @ u
for a in np.arange(lo, hi, 5):
    k = (s >= a / 1000) & (s < (a + 5) / 1000)
    if k.sum() < 10:
        continue
    c = pts[k].mean(0) - closest
    c -= u * (c @ u)
    rr = np.linalg.norm((pts[k] - pts[k].mean(0)) - np.outer((pts[k] - pts[k].mean(0)) @ u, u), axis=1)
    print(f'{a:+5.0f} mm: centre off axis {np.linalg.norm(c) * 1000:5.1f} mm (e1 {c @ e1 * 1000:+5.1f}, back {c @ -p * 1000:+5.1f}),'
          f' radius {rr.mean() * 1000:4.1f} mm')
