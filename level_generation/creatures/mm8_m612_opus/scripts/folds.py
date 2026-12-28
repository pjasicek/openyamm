"""folds.py [fix]: triangles of the game mesh that turn over against their surroundings in a clip (dark notches). fix: flips the edge that causes them, only where that is better in the rest pose and in every sampled frame -> work/rig.npz"""
import sys, collections
from strip import *
r = Rig(); o = np.load(P / 'work/clips.npz'); V = [r.V[None]]
for c in ('Standing', 'Walking', 'Walk2', 'Attack', 'Cast', 'Hit', 'Death', 'Dead', 'Fidget'): R, p = o[c + '|R'], o[c + '|p']; k = slice(None, None, {'Standing': 30, 'Dead': 40}.get(c, 3)); V.append(r.skin(R[k], p[k]))
V = np.concatenate(V); F = r.F.copy(); print(len(V), 'poses', len(F), 'triangles')
# vertices at one place count as one (hard edges, seams)
_, w = np.unique(np.round(r.V * 1e5).astype(int), axis=0, return_inverse=True); w = w.ravel(); part = np.asarray(r.g['part']) if len(r.g['part']) == len(r.V) else None
cr = lambda X, f: np.cross(X[:, f[:, 1]] - X[:, f[:, 0]], X[:, f[:, 2]] - X[:, f[:, 0]])
def vn(F):
    n = cr(V, F); N = np.zeros((len(V), w.max() + 1, 3)); [np.add.at(N, (slice(None), w[F[:, i]]), n) for i in range(3)]; return N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
def cost(f, N): n = cr(V, f); a = np.linalg.norm(n, axis=2); return ((n / np.maximum(a, 1e-12)[..., None]) * sum(N[:, w[f[:, i]]] for i in range(3)) / 3).sum(2), a
def bad(F, N): d, a = cost(F, N); return d, (d < -.05) & (a > 6e-6)
N = vn(F); d, b = bad(F, N); print('folded triangles', b.any(0).sum(), 'pose-triangles', b.sum(), 'in rest', b[0].sum())
if 'fix' in sys.argv:
    for it in range(6):
        N = vn(F); d, b = bad(F, N); L = np.flatnonzero(b.any(0)); L = L[np.argsort(-b.sum(0)[L])]; E = collections.defaultdict(list); [E[tuple(sorted((t[i], t[(i + 1) % 3])))].append(k) for k, t in enumerate(F) for i in range(3)]; used = set(); nf = 0
        for k in L:
            best = None
            for i in range(3):
                a, c, z = F[k][i], F[k][(i + 1) % 3], F[k][(i + 2) % 3]; q = [x for x in E[tuple(sorted((a, c)))] if x != k]
                if len(q) != 1 or k in used or q[0] in used: continue
                y = [x for x in F[q[0]] if x not in (a, c)]
                if len(y) != 1 or tuple(sorted((z, y[0]))) in E: continue
                y = y[0]; n = np.array([[z, a, y], [z, y, c]]); dn, an = cost(n, N); o_ = [k, q[0]]
                old = np.minimum(d[:, o_], .3).sum(); new = np.minimum(dn, .3).sum(); nb = ((dn < -.05) & (an > 6e-6)).sum()
                if nb < b[:, o_].sum() and dn[0].min() > .3 and new > old and (best is None or nb < best[0]): best = (nb, q[0], n)
            if best: F[k], F[best[1]] = best[2]; used |= {k, best[1]}; nf += 1
        print('round', it, 'flips', nf)
        if not nf: break
    N = vn(F); d, b = bad(F, N); g = dict(np.load(P / 'work/rig.npz')); g['f'] = F.astype(g['f'].dtype); np.savez(P / 'work/rig.npz', **g)
    print('after: folded triangles', b.any(0).sum(), 'pose-triangles', b.sum())
bn = r.W.argmax(1) if r.W.ndim == 2 else None
for k in np.argsort(-b.sum(0))[:14]: print('  poses', b[:, k].sum(), 'area mm2', round(float(np.linalg.norm(cr(V[:1], F[k:k + 1]))) / 2 * 1e6, 1), 'at', r.V[F[k]].mean(0).round(3), r.NM[bn[F[k][0]]] if bn is not None else '')
