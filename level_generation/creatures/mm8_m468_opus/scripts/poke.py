"""poke.py [clips,]: exact partner of through.py. 91 points of every skin face of trunk and legs, every frame of every clip: a point counts when whole cloth that lies beside it at rest is at most 12 mm behind it (seen from outside) and none in front. Prints per face the depth it stands out, mm; RIG=, CL=. J=<file>: writes face -> depth and frames."""
import os, sys
from geo import *
import rt
r = rt.Rig(P / os.environ.get('RIG', 'work/frozen/rig.npz')); C = np.load(P / os.environ.get('CL', 'work/frozen/clips.npz')); F = r.g['f']; PN = [str(x) for x in r.g['parts']]; pf = np.array(PN)[r.g['part'][F[:, 0]]]; W = r.W; NM = r.NM; N_ = 12
BU = np.array([(a / N_, b / N_, 1 - a / N_ - b / N_) for a in range(N_ + 1) for b in range(N_ + 1 - a)]); ARM = W[:, [i for i, x in enumerate(NM) if any(k in x for k in ('UpperArm', 'Forearm', 'Hand', 'Finger'))]].sum(1)
g = np.nonzero((pf == 'Skin') & (ARM[F].max(1) < .6) & (r.V[F].mean(1)[:, 2] < 1.66) & (r.V[F].mean(1)[:, 2] > .3))[0]; g = np.setdiff1d(g, [1875, 1887, 1888, 1890]); cl = np.nonzero(np.isin(pf, ('Trousers', 'Vest')))[0]; ot = np.nonzero(pf != 'Skin')[0]; RC = r.V[F].mean(1); tot = {}
for n in (sys.argv[1].split(',') if len(sys.argv) > 1 else 'Standing,Fidget,Walk2,Jog,Sprint,Attack,Cast,Hit,Death'.split(',')):
    X = r.skin(C[n + '|R'], C[n + '|p']); per = {}
    for f, x in enumerate(X):
        T = Tree(x, F[cl]); TA = Tree(x, F[ot]); q = np.einsum('kb,fbc->fkc', BU, x[F[g]]).reshape(-1, 3); fn = un(np.cross(x[F[g, 1]] - x[F[g, 0]], x[F[g, 2]] - x[F[g, 0]])); d = np.repeat(fn, len(BU), 0); fi = np.repeat(np.arange(len(g)), len(BU))
        t, i, _ = T.ray(q + d * 1e-4, -d, .012); m = np.nonzero((i >= 0) & (t > 2e-4))[0]; m = m[((T.fn[i[m]] * d[m]).sum(1) > .3) & (np.linalg.norm(RC[g[fi[m]]] - RC[cl[i[m]]], axis=1) < .07)]
        if not len(m): continue
        t2, i2, _ = TA.ray(q[m] + d[m] * 1e-4, d[m], .05); m_ = m[i2 < 0]; t_ = t[m_]
        for k in np.unique(fi[m_]): z = t_[fi[m_] == k]; per.setdefault(int(g[k]), []).append((f, round(float(z.max()) * 1e3, 2), len(z), pf[cl[i[m_[fi[m_] == k][z.argmax()]]]][0], int(cl[i[m_[fi[m_] == k][z.argmax()]]])))
    print(n, 'faces', len(per), '; '.join(f'{k}{l[0][3]}{RC[k].round(2).tolist()} {max(y[1] for y in l)}mm f{min(y[0] for y in l)}-{max(y[0] for y in l)} x{len(l)} n{max(y[2] for y in l)}' for k, l in sorted(per.items(), key=lambda y: -max(z[1] for z in y[1])))[:1500], flush=True)
    for k, l in per.items(): a = tot.setdefault(k, [0, l[0][3], []]); a[0] = max(a[0], max(y[1] for y in l)); a[2] += [(n, y[0], y[1], y[4]) for y in l]
print('all faces', len(tot), 'points standing out x frames', sum(len(a[2]) for a in tot.values()))
if 'J' in os.environ: json.dump({str(k): v for k, v in tot.items()}, open(P / os.environ['J'], 'w'))
