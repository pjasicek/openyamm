"""Base probe (no Blender): LOD0 vertex positions by dominant joint, joint rest positions, bounding boxes per joint
group, region-mask channel coverage. Usage: probe_base.py <glb>"""
import sys
import json
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb

g = Glb(sys.argv[1])
d = g.doc
mesh = d['meshes'][0]
prim = mesh['primitives'][0]
P = g.accessor(prim['attributes']['POSITION'])
J = g.accessor(prim['attributes']['JOINTS_0'])
W = g.accessor(prim['attributes']['WEIGHTS_0'])
skin = d['skins'][0]
names = [d['nodes'][j]['name'] for j in skin['joints']]
IB = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4)
print('verts', len(P), 'bbox', P.min(0).round(3), P.max(0).round(3))
jpos = {}
for k, n in enumerate(names):
    m = np.linalg.inv(IB[k].T)
    jpos[n] = m[:3, 3]
dom = J[np.arange(len(J)), W.argmax(1)]
print('joints:')
for k, n in enumerate(names):
    sel = dom == k
    s = ''
    if sel.any():
        s = f'n={sel.sum():5d} min {P[sel].min(0).round(3)} max {P[sel].max(0).round(3)}'
    print(f'  {k:2d} {n:22s} rest {jpos[n].round(3)} {s}')
