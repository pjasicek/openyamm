"""T2R face graft, LOD1: label the base's Monk_LOD1 triangles with the LOD0 piece they come from (hood 7, plate 8, ...:
work/face_piece_labels.npy numbering), by the LOD0 triangle nearest to each LOD1 triangle centroid (same-side
normal preferred), written to work/face_piece_labels_lod1.npy; prints per-label counts and the LOD1 hood/plate
weights."""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
g = Glb(HERE / 'base' / 'mm6_mnk1.glb')
d = g.doc
mi = [i for i, m in enumerate(d['meshes']) if m['name'] == 'Monk_LOD1'][0]


def prim(mesh):
    pr = d['meshes'][mesh]['primitives'][0]
    V = g.accessor(pr['attributes']['POSITION']).astype(float)
    T = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
    return pr, V, T


_, V0, T0 = prim(0)
pr1, V1, T1 = prim(mi)
pl0 = np.load(HERE / 'work' / 'face_piece_labels.npy')
c0, c1 = V0[T0].mean(1), V1[T1].mean(1)
n0 = np.cross(V0[T0[:, 1]] - V0[T0[:, 0]], V0[T0[:, 2]] - V0[T0[:, 0]])
n1 = np.cross(V1[T1[:, 1]] - V1[T1[:, 0]], V1[T1[:, 2]] - V1[T1[:, 0]])
n0 /= np.maximum(np.linalg.norm(n0, axis=1, keepdims=True), 1e-12)
n1 /= np.maximum(np.linalg.norm(n1, axis=1, keepdims=True), 1e-12)
dist, idx = cKDTree(c0).query(c1, k=8)
lab = np.empty(len(T1), int)
for i in range(len(T1)):
    same = (n0[idx[i]] @ n1[i]) > 0
    j = idx[i][same][0] if same.any() else idx[i][0]
    lab[i] = pl0[j]
np.save(HERE / 'work' / 'face_piece_labels_lod1.npy', lab)
ids, cnt = np.unique(lab, return_counts=True)
print('LOD1 mesh', mi, d['meshes'][mi]['name'], 'tris', len(T1), 'labels', dict(zip(ids.tolist(), cnt.tolist())))
print('LOD0 tris per label', dict(zip(*[x.tolist() for x in np.unique(pl0, return_counts=True)])))
names = [d['nodes'][j]['name'] for j in d['skins'][0]['joints']]
J = np.concatenate([g.accessor(pr1['attributes']['JOINTS_0']), g.accessor(pr1['attributes']['JOINTS_1'])], 1)
W = np.concatenate([g.accessor(pr1['attributes']['WEIGHTS_0']), g.accessor(pr1['attributes']['WEIGHTS_1'])], 1)
hk = names.index('B_Head')
for p in (7, 8):
    vs = np.unique(T1[lab == p])
    hw = np.where(J[vs] == hk, W[vs], 0).sum(1)
    print(f'label {p}: tris {int((lab == p).sum())} verts {len(vs)} B_Head weight min {hw.min():.3f} mean '
          f'{hw.mean():.3f}; box {V1[vs].min(0).round(3)} .. {V1[vs].max(0).round(3)}; max centroid offset to '
          f'LOD0 {dist[lab == p, 0].max() * 1000:.1f} mm')
