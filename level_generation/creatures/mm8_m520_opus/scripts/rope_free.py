"""rope_free.py: where the hide stands out of the belt ropes, the rope ring goes outwards (rig pose; UVs, weights, topology stay). Reads work/frozen/rig*_prerope.npz (made on the first run), writes rig.npz and rig_cover.npz."""
import shutil
from geo import *
for n in ('rig', 'rig_cover'):
    b = P / f'work/frozen/{n}_prerope.npz'
    if not b.exists(): shutil.copy2(P / f'work/frozen/{n}.npz', b)
    g = dict(np.load(b)); names = [str(x) for x in g['parts']]; V = g['v'].copy(); fp = g['part'][g['f'][:, 0]]; hide = np.isin(fp, [i for i, x in enumerate(names) if x == 'Hide']); HT = Tree(V, g['f'][hide]); r = np.flatnonzero(g['part'] == names.index('Rope')); X = V[r]; c0 = V[g['part'] == names.index('Hide')].mean(0); c0[2] = 0
    # rings: rope vertices joined by the faces, split by angle round the body and strand
    key = np.round(X, 5); _, w = np.unique(key, axis=0, return_inverse=True); w = w.ravel(); F = g['f'][fp == names.index('Rope')]; back = {v: i for i, v in enumerate(r)}; F = np.array([[w[back[v]] for v in t] for t in F]); U = np.array([X[w == i][0] for i in range(w.max() + 1)])
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; m = len(U); k, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (m, m)), directed=False); D = np.zeros(m)
    for s in range(k):
        i = np.flatnonzero(lab == s); a = np.arctan2(U[i, 1] - c0[1], U[i, 0] - c0[0]); ctr = lambda q: (lambda W: (U[i] * W[:, None]).sum(0) / W.sum())(np.exp(-((np.angle(np.exp(1j * (a - q)))) / .10) ** 2)); A = np.linspace(-np.pi, np.pi, 72, endpoint=False); need = np.zeros(72)
        for j, q in enumerate(A):
            p = ctr(q); d = np.array([np.cos(q), np.sin(q), 0]); t = np.linspace(-.05, .05, 81); best = -1
            for dz in (-.006, 0, .006):
                pts = p + d * t[:, None] + [0, 0, dz]; dist = HT.near(pts, .05)[0]; near = dist < .0018
                if near.any(): best = max(best, t[near].max())
            need[j] = max(0, best + .003) if best > -1 else 0
        need = np.minimum(need, .016); sm = need.copy()
        for _ in range(3): sm = np.maximum(sm, .8 * np.maximum(np.roll(sm, 1), np.roll(sm, -1)))
        sm = (np.roll(sm, 1) + 2 * sm + np.roll(sm, -1)) / 4; D[i] = np.interp(a, np.r_[A, np.pi], np.r_[sm, sm[0]]); print(n, 'rope', s, 'verts', len(i), 'pushed mm p10,50,90', (np.percentile(need, [10, 50, 90]) * 1e3).round(1).tolist(), 'share', round((need > 0).mean(), 2))
    d = U - c0; d[:, 2] = 0; d /= np.linalg.norm(d, axis=1)[:, None]; V[r] = (U + d * D[:, None])[w]; g['v'] = V; np.savez(P / f'work/frozen/{n}.npz', **g)
