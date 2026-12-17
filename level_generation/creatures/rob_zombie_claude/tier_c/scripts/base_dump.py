"""Dump the base LOD0 (tier_c/base/mm7_m438.glb) to tier_c/work/base_lod0.npz for the Blender and numpy steps:
per vertex pos, nrm, uv (2080x1024 atlas), joints (skin joint index), weights; tris; per face: comp (connected piece,
welded by position), part: 0 body set, 1 head set (uv.x > 0.5), 2 stump bone shafts (pieces 2 and 3, rigid on
B_R_Forearm); joint names; rest world matrices of every skin joint (bind space, from the inverse binds).
Usage: python3 base_dump.py"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

C = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(C.parents[1] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

g = Glb(C / 'base' / 'mm7_m438.glb')
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
prim = g.json['meshes'][0]['primitives'][0]
A = prim['attributes']
pos = g.accessor(A['POSITION']).astype(np.float64)
nrm = g.accessor(A['NORMAL']).astype(np.float64)
uv = g.accessor(A['TEXCOORD_0']).astype(np.float64)
jo = g.accessor(A['JOINTS_0']).astype(np.int64)
wt = g.accessor(A['WEIGHTS_0']).astype(np.float64)
if wt.max() > 1.5:
    wt = wt / (255.0 if wt.max() <= 255 else 65535.0)
wt /= wt.sum(1, keepdims=True)
tri = g.accessor(prim['indices']).astype(np.int64).reshape(-1, 3)
key = np.round(pos / 1e-5).astype(np.int64)
_, weld = np.unique(key, axis=0, return_inverse=True)
weld = weld.ravel()
e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]]])
e = weld[e]
n = weld.max() + 1
_, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False)
comp = lab[weld][tri[:, 0]]
part = np.zeros(len(tri), np.int32)
part[uv[tri].mean(1)[:, 0] > 0.5] = 1
jn = [names[j] for j in m.joints]
fa = jo[tri[:, 0], 0]
shaft = np.isin(comp, [2, 3])
assert all(jn[j] == 'B_R_Forearm' for j in jo[np.unique(tri[shaft])][:, 0]), 'shaft pieces moved'
part[shaft] = 2
ibm = m.inverse_binds
rest = np.linalg.inv(ibm)
np.savez_compressed(C / 'work' / 'base_lod0.npz', pos=pos, nrm=nrm, uv=uv, joints=jo, weights=wt, tri=tri, comp=comp,
                    part=part, joint_names=np.array(jn), rest=rest, weld=weld)
print('DUMP verts', len(pos), 'tris', len(tri), 'body/head/shaft faces', np.bincount(part).tolist())
