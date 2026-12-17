#!/usr/bin/env python3
"""Lane L6 grip fixes: how much skin weight each hand/finger joint carries, per mesh (all LODs): vertex count with any
weight, with weight > 0.5, and the max weight.
Usage: l6_gripfix_weights.py <body glb> <side L|R>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

g = Glb(sys.argv[1])
side = sys.argv[2]
doc = g.json
names = [n.get('name') for n in doc['nodes']]
jn = [names[j] for j in doc['skins'][0]['joints']]
for mesh in doc['meshes']:
    for prim in mesh['primitives']:
        at = prim['attributes']
        if 'JOINTS_0' not in at:
            continue
        J = g.accessor(at['JOINTS_0']).astype(int)
        W = g.accessor(at['WEIGHTS_0'])
        out = []
        for k, n in enumerate(jn):
            if not (n.startswith(f'B_{side}_Finger') or n == f'B_{side}_Hand'):
                continue
            w = np.where(J == k, W, 0).sum(1)
            if (w > 0).any():
                out.append(f'{n}:{int((w > 0).sum())}/{int((w > 0.5).sum())}/{w.max():.2f}')
        print(mesh.get('name'), len(J), ' '.join(out))
