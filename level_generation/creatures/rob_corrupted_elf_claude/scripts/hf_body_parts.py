"""Head-fix lane: loose parts of an npz mesh (P, T) with sizes and boxes; with --drop-small n writes <out npz> without the
parts under n triangles (the quiver, its arrows and the bow's bits near the head) and with --keep-largest only the
largest part. Usage: hf_body_parts.py <npz> [--drop-small n --out <npz>]"""
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

d = np.load(sys.argv[1])
P, T = d['P'], d['T'].astype(int)
_, inv = np.unique(np.round(P, 5), axis=0, return_inverse=True)
inv = inv.ravel()
tt = inv[T]
r = np.r_[tt[:, 0], tt[:, 1], tt[:, 2]]
c = np.r_[tt[:, 1], tt[:, 2], tt[:, 0]]
nc, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(inv.max() + 1,) * 2), directed=False)
tl = lab[tt[:, 0]]
sizes = np.bincount(tl)
for comp in np.argsort(-sizes)[:25]:
    if sizes[comp] == 0:
        continue
    q = P[T[tl == comp]].reshape(-1, 3)
    print('part', comp, 'tris', sizes[comp], 'bbox', q.min(0).round(3), q.max(0).round(3))
if '--drop-small' in sys.argv:
    n = int(sys.argv[sys.argv.index('--drop-small') + 1])
    out = sys.argv[sys.argv.index('--out') + 1]
    keep = sizes[tl] >= n
    np.savez(out, P=P, T=T[keep])
    print('kept', keep.sum(), 'of', len(T))
