#!/usr/bin/env python3
"""Lane L6 (servant grip): connected parts (split vertices welded by position) among a mesh's vertices weighted to
B_<s>_Hand (any weight), whole triangles only; per part the vertex count, the bind-space extent in the hand frame
(acr, fwd, pal cm as l6_hand_layout.py) and the mean triangle area (cloth flaps are few large triangles).
Usage: l6_hand_parts.py <body glb> <side L|R> [mesh index in Model.primitives, default the first skinned]"""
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
jn = [names[j] for j in m.joints]
bind = np.linalg.inv(m.inverse_binds.astype(float))
head = lambda n: bind[jn.index(n)][:3, 3]  # noqa: E731
H = head(f'B_{s}_Hand')
mcp = np.array([head(f'B_{s}_Finger{i}') for i in (1, 2, 3, 4)])
kn = mcp.mean(0)
fwd = (kn - H) / np.linalg.norm(kn - H)
acr = mcp[0] - mcp[3]
acr -= fwd * (acr @ fwd)
acr /= np.linalg.norm(acr)
pal = -np.cross(acr, fwd)      # the mesh curl side for the servant's left hand (l6_hand_layout.py)
k = int(sys.argv[3]) if len(sys.argv) > 3 else next(i for i, pr in enumerate(m.primitives) if pr['skinned'])
p = m.primitives[k]
hj = jn.index(f'B_{s}_Hand')
w = np.where(p['joints'] == hj, p['weights'], 0).sum(1)
X = p['positions']
key = np.round(X / 1e-4).astype(np.int64)
_, inv = np.unique(key, axis=0, return_inverse=True)
inv = inv.ravel()
T = inv[p['triangles']]
sel_t = (w[p['triangles']] > 0).all(1)
T = T[sel_t]
nU = inv.max() + 1
e = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]
A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(nU, nU))
n, lab = connected_components(A, directed=False)
used = np.zeros(nU, bool)
used[T.ravel()] = True
UX = np.zeros((nU, 3))
UX[inv] = X
area = 0.5 * np.linalg.norm(np.cross(UX[T[:, 1]] - UX[T[:, 0]], UX[T[:, 2]] - UX[T[:, 0]]), axis=1)
L = np.c_[(UX - H) @ acr, (UX - H) @ fwd, (UX - H) @ pal] * 100
print(p.get('name', k), 'hand-weighted triangles', len(T), 'parts', len(set(lab[used])))
rows = []
for c in set(lab[used]):
    v = np.flatnonzero((lab == c) & used)
    tm = lab[T[:, 0]] == c
    rows.append((len(v), c, L[v].min(0).round(1), L[v].max(0).round(1), round(float(area[tm].mean() * 1e4), 2)))
for r in sorted(rows, key=lambda r: -r[0])[:15]:
    print(f'  part {r[1]:4d} verts {r[0]:4d} acr {r[2][0]:6.1f}..{r[3][0]:5.1f} fwd {r[2][1]:6.1f}..{r[3][1]:5.1f} '
          f'pal {r[2][2]:6.1f}..{r[3][2]:5.1f} mean tri cm2 {r[4]}')
