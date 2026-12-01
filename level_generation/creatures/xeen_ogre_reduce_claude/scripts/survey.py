"""Survey a skinned GLB body's LOD0 primitive: UV halves (body / head atlas), dominant joints, connected pieces,
double-sided pairs, image sizes. Usage: survey.py <glb> <node>"""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, str(Path(__file__).parent))
import bglbio

doc, binary = bglbio.read(sys.argv[1])
node = next(n for n in doc['nodes'] if n.get('name') == sys.argv[2] and 'mesh' in n)
pr = bglbio.prims(doc, binary, node['mesh'])[0]
T, P, UV = pr['T'], pr['POSITION'].astype(float), pr['TEXCOORD_0'].astype(float)
J, W = pr['JOINTS_0'], pr['WEIGHTS_0'].astype(float)
jn = [doc['nodes'][j]['name'] for j in doc['skins'][node['skin']]['joints']]
print('verts', len(P), 'tris', len(T), 'bbox', P.min(0).round(3), P.max(0).round(3))
print('uv range', UV.min(0).round(3), UV.max(0).round(3))
mat = doc['materials'][doc['meshes'][node['mesh']]['primitives'][0]['material']]
print('material', mat.get('name'), 'doubleSided', mat.get('doubleSided'), 'alpha', mat.get('alphaMode'))
for im in doc['images']:
    print('image', im.get('name'), im.get('mimeType'))
fu = UV[T].mean(1)[:, 0]
print('faces u<0.5', int((fu < 0.5).sum()), 'u>=0.5', int((fu >= 0.5).sum()))
dom = np.array([jn[J[i][W[i].argmax()]] for i in range(len(P))])
fd = Counter(dom[T[:, 0]])
print('faces by dominant joint (corner 0):', sorted(fd.items(), key=lambda x: -x[1])[:40])
# topological pieces by position
key = np.round(P, 5); _, tp = np.unique(key, axis=0, return_inverse=True); tp = tp.reshape(-1)
nv = tp.max() + 1; tt = tp[T]
e = np.r_[tt[:, [0, 1]], tt[:, [1, 2]], tt[:, [2, 0]]]
g = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(nv, nv))
nc, lab = connected_components(g, directed=False)
fl = lab[tt[:, 0]]; cnt = Counter(fl)
print('pieces', nc, 'sizes', sorted(cnt.values(), reverse=True)[:40])
for c, n in sorted(cnt.items(), key=lambda x: -x[1])[:40]:
    f = fl == c; v = np.unique(T[f])
    print(f'  piece {c}: {n} faces, z {P[v,1].min():.3f}..{P[v,1].max():.3f} x {P[v,0].min():.3f}..{P[v,0].max():.3f}, '
          f'u<0.5 {int((fu[f] < 0.5).sum())}, dom {Counter(dom[v]).most_common(2)}')
# reversed duplicates
s = {tuple(sorted(r)): i for i, r in enumerate(tt)}
print('position-duplicate faces', len(tt) - len(s))
