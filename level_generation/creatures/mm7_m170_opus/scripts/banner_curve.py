"""banner_curve.py: weights of the banners only (the lead, STOP B): each vertex is spread over the neighbouring bones of its chain, so the cloth bends in a curve and not along one line.
A vertex keeps four bones; they and their weights are fitted so that it follows the wide weights in every frame of every clip. Reads work/frozen/rig.npz, writes work/rig.npz."""
from itertools import combinations
from pathlib import Path
import numpy as np
from scipy.optimize import nnls
P = Path(__file__).resolve().parents[1]; SPREAD = 1.2; g = dict(np.load(P / 'work/frozen/rig.npz')); names = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(names)}; pt = np.array([str(x) for x in g['parts']])[g['part']]; V, W = g['v'], g['w'].copy(); c = np.load(P / 'work/clips.npz')
clips = sorted({k.split('|')[0] for k in c.files}); A = []; t = []
for k in clips: R, p = c[k + '|R'], c[k + '|p']; a = R @ g['R'].transpose(0, 2, 1); A.append(a); t.append(p - np.einsum('fjab,jb->fja', a, g['pos']))
A, t = np.concatenate(A), np.concatenate(t); sel = np.arange(0, len(A), 3); A, t = A[sel], t[sel]
def tent(x):
    """rows: depths; columns: rod, bone 1, 2, 3 (as rig_mesh.py depth())."""
    w = np.zeros((len(x), 4)); q = np.clip(x - .5, -.5, 2); lo = np.floor(q).astype(int); f = q - lo
    for b, a in ((lo, 1 - f), (lo + 1, f)): np.add.at(w, (np.arange(len(x)), np.clip(b + 1, 0, 3)), a)
    return w
for s in 'LR':
    B = [np.array([g['pos'][ix[f'Banner{s}{k}_{i}']] for i in (1, 2, 3)]) for k in range(3)]; B = [np.r_[b, [2 * b[2] - b[1]]] for b in B]; C = [abs(b[0, 0]) for b in B]; m = np.flatnonzero(pt == f'Banner.{s}'); v = V[m]; u = np.interp(np.abs(v[:, 0]), C, range(3)); full = np.zeros((len(m), len(names)))
    for k in range(3):
        x = np.interp(-v[:, 2], -B[k][:, 2], range(4)); sg = SPREAD * np.clip(x / .9, 0, 1); w = sum(tent(np.clip(x + d * sg, 0, 3.6)) * h for d, h in zip(np.linspace(-1.8, 1.8, 9), np.exp(-np.linspace(-1.8, 1.8, 9) ** 2 / 2))); w /= w.sum(1)[:, None]
        for i, n in enumerate(['Rod_' + s] + [f'Banner{s}{k}_{j}' for j in (1, 2, 3)]): full[:, ix[n]] += w[:, i] * np.clip(1 - np.abs(u - k), 0, 1)
    err = []
    for i, vi in enumerate(m):
        use = np.flatnonzero(full[i] > .012); X = np.einsum('fjab,b->fja', A[:, use], V[vi]) + t[:, use]; Y = (X * full[i, use][None, :, None]).sum(1) / full[i, use].sum(); best = None
        for q in ([tuple(range(len(use)))] if len(use) <= 4 else combinations(range(len(use)), 4)):
            M = X[:, list(q)].transpose(0, 2, 1).reshape(-1, len(q)); a, r = nnls(np.r_[M, np.full((1, len(q)), 1e3)], np.r_[Y.ravel(), 1e3])
            if best is None or r < best[0]: best = (r, use[list(q)], a / a.sum())
        W[vi] = 0; W[vi, best[1]] = best[2]; err.append(best[0] / np.sqrt(len(Y)))
    z = np.flatnonzero(pt == f'ZBanner.{s}'); d = np.linalg.norm(V[z][:, None] - v[None], axis=2); W[z] = W[m[d.argmin(1)]]; print(s, len(m), 'vertices, distance to the wide weights: mean', round(np.mean(err) * 1000, 1), 'max', round(np.max(err) * 1000, 1), 'mm; lining offset max', round(d.min(1).max() * 1000, 2), 'mm')
o = ~np.char.startswith(np.char.replace(pt, 'ZB', 'B'), 'Banner'); assert np.array_equal(W[o], g['w'][o]) and np.allclose(W.sum(1), 1, atol=1e-4); g['w'] = W.astype(g['w'].dtype); np.savez(P / 'work/rig.npz', **g)
