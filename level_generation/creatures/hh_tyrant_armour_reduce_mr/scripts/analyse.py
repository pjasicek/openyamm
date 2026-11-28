#!/usr/bin/env python3
"""Source LOD0 analysis: weld by position, duplicate (reversed) faces, components, hard normals, bounds.
    analyse.py <part.glb>..."""
import sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
import glb_pose


def lod0(path):
    g = glb_pose.Glb(path)
    mesh = g.json['meshes'][0]
    prim = mesh['primitives'][0]
    a = prim['attributes']
    return (g.accessor(a['POSITION']).astype(float), g.accessor(a['NORMAL']).astype(float),
            g.accessor(a['TEXCOORD_0']).astype(float), g.accessor(prim['indices']).astype(int).reshape(-1, 3))


def weld(P):
    key = np.round(P / 1e-6).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return first, inv.reshape(-1)


if __name__ == '__main__':
    for path in sys.argv[1:]:
        P, N, U, T = lod0(path)
        first, inv = weld(P)
        F = inv[T]
        srt = np.sort(F, axis=1)
        _, cnt = np.unique(srt, axis=0, return_counts=True)
        deg = (F[:, 0] == F[:, 1]) | (F[:, 1] == F[:, 2]) | (F[:, 0] == F[:, 2])
        nv = len(first)
        e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
        adj = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(nv, nv))
        nc, lab = connected_components(adj, directed=False)
        flab = lab[F[:, 0]]
        sizes = np.bincount(flab)
        # hard normals: same welded position, normals differing > 1 deg
        hard = 0
        for w in range(nv):
            pass
        order = np.argsort(inv)
        Ns = N[order]; ws = inv[order]
        starts = np.r_[0, np.where(np.diff(ws))[0] + 1]
        ref = Ns[starts][np.repeat(np.arange(len(starts)), np.diff(np.r_[starts, len(ws)]))]
        dif = (Ns * ref).sum(1) < np.cos(np.radians(1))
        lo, hi = P.min(0), P.max(0)
        # open edges
        es = np.sort(e, axis=1)
        _, ec = np.unique(es, axis=0, return_counts=True)
        print(f'{Path(path).name}: tris {len(T)} verts {len(P)} welded {nv} dup-face-sets {int((cnt>1).sum())} '
              f'degenerate {int(deg.sum())} components {nc} sizes {sorted(sizes.tolist(), reverse=True)[:12]} '
              f'(+{max(0,nc-12)} more, smallest {sizes.min()}) split-normal-verts {int(dif.sum())} '
              f'open-edges {int((ec==1).sum())} nonmanifold {int((ec>2).sum())} bbox {np.round(lo,3)} {np.round(hi,3)}')
