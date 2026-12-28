"""through.py: skin that a player sees in front of whole cloth. Every frame (STEP=) of every clip (ONLY=) is looked at along parallel rays (PITCH= mm apart) from 12 sides at eye level, 6 from above and 6 from below. A ray counts when it meets skin of trunk or legs first and, at most 40 mm behind it, the outer front face of trousers or vest (behind the skin of a tear there is only leg). Per clip and cloth: worst sight per frame in cm2, and with WHERE=n the skin and cloth faces. RIG= CL= as in round1.py."""
import os
from geo import *
import rt
r = rt.Rig(P / os.environ.get('RIG', 'work/frozen/rig.npz')); C = np.load(P / os.environ.get('CL', 'work/frozen/clips.npz')); F = r.g['f']; PN = [str(x) for x in r.g['parts']]; pf = np.array(PN)[r.g['part'][F[:, 0]]]; W = r.W; NM = r.NM
ARM = W[:, [i for i, x in enumerate(NM) if any(k in x for k in ('UpperArm', 'Forearm', 'Hand', 'Finger'))]].sum(1); body = (pf == 'Skin') & (ARM[F].max(1) < .6) & (r.V[F].mean(1)[:, 2] < 1.66) & (r.V[F].mean(1)[:, 2] > .3); KS = ('Trousers', 'Vest'); S = float(os.environ.get('PITCH', 4)) / 1e3; ST = int(os.environ.get('STEP', 1)); WH = int(os.environ.get('WHERE', 0))
body[[1875, 1887, 1888, 1890]] = False      # skin in the open tear over the fold of the knee, in front of whole cloth only for a look from above
RC = r.V[F].mean(1)      # a bare calf folded against the thigh of the trousers is no hole: skin and cloth must be neighbours at rest
D_ = [(a, e) for a in range(0, 360, 30) for e in (0,)] + [(a, e) for a in range(15, 360, 60) for e in (40, -40)]; tot = {}
for n in os.environ.get('ONLY', 'Standing,Fidget,Walk2,Jog,Sprint,Attack,Cast,Hit,Death').split(','):
    X = r.skin(C[n + '|R'][::ST], C[n + '|p'][::ST]); o = {k: {} for k in KS}; w = {k: {} for k in KS}
    for f, x in enumerate(X):
        T = Tree(x, F); c = x[np.unique(F[np.isin(pf, KS)])]
        for a, e in D_:
            a_, e_ = np.radians(a), np.radians(e); d = -np.array([np.sin(a_) * np.cos(e_), -np.cos(a_) * np.cos(e_), np.sin(e_)]); u = un(np.cross(d, [0, 0, 1.])); v = np.cross(u, d); U, Z = c @ u, c @ v; g = np.stack(np.meshgrid(np.arange(U.min(), U.max(), S), np.arange(Z.min(), Z.max(), S)), -1).reshape(-1, 2); q = g[:, :1] * u + g[:, 1:] * v + d * ((c @ d).min() - 1); t, i, _ = T.ray(q, d, 5.); m = np.nonzero((i >= 0) & body[np.maximum(i, 0)])[0]
            if not len(m): continue
            m = m[(T.fn[i[m]] @ d) < 0]; p = q[m] + d * (t[m, None] + 2e-4); t2, i2, _ = T.ray(p, d, .04); ok = (i2 >= 0) & (np.linalg.norm(RC[i[m]] - RC[np.maximum(i2, 0)], axis=1) < .085) & np.isin(pf[np.maximum(i2, 0)], KS) & ((T.fn[np.maximum(i2, 0)] @ d) < -.1)
            for k in KS:
                z = np.nonzero(ok & (pf[np.maximum(i2, 0)] == k))[0]
                if len(z):
                    ar = len(z) * S * S * 1e4
                    if ar > o[k].get(f * ST, (0,))[0]: o[k][f * ST] = (round(ar, 1), a, e)
                    if WH: [w[k].setdefault((int(i[m[j]]), int(i2[j])), []).append((f * ST, a, e, float(t2[j]) * 1e3)) for j in z]
    print(n, len(X), {k: f'{sum(x_[0] >= .3 for x_ in v.values())} frames over .3 cm2, worst {max(v.items(), key=lambda y: y[1][0], default=0)}: ' + ' '.join(f'{f}:{x_[0]}' for f, x_ in v.items() if x_[0] >= .3)[:400] for k, v in o.items()}, flush=True)
    if WH:
        for k in KS:
            for (s_, c_), l in sorted(w[k].items(), key=lambda y: -len(y[1]))[:WH]: print('    ', k, 'skin', s_, r.V[F[s_]].mean(0).round(3).tolist(), 'before', c_, r.V[F[c_]].mean(0).round(3).tolist(), 'rays', len(l), 'frames', len({y[0] for y in l}), f'{min(y[0] for y in l)}-{max(y[0] for y in l)}', 'mm', round(max(y[3] for y in l), 1), 'e.g. f/yaw/pitch', l[len(l) // 2][:3])
