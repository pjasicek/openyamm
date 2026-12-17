#!/usr/bin/env python3
"""Small connected pieces of the LOD0 body mesh (gltf venv): for each piece under MAXF faces, its face count, its
centre, the joints that own its vertices (dominant weight), and its size. Args: <glb> [max faces, default 400]"""
import sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); MAXF = int(sys.argv[2]) if len(sys.argv) > 2 else 400
names = [n.get('name') for n in m.glb.json['nodes']]; jn = [names[j] for j in m.joints]
P = m.primitives; USE = [k for k, pr in enumerate(P) if pr['node'] == P[0]['node'] and pr['skinned']]
X0 = m.skinned_positions(m.world({}))
for k in USE:
    pr = P[k]; T = pr['triangles']; X = X0[k][0]
    # weld by position so UV seams do not split pieces
    key = np.round(X / 1e-5).astype(np.int64)
    _, wid = np.unique(key, axis=0, return_inverse=True); wid = wid.ravel()
    Tw = wid[T]
    n = wid.max() + 1
    r = np.r_[Tw[:, 0], Tw[:, 1], Tw[:, 2]]; c = np.r_[Tw[:, 1], Tw[:, 2], Tw[:, 0]]
    nc, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(n, n)), directed=False)
    flab = lab[Tw[:, 0]]
    cnt = np.bincount(flab, minlength=nc)
    print(f'primitive {k} material {pr.get("material")}: {len(T)} faces, {nc} pieces')
    for p in np.argsort(cnt):
        if cnt[p] == 0 or cnt[p] > MAXF:
            continue
        fv = np.unique(T[flab == p])
        dom = [jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in fv]
        u, cc = np.unique(dom, return_counts=True)
        ext = X[fv].max(0) - X[fv].min(0)
        print(f'  piece {p}: {cnt[p]} faces centre {np.round(X[fv].mean(0), 3)} size cm {np.round(ext * 100, 1)} joints {dict(zip(u.tolist(), cc.tolist()))}')
