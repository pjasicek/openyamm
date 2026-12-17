#!/usr/bin/env python3
"""Probe for the grip audit: body clips, right-hand bones and their vertex counts, Xbase's parent, prop node TRS."""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

g = Glb(HERE / 'export' / 'rob_soldier.glb')
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
jn = [names[j] for j in m.joints]
print('clips', {c: round(m.clip_times(c)[-1], 3) for c in m.clips})
xb = names.index('Xbase')
print('Xbase parent', names[m.parent[xb]], 'rest', m.rest[xb])
body = m.primitives[0]
dom = body['joints'][np.arange(len(body['joints'])), body['weights'].argmax(1)]
for j in m.joints:
    if ' R ' in names[j] and any(k in names[j] for k in ('Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky', 'Forearm')):
        print(names[j], 'parent', names[m.parent[j]], 'verts', int((dom == jn.index(names[j])).sum()))
print('prims', [(i, len(p['positions']), p['skinned']) for i, p in enumerate(m.primitives)])
for p in ('rob_soldier_spear.glb', 'rob_soldier_glaive.glb'):
    h = Glb(HERE / 'export' / p)
    print(p, h.json['nodes'][0])
    P = h.accessor(h.json['meshes'][0]['primitives'][0]['attributes']['POSITION'])
    print(' bbox', P.min(0), P.max(0))
