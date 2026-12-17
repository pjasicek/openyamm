#!/usr/bin/env python3
"""Lane L6: per clip, how much the rotation keys of the named joints (regex) move: key count and the largest angle
between any key and the clip's first key, and between the first key and Standing's first key.
Usage: l6_key_range.py <glb> <joint regex>"""
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

g = Glb(sys.argv[1])
rx = re.compile(sys.argv[2])
names = [n.get('name') for n in g.json['nodes']]


def ang(q1, q2):
    return float(np.degrees(2 * np.arccos(min(1.0, abs(float(np.dot(q1, q2)))))))


ref = {}
rows = []
for an in g.json.get('animations', []):
    for ch in an['channels']:
        n = names[ch['target']['node']]
        if ch['target']['path'] != 'rotation' or not rx.search(n):
            continue
        q = g.accessor(an['samplers'][ch['sampler']]['output']).astype(float)
        q /= np.linalg.norm(q, axis=1, keepdims=True)
        if an['name'] == 'Standing':
            ref[n] = q[0]
        rows.append((an['name'], n, len(q), max(ang(q[0], x) for x in q), q[0]))
for clip, n, cnt, rng, q0 in rows:
    print(f'{clip:10s} {n:18s} keys {cnt:3d} range {rng:6.1f} deg  first vs Standing {ang(q0, ref.get(n, q0)):6.1f} deg')
