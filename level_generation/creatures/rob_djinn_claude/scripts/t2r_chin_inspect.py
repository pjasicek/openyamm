"""T2R goatee split (lane B1): list a GLB's meshes, primitives, extras (LODs, shadows), triangle counts and the
connected pieces of each colour LOD around the chin.
Usage: t2r_chin_inspect.py <glb>"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
doc = g.doc
for i, m in enumerate(doc['meshes']):
    prs = m['primitives']
    tris = [g.doc['accessors'][p['indices']]['count'] // 3 for p in prs]
    print(i, m.get('name'), 'prims', len(prs), 'tris', tris, 'attrs', list(prs[0]['attributes']),
          'extras', json.dumps(m.get('extras', {}))[:300])
for i, n in enumerate(doc['nodes']):
    if 'mesh' in n:
        print('node', i, n.get('name'), 'mesh', n['mesh'], 'skin', n.get('skin'), 'extras', json.dumps(n.get('extras', {}))[:200])
print('animations', [a.get('name') for a in doc.get('animations', [])])
print('materials', [m.get('name') for m in doc['materials']])
print('variants', doc.get('extensions', {}).get('KHR_materials_variants'))


def pieces(pos, tri):
    _, weld = np.unique(np.round(pos, 6), axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    wt = weld[tri]
    n = int(weld.max()) + 1
    r = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
    c = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
    _, lab = connected_components(sparse.coo_matrix((np.ones(len(r)), (r, c)), shape=(n, n)), directed=False)
    return lab[wt[:, 0]]


for i, m in enumerate(doc['meshes']):
    pr = m['primitives'][0]
    pos = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
    tri = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
    cen = pos[tri].mean(1)
    chin = (cen[:, 1] > 1.70) & (cen[:, 1] < 1.80) & (np.abs(cen[:, 0]) < 0.05) & (cen[:, 2] > 0.05)
    tl = pieces(pos, tri)
    print(m.get('name'), 'verts', len(pos), 'tris', len(tri), 'pieces', tl.max() + 1,
          'chin tris', int(chin.sum()), 'chin pieces', np.unique(tl[chin], return_counts=True))
