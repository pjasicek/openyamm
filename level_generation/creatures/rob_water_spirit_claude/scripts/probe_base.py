"""Base mm7_m282 probe: LOD0 connected islands (by shared position) with their size, bounds and dominant joints, so the
parts to cut (hair snakes, quiver, rattle) can be named. Usage: probe_base.py <glb>"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rob_manticore_claude' / 'scripts'))
from glb import Glb  # noqa: E402

G = Glb(sys.argv[1])
gd = G.doc
names = [n.get('name') for n in gd['nodes']]
joints = [names[j] for j in gd['skins'][0]['joints']]
p = gd['meshes'][0]['primitives'][0]
pos = G.accessor(p['attributes']['POSITION'])
J = G.accessor(p['attributes']['JOINTS_0'])
W = G.accessor(p['attributes']['WEIGHTS_0']).astype(float)
if W.max() > 1.5:
    W = W / 255.0
tri = G.accessor(p['indices']).reshape(-1, 3)
key = np.round(pos / 1e-5).astype(np.int64)
_, uid = np.unique(key, axis=0, return_inverse=True)
uid = uid.ravel()
parent = np.arange(uid.max() + 1)


def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


for a, b, c in uid[tri]:
    for x, y in ((a, b), (b, c)):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[rx] = ry
roots = np.array([find(u) for u in uid])
dom = J[np.arange(len(J)), W.argmax(1)]
print('verts', len(pos), 'tris', len(tri), 'bounds', pos.min(0).round(3), pos.max(0).round(3))
for r, n in Counter(roots).most_common(60):
    sel = roots == r
    nt = int(sel[tri].all(1).sum())
    top = Counter(joints[d] for d in dom[sel]).most_common(3)
    print(f'island verts {n:5d} tris {nt:5d} min {pos[sel].min(0).round(3)} max {pos[sel].max(0).round(3)} {top}')
