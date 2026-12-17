#!/usr/bin/env python3
"""T -> R phase, lane B1: list a GLB's skin joints that match a pattern (default: head and neck), with how many LOD0
vertices carry weight on each. Usage: t2r_joints.py <glb> [regex]"""
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rob_prophet_claude' / 'scripts'))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
pat = re.compile(sys.argv[2] if len(sys.argv) > 2 else 'head|neck|jaw|hair|beard|eye', re.I)
joints = [g.doc['nodes'][j]['name'] for j in g.doc['skins'][0]['joints']]
pr = g.doc['meshes'][0]['primitives'][0]
J = g.accessor(pr['attributes']['JOINTS_0'])
W = g.accessor(pr['attributes']['WEIGHTS_0']).astype(np.float64)
if W.max() > 1.5:
    W /= 255.0 if W.max() <= 255 else 65535.0
for k, name in enumerate(joints):
    if pat.search(name):
        n = int(((J == k) & (W > 0.01)).any(1).sum())
        print(f'{k:3d} {name}: {n} vertices')
print('joints', len(joints))
