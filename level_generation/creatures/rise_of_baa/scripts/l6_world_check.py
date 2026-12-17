#!/usr/bin/env python3
"""Lane L6: world positions of a few nodes at <clip> 0 s and the scene roots (orientation sanity check).
Usage: l6_world_check.py <glb> <node> [...]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

g = Glb(sys.argv[1])
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
sc = g.json['scenes'][g.json.get('scene', 0)]['nodes']
print('scene roots', [(names[i], g.json['nodes'][i].get('rotation'), g.json['nodes'][i].get('scale')) for i in sc])
W = m.world(m.sample('Standing', 0.0))
for n in sys.argv[2:]:
    print(n, W[names.index(n)][:3, 3].round(3), 'y axis', W[names.index(n)][:3, 1].round(2))
