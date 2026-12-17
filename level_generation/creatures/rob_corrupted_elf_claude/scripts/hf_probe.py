"""Head-fix lane probe: LOD0 primitives of a GLB, the head region (B_Head+B_Neck weight >= 0.5) of the body primitive,
its UV texel density on the 2048 atlas (texels per cm on the face), loose parts in the head, the eye parts.
Usage: hf_probe.py <glb>"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
doc = g.doc
skin = doc['skins'][0]
names = [doc['nodes'][j].get('name') for j in skin['joints']]
mats = doc['materials']
m0 = doc['meshes'][0]
for k, p in enumerate(m0['primitives']):
    t = g.accessor(p['indices']).reshape(-1, 3)
    P = g.accessor(p['attributes']['POSITION'])
    print('prim', k, mats[p['material']]['name'], 'tris', len(t), 'verts', len(P),
          'bbox', P.min(0).round(3), P.max(0).round(3))
p = m0['primitives'][0]
P = g.accessor(p['attributes']['POSITION']).astype(float)
UV = g.accessor(p['attributes']['TEXCOORD_0']).astype(float)
J = g.accessor(p['attributes']['JOINTS_0']).astype(int)
W = g.accessor(p['attributes']['WEIGHTS_0']).astype(float)
T = g.accessor(p['indices']).reshape(-1, 3)
hi = [names.index('B_Head'), names.index('B_Neck')]
hw = sum((W * (J == j)).sum(1) for j in hi)
headw = W[:, :] * (J == names.index('B_Head'))
print('head weight verts >=0.5', (hw >= 0.5).sum(), 'of', len(P))
tri_head = hw[T].mean(1) >= 0.5
print('head tris', tri_head.sum())
# density: 3D area vs UV area on the face (front, z > 0.06 rel, y 1.38-1.55)
a3 = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) / 2
u = UV * 2048
a2 = np.abs(np.cross(u[T[:, 1]] - u[T[:, 0]], u[T[:, 2]] - u[T[:, 0]])) / 2
c = P[T].mean(1)
face = tri_head & (c[:, 2] > 0.07)
print('face tris', face.sum(), 'texels per cm (2048):', np.sqrt(a2[face].sum() / (a3[face].sum() * 1e4)).round(2))
print('head bbox', P[hw >= 0.5].min(0).round(3), P[hw >= 0.5].max(0).round(3))
# loose parts of the head region
n = len(P)
key = np.round(P, 5)
_, inv = np.unique(key, axis=0, return_inverse=True)
inv = inv.ravel()
tt = inv[T]
r = np.concatenate([tt[:, 0], tt[:, 1], tt[:, 2]])
cc = np.concatenate([tt[:, 1], tt[:, 2], tt[:, 0]])
A = coo_matrix((np.ones(len(r)), (r, cc)), shape=(inv.max() + 1,) * 2)
nc, lab = connected_components(A, directed=False)
tl = lab[tt[:, 0]]
for comp in np.unique(tl[tri_head]):
    sel = tl == comp
    cc3 = c[sel]
    print('part', comp, 'tris', sel.sum(), 'head share', round(tri_head[sel].mean(), 2), 'bbox',
          cc3.min(0).round(3), cc3.max(0).round(3))
