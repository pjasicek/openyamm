"""L6 head route check: the LOD0 head primitive (#1) of two head-split GLBs has the same triangles and the same vertex
attributes except TEXCOORD_0 (what apply.py's head pass asserts against work/head_before.npz), and every mesh has
the same primitive face counts. Usage: same_head_prim.py <family> <a.glb> <b.glb>"""
import json
import sys
from pathlib import Path

import numpy as np

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
family = sys.argv[1]
P = C / f'rob_{family}_claude'
sys.path.insert(0, str(P / 'scripts'))
from glb import Glb  # noqa: E402

mesh = json.loads((P / 'texpass.json').read_text())['layout_meshes'][0]
a, b = Glb(sys.argv[2]), Glb(sys.argv[3])
bad = []
for ma, mb in zip(a.doc['meshes'], b.doc['meshes']):
    ca = [a.doc['accessors'][p['indices']]['count'] // 3 for p in ma['primitives']]
    cb = [b.doc['accessors'][p['indices']]['count'] // 3 for p in mb['primitives']]
    if ca != cb:
        bad.append((ma['name'], ca, cb))
mi = [i for i, m in enumerate(a.doc['meshes']) if m['name'] == mesh][0]
pa, pb = a.doc['meshes'][mi]['primitives'][1], b.doc['meshes'][mi]['primitives'][1]
fa, fb = a.accessor(pa['indices']), b.accessor(pb['indices'])
if not np.array_equal(fa, fb):
    bad.append('head indices')
for k in pa['attributes']:
    if k == 'TEXCOORD_0':
        continue
    if not np.array_equal(a.accessor(pa['attributes'][k]), b.accessor(pb['attributes'][k])):
        bad.append(f'head {k}')
print('SAME HEAD PRIM' if not bad else f'DIFFER {bad}', 'head tris', len(fa) // 3, 'verts',
      a.doc['accessors'][pa['attributes']['POSITION']]['count'])
