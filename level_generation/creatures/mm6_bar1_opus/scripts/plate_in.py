"""plate_in.py [npz] [clips]: how far the edge and face of the breastplate sink into the skin, mm beyond the standing model, per side and clip (skin that comes through at a raised arm)."""
import sys
import numpy as np, rt
from scipy.spatial import cKDTree
r = rt.Rig('work/rig.npz'); d = np.load(rt.P / f'work/{sys.argv[1] if len(sys.argv) > 1 else "clips"}.npz'); V, F = r.g['v'], r.g['f']; pn = np.array([str(x) for x in r.g['parts']]); pt = pn[r.g['part']]
ci = np.unique(F[pt[F[:, 0]] == 'Cuirass']); bf = F[pt[F[:, 0]] == 'Body']; bf = bf[(V[bf][:, :, 2].min(1) > 1.05) & (V[bf][:, :, 2].max(1) < 1.45)]
def depth(X):
    T = X[bf]; c = T.mean(1); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; Q = X[ci]; dd, i = cKDTree(c).query(Q, k=6); s = ((Q[:, None] - c[i]) * n[i]).sum(2); w = 1 / (dd + 1e-4); return -(s * w).sum(1) / w.sum(1) * 1000
r0 = depth(V); L = V[ci][:, 0] > .03; Rr = V[ci][:, 0] < -.03
for c in (sys.argv[2:] or sorted({k.split('|')[0] for k in d.files if k.endswith('|R')})):
    X = r.skin(d[c + '|R'], d[c + '|p']); D = np.stack([depth(x) - r0 for x in X]); o = []
    for lab, m in (('left', L), ('right', Rr)): q = D[:, m].max(1); o.append(f'{lab} {q.max():.0f} mm at frame {q.argmax()}, frames over 6 mm {np.nonzero(q > 6)[0].tolist()}, points {int((D[q.argmax(), m] > 6).sum())}')
    print(c, '|', ' | '.join(o))
