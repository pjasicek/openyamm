#!/usr/bin/env python3
"""Does Dead hold Death's last pose? (gltf venv) Per arm joint: the angle between Death's local rotation at its end and
Dead's at 0 and at its end; Dead's key count and duration. Args: <glb>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); names = [n.get('name') for n in m.glb.json['nodes']]; ix = {n: i for i, n in enumerate(names)}
td, tD = m.clip_times('Death')[-1], m.clip_times('Dead')[-1]
a, b0, b1 = m.sample('Death', td), m.sample('Dead', 0.0), m.sample('Dead', tD)
print('Death', td, 's; Dead', tD, 's')
for s in 'LR':
    for j in ('Clavicle', 'UpperArm', 'Forearm', 'Hand'):
        n = ix[f'Bip01 {s} {j}']
        ang = lambda p, q: np.degrees(2 * np.arccos(min(1.0, abs(float(np.dot(p, q))))))
        print(f'  {s} {j:9s} end->Dead0 {ang(a[n][1], b0[n][1]):6.2f}  Dead0->Dead1 {ang(b0[n][1], b1[n][1]):6.2f}')
n = ix['Bip01 Pelvis']; print('  pelvis pos Death end', np.round(a[n][0], 3), 'Dead0', np.round(b0[n][0], 3))
