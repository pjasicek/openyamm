#!/usr/bin/env python3
"""Which joints carry the hand skin that sticks out of a fist: LOD0 skinned vertices whose dominant joint is the hand
or under it, posed at <clip> t; per dominant joint the vertex count and the farthest distance from the MCP centroid,
plus the weight split of the 10 farthest vertices.
Usage: hand_outliers.py <glb> <hand joint> [clip] [t]"""
import sys

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model  # noqa: E402

m = Model(Glb(sys.argv[1]))
doc = m.glb.json
names = [n.get('name') for n in doc['nodes']]
hand = names.index(sys.argv[2])
clip = sys.argv[3] if len(sys.argv) > 3 else 'Standing'
t = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
sub, stack = set(), [hand]
while stack:
    x = stack.pop()
    sub.add(x)
    stack.extend(doc['nodes'][x].get('children', []))
W = m.world(m.sample(clip, t))
X = [pts for pts, _ in m.skinned_positions(W)]
kids = [c for c in doc['nodes'][hand].get('children', []) if 'finger' in names[c].lower() or 'index' in
        names[c].lower() or 'middle' in names[c].lower()]
kn = np.mean([W[c][:3, 3] for c in kids], 0)
rows = []
for k, p in enumerate(m.primitives):
    if not p['skinned']:
        continue
    jw = p['joints']
    ww = p['weights']
    dom = np.array(m.joints)[jw[np.arange(len(jw)), ww.argmax(1)]]
    sel = np.isin(dom, list(sub))
    for v in np.where(sel)[0]:
        rows.append((float(np.linalg.norm(X[k][v] - kn)), names[dom[v]],
                     {names[m.joints[j]]: round(float(w), 2) for j, w in zip(jw[v], ww[v]) if w > 0.01}))
by = {}
for d, n, _ in rows:
    c, dm = by.get(n, (0, 0.0))
    by[n] = (c + 1, max(dm, d))
for n, (c, dm) in sorted(by.items()):
    print(f'{n:24s} {c:5d} verts, farthest {dm * 100:5.1f} cm from the knuckles')
for d, n, wts in sorted(rows, key=lambda r: -r[0])[:10]:
    print(f'{d * 100:5.1f} cm {n:22s} {wts}')
