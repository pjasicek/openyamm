"""never.py: faces of LOD0 that no direction sees in any pose of any clip (centre and three points near the corners, 64 directions, every third frame)"""
import numpy as np; import lods as L; from lods import *; c = np.load(P / 'work/frozen/clips.npz'); H = g['head']; best = np.zeros(len(F))
for k in sorted({k.split('|')[0] for k in c.files if k.endswith('|R')}):
    R, p = c[k + '|R'], c[k + '|p']
    for fr in range(0, len(R), 3):
        X = np.einsum('vj,vja->va', WT[:, :R.shape[1]], np.einsum('jab,vb->vja', R[fr], V) + p[fr] - np.einsum('jab,jb->ja', R[fr], H)); n = nrm(np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])); T = bvh.Tree(X, F)
        for b in ((1/3, 1/3, 1/3), (.9, .05, .05), (.05, .9, .05), (.05, .05, .9)): q = (X[F] * np.array(b)[None, :, None]).sum(1); best = np.maximum(best, T.open(q + 5e-4 * n, n, 3., 64))
never = best <= 0; print('never seen', int(never.sum()), {PN[i]: int(v) for i, v in enumerate(np.bincount(PT[never], minlength=len(PN))) if v}); np.save(W / 'never.npy', best)
