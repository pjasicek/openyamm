"""Solves how much every point of shirt and sleeve goes with the arm (the rest goes with the bodice), so that no thread of cloth is pulled long in any frame
of any clip: positions are linear in that share, the longest edges are shortened by gradient steps, neighbours stay alike. Reads work/cloth.npz (rig_mesh.py) and
work/clips.npz, writes work/cloth_m.npz; then run rig_mesh.py and clips.py again."""
import sys
from motion import *
C = np.load(P / 'work/cloth.npz'); c = np.load(P / 'work/clips.npz'); out = {}; LIM = 1.55
for s in 'LR':
    n = [f'Shirt.{s}', f'Sleeve.{s}']; na = len(C[n[0] + '|v']); v = np.concatenate([C[x + '|v'] for x in n]); wa, wb, m0 = (np.concatenate([C[x + '|' + y] for x in n]) for y in ('wa', 'wb', 'm')); e = np.concatenate([C[n[0] + '|e'], C[n[1] + '|e'] + na])
    _, fi, inv = np.unique((v * 2e4).round().astype(int), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); e = np.unique(np.sort(inv[e], 1), axis=0); e = e[e[:, 0] != e[:, 1]]; pi = np.concatenate([np.nonzero(part == PARTS.index(x))[0] for x in n]); X_ = V[pi][fi]; wa, wb, m = wa[fi], wb[fi], m0[fi].copy()
    u, t = ix[f'B_{s}_UpperArm'], ix[f'B_{s}_UpperArmTwist']; pw = W[pi][fi]; tot = pw[:, u] + pw[:, t]; k = np.where(tot > .02, pw[:, t] / np.maximum(tot, 1e-6), 0); x = wa[:, u].copy(); wa[:, u], wa[:, t] = x * (1 - k), x * k
    A, B = [], []
    for cl in ('Standing', 'Attack', 'Hit', 'Death', 'Walking', 'Running', 'Fidget'):
        R, p = c[cl + '|R'], c[cl + '|p']; f = np.arange(0, len(R), 1 if cl in ('Attack', 'Death') else 4); Q = R[f] @ BR.transpose(0, 2, 1); T = p[f] - np.einsum('njab,jb->nja', Q, Bp); q = np.einsum('njab,vb->njva', Q, X_) + T[:, :, None]; A.append(np.einsum('vj,njva->nva', wa, q)); B.append(np.einsum('vj,njva->nva', wb, q))
    A, B = np.concatenate(A), np.concatenate(B); D = A - B; a, b = e.T; r = np.linalg.norm(X_[a] - X_[b], axis=1); fix0 = np.unique(inv[:20]); far = np.unique(inv[-60:]); free = np.ones(len(m), bool); free[fix0] = free[far] = False; m[fix0] = 0; m[far] = 1; prior = m.copy(); nb = np.bincount(e.ravel(), minlength=len(m)); g1 = np.zeros_like(m); g2 = np.zeros_like(m)
    def look(m): x = B + D * m[:, None]; d = x[:, a] - x[:, b]; l = np.linalg.norm(d, axis=2); return d, l
    l0 = (look(m)[1] / r).max(0)
    for it in range(1500):
        d, l = look(m); o = np.maximum(l / r - LIM, 0); f_ = (o * (1 + o) ** 2 / r / np.maximum(l, 1e-6))[..., None] * d; ga = (f_ * D[:, a]).sum((0, 2)); gb = -(f_ * D[:, b]).sum((0, 2)); g = np.bincount(a, ga, len(m)) + np.bincount(b, gb, len(m)); lap = nb * m - np.bincount(a, m[b], len(m)) - np.bincount(b, m[a], len(m)); g = g + 1.2 * lap + .10 * (m - prior); g1 = .9 * g1 + .1 * g; g2 = .99 * g2 + .01 * g * g; m = np.where(free, np.clip(m - .004 * g1 / (np.sqrt(g2) + 1e-6), 0, 1), m)
    l1 = (look(m)[1] / r).max(0); j = l1.argmax(); print(f'CLOTH {s}: worst edge x{l0.max():.2f} -> x{l1.max():.2f} (rest {X_[a[j]].round(2).tolist()}), over 2.2: {(l0 > 2.2).sum()} -> {(l1 > 2.2).sum()}, share moved at most {np.abs(m - prior).max():.2f}'); mm = m[inv]; out[n[0]], out[n[1]] = mm[:na], mm[na:]
np.savez(P / 'work/cloth_m.npz', **out)
