#!/usr/bin/env python3
"""Lane L6 grip fixes: where grip_sheet's back excess comes from at a clip time (review-viewer GLB): the handle
surface points over the back of the hand, per 5 mm cell (across e, along the handle u, mm from the hand centroid):
the excess, which joint owns the fist's top in that cell and its 3x3 ring, and the cell's thumb cover (thumb skin
height there, which the gate ignores).
Usage: l6_back_detail.py <viewer glb> <hand> <prop> <finger prefix> <clip> <t>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l6_grip_measure import GripMeasure, BARY, REACH  # noqa: E402

glb, hand, prop, finger, clip, t = sys.argv[1:7]
gm = GripMeasure(glb, hand=hand, prop=prop, finger=finger)
P, W = gm.posed(clip, float(t))
print(gm.measure(P, W))
H = W[gm.m.joints[gm.hand_j]]
hc = P[gm.is_hand].mean(0)
fist = P[gm.is_hand | gm.is_finger].mean(0)
qs = (P[gm.PROP_TRI][:, None, :, :] * BARY[None, :, :, None]).sum(2).reshape(-1, 3)
qs = qs[np.linalg.norm(qs - fist, axis=1) < REACH]
q_all = P[gm.is_prop]
u = np.linalg.svd(q_all - q_all.mean(0))[2][0]
p = H[:3, :3] @ gm.p_local
p -= u * p.dot(u)
p /= np.linalg.norm(p)
e0 = np.cross(u, p)
tri = gm.FIST_TRI
fv = (P[tri][:, None, :, :] * BARY[None, :, :, None]).sum(2).reshape(-1, 3)
fown = np.repeat(gm.dname[tri[:, 0]], len(BARY))
cell = lambda X: np.floor(np.c_[(X - hc) @ e0, (X - hc) @ u] / 0.005).astype(int)   # noqa: E731
own, who = {}, {}
for c, h, w in zip(map(tuple, cell(fv)), (fv - hc) @ -p, fown):
    if h > own.get(c, -1e9):
        own[c], who[c] = h, w
top, topwho = {}, {}
for (cx, cy) in own:
    ring = [(cx + dx, cy + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
    if all(r in own for r in ring):
        k = max(ring, key=lambda r: own[r])
        top[(cx, cy)], topwho[(cx, cy)] = own[k], who[k]
th_ids = gm.fing[0]
TT = P[th_ids]
tcell = {}
for c, h in zip(map(tuple, cell(TT)), (TT - hc) @ -p):
    tcell[c] = max(tcell.get(c, -1e9), h)
hq = (qs - hc) @ -p
bad = {}
for i, c in enumerate(map(tuple, cell(qs))):
    if c in top and hq[i] - top[c] > 0.001:
        bad[c] = max(bad.get(c, 0), hq[i] - top[c])
for c in sorted(bad):
    print(f'cell e {c[0] * 5:+4d} u {c[1] * 5:+4d} mm: excess {bad[c] * 1000:5.1f} mm, top by {topwho[c]}, thumb top there '
          f"{(tcell.get(c, np.nan) - top[c]) * 1000:+.1f} mm vs fist top")
