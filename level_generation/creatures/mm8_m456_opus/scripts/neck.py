"""neck.py [rig.npz] [clip ...]: skin of the neck against the mail collar and the breastplate: how far a skin vertex stands outside the collar at its own height and direction (rest, or over the frames of the clips), millimetres. The head gates do not look at skin."""
import sys
from motion import *
K = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].endswith('.npz') else P / 'work/rig.npz'; r_ = np.load(K); V_ = r_['v'].astype(float); W_ = r_['w']; pt = r_['part']; nm = [str(x) for x in r_['parts']]; nj = [str(x) for x in r_['names']]; clips = [a for a in sys.argv[1:] if not a.endswith('.npz')]
sk, co = np.where(pt == nm.index('Skin'))[0], np.where(pt == nm.index('Collar'))[0]; F = r_['f']; cf = F[pt[F[:, 0]] == nm.index('Collar')]; hw = W_[sk][:, nj.index('B_Head')] + .55 * W_[sk][:, nj.index('B_Neck')]
def out(X):                                                # rays from the neck's middle through each skin vertex: hits of the collar nearer than the vertex
    lo, hi = X[co][:, 2].min(), X[co][:, 2].max(); c = X[co].mean(0); T_ = X[cf]; res = {}
    for i in sk[hw < .5]:
        p = X[i]
        if not lo - .01 < p[2] < hi + .01: continue
        o = np.array([c[0], c[1], p[2]]); d = p - o; L_ = np.linalg.norm(d); d /= L_; e1, e2 = T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]; q = np.cross(np.broadcast_to(d, e2.shape), e2); a = (e1 * q).sum(1); a[np.abs(a) < 1e-12] = 1e-12; s = o - T_[:, 0]; u = (s * q).sum(1) / a; z = np.cross(s, e1); v = (z @ d) / a; t = (e2 * z).sum(1) / a; h = t[(u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)]
        if len(h) and L_ > h.max() - .0005: res[i] = (L_ - h.max()) * 1000
    return res
if not clips:
    q = out(V_); print(K.name, 'skin outside the collar at rest:', len(q), 'vertices'); [print('  ', V_[i].round(3), 'head share', hw[np.where(sk == i)[0][0]].round(2), 'mm', round(m, 1)) for i, m in sorted(q.items(), key=lambda x: -x[1])[:25]]
else:
    c = np.load(P / 'work/clips.npz')
    for n in clips:
        w = {}
        for f in range(0, len(c[n + '|R']), 3): Rf, pf = c[n + '|R'][f:f + 1].astype(float), c[n + '|p'][f:f + 1].astype(float); X = (skin(Rf, pf)[0] - pf[0, ix['B_Neck']]) @ fr(Rf, ix['B_Neck'])[0]; [w.__setitem__(i, max(w.get(i, (-9, 0)), (round(m, 1), f))) for i, m in out(X).items()]
        print(n, 'skin outside the collar', len(w), 'vertices, worst (mm, frame)', sorted(w.values())[-4:])
