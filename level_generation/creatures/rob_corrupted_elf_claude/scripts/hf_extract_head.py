"""Head-fix lane: the elf's head shell (the loose part of LOD0 primitive 0 holding the nose tip, 1682 triangles) and the
rest of the body near it, from a GLB, as npz for the geometry steps.
Writes <out>/head.npz: P, N, UV, J, W (vertex attributes of the primitive's vertices used by the head), T (local),
src_tri (triangle indices into primitive 0), src_vert (vertex indices into primitive 0), joint_names;
<out>/body_near.npz: P, T of every other LOD0 primitive-0/1 triangle within 0.35 m of the head centre (occluders).
Usage: hf_extract_head.py <glb> <out dir>"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
doc = g.doc
names = [doc['nodes'][j].get('name') for j in doc['skins'][0]['joints']]
p = doc['meshes'][0]['primitives'][0]
P = g.accessor(p['attributes']['POSITION']).astype(float)
N = g.accessor(p['attributes']['NORMAL']).astype(float)
UV = g.accessor(p['attributes']['TEXCOORD_0']).astype(float)
J = g.accessor(p['attributes']['JOINTS_0']).astype(int)
W = g.accessor(p['attributes']['WEIGHTS_0']).astype(float)
T = g.accessor(p['indices']).reshape(-1, 3).astype(int)
_, inv = np.unique(np.round(P, 5), axis=0, return_inverse=True)
inv = inv.ravel()
tt = inv[T]
r = np.concatenate([tt[:, 0], tt[:, 1], tt[:, 2]])
c = np.concatenate([tt[:, 1], tt[:, 2], tt[:, 0]])
nc, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(inv.max() + 1,) * 2), directed=False)
tl = lab[tt[:, 0]]
mid = (np.abs(P[:, 0] + 0.007) < 0.03) & (P[:, 1] > 1.38) & (P[:, 1] < 1.5)
nose_v = np.flatnonzero(mid)[np.argmax(P[mid, 2])]
comp = lab[inv[nose_v]]
src_tri = np.flatnonzero(tl == comp)
src_vert, Tl = np.unique(T[src_tri], return_inverse=True)
Tl = Tl.reshape(-1, 3)
np.savez_compressed(out / 'head.npz', P=P[src_vert], N=N[src_vert], UV=UV[src_vert], J=J[src_vert], W=W[src_vert],
                    T=Tl, src_tri=src_tri, src_vert=src_vert, joint_names=np.array(names), nose=P[nose_v])
print('head tris', len(src_tri), 'verts', len(src_vert), 'nose', P[nose_v].round(4))
items = []
ctr = P[src_vert].mean(0)
for k in ((0,) if len(sys.argv) > 3 else (0, 1)):
    pp = doc['meshes'][0]['primitives'][k]
    PP = g.accessor(pp['attributes']['POSITION']).astype(float)
    TT = g.accessor(pp['indices']).reshape(-1, 3).astype(int)
    keep = np.linalg.norm(PP[TT].mean(1) - ctr, axis=1) < 0.35
    if k == 0:
        keep[src_tri] = False
    items.append((PP, TT[keep]))
# merge
offs = 0
Ps, Ts = [], []
for PP, TT in items:
    Ps.append(PP)
    Ts.append(TT + offs)
    offs += len(PP)
np.savez_compressed(out / ('body_near_a.npz' if len(sys.argv) > 3 else 'body_near.npz'), P=np.concatenate(Ps), T=np.concatenate(Ts))
print('body near tris', sum(len(t) for t in Ts))
