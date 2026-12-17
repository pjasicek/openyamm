#!/usr/bin/env python3
"""Print given nodes' parent chain, rest TRS, and which clips key them (path: count, value range).
Usage: node_info.py <glb> <node> [<node>...]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model  # noqa: E402

g = Glb(sys.argv[1])
m = Model(g)
nodes = g.json['nodes']
names = [n.get('name', '') for n in nodes]
for name in sys.argv[2:]:
    i = names.index(name)
    chain, p = [], m.parent[i]
    while p >= 0:
        chain.append(names[p])
        p = m.parent[p]
    print(f'== {name}: parents {" < ".join(chain[:4])}')
    print('   rest', {k: nodes[i].get(k) for k in ('translation', 'rotation', 'scale') if k in nodes[i]},
          'children', [names[c] for c in nodes[i].get('children', [])])
    for an in g.json.get('animations', []):
        for ch in an['channels']:
            if ch['target']['node'] != i:
                continue
            v = g.accessor(an['samplers'][ch['sampler']]['output']).astype(float)
            print(f"   {an['name']:14s} {ch['target']['path']:11s} keys {len(v):4d} min {np.round(v.min(0), 4)} "
                  f"max {np.round(v.max(0), 4)}")
