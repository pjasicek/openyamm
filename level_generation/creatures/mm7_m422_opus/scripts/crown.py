"""crown.py: Review 3, hair outline: ridges of the locks on crown and sides are laid down to at most 1.6 mm over the cap. Moves vertices only (rig.npz and geo_Head.npz), UVs and faces stay.
Reads the copies in work/frozen/*_before_crown.npz, so it can run again. Afterwards: normals.py Head, build.sh compose."""
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P / 'work/frozen/rig_before_crown.npz')); q = dict(np.load(P / 'work/frozen/geo_Head_before_crown.npz')); N = [str(x) for x in g['parts']]; v = g['v'].copy(); h = N.index('Hair'); F = g['f'][g['part'][g['f'][:, 0]] == h]; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
_, key = np.unique(np.round(v, 5), axis=0, return_inverse=True); key = key.ravel(); K = key[F]; n = key.max() + 1; _, lab = connected_components(coo_matrix((np.ones(len(K) * 2), (np.r_[K[:, 0], K[:, 1]], np.r_[K[:, 1], K[:, 2]])), shape=(n, n)), directed=False); lf = lab[K[:, 0]]; big = np.bincount(lf).argmax(); cap = F[lf == big]; lk = np.unique(F[lf != big])
EZ = v[g['part'] == N.index('Eye.L')][:, 2].mean(); C0 = np.array([0, -.040, EZ + .014]); d = v[lk] - C0; r = np.linalg.norm(d, axis=1); d /= r[:, None]; A, B, C = (v[cap[:, i]] - C0 for i in range(3)); rc = np.full(len(lk), np.nan)
for i, x in enumerate(d):                                  # the cap's radius along the same ray
    e1, e2 = B - A, C - A; p = np.cross(x, e2); det = (e1 * p).sum(1); ok = np.abs(det) > 1e-14; det = np.where(ok, det, 1); u = -(A * p).sum(1) / det; w = np.cross(-A, e1); vv = (w @ x) / det; t = (e2 * w).sum(1) / det; m = ok & (u >= -1e-4) & (vv >= -1e-4) & (u + vv <= 1.0001) & (t > 0)
    if m.any(): rc[i] = t[m].max()
z = v[lk][:, 2] - EZ; az = np.abs(np.degrees(np.arctan2(d[:, 0], -d[:, 1]))); w = np.maximum(ss(.050, .072, z), ss(38, 55, az) * ss(-.005, .012, z) * (1 - ss(120, 150, az))); over = r - rc; lim = .0008 + .0016 * (1 - np.exp(-np.maximum(over - .0008, 0) / .0030)); new = np.where(np.isfinite(rc) & (over > .0008), over + (lim - over) * w, over); mv = np.isfinite(rc)
print('cap triangles', len(cap), 'lock vertices', len(lk), 'over the cap before, mm', np.nanpercentile(over * 1000, [50, 90, 100]).round(1), 'after', np.nanpercentile(new * 1000, [50, 90, 100]).round(1), 'moved', int((np.abs(new - over)[mv] > 1e-4).sum()), 'most', (np.nanmax(over - new) * 1000).round(1)); v[lk[mv]] = C0 + d[mv] * (rc + new)[mv][:, None]
old = q['v'].copy(); q['v'] = old.copy(); q['v'][q['f'].ravel()] = v[q['ri'].ravel()]; print('check', np.abs(q['v'][q['f']] - v[q['ri']]).max()); g['v'] = v.astype(g['v'].dtype); np.savez(P / 'work/rig.npz', **g); np.savez(P / 'work/geo_Head.npz', **q)
