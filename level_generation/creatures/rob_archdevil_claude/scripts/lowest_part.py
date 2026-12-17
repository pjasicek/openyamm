#!/usr/bin/env python3
"""Which bone carries the lowest LOD0 vertex of a clip at a time. Args: <glb> <clip> <time> ..."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); names = [n.get('name') for n in m.glb.json['nodes']]
for t in sys.argv[3:]:
    W = m.world(m.sample(sys.argv[2], float(t)))
    for prim, (pos, tri) in zip(m.primitives, m.skinned_positions(W)):
        if not prim['skinned']: continue
        i = int(np.argmin(pos[:, 1])); j = prim['joints'][i]; w = prim['weights'][i]
        print(t, round(float(pos[i, 1]), 3), [(names[m.joints[a]], round(float(b), 2)) for a, b in zip(j, w) if b > 0.05])
        break
