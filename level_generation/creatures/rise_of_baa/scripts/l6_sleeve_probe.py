#!/usr/bin/env python3
"""Lane L6 (servant grip): the sleeve flaps weighted to B_<s>_Hand (the large-triangle part of the hand-weighted
skin, l6_hand_parts.py) per mesh: their joints and weights; and the hand joint's local rotation range over every clip
(angle from its rest rotation), to judge moving the sleeve onto the forearm.
Usage: l6_sleeve_probe.py <body glb> <side L|R>"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

g = Glb(sys.argv[1])
s = sys.argv[2]
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
hj = jn.index(f'B_{s}_Hand')
print('hand parent chain:', end=' ')
k = ni[f'B_{s}_Hand']
while k >= 0:
    print(names[k], end=' <- ')
    k = m.parent[k]
print()
for pi, p in enumerate(m.primitives):
    if not p['skinned']:
        continue
    w = np.where(p['joints'] == hj, p['weights'], 0).sum(1)
    X = p['positions']
    _, inv = np.unique(np.round(X / 1e-4).astype(np.int64), axis=0, return_inverse=True)
    inv = inv.ravel()
    tri = p['triangles'][(w[p['triangles']] > 0).all(1)]
    T = inv[tri]
    nU = inv.max() + 1
    UX = np.zeros((nU, 3))
    UX[inv] = X
    area = 0.5 * np.linalg.norm(np.cross(UX[T[:, 1]] - UX[T[:, 0]], UX[T[:, 2]] - UX[T[:, 0]]), axis=1)
    e = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]
    n, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(nU, nU)), directed=False)
    for c in sorted(set(lab[T[:, 0]])):
        tm = lab[T[:, 0]] == c
        verts = np.unique(tri[tm].ravel())
        jw = {}
        for v in verts:
            for j, x in zip(p['joints'][v], p['weights'][v]):
                if x > 0:
                    jw[jn[j]] = jw.get(jn[j], 0) + x
        tot = sum(jw.values())
        print(f'prim {pi} part {c}: tris {int(tm.sum())} verts {len(verts)} mean tri cm2 {area[tm].mean() * 1e4:.2f} '
              f'weights', {k: round(v / tot, 3) for k, v in sorted(jw.items(), key=lambda x: -x[1])[:6]})
rest = m.rest[ni[f'B_{s}_Hand']][1]
worst = {}
for clip in m.clips:
    for t in m.clip_times(clip):
        q = m.sample(clip, t).get(ni[f'B_{s}_Hand'], m.rest[ni[f'B_{s}_Hand']])[1]
        ang = 2 * np.degrees(np.arccos(min(1.0, abs(float(q @ rest)))))
        worst[clip] = max(worst.get(clip, 0), ang)
print('hand local rotation, max angle from rest per clip (deg):', {k: round(v, 1) for k, v in worst.items()})
