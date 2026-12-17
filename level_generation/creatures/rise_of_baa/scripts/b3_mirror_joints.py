#!/usr/bin/env python3
"""Lane B3: joints whose inverse bind matrix or node transform carries a mirror (negative determinant), and clips with
negative scale keys: a mirrored skinning matrix flips the triangles' winding on screen, so a double-sided material's
back-face normal flip lights those faces from the wrong side (the drake's far membrane reading white).
Usage: b3_mirror_joints.py <glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.argv = sys.argv[:2] + ['0']
from b3_prim_weights import acc, doc  # noqa: E402

skin = doc['skins'][0]
ibm = acc(skin['inverseBindMatrices']).reshape(-1, 4, 4)
names = [doc['nodes'][j].get('name') for j in skin['joints']]
neg = [names[i] for i, m in enumerate(ibm) if np.linalg.det(m.T[:3, :3]) < 0]
print('joints', len(names), 'mirrored inverse bind matrices:', neg)
nodes_neg = [n.get('name') for n in doc['nodes'] if 'scale' in n and np.prod(n['scale']) < 0]
print('nodes with negative scale:', nodes_neg)
for a in doc.get('animations', []):
    bad = set()
    for ch in a['channels']:
        if ch['target']['path'] != 'scale':
            continue
        s = acc(a['samplers'][ch['sampler']]['output'])
        if (np.prod(s, axis=1) < 0).any():
            bad.add(doc['nodes'][ch['target']['node']].get('name'))
    if bad:
        print('clip', a['name'], 'negative scale keys on', sorted(bad))
