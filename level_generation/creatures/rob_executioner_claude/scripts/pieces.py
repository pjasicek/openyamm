#!/usr/bin/env python3
"""Connected pieces of a static GLB mesh (gltf venv, no Blender): vertices welded by position, then per piece its face
count, bounding box (glTF y-up, metres as stored) and centre, largest first. Args: <glb> [min faces, default 1]"""
import sys
import numpy as np
from pathlib import Path
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
md = Model(Glb(sys.argv[1])); MINF = int(sys.argv[2]) if len(sys.argv) > 2 else 1
W0 = md.world({})
Vs, Fs, off = [], [], 0
for pr in md.primitives:
    M = W0[pr['node']] if pr.get('node') is not None and pr['node'] < len(W0) else np.eye(4)
    P = pr['positions'] @ M[:3, :3].T + M[:3, 3]
    Vs.append(P); Fs.append(pr['triangles'] + off); off += len(P)
V, F = np.concatenate(Vs), np.concatenate(Fs)

_, wid = np.unique(np.round(V / 1e-6).astype(np.int64), axis=0, return_inverse=True); wid = wid.ravel()
Fw = wid[F]; n = wid.max() + 1
r = np.r_[Fw[:, 0], Fw[:, 1]]; c = np.r_[Fw[:, 1], Fw[:, 2]]
nc, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(n, n)), directed=False)
fl = lab[Fw[:, 0]]; cnt = np.bincount(fl, minlength=nc)
lo, hi = V.min(0), V.max(0)
print(f'{len(V)} vertices, {len(F)} faces, {nc} pieces; bbox {np.round(lo, 3)} .. {np.round(hi, 3)}')
for p in np.argsort(-cnt):
    if cnt[p] < MINF:
        continue
    vv = V[np.unique(F[fl == p])]
    print(f'piece {p:3d}: {cnt[p]:6d} faces centre {np.round(vv.mean(0), 3)} size {np.round(vv.max(0) - vv.min(0), 3)}')
