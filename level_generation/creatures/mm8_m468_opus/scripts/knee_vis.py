"""knee_vis.py [clips..]: can the trousers inside the leg be SEEN? Rays from 96 directions in every frame at both knees; counted is skin behind the knee that no ray reaches in the stand (there cloth covers it) but that is the first thing hit in the clip. RIG=, OUT= (picture list) as environment."""
import os, sys
from geo import *
import rt
r = rt.Rig(P / os.environ.get('RIG', 'work/frozen/rig.npz')); C = np.load(P / 'work/frozen/clips.npz'); PN = [str(x) for x in r.g['parts']]; F = r.g['f']; pt = r.g['part'][F[:, 0]]; J = r.g['pos']; cen = r.V[F].mean(1); SK = pt == PN.index('Skin')
reg = np.zeros(len(F), int)
for k, s in enumerate('RL', 1):
    kn, hp, an = (J[r.ix[f'B_{s}_{x}']] for x in ('Calf', 'Thigh', 'Foot')); t = np.clip((cen[:, 2] - an[2]) / (hp[2] - an[2]), 0, 1); ax = an + (hp - an) * t[:, None]; reg[SK & (np.sign(cen[:, 0]) == np.sign(kn[0])) & (cen[:, 1] > ax[:, 1]) & (np.abs(cen[:, 2] - kn[2]) < .16)] = k
D_ = np.array([(np.cos(np.radians(e)) * np.array([np.sin(a), np.cos(a), 0]) + np.sin(np.radians(e)) * np.array([0, 0, 1.])) for e in (-25, 0, 20, 50) for a in np.arange(24) * np.pi / 12]); g = np.arange(-.16, .1601, .005); u, v = (x.ravel() for x in np.meshgrid(g, g))
C0 = C['Standing|R'][:1], C['Standing|p'][:1]; X0 = r.skin(*C0)[0]; T0 = Tree(X0, F)
def shown(q, n):      # is this point of the stand seen from any of the 96 directions?
    o = q + n * 5e-4; s = np.zeros(len(q), bool)
    for d in D_: k = np.nonzero(~s & ((n @ d) > .02))[0]; s[k[T0.ray(o[k], d)[1] < 0]] = 1
    return s
def seen(X, p):       # first hits per knee and view; new = the same spot of skin lies under the cloth in the stand
    T = Tree(X, F); H = [[], [], [], []]
    for q, d in enumerate(D_):      # d points from the knee to the eye
        a = un(np.cross(d, [0, 0, 1.])); b = np.cross(a, d)
        for k, s in enumerate('RL', 1):
            o = p[r.ix[f'B_{s}_Calf']] + d * 3 + u[:, None] * a + v[:, None] * b; t, i = T.ray(o, -d)[:2]; ok = np.nonzero(i >= 0)[0]; ok = ok[reg[i[ok]] == k]; h = o[ok] - d * t[ok][:, None]; H[0].append(h); H[1].append(i[ok]); H[2].append(np.full(len(ok), q)); H[3].append(np.full(len(ok), k))
    h, i, q, k = (np.concatenate(x) for x in H); A, B, C_ = (X[F[i, c]] for c in range(3)); n = np.cross(B - A, C_ - A); nn = (n * n).sum(1); w1 = (np.cross(C_ - B, h - B) * n).sum(1) / nn; w2 = (np.cross(A - C_, h - C_) * n).sum(1) / nn; w = np.c_[w1, w2, 1 - w1 - w2]
    Q = (X0[F[i]] * w[..., None]).sum(1); n0 = un(np.cross(X0[F[i, 1]] - X0[F[i, 0]], X0[F[i, 2]] - X0[F[i, 0]])); new = ~shown(Q, n0); out = np.zeros((3, len(D_)), int); np.add.at(out, (k[new], q[new]), 1); return out
o0 = seen(X0, C['Standing|p'][0]); print('control, the stand itself: worst view R, L (should be 0)', o0[1].max(), o0[2].max())
for n in sys.argv[1:] or ['Death', 'Sprint', 'Jog', 'Walk2', 'Attack', 'Cast', 'Hit']:
    X = r.skin(C[n + '|R'], C[n + '|p']); step = int(os.environ.get('STEP', 1)); fs = range(0, len(X), step); O = [seen(X[f], C[n + '|p'][f]) for f in fs]
    for k, s in ((1, 'R'), (2, 'L')): M = np.array([o[k] for o in O]); f, q = np.unravel_index(M.argmax(), M.shape); print(f'{n:7s} {s}: skin that the cloth covers in the stand and the eye sees now, cm2 per view: mean {M.mean() * .25:5.2f}, worst {M.max() * .25:5.1f} in frame {fs[f]} azimuth {(q % 24) * 15} height {(-25, 0, 20, 50)[q // 24]}; worst per frame', (M.max(1) * .25).round().astype(int).tolist(), flush=True)
