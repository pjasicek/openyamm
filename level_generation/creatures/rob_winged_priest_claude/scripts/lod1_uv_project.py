"""LOD1 UVs projected per chart (LOD playbook §7: LOD1 shares LOD0's atlas, and Blender's collapse leaves triangles
spanning two UV islands, reduction_uv_audit.py "escaping" faces). Each LOD1 triangle takes the LOD0 chart under its
centre (the nearest LOD0 triangle facing the same way), and each corner the UV of the closest point of that chart;
LOD1 vertices are split where corners of different charts meet. LOD1's other attributes are copied per new vertex;
the shadow meshes and every other mesh are unchanged (mm6_demon_texpass_claude/scripts/tp_apply.py's LOD1 method).
Usage: lod1_uv_project.py <in glb> <out glb>"""
import sys, types
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb
sys.modules.setdefault('pymeshlab', types.ModuleType('pymeshlab'))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'lod_repair_claude' / 'scripts'))
import transfer_textures as TT  # noqa: E402

G = Glb(sys.argv[1])
d = G.doc
node = next(n for n in d['nodes'] if 'mesh' in n and 'skin' in n)
m0 = d['meshes'][node['mesh']]
lod1 = m0['extras']['openyamm_lods'][0]
p0prim = m0['primitives'][0]
p1prim = d['meshes'][lod1]['primitives'][0]
assert len(m0['primitives']) == 1 and len(d['meshes'][lod1]['primitives']) == 1
P0 = G.accessor(p0prim['attributes']['POSITION']).astype(np.float64)
F0 = G.accessor(p0prim['indices']).astype(np.int64).reshape(-1, 3)
UV0 = G.accessor(p0prim['attributes']['TEXCOORD_0']).astype(np.float64)
P1 = G.accessor(p1prim['attributes']['POSITION']).astype(np.float64)
F1 = G.accessor(p1prim['indices']).astype(np.int64).reshape(-1, 3)
# charts: triangles connected through shared exported vertices (UV seams split vertices)
rows = np.repeat(np.arange(len(F0)), 3)
A = coo_matrix((np.ones(len(rows)), (rows, F0.ravel())), shape=(len(F0), len(P0))).tocsr()
adj = A @ A.T
_, chart = connected_components(adj, directed=False)
n0f = np.cross(P0[F0[:, 1]] - P0[F0[:, 0]], P0[F0[:, 2]] - P0[F0[:, 0]])
n0f /= np.maximum(np.linalg.norm(n0f, axis=1, keepdims=True), 1e-12)
tree = cKDTree(P0[F0].mean(1))
centre = P1[F1].mean(1)
fn = np.cross(P1[F1[:, 1]] - P1[F1[:, 0]], P1[F1[:, 2]] - P1[F1[:, 0]])
fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
_, cand = tree.query(centre, k=32)
dist, _ = TT.closest_on_triangles(centre, P0[F0[cand, 0]], P0[F0[cand, 1]], P0[F0[cand, 2]])
cost = dist + np.where((n0f[cand] * fn[:, None]).sum(-1) < 0.0, 1e3, 0.0)
host = cand[np.arange(len(F1)), np.argmin(cost, 1)]
tri_chart = chart[host]
uv_tri = UV0[F0]
by_chart = {}
for c in np.unique(tri_chart):
    faces = np.nonzero(chart == c)[0]
    by_chart[c] = (faces, cKDTree(P0[F0[faces]].mean(1)))
newuv = np.zeros((len(F1), 3, 2))
worst = 0.0
for t in range(len(F1)):
    faces, ctree = by_chart[tri_chart[t]]
    k = min(16, len(faces))
    _, local = ctree.query(P1[F1[t]], k=k)
    cf = faces[np.asarray(local).reshape(3, -1)]
    dd, w = TT.closest_on_triangles(P1[F1[t]], P0[F0[cf, 0]], P0[F0[cf, 1]], P0[F0[cf, 2]])
    b = np.argmin(dd, 1)
    worst = max(worst, float(dd[np.arange(3), b].max()))
    newuv[t] = (w[np.arange(3), b][:, :, None] * uv_tri[cf[np.arange(3), b]]).sum(1)
# split vertices: key (old vertex, rounded new uv)
key = np.concatenate([F1.reshape(-1, 1).astype(np.float64), np.round(newuv.reshape(-1, 2), 6)], 1)
_, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
inv = inv.ravel()
src = F1.reshape(-1)[first]
uv = newuv.reshape(-1, 2)[first]
F1n = inv.reshape(-1, 3)
for sem, idx in list(p1prim['attributes'].items()):
    data = G.accessor(idx)
    acc = dict(d['accessors'][idx]); acc.pop('sparse', None)
    d['accessors'].append(acc)
    p1prim['attributes'][sem] = len(d['accessors']) - 1
    G.set_accessor(p1prim['attributes'][sem], uv if sem == 'TEXCOORD_0' else data[src])
acc = dict(d['accessors'][p1prim['indices']])
acc['componentType'] = 5123 if len(src) < 65535 else 5125
d['accessors'].append(acc)
p1prim['indices'] = len(d['accessors']) - 1
G.set_accessor(p1prim['indices'], F1n.reshape(-1))
G.save(sys.argv[2])
print('LOD1UV', sys.argv[2], 'triangles', len(F1), 'vertices', len(P1), '->', len(src), 'charts', len(by_chart),
      'worst corner distance mm', round(worst * 1000, 2))
