#!/usr/bin/env python3
"""List the right-hand finger rotation channels of a body GLB: clip, bone, key count, output component type, whether
the output accessor is shared with another channel, and the key spread (max angle from the first key, degrees).
Usage: grip_finger_channels.py <body glb>"""
import sys
from collections import Counter

import numpy as np

from grip_audit_lib import Glb

g = Glb(sys.argv[1])
names = [n.get('name') for n in g.json['nodes']]
use = Counter()
for a in g.json['animations']:
    for c in a['channels']:
        use[a['samplers'][c['sampler']]['output']] += 1
for a in g.json['animations']:
    rows = []
    for c in a['channels']:
        n = names[c['target']['node']]
        if c['target']['path'] != 'rotation' or not any(k in n for k in ('R Index', 'R Middle', 'R Ring', 'R Pinky', 'R Thumb')):
            continue
        s = a['samplers'][c['sampler']]
        acc = g.json['accessors'][s['output']]
        q = g.accessor(s['output'])
        q = q / np.linalg.norm(q, axis=1, keepdims=True)
        spread = np.degrees(2 * np.arccos(np.clip(np.abs(q @ q[0]), 0, 1))).max()
        rows.append(f'{n.split()[-1]}:{acc["count"]}k/{acc["componentType"]}/{"S" if use[s["output"]] > 1 else "-"}/{spread:.0f}')
    print(a['name'], ' '.join(rows))
