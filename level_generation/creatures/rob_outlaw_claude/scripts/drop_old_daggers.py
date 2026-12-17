#!/usr/bin/env python3
"""Drop the base's built-in daggers from the body (coordinator 2026-12-11: the Outlaw's dagger becomes a prop from
L1's profile masters, export/rob_outlaw_dagger.glb on Ybasesword and _left on Ybasedagger): every triangle whose three
vertices are dominated by Ybasesword or Ybasedagger leaves the index buffers of every skinned mesh (LODs and shadow
meshes included); vertices, skins, clips and materials stay. The joints and their clip keys (scale 0.001 outside the
dagger clips) stay, so the attached props show in the same clips the old daggers did.
Usage: drop_old_daggers.py <in glb> <out glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
doc = g.doc
names = [n.get('name') for n in doc['nodes']]
jl = [names[j] for j in doc['skins'][0]['joints']]
drop_j = [jl.index('Ybasesword'), jl.index('Ybasedagger')]
seen = set()
for m in doc['meshes']:
    for pi, pr in enumerate(m['primitives']):
        a = pr['attributes']
        if 'JOINTS_0' not in a:
            continue
        J = g.accessor(a['JOINTS_0'])
        W = g.accessor(a['WEIGHTS_0']).astype(float)
        dom = J[np.arange(len(J)), np.argmax(W, 1)]
        bad = np.isin(dom, drop_j)
        if not bad.any():
            continue
        ii = pr['indices']
        assert ii not in seen, 'shared index accessor'
        seen.add(ii)
        tri = g.accessor(ii).reshape(-1, 3)
        keep = ~bad[tri].all(1)
        g.set_accessor(ii, tri[keep].reshape(-1))
        print(f'{m["name"]} prim {pi}: triangles {len(tri)} -> {int(keep.sum())}')
g.save(sys.argv[2])
print('WROTE', sys.argv[2])
