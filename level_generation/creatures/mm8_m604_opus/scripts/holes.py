"""which part shows its back faces: holes.py [clip frame ...]. Counts pixels where a back face lies clearly in front, per part, from 26 directions"""
import sys; from anim import *
from rast import view
from geo import tri
d = np.load(P / 'work/clips.npz'); K = np.array([str(x) for x in r.g['parts']])[r.g['part'][r.g['f'][:, 0]]]; F = r.g['f']; ck = np.isin(K, ('Mantle', 'LoinF', 'LoinB')); F = np.vstack([F, F[ck][:, ::-1]]); K = np.r_[K, K[ck]]; a = sys.argv[1:] or ['Standing', '0', 'Attack', '14', 'Attack', '29', 'Walk2', '0', 'Walk2', '14', 'Jog', '6', 'Hit', '6', 'Dead', '0']; tot = {}
for c, f in zip(a[::2], a[1::2]):
    f = int(f); X = r.skin(d[c + '|R'][f:f + 1], d[c + '|p'][f:f + 1])[0]; at = (X.min(0) + X.max(0)) / 2; o = {}
    for el in (-60, -30, 0, 30, 60):
        for az in range(0, 360, 45):
            kw = dict(az=az, el=el, at=at, size=2.2, res=700, ss=1); im, idx, *_ = view(X, F, (1, 1, 1), cull=False, buffers=True, **kw); im2 = view(X, F, (0, .5, 0), cull=True, **kw); m = (im2[..., 0] > .9) & (im2[..., 1] < .1)
            for k, n in zip(*np.unique(K[idx[m]], return_counts=True)): o[k] = o.get(k, 0) + int(n)
    print(c, f, dict(sorted(o.items(), key=lambda x: -x[1])))
