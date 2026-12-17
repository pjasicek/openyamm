#!/usr/bin/env python3
"""Lane L6: the grip gate's measure (grip_sheet.py via l6_grip_measure.py) at chosen frames of a review-viewer GLB,
with the deepest finger/thumb skin inside the prop (nearest prop surface sample's face normal).
Usage: l6_gate_rows.py <viewer glb> <hand> <prop> <finger> "Clip:t,Clip:t,..." """
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l6_grip_measure import GripMeasure, BARY  # noqa: E402

glb, hand, prop, finger, frames = sys.argv[1:6]
gm = GripMeasure(glb, hand=hand, prop=prop, finger=finger)
for fr in frames.split(','):
    clip, t = fr.split(':')
    P, W = gm.posed(clip, float(t))
    row = gm.measure(P, W)
    TRI = gm.PROP_TRI
    pts = (P[TRI][:, None, :, :] * BARY[None, :, :, None]).sum(2).reshape(-1, 3)
    n = np.cross(P[TRI[:, 1]] - P[TRI[:, 0]], P[TRI[:, 2]] - P[TRI[:, 0]])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    nn = np.repeat(n, len(BARY), axis=0)
    tree = cKDTree(pts)
    fv = np.flatnonzero(gm.is_finger)
    d, k = tree.query(P[fv])
    sgn = np.einsum('ij,ij->i', P[fv] - pts[k], nn[k])
    ins = d[(sgn < 0) & (d < 0.03)]
    row['finger_inside_mm'] = round(float(ins.max() * 1000), 1) if len(ins) else 0.0
    hv = np.flatnonzero(gm.is_hand)
    d, k = tree.query(P[hv])
    sgn = np.einsum('ij,ij->i', P[hv] - pts[k], nn[k])
    ins = d[(sgn < 0) & (d < 0.03)]
    row['hand_inside_mm'] = round(float(ins.max() * 1000), 1) if len(ins) else 0.0
    print(f'{clip}:{t}', row)
