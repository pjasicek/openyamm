"""dens.py [folder]: pixels per metre of every texture set (median by area, without linings), the share of the atlas in use, stretch p90, per part family."""
import sys
import numpy as np
import sets
D = sets.WD / (sys.argv[1] if len(sys.argv) > 1 else 'frozen')
for w, S in sets.SIZE.items():
    f = D / f'geo_{w}.npz'
    if not f.exists(): continue
    q = np.load(f); X = q['v'][q['f']]; e1, e2 = X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]; a = np.linalg.norm(np.cross(e1, e2), axis=1) / 2; U = q['uv'] * S; d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; au = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / 2; px = np.sqrt(au / np.maximum(a, 1e-12)); lab = sets.labels(q, w); k = ~q['lin']
    x = unit = e1 / np.maximum(np.linalg.norm(e1, axis=1), 1e-9)[:, None]; n = np.cross(e1, e2); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; y = np.cross(n, x); P2 = np.stack([np.stack([(e1 * x).sum(1), 0 * a], -1), np.stack([(e2 * x).sum(1), (e2 * y).sum(1)], -1)], -1); J = np.stack([d1, d2], -1) @ np.linalg.pinv(P2); s = np.linalg.svd(J, compute_uv=False); st = s[:, 0] / np.maximum(s[:, 1], 1e-9)
    def med(v, m): o = np.argsort(v[m]); c = np.cumsum(a[m][o]); return v[m][o][np.searchsorted(c, c[-1] / 2)]
    print(w, S, 'use', round(float(au.sum() / S ** 2), 3), 'px/m median', round(float(med(px, k))), 'stretch p90', round(float(np.percentile(np.repeat(st[k], np.maximum(1, (a[k] * 1e6).astype(int))), 90)), 2), {str(fm): round(float(med(px, k & np.char.startswith(lab, fm)))) for fm in sorted({x.split('.')[0] + ('.' + x.split('.')[1] if x.startswith(('Bone', 'Rim')) else '') for x in map(str, lab[k])})})
