#!/usr/bin/env python3
"""Where a clip stretches: the dominant-bone pairs of edges over 2x (or under 0.4x) their rest length.
Usage: stretch_where.py <glb> <clip> <time>"""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
import glb_pose
m = glb_pose.Model(glb_pose.Glb(Path(sys.argv[1])))
names = [m.glb.json['nodes'][j]['name'] for j in m.joints]
rest = m.skinned_positions(m.world(m.sample('Standing', 0.0)))
pose = m.skinned_positions(m.world(m.sample(sys.argv[2], float(sys.argv[3]))))
c = Counter()
for prim, (p0, tri), (p1, _) in zip(m.primitives, rest, pose):
    e = np.unique(np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1), axis=0)
    l0 = np.linalg.norm(p0[e[:, 0]] - p0[e[:, 1]], axis=1)
    r = np.linalg.norm(p1[e[:, 0]] - p1[e[:, 1]], axis=1) / np.maximum(l0, 1e-6)
    bad = e[((r > 2.0) | (r < 0.4)) & (l0 > 1e-4)]
    dom = prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(1)]
    for a, b in bad:
        c[tuple(sorted((names[dom[a]], names[dom[b]])))] += 1
for k, v in c.most_common(15):
    print(v, k)
