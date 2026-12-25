"""arm_axis.py [clips=name] [rig=name] [raw=folder in work/] [clip ...]: does the line shoulder, elbow, wrist, fingertip itself go through a mantle half? (gate.py only tests skin against that line, so it cannot see this.)
Prints per clip and arm the frames, and how far from the cloth's nearest free edge the hole is (mm): an arm that comes out under the hem has none."""
import sys, numpy as np, sim, fast
P = sim.P; arg = dict(a.split('=') for a in sys.argv[1:] if '=' in a); want = [a for a in sys.argv[1:] if '=' not in a]; q, g = np.load(P / f"work/{arg.get('clips', 'clips')}.npz"), np.load(P / f"work/{arg.get('rig', 'rig')}.npz"); N = [str(x) for x in g['names']]; W, V = g['w'].astype(float), g['v'].astype(float); nr, nc = 10, 33; i = np.arange(nr * nc).reshape(nr, nc); F = np.concatenate([np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, :-1]], -1).reshape(-1, 3), np.stack([i[1:, 1:], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3)]); free = np.unique(np.r_[i[-1], i[:, 0], i[:, -1]]); bad = 0
for c in want or sorted({x.split('|')[0] for x in q.files if x.endswith('|R')} - {'Dead'}):
    A = q[c + '|R'].astype(float) @ g['R'].transpose(0, 2, 1); p = q[c + '|p'].astype(float); t = p - np.einsum('fjab,jb->fja', A, g['pos'])
    if 'raw' in arg: Y = np.load(P / f"work/{arg['raw']}/cloth_{c}.npy").astype(float)[:, -2 * nr * nc:]
    for s, side in enumerate('LR'):
        ids = sim.IDS['Mantle'][s]; out = []
        for f in range(len(p)):
            X = Y[f, s * nr * nc:(s + 1) * nr * nc] if 'raw' in arg else np.einsum('nj,jab,nb->na', W[ids], A[f], V[ids]) + W[ids] @ t[f]; J = [p[f, N.index(f'B_{side}_{k}')] for k in ('UpperArm', 'Forearm', 'Hand', 'Finger31')]; J = [J[0] * .5 + J[1] * .5] + J[1:]
            for a, b in zip(J[:-1], J[1:]):
                e1, e2, d = X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]], b - a; h = np.cross(d, e2); det = (e1 * h).sum(1); det = np.where(np.abs(det) < 1e-14, 1e-14, det); r = a - X[F[:, 0]]; u = (r * h).sum(1) / det; k = np.cross(r, e1); v = (k @ d) / det; tt = (e2 * k).sum(1) / det
                for j in np.flatnonzero((u >= 0) & (v >= 0) & (u + v <= 1) & (tt >= 0) & (tt <= 1)): out.append((f, np.linalg.norm(X[free] - (a + d * tt[j]), axis=1).min() * 1000))
        if out: bad += 1; print(f'{c:9s}{side}: arm line through its mantle half in frames {sorted({f for f, _ in out})}, hole up to {max(d for _, d in out):.0f} mm from the edge')
print('ARM LINE', f'{bad} arms through' if bad else 'clean')
