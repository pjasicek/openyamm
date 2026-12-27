"""Which part of the body pushes the cape in the finished frames: dbg_cape.py <clip> [clip..]"""
import sys
A = sys.argv[1:]; sys.argv = ['x']
from sim import *
k, s, hF = NETS[0]; Bf = BODY['cape']; own = np.where(Bf.max(1) < nb, np.array([f'{BASE[min(a, nb - 1)]}' for a in Bf[:, 0]], object), np.where(Bf.max(1) < nb + len(SV), 'spear', 'BUCKLER'))
for c in A:
    q = np.load(TMP / f'sim_{c}.npz'); R, p = q[c + '|R'], q[c + '|p']; VA = allv(R, p); X = r.skin(R, p, s.v); rows = []
    for f in range(len(R)):
        T = Tree(VA[f], Bf); dd, i, a, _, nn = T.near(X[f], .10); so = ((X[f] - a) * nn).sum(1); m = np.where((i >= 0) & (np.abs(so) > .5 * dd) & (so < -.004) & (s.w0 <= .45), dd, 0)
        fn = ((X[f] - a) * T.fn[np.maximum(i, 0)]).sum(1)
        for v in np.argsort(-m)[:2]:
            if m[v] > .006: b = Bf[i[v]].max(); wh = r.W[Bf[i[v]][0]].argmax() if b < nb else -1; rows.append((f, round(1e3 * float(m[v])), own[i[v]], NM[wh] if wh >= 0 else '', 'rest', s.V0[v].round(2).tolist(), 'now', X[f][v].round(2).tolist(), 'face sign', round(1e3 * float(fn[v])), 'points', int((m > .006).sum())))
    print(c, len(rows), *rows[:14], sep='\n  ')
