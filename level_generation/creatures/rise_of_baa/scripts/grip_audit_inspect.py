#!/usr/bin/env python3
"""Grip audit survey: for each GLB, the hand/finger joints, the mesh nodes (parent, skinned or rigid) and the joints
that dominate vertices but look like props (weapon, grip, socket, staff ...). Read only.
Usage: grip_audit_inspect.py <glb> [<glb> ...]"""
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

PROPISH = re.compile(r'weapon|grip|sword|spear|whip|staff|bow|prop|socket|axe|hammer|mace|dagger|club|blade|shaft|'
                     r'haft|wand|flail|pick|glaive|shield|crescent|banner|string|lance|knife|torch', re.I)
HANDISH = re.compile(r'hand|finger|thumb|index|middle|ring|pinky|little', re.I)

for path in sys.argv[1:]:
    print('=' * 100)
    print(path)
    try:
        g = Glb(path)
        m = Model(g)
    except Exception as exc:  # noqa: BLE001
        print('  ERROR', exc)
        continue
    nodes = g.json['nodes']
    names = [n.get('name', f'#{i}') for i, n in enumerate(nodes)]
    jn = [names[j] for j in m.joints]
    hands = [n for n in jn if HANDISH.search(n)]
    print('  joints', len(jn), '| hand-ish:', ' '.join(hands[:60]))
    pj = [n for n in names if PROPISH.search(n)]
    print('  prop-ish nodes:', ' '.join(f"{n}(<{names[m.parent[names.index(n)]] if m.parent[names.index(n)] >= 0 else '-'})"
                                         for n in pj))
    for i, n in enumerate(nodes):
        if 'mesh' in n:
            mesh = g.json['meshes'][n['mesh']]
            nv = sum(g.json['accessors'][p['attributes']['POSITION']]['count'] for p in mesh['primitives'])
            par = names[m.parent[i]] if m.parent[i] >= 0 else '-'
            print(f"  mesh node {names[i]!r} mesh {mesh.get('name')!r} verts {nv} parent {par!r} "
                  f"skin {'skin' in n}")
    for p in m.primitives:
        if not p['skinned']:
            continue
        dom = p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]
        c = Counter(jn[d] for d in dom)
        sus = {k: v for k, v in c.items() if PROPISH.search(k)}
        if sus:
            print(f"  prim on node {names[p['node']]!r}: prop-dominated verts {sus}")
    print('  clips', ' '.join(m.clips))
