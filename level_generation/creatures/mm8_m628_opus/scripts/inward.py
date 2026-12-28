"""inward.py [fix]: closed pieces of the frozen UV files whose faces look inwards (signed volume below zero); fix turns them round (winding and normals)."""
import sys
import numpy as np, sets
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
names = np.array(sets.names())
for w in sets.SIZE:
    fp = sets.WD / f'frozen/geo_{w}.npz'; q = dict(np.load(fp)); V, F = q['v'].astype(float), q['f']; u, i = np.unique(np.round(V, 5), axis=0, return_inverse=True); f = i.reshape(-1)[F]; n = len(u); e = np.vstack([f[:, [0, 1]], f[:, [1, 2]]]); lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False)[1][f[:, 0]]; flip = np.zeros(len(F), bool); lab = lab * 1000 + q['part']; T = V[F]
    for l in np.unique(lab):
        k = lab == l; c = T[k].mean((0, 1)); a = np.cross(T[k][:, 1] - c, T[k][:, 2] - c); vol = np.einsum('ij,ij->', T[k][:, 0] - c, a) / 6; ed = np.sort(np.vstack([f[k][:, [0, 1]], f[k][:, [1, 2]], f[k][:, [2, 0]]]), 1); cnt = np.unique(ed, axis=0, return_counts=True)[1]; openy = (cnt == 1).mean()
        if vol < 0: print(w, names[q['part'][k][0]], sets.MATS[q['mat'][k][0]], 'faces', k.sum(), 'volume mm3', round(vol * 1e9), 'open edges', round(openy, 2)); flip |= k & (openy < .35)
    print(w, 'inward', flip.sum())
    if 'fix' in sys.argv and w == 'Bow' and flip.any():
        for a in ('f', 'uv', 'n'): q[a][flip] = q[a][flip][:, [0, 2, 1]]
        q['n'][flip] *= -1; np.savez(fp, **q); print('turned', flip.sum())
