#!/usr/bin/env python3
"""Binding numbers of a creature GLB: Standing height (top of LOD0 at t=0, horn tips included) and the walking and
running stride (per cycle: twice a foot's fore-aft sweep in model space). Args: <glb>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); names = [n.get('name') for n in m.glb.json['nodes']]; ix = {n: i for i, n in enumerate(names)}
pos, _ = m.skinned_positions(m.world(m.sample('Standing', 0.0)))[0]
print('STAND top', round(float(pos[:, 1].max()), 3), 'bottom', round(float(pos[:, 1].min()), 3))
for c in ('Walking', 'Running'):
    T = m.clip_times(c)[-1]
    z = [m.world(m.sample(c, float(t)))[ix['Bip01 L Foot']][2, 3] for t in np.linspace(0, T, 60)]
    print(c, 'duration', round(float(T), 3), 'stride', round(2 * (max(z) - min(z)), 3))
