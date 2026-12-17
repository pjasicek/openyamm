#!/usr/bin/env python3
"""Lane L6: the skin joints that no vertex of any skinned primitive weights (> 0), with their parent, children and
whether any clip animates them. Usage: l6_unused_joints.py <glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

g = Glb(sys.argv[1])
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
used = set()
for pr in m.primitives:
    if pr['skinned']:
        J, W = pr['joints'], pr['weights']
        used |= set(np.unique(J[W > 0]).tolist())
anim = {}
for an in g.json.get('animations', []):
    for ch in an['channels']:
        anim.setdefault(ch['target'].get('node'), set()).add(ch['target']['path'])
for k, j in enumerate(m.joints):
    if k not in used:
        kids = [names[c] for c in g.json['nodes'][j].get('children', [])]
        print(f'{k:3d} {names[j]:24s} parent {names[m.parent[j]] if m.parent[j] >= 0 else "-":20s} '
              f'children {kids} animated {sorted(anim.get(j, []))}')
print(len(m.joints), 'joints,', len(m.joints) - len(used), 'unused')
