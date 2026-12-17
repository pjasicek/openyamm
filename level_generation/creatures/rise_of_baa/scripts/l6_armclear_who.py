#!/usr/bin/env python3
"""Lane L6: what is deepest in l6_arm_clear.py's measure (the arm's forearm/hand/finger skin and the prop beyond
GRIP_EXCL from its origin, inside the rest of the body) at the worst frame of a clip: per class (the prop, or the
vertex's dominant joint) the deepest depth, and where (the body vertex's dominant joint). Same measure as
l6_arm_clear.py (nearest body vertex and its normal, within 6 cm), on its 96 fps grid.
Usage: l6_armclear_who.py <glb> <prop glb> <socket> <side L|R> <clip>"""
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model  # noqa: E402

SRC, PICK, SOCKET, S, CLIP = sys.argv[1:6]
GRIP_EXCL = 0.09
g = Glb(SRC)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
pk = Glb(PICK)
pp = pk.accessor(pk.json['meshes'][pk.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
pp = pp[np.linalg.norm(pp, axis=1) > GRIP_EXCL]
dom = np.concatenate([pr['joints'][np.arange(len(pr['joints'])), np.argmax(pr['weights'], 1)] for pr in m.primitives])
domn = np.array([jn[k] for k in dom])
ARM = ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger', 'Twist')
LOW = ('Forearm', 'Hand', 'Finger')
arm = np.array([n.startswith(f'B_{S}_') and any(a in n for a in ARM) for n in domn])
low = np.array([n.startswith(f'B_{S}_') and any(a in n for a in LOW) for n in domn])
sock = ni[SOCKET]


def measure(W):
    parts = m.skinned_positions(W)
    pts = np.concatenate([p for p, _ in parts])
    nrm = np.zeros_like(pts)
    off = 0
    for p, t in parts:
        fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        for c in range(3):
            np.add.at(nrm, t[:, c] + off, fn)
        off += len(p)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    q = np.concatenate([pts[low], pp @ W[sock][:3, :3].T + W[sock][:3, 3]])
    cls = np.concatenate([domn[low], np.array(['PROP'] * len(pp))])
    other = ~arm
    tree = cKDTree(pts[other])
    d, i = tree.query(q, k=1)
    sd = np.einsum('ij,ij->i', q - pts[other][i], nrm[other][i])
    ins = (sd < 0) & (d < 0.06)
    dep = np.where(ins, -sd, 0.0)
    where = domn[other][i]
    return dep, cls, where


times = np.arange(0.0, m.clip_times(CLIP)[-1] + 1e-9, 1.0 / 96.0)
best = (-1.0, 0.0)
for t in times:
    dep, _, _ = measure(m.world(m.sample(CLIP, float(t))))
    if dep.max() > best[0]:
        best = (float(dep.max()), float(t))
dep, cls, where = measure(m.world(m.sample(CLIP, best[1])))
print(f'{CLIP}: worst {best[0] * 100:.2f} cm at {best[1]:.3f} s')
for c in sorted(set(cls), key=lambda c: -dep[cls == c].max()):
    k = np.flatnonzero(cls == c)
    j = k[np.argmax(dep[k])]
    if dep[j] > 0.003:
        print(f'  {c:18s} deepest {dep[j] * 100:5.2f} cm into {where[j]}  ({int((dep[k] > 0.003).sum())} points > 3 mm)')
