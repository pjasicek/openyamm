#!/usr/bin/env python3
"""Lane L6: which side the curled fingertips lie on, to check the palmar sign of a hand frame: LOD0 hand vertices
beyond the finger roots (along fwd) and their mean offset along the bone-frame palmar normal (left: -(across x fwd)).
Usage: l6_palm_side_check.py <glb> <side L|R>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

g = Glb(sys.argv[1])
s = sys.argv[2]
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
W = m.world(m.sample('Standing', 0.0))
sp = m.skinned_positions(W)
pr = next(k for k, p in enumerate(m.primitives) if p['skinned'])
P = sp[pr][0]
p0 = m.primitives[pr]
dom = p0['joints'][np.arange(len(P)), p0['weights'].argmax(1)]
hand = np.array([jn[d] == f'B_{s}_Hand' or jn[d].startswith(f'B_{s}_Finger') for d in dom])
H = W[ni[f'B_{s}_Hand']][:3, 3]
mcp = np.array([W[ni[f'B_{s}_Finger{i}']][:3, 3] for i in (1, 2, 3, 4)])
kn = mcp.mean(0)
fwd = (kn - H) / np.linalg.norm(kn - H)
acr = mcp[0] - mcp[3]
acr -= fwd * (acr @ fwd)
acr /= np.linalg.norm(acr)
nrm = np.cross(acr, fwd) * (1 if s == 'R' else -1)
X = P[hand] - kn
beyond = X[(X @ fwd > 0.0) & (np.abs(X @ acr) < 0.05) & (np.linalg.norm(X, axis=1) < 0.12)]
print('vertices beyond the finger roots', len(beyond), 'mean (fwd, palmar) cm', np.round([np.mean(beyond @ fwd) * 100,
      np.mean(beyond @ nrm) * 100], 2), 'max fwd cm', round(float((beyond @ fwd).max() * 100), 2))
