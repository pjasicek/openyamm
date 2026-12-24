"""relax.py [target]: the cloth under the arms. Run after clips.py: finds the jerkin's edges that the clips stretch most and spreads the change of weight there over their neighbours
(a harmonic solve in which every edge that stretches too far gets stiffer), then writes the new weights into work/rig.npz. rig_mesh.py starts again from the plain ones."""
import sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P / 'work/rig.npz')); c = np.load(P / 'work/clips.npz'); goal = float(sys.argv[1]) if len(sys.argv) > 1 else 2.35
V, W, F = g['v'], g['w'].copy(), g['f']; pn = [str(x) for x in g['parts']]; J = np.nonzero(g['part'] == pn.index('Jerkin'))[0]; m = -np.ones(len(V), int); m[J] = np.arange(len(J)); f = m[F[(m[F] >= 0).all(1)]]; E = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0)
v, w0 = V[J], W[J]; L = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1); A, t = [], []
for k in c.files:
    if not k.endswith('|R'): continue
    a = np.einsum('fjab,jcb->fjac', c[k], g['R']); A.append(a); t.append(c[k[:-1] + 'p'] - np.einsum('fjab,jb->fja', a, g['pos']))
A, t = np.concatenate(A), np.concatenate(t)
def four(w): i = np.argsort(-w, axis=1)[:, 4:]; w = w.copy(); np.put_along_axis(w, i, 0, 1); return w / w.sum(1, keepdims=True)
zone = np.linalg.norm((v - np.c_[np.sign(v[:, 0]) * .200, np.zeros(len(v)), np.full(len(v), 1.235)]) / [.125, .16, .15], axis=1) < 1
near = zone[E].any(1)
def stretch(w):
    r = np.zeros(len(E))
    for s in range(0, len(A), 40): x = np.einsum('vj,fjab,vb->fva', w, A[s:s + 40], v, optimize=True) + np.einsum('vj,fja->fva', w, t[s:s + 40]); r = np.maximum(r, (np.linalg.norm(x[:, E[:, 0]] - x[:, E[:, 1]], axis=2) / L).max(0))
    return np.where(near, r, 1.)
k = 1 / np.maximum(L, .004); best = (stretch(w0).max(), w0); print('before', best[0].round(2)); n = len(v); w = w0
for it in range(90):
    G = coo_matrix((np.r_[k, k], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); D = np.asarray(G.sum(1)).ravel(); i, o = np.nonzero(zone)[0], np.nonzero(~zone)[0]; w = w0.copy(); w[i] = splu((diags(D[i]) - G[i][:, i]).tocsc()).solve(G[i][:, o] @ w0[o]); w = four(np.maximum(w, 0)); r = stretch(w)
    if r.max() < best[0]: best = (r.max(), w)
    if r.max() < goal: break
    k = k * np.clip(r / 2.1, .93, 1.6) ** .8
r = stretch(best[1]); print('after', best[0].round(2), 'rounds', it + 1, 'edges over 2.5:', int((r > 2.5).sum()), 'points moved', int(zone.sum()), '; worst places', [(E_.round(2).tolist(), round(float(x), 2)) for E_, x in zip(v[E[np.argsort(-r)[:3], 0]], np.sort(r)[::-1])]); W[J] = best[1]; g['w'] = W.astype(g['w'].dtype); np.savez_compressed(P / 'work/rig.npz', **g)
