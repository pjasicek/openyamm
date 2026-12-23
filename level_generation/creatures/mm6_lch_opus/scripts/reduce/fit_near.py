#!/usr/bin/env python3
"""fit_near.py <glb> <level> [limit mm] : in place; the parts of LOD1 (triangles of qem.py, LOD0's textures and UVs) are fitted to the real surface by at most so many millimetres. Copies of a corner
(UV seams, split normals) move together; soles, eyes and teeth stay (floor contact, glow)."""
import sys; from pathlib import Path; L = int(sys.argv[2]); LIM = float(sys.argv[3]) / 1000 if len(sys.argv) > 3 else .008; sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from glbio import *
from fit import fit
K_ = lambda x: np.unique(x.round(6), axis=0, return_inverse=True); prims = M[f'Lich_LOD{L}']['primitives']; pp = [acc(p['attributes']['POSITION']).astype(float) for p in prims]; ff = [acc(p['indices']).reshape(-1, 3).astype(int) for p in prims]; tr = cKDTree(X); hide = shell.inner(); most = []
for p, pos, F in zip(prims, pp, ff):
    n = np.array([[str(y) for y in x] for x in vp[tr.query(pos[F].reshape(-1, 3))[1]].reshape(-1, 3)]); n = np.where(n[:, 1] == n[:, 2], n[:, 1], n[:, 0]); out = pos.copy(); done = np.zeros(len(pos), bool)
    for x in np.unique(n):
        if x.startswith(('Sole', 'Eye', 'Teeth', 'Gem', 'Red', 'Lip', 'Plug', 'Inner', 'Rib')): continue
        f = F[n == x]; q, i = K_(pos[np.unique(f)]); u = np.unique(f); m = np.zeros(len(pos), int); m[u] = i.ravel(); g = m[f]; g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]; f0 = shell.F[shell.PN == x]
        if len(g) < 4 or len(g) == len(f0): continue
        v = fit(q, g, X, f0, limit=LIM); w = u[~done[u]]; out[w] = v[m[w]]; done[u] = True; most.append((round(float(np.linalg.norm(v - q, axis=1).mean()) * 1000, 1), x))
    A = p['attributes']; A['POSITION'] = put(out.astype('<f4'), d['accessors'][A['POSITION']], 34962)
print('FIT', len(most), 'parts, largest mean move mm', sorted(most, reverse=True)[:6]); save()
