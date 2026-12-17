#!/usr/bin/env python3
"""Lane L6 (servant grip): are a mitten-weighted hand's fingers separate by connectivity? LOD0 vertices weighted to
B_<s>_Hand (> 0.5) within --radius of the hand joint, in bind space; for each depth along the hand's finger direction
(hand joint -> finger-root centroid), the connected pieces (mesh edges) among the vertices beyond that depth, with
vertex counts (split vertices welded by position) and the across position of each piece's centroid (little -> index axis, cm).
Usage: l6_finger_pieces.py <body glb> <side L|R> [--radius 0.14]"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

g = Glb(sys.argv[1])
s = sys.argv[2]
radius = float(sys.argv[sys.argv.index('--radius') + 1]) if '--radius' in sys.argv else 0.14
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
jn = [names[j] for j in m.joints]
bind = np.linalg.inv(m.inverse_binds.astype(float))
hj = jn.index(f'B_{s}_Hand')
H = bind[hj][:3, 3]
mcp = np.array([bind[jn.index(f'B_{s}_Finger{i}')][:3, 3] for i in (1, 2, 3, 4)])
kn = mcp.mean(0)
fwd = (kn - H) / np.linalg.norm(kn - H)
acr = mcp[0] - mcp[3]
acr -= fwd * (acr @ fwd)
acr /= np.linalg.norm(acr)
p = next(pr for pr in m.primitives if pr['skinned'])
w = np.where(p['joints'] == hj, p['weights'], 0).sum(1)
X = p['positions']
sel = (w > 0.5) & (np.linalg.norm(X - H, axis=1) < radius)
# weld split vertices (UV seams, flat shading): the same position is one vertex for connectivity
_key = np.round(p['positions'] / 1e-4).astype(np.int64)
_u, _inv = np.unique(_key, axis=0, return_inverse=True)
_first = np.zeros(len(_u), int)
_first[_inv[::-1]] = np.arange(len(_inv))[::-1]
T = _first[_inv.ravel()][p['triangles']]
print('hand vertices', int(sel.sum()), 'finger roots at depth', round(float((kn - H) @ fwd) * 100, 2), 'cm')
for d in np.arange(0.04, 0.13, 0.005):
    keep = sel & ((X - H) @ fwd > d)
    idx = np.flatnonzero(keep)
    if len(idx) < 5:
        break
    remap = -np.ones(len(X), int)
    remap[idx] = np.arange(len(idx))
    e = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]
    e = e[keep[e[:, 0]] & keep[e[:, 1]]]
    A = coo_matrix((np.ones(len(e)), (remap[e[:, 0]], remap[e[:, 1]])), shape=(len(idx), len(idx)))
    n, lab = connected_components(A, directed=False)
    parts = sorted([(int((lab == k).sum()), round(float((X[idx[lab == k]] - kn).mean(0) @ acr) * 100, 1),
                     round(float(((X[idx[lab == k]] - H) @ fwd).max()) * 100, 1)) for k in range(n)], reverse=True)
    print(f'depth {d * 100:4.1f} cm: {n} pieces (verts, across cm, max depth cm) {parts[:8]}')
