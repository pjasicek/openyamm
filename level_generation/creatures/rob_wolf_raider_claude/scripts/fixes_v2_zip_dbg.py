"""Fixes v2: where the repaired body (zip_plan.npz) still has boundary or non-manifold edges, and which faces use them
(debug print). Usage: python3 fixes_v2_zip_dbg.py"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fixes_v2_geo as G  # noqa: E402

N = HERE.parent
D = N / 'work' / 'diag_v2'
plan = np.load(D / 'zip_plan.npz')
P = plan['P_bind']
body = G.polys(plan['body_loop_verts'], plan['body_loop_tot'])
cnt, half = G.edge_use(body)
newset = set(tuple(sorted(t)) for t in plan['tris'].tolist())
for k, c in cnt.items():
    if c != 2:
        fs = [i for i, p in enumerate(body) if k[0] in p and k[1] in p]
        print('EDGE', k, 'uses', c, 'at', np.round(P[list(k)].mean(0), 3), 'faces',
              [(i, body[i].tolist(), tuple(sorted(body[i].tolist())) in newset) for i in fs])
sd = {}
for i, p in enumerate(body):
    for a, b in zip(p.tolist(), np.roll(p, -1).tolist()):
        sd.setdefault((a, b), []).append(i)
print('same-direction half-edges', [(k, v) for k, v in sd.items() if len(v) > 1])
