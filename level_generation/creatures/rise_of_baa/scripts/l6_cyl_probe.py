#!/usr/bin/env python3
"""Lane L6 (servant grip): in a review-viewer GLB (prop merged on its socket), fit the shaft's centre line from the
prop vertices near the hand (as l6_fist_cyl.py does) and print, per finger joint, how far its dominated skin vertices
come inside that cylinder; also the prop's own radius spread there (is the shaft round where the hand is?).
Usage: l6_cyl_probe.py <viewer glb> <side L|R> <socket> <clip> <t>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

path, s, sock, clip, t = sys.argv[1:6]
g = Glb(path)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
jn = [names[j] for j in m.joints]
W = m.world(m.sample(clip, float(t)))
pos = m.skinned_positions(W)
prims = [k for k, p in enumerate(m.primitives) if p['skinned']]
sid = jn.index(sock)
hand = jn.index(f'B_{s}_Hand')
P = []
D = []
for k in prims:
    pr = m.primitives[k]
    X = pos[k][0]
    dom = pr['joints'][np.arange(len(X)), pr['weights'].argmax(1)]
    P.append(X)
    D.append(dom)
P = np.concatenate(P)
D = np.concatenate(D)
prop = P[D == sid]
hc = W[names.index(f'B_{s}_Hand')][:3, 3]
print(f"prop vertices {len(prop)}, nearest to the hand joint {np.linalg.norm(prop - hc, axis=1).min() * 100 if len(prop) else -1:.1f} cm")
near = prop[np.linalg.norm(prop - hc, axis=1) < 0.30]   # a low-poly shaft has rings far apart
cen = near.mean(0)
_, _, vt = np.linalg.svd(near - cen)
u = vt[0]
v = near - cen
rr = np.linalg.norm(v - np.outer(v @ u, u), axis=1)
print(f'prop near the hand: {len(near)} vertices, axis {u.round(3)}, radius pct10/50/90/max '
      f'{np.percentile(rr, 10) * 100:.2f} {np.percentile(rr, 50) * 100:.2f} {np.percentile(rr, 90) * 100:.2f} '
      f'{rr.max() * 100:.2f} cm')
R = np.percentile(rr, 90)
al = v @ u
print(f'along the axis near the hand {al.min() * 100:.1f}..{al.max() * 100:.1f} cm')
for j in sorted(set(D.tolist())):
    n = jn[j]
    if not n.startswith(f'B_{s}_Finger') and n != f'B_{s}_Hand':
        continue
    X = P[D == j]
    w = X - cen
    r = np.linalg.norm(w - np.outer(w @ u, u), axis=1)
    a = w @ u
    ins = R - r
    k = ins.argmax()
    print(f'{n:16s} {len(X):4d} verts  deepest inside {max(ins[k], 0) * 1000:5.1f} mm at along {a[k] * 100:5.1f} cm '
          f'(prop span there: {"yes" if al.min() <= a[k] <= al.max() else "NO"})')
