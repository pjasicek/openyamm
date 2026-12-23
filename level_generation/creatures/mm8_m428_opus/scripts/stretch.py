"""Longest visible edges over all clips against their rest length (tip 5: over 2.5 times the weave smears), and how far the planted soles slide."""
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); V, W, T = g['v'], g['w'], g['f']; PT = np.array([str(x) for x in g['parts']]); part = PT[g['part']]
E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); r = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); ok = (r > .006) & ~np.char.endswith(part[E[:, 0]], '_in') & ~np.isin(part[E[:, 0]], ('Underskirt_disc', 'Overskirt_shelf', 'Leg.L', 'Leg.R')) & ~np.char.startswith(part[E[:, 0]], 'Overskirt_wall'); E, r = E[ok], r[ok]
for k in sorted({x.split('|')[0] for x in c.files}):
    R, p = c[k + '|R'], c[k + '|p']; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, g['pos']); best = {}; sole = []
    for f in range(len(R)):
        X = np.einsum('vj,jab,vb->va', W, A[f], V, optimize=True) + W @ t[f]; q = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / r; sole.append([X[part == 'Sole.' + s].mean(0) for s in 'LR'])
        for n in np.unique(part[E[:, 0]]):
            m = part[E[:, 0]] == n; i = np.nonzero(m)[0][q[m].argmax()]
            if q[i] > best.get(n, (0,))[0]: best[n] = (q[i], f, int((q[m] > 2.5).sum()), V[E[i]].mean(0).round(2).tolist(), round(r[i] * 1000))
    s = np.array(sole); d = np.linalg.norm(s[..., :2] - s[:1, :, :2], axis=2).max(0) * 1000
    print(f'== {k}: soles move L {d[0]:.0f} R {d[1]:.0f} mm;', '; '.join(f'{n} {b[0]:.1f}x frame {b[1]} ({b[2]} edges over 2.5) at rest {b[3]}, {b[4]} mm' for n, b in sorted(best.items(), key=lambda z: -z[1][0]) if b[0] > 1.8) or 'nothing over 1.8x')
