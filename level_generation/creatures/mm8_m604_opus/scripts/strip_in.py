"""The simulated strips (work/tmp/sim_<clip>_Loin?.npz) onto the strip joints with the weights they have. strip_in.py [clips] -> work/clips.npz"""
import sys, os
from anim import *
d = dict(np.load(P / 'work/clips.npz')); R0, p0 = d['Standing|R'][0].copy(), d['Standing|p'][0].copy(); X0 = r.skin(R0[None], p0[None])[0]; names = sys.argv[1:] or ['Walk2', 'Jog', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death']
def rigid(w, a, B):
    s = w.sum(); ca = (w[:, None] * a).sum(0) / s; cb = np.einsum('v,fvc->fc', w, B) / s; C = np.einsum('v,fva,vb->fab', w, B - cb[:, None], a - ca); U, _, Vt = np.linalg.svd(C + 1e-9 * np.eye(3)); D = np.ones((len(B), 3)); D[:, 2] = np.sign(np.linalg.det(U @ Vt)); R_ = (U * D[:, None]) @ Vt; return R_, cb - R_ @ ca
for c in names:
    for q in 'FB':
        MV = np.flatnonzero(BASE == 'Loin' + q); J = [i for i, n in enumerate(NM) if n.startswith('B_Loin' + q)]; X = np.load(P / f'work/tmp/sim_{c}_Loin{q}.npz')['X']; K = [0] + J; W = r.W[MV][:, K]; W = W / W.sum(1, keepdims=True); x0 = X0[MV]; n = len(X); M, m = np.zeros((n, len(K), 3, 3)), np.zeros((n, len(K), 3)); M[:, 0] = d[c + '|R'][:, 0] @ R0[0].T; m[:, 0] = d[c + '|p'][:, 0] - np.einsum('fab,b->fa', M[:, 0], p0[0])
        for k in range(1, len(K)): M[:, k], m[:, k] = rigid(W[:, k] + 1e-4, x0, X)
        for it in range(25):
            y = np.einsum('fjab,vb->fvja', M, x0) + m[:, None]; tot = np.einsum('vj,fvja->fva', W, y)
            for k in range(1, len(K)):
                w = W[:, k]; s = w > .02; own = y[:, s, k]; t = X[:, s] - (tot[:, s] - w[s][None, :, None] * own); near = np.exp(-((x0 - p0[K[k]]) ** 2).sum(1) / .08 ** 2 / 2); M[:, k], m[:, k] = rigid(np.r_[w[s] ** 2, .06 * near], np.vstack([x0[s], x0]), np.concatenate([t / w[s][None, :, None], X], 1)); new = np.einsum('fab,vb->fva', M[:, k], x0) + m[:, None, k]; tot += w[None, :, None] * (new - y[:, :, k]); y[:, :, k] = new
        if c in ('Attack', 'Hit', 'Fidget'):
            for f in (0, -1): M[f, 1:] = M[f, :1]; m[f, 1:] = m[f, :1]
        e = np.linalg.norm(np.einsum('vj,fvja->fva', W, np.einsum('fjab,vb->fvja', M, x0) + m[:, None]) - X, axis=2) * 1e3; print(c, q, 'off mm', np.percentile(e, [50, 95, 100]).round(1)); d[c + '|R'][:, J] = M[:, 1:] @ R0[J]; d[c + '|p'][:, J] = np.einsum('fjab,jb->fja', M[:, 1:], p0[J]) + m[:, 1:]
        if c in ('Walk2', 'Jog', 'Sprint'):  # same first and last frame
            for j in J: d[c + '|R'][-1, j] = d[c + '|R'][0, j]; g = d[c + '|p'][-1, 0] - d[c + '|p'][0, 0]; d[c + '|p'][-1, j] = d[c + '|p'][0, j] + g
d['Dead|R'], d['Dead|p'] = np.repeat(d['Death|R'][-1:], 2, 0), np.repeat(d['Death|p'][-1:], 2, 0); np.savez(P / 'work/clips.npz', **d)
