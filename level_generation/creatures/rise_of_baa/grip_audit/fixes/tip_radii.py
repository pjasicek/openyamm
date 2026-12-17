#!/usr/bin/env python3
"""Per finger chain of one hand: the distal segment's farthest skin vertex from the handle axis (the socket's local
--axis through its origin) and its axial position, at <clip> t. A finger whose tip sits several cm off the axis
sticks out of the fist.
Usage: tip_radii.py <glb> <hand joint> <socket> [clip] [t] [axis x|y|z]"""
import sys

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model  # noqa: E402

m = Model(Glb(sys.argv[1]))
doc = m.glb.json
names = [n.get('name') for n in doc['nodes']]
hand, sock = names.index(sys.argv[2]), names.index(sys.argv[3])
clip = sys.argv[4] if len(sys.argv) > 4 else 'Standing'
t = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
ax = 'xyz'.index(sys.argv[6] if len(sys.argv) > 6 else 'y')
W = m.world(m.sample(clip, t))
S = W[sock]
A = S[:3, ax] / np.linalg.norm(S[:3, ax])
C = S[:3, 3]
X = [pts for pts, _ in m.skinned_positions(W)]
dom = {}
for k, p in enumerate(m.primitives):
    if p['skinned']:
        d = np.array(m.joints)[p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]]
        for j in np.unique(d):
            dom.setdefault(int(j), []).append(X[k][d == j])
for root in doc['nodes'][hand].get('children', []):
    chain = [root]
    while doc['nodes'][chain[-1]].get('children'):
        chain.append(doc['nodes'][chain[-1]]['children'][0])
    tip = chain[-1]
    if tip not in dom:
        continue
    P = np.vstack(dom[tip])
    v = P - C
    s = v @ A
    r = np.linalg.norm(v - np.outer(s, A), axis=1)
    k = r.argmax()
    print(f'{names[root]:18s} -> {names[tip]:18s} tip radius {r[k] * 100:5.1f} cm (median {np.median(r) * 100:4.1f}) '
          f'at axial {s[k] * 100:+5.1f} cm')
