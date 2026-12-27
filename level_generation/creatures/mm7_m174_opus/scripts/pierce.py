"""pierce.py: does the axis of an arm (shoulder - elbow - wrist - knuckles) cross the mantle's own half? Crossings of the outer sheet per clip and frame; `free` is the distance of a crossing to the sheet's edge."""
import sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); V, W, F = g['v'], g['w'], g['f']; PN = [str(x) for x in g['parts']]; NM = [str(x) for x in g['names']]; b = np.load(P / 'work/base.npz'); gR, gC = b['grid'][:2]; st = dict(zip([str(x) for x in b['parts']], b['start']))
def skin(k, f, ids): R, p = c[k + '|R'][f], c[k + '|p'][f]; A = np.einsum('jab,jcb->jac', R, g['R']); t = p - np.einsum('jab,jb->ja', A, g['pos']); w = W[ids]; return np.einsum('vj,jab,vb->va', w, A, V[ids]) + w @ t
def hit(o, d, T):
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; h = np.cross(d, e2); a = (e1 * h).sum(1); a = np.where(np.abs(a) < 1e-12, 1e-12, a); s = o - T[:, 0]; u = (s * h).sum(1) / a; q = np.cross(s, e1); v = (q @ d) / a; t = (e2 * q).sum(1) / a; return np.flatnonzero((u >= 0) & (v >= 0) & (u + v <= 1) & (t >= 0) & (t <= 1))
bad = 0
for k in sys.argv[1:] or sorted({x.split('|')[0] for x in c.files}):
    for s in 'LR':
        o = st[f'Mantle.{s}']; ids = o + np.arange(gR * gC); m = np.isin(F, ids).all(1); T = F[m] - o; out = []
        for f in range(len(c[k + '|R'])):
            X = skin(k, f, ids); p = c[k + '|p'][f]; J = [p[NM.index(f'B_{s}_{n}')] for n in ('UpperArm', 'Forearm', 'Hand')]
            for i in (0, 1):
                for h in hit(J[i], J[i + 1] - J[i], X[T]): r, cc = divmod(int(T[h].min()), gC); out.append((f, 'uf'[i], r, cc))
        fr = sorted({x[0] for x in out}); bad += len(fr); print(f'{k:9s}{s} frames crossed {len(fr):3d}', (fr[0], fr[-1]) if fr else '', 'rows', sorted({x[2] for x in out}), 'columns', sorted({x[3] for x in out}), 'segments', sorted({x[1] for x in out}))
print('PIERCE', bad)
