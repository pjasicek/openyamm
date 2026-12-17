#!/usr/bin/env python3
"""Lane L6 grip fixes: print a body GLB's hand rig and the socket's animation channels (which clips key it, how far
its keys move from rest), the finger channels per clip, and the prop GLB's node/mesh layout.
Usage: l6_gripfix_probe.py <body glb> <socket> <side L|R> [prop glb]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

g = Glb(sys.argv[1])
sock, side = sys.argv[2], sys.argv[3]
doc = g.json
names = [n.get('name') for n in doc['nodes']]
ni = {n: i for i, n in enumerate(names)}
parent = {c: i for i, n in enumerate(doc['nodes']) for c in n.get('children', [])}
skin_joints = [names[j] for j in doc['skins'][0]['joints']]
hand = f'B_{side}_Hand'
print('hand', hand, 'children', [names[c] for c in doc['nodes'][ni[hand]].get('children', [])])
for n in names:
    if n and (n.startswith(f'B_{side}_Finger') or n == sock or n == hand):
        nd = doc['nodes'][ni[n]]
        print(f"  {n:22s} parent {names[parent.get(ni[n], -1)] if ni[n] in parent else '-':18s} joint {n in skin_joints} "
              f"T {np.round(nd.get('translation', [0, 0, 0]), 4).tolist()} R {np.round(nd.get('rotation', [0, 0, 0, 1]), 4).tolist()} "
              f"S {np.round(nd.get('scale', [1, 1, 1]), 4).tolist()}")
print('meshes', [(m.get('name'), len(m['primitives'])) for m in doc['meshes']])
for an in doc['animations']:
    sk = []
    fingers = set()
    for ch in an['channels']:
        n = names[ch['target']['node']]
        smp = an['samplers'][ch['sampler']]
        if n == sock:
            v = g.accessor(smp['output'])
            rest = np.array(doc['nodes'][ni[n]].get({'translation': 'translation', 'rotation': 'rotation',
                                                       'scale': 'scale'}[ch['target']['path']],
                                                      {'translation': [0, 0, 0], 'rotation': [0, 0, 0, 1],
                                                       'scale': [1, 1, 1]}[ch['target']['path']]))
            sk.append(f"{ch['target']['path']} n{len(v)} maxdev {np.abs(v - rest).max():.4f} "
                      f"range {np.round(v.min(0), 3).tolist()}..{np.round(v.max(0), 3).tolist()}")
        if n.startswith(f'B_{side}_Finger'):
            fingers.add(f"{n}:{ch['target']['path'][0]}")
    print(f"clip {an['name']:10s} socket: {sk}  finger channels {len(fingers)}")
if len(sys.argv) > 4:
    p = Glb(sys.argv[4])
    print('prop nodes', [(n.get('name'), n.get('mesh'), n.get('translation'), n.get('rotation'), n.get('scale'))
                         for n in p.json['nodes']])
    print('prop meshes', [(m.get('name'), len(m['primitives'])) for m in p.json['meshes']])
    P = p.accessor(p.json['meshes'][0]['primitives'][0]['attributes']['POSITION'])
    print('prop mesh0 bbox', P.min(0).round(3), P.max(0).round(3), 'verts', len(P))
