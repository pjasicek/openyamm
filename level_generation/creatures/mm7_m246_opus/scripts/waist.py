"""waist.py [clips.npz] [rig.npz]: what lies on the vest at the waist, worst frame per clip: baldric vertices under the vest (count deeper than 2 mm, depth mm) and vest vertices in front of the belt (mm)."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); import numpy as np, geo; from geo import P, PV, PF, T, V, sdist, vnormals
f = [x for x in sys.argv[1:] if x.endswith('.npz')]; C = np.load(f[0] if f else P / 'work/clips.npz')
if len(f) > 1: q = np.load(f[1]); geo.V, geo.W, geo.BR, geo.Bp = q['v'], q['w'], q['R'], q['pos']
VT = T[PF == 'Vest']; BT = T[PF == 'Belt']; nr = vnormals(V, T); d0, _ = sdist(V, V, VT, .05); dv, _ = sdist(V, V, BT, .05); bal = np.flatnonzero((PV == 'Baldric') & (d0 > .003) & (d0 < .04)); BA = T[PF == 'Baldric']; BA = BA[np.isin(BA, bal).all(1)]; BC = np.array([[a, b, 1 - a - b] for a in (.1, .3, .5, .7) for b in (.1, .3, .5, .7) if a + b < 1]); ves = np.flatnonzero((PV == 'Vest') & (V[:, 2] > 1.03) & (V[:, 2] < 1.20))
def skin1(R, p): A = R @ geo.BR.transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, geo.Bp); return np.einsum('vj,jab,vb->va', geo.W, A, geo.V, optimize=True) + geo.W @ t
for k in dict.fromkeys(x.split('|')[0] for x in C.files):
    r = []
    for R, p in zip(C[k + '|R'], C[k + '|p']):
        x = skin1(R, p); q_ = np.einsum('kc,tcj->tkj', BC, x[BA]).reshape(-1, 3); a, j = sdist(q_, x, VT, .06); a = np.where(j >= 0, a, 0); b, i = sdist(x[ves], x, BT, .06); b = np.where((i >= 0) & (b < 0), -b, 0); r.append((100 * (a < 0).mean(), max(0, -a.min() * 1000), b.max() * 1000))
    r = np.array(r); w = r[:, 1].argmax(); print(f'{k:9s} baldric under vest {r[:, 0].max():4.1f} % of its face, deepest {r[:, 1].max():4.1f} mm at {w / 30:.2f} s | vest in the belt {r[:, 2].max():4.1f} mm')
