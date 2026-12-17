#!/usr/bin/env python3
"""Lane L6 grip fixes: per clip, are the given nodes' rotation keys constant, and equal across clips? Also the count of
LOD0 vertices dominated by each hand/finger joint.
Usage: l6_gripfix_keys.py <body glb> <side L|R>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

g = Glb(sys.argv[1])
side = sys.argv[2]
m = Model(g)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
jn = [names[j] for j in m.joints]
for p in m.primitives:
    if not p['skinned']:
        continue
    d = p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]
    u, c = np.unique(d, return_counts=True)
    print('dominant', {jn[a]: int(b) for a, b in zip(u, c) if jn[a].startswith(f'B_{side}_Finger') or jn[a] == f'B_{side}_Hand'})
per = {}
for an in doc['animations']:
    for ch in an['channels']:
        n = names[ch['target']['node']]
        if not n.startswith(f'B_{side}_Finger') or ch['target']['path'] != 'rotation':
            continue
        v = g.accessor(an['samplers'][ch['sampler']]['output'])
        v = v * np.sign(v[:, 3:4] + 1e-9)
        per.setdefault(n, []).append((an['name'], float(np.abs(v - v[0]).max()), v[0].round(3).tolist()))
for n, rows in sorted(per.items()):
    firsts = np.array([r[2] for r in rows])
    print(f"{n:18s} within-clip maxdev {max(r[1] for r in rows):.4f} across-clip spread {np.abs(firsts - firsts[0]).max():.4f} "
          f"first {rows[0][2]} rest {np.round(doc['nodes'][names.index(n)].get('rotation', [0, 0, 0, 1]), 3).tolist()}")
