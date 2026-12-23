"""inner(): the inner shells of bracers, sleeves, cuffs, boot shafts and belt (rest pose). The far LODs leave them out: collapsed together with the outer shell they tore it open, and
their dark colour came through. A triangle is inner if it looks at the middle of its own tube and straight ahead meets the same part from inside. Used by build_far.py, transfer_far.py."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); V, F = g['v'].astype(float), g['f']; N = [str(x) for x in g['parts']]; PN = np.array(N)[g['part'][F[:, 0]]]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); CEN = (V @ C.T)[F].mean(1)
def inner():
    T = V[F]; c = T.mean(1); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; out = np.zeros(len(F), bool)
    for x in sorted(set(PN)):
        if not x.startswith(('Bracer', 'Sleeve', 'Cuff', 'Boot', 'Belt')): continue
        i = np.flatnonzero(PN == x); v = V[np.unique(F[i])]; ax = np.array([0, 0, 1.]) if x.startswith(('Cuff', 'Boot', 'Belt')) else np.linalg.svd(v - v.mean(0), full_matrices=False)[2][0]; s = c[i] @ ax; vs = v @ ax; mid = np.array([v[np.abs(vs - a) < .035].mean(0) if (np.abs(vs - a) < .035).any() else v.mean(0) for a in s]); r = c[i] - mid; r -= (r @ ax)[:, None] * ax; r /= np.linalg.norm(r, axis=1)[:, None] + 1e-12
        cand = (n[i] * r).sum(1) < -.15; A, e1, e2 = T[i][:, 0], T[i][:, 1] - T[i][:, 0], T[i][:, 2] - T[i][:, 0]
        for k in np.flatnonzero(cand):
            o, d = c[i[k]] + n[i[k]] * .001, n[i[k]]; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-14; det = np.where(ok, det, 1); q = o - A; a = (q * h).sum(1) / det; w = np.cross(q, e1); b = (w @ d) / det; t = (e2 * w).sum(1) / det; out[i[k]] = (ok & (a >= 0) & (b >= 0) & (a + b <= 1) & (t > .002) & (t < .3)).any()
        if x.startswith('Boot'): out[i] &= c[i][:, 2] > .16
        print('INNER', x, int(out[i].sum()), 'of', len(i))
    return out
def at_points(name=lambda x: x):
    """What parts have a point where: the rim of a cuff shares its points with the plug in the shaft. -> function points -> list of sets."""
    from scipy.spatial import cKDTree
    X = V @ C.T; u, i = np.unique(X.round(5), axis=0, return_inverse=True); i = i.ravel(); S = [set() for _ in u]
    for f, x in zip(F, PN):
        for v in f: S[i[v]].add(name(x))
    t = cKDTree(u); return lambda p: [S[k] for k in t.query(p)[1]]
def face_parts(sets, F, n, first=()):
    """Part per far triangle from the parts its three corners share: the plug only if the triangle lies flat, else the part that is not a plug; '' when the corners share none."""
    out = []
    for f, m in zip(F, n):
        c = sets[f[0]] & sets[f[1]] & sets[f[2]]; plug = {x for x in c if x.startswith('Plug')}; rest = sorted(c - plug, key=lambda x: (not x.startswith(tuple(first)) if first else 0, x)); out.append(sorted(plug)[0] if plug and (abs(m[1]) > .8 or not rest) else rest[0] if rest else '')
    return np.array(out, object)
