#!/usr/bin/env python3
"""Off hand next to a shaft held by the other hand, in world terms: per time, the hand frame (fwd wrist->knuckles,
palmar normal) in world (glTF +y up), the shaft axis (the prop's principal axis, on its socket) and where the shaft's
closest point lies from the knuckle centroid: along the palmar normal, along fwd, across, and world up; the angle of
the shaft to the across axis, and the elbow angle.
Usage: offhand_probe.py <body glb> <prop glb> <socket> <side L|R> <clip> <t> [<t> ...]"""
import re
import sys

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model  # noqa: E402

body, prop, sock, side, clip = sys.argv[1:6]
m = Model(Glb(body))
names = [n.get('name') for n in m.glb.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
tok = f' {side} ' if any(f' {side} ' in n for n in names) else f'_{side}_'
hand = next(n for n in names if tok in n and re.search(r'hand$', n, re.I))
fore = names[m.parent[ni[hand]]]
upper = names[m.parent[ni[fore]]]
roots = {}
for c in m.glb.json['nodes'][ni[hand]].get('children', []):
    low = names[c].lower()
    for k, w in (('index', ('index', 'finger1')), ('middle', ('middle', 'finger2')), ('little', ('pinky', 'little', 'finger4'))):
        if any(x in low for x in w) and 'finger1' not in low.replace(w[-1], '') or any(x == low.split()[-1] for x in w):
            roots.setdefault(k, names[c])
roots = {k: next(names[c] for c in m.glb.json['nodes'][ni[hand]]['children'] if any(x in names[c].lower() for x in w))
         for k, w in (('index', ('index', 'finger1')), ('middle', ('middle', 'finger2')),
                      ('little', ('pinky', 'little', 'finger4')))}
pg = Glb(prop)
P = pg.accessor(pg.json['meshes'][pg.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
c0 = P.mean(0)
u0 = np.linalg.eigh(np.cov((P - c0).T))[1][:, -1]
print('hand', hand, 'fore', fore, 'upper', upper, 'roots', roots)
for t in (float(x) for x in sys.argv[6:]):
    W = m.world(m.sample(clip, t))
    S = W[ni[sock]]
    C = S[:3, :3] @ c0 + S[:3, 3]
    A = S[:3, :3] @ u0
    A /= np.linalg.norm(A)
    wr = W[ni[hand]][:3, 3]
    kn = np.mean([W[ni[r]][:3, 3] for r in roots.values()], 0)
    fwd = (kn - wr) / np.linalg.norm(kn - wr)
    acr = W[ni[roots['index']]][:3, 3] - W[ni[roots['little']]][:3, 3]
    acr -= fwd * (acr @ fwd)
    acr /= np.linalg.norm(acr)
    n = (1 if side == 'R' else -1) * np.cross(acr, fwd)
    d = kn - C
    q = C + A * (d @ A)
    v = q - kn
    sh, el = W[ni[upper]][:3, 3], W[ni[fore]][:3, 3]
    a1, a2 = el - sh, wr - el
    elbow = np.degrees(np.arccos(np.clip(a1 @ a2 / np.linalg.norm(a1) / np.linalg.norm(a2), -1, 1)))
    print(f't {t:5.3f} shaft from knuckles: palmar {v @ n * 100:+6.1f} fwd {v @ fwd * 100:+6.1f} across {v @ acr * 100:+6.1f}'
          f' world-up {v[1] * 100:+6.1f} cm | angle to across {np.degrees(np.arccos(abs(A @ acr))):5.1f} | palm normal '
          f'{np.round(n, 2)} fwd {np.round(fwd, 2)} | elbow bend {elbow:5.1f} | reach {np.linalg.norm(wr - sh) * 100:5.1f} cm')
