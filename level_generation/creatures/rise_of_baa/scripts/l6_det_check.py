#!/usr/bin/env python3
"""Lane L6: determinant of hand/finger world matrices at Standing 0 s and of their bind matrices (mirrored frames).
Usage: l6_det_check.py <glb>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402
g = Glb(sys.argv[1]); m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
W = m.world(m.sample('Standing', 0.0))
for k, j in enumerate(m.joints):
    n = names[j]
    if 'Hand' in n or n in ('Rig',) or 'Forearm' in n or n.endswith('Finger1') or n in ('Staff', 'Bow', 'B_Staff'):
        print(f'{n:20s} world det {np.linalg.det(W[j][:3, :3]):+.3f} bind det {np.linalg.det(np.linalg.inv(m.inverse_binds[k])[:3, :3]):+.3f}')
