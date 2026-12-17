#!/usr/bin/env python3
"""Vertices whose dominant joint is in the tree of a named joint, per viewer GLB.

    count_joint_verts.py <glb> <joint> [...]
"""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
from glb_pose import Glb, Model  # noqa: E402

glb = Glb(sys.argv[1])
m = Model(glb)
names = [n.get('name', '') for n in glb.json['nodes']]
ch = [n.get('children', []) for n in glb.json['nodes']]
for j in sys.argv[2:]:
    tree, st = set(), [names.index(j)]
    while st:
        k = st.pop()
        tree.add(k)
        st += ch[k]
    n = 0
    for p in m.primitives:
        if p['skinned']:
            d = np.array(m.joints)[p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]]
            n += int(np.isin(d, list(tree)).sum())
    print(j, n, sorted(names[k] for k in tree)[:12])
