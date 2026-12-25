"""Holes as the game shows them, by part: rays from 14 directions; a ray that meets a back face first and no front face within 25 mm looks through the model (the game draws front faces only). see.py [clip ...]"""
import sys
from posed import *
from nb import Tree
c = np.load(P / 'work/clips.npz'); PN = np.array(PARTS); FP = PN[part[FC[:, 0]]]
tot = {}; rays = 0
for n in sys.argv[1:] or sorted({k.split('|')[0] for k in c.files}):
    N = len(c[n + '|R']) - 1
    for f in ([N // 4, 3 * N // 4] if n in ('Standing', 'Walking', 'Running', 'Sprint') else sorted({round(N * k) for k in ((1,) if n == 'Dead' else (.2, .35, .5, .65, .8, 1))})):
        X = skin(c[n + '|R'][f:f + 1], c[n + '|p'][f:f + 1])[0]; t = Tree(X, FC)
        for az, el in [(a, e) for e in (-25, 15) for a in range(0, 360, 60)] + [(0, -60), (0, 60)]:
            z, e = np.radians([az, el]); D = -np.array([math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e)]); u = unit(np.cross(D, Z)); w = np.cross(u, D); U, Y = X @ u, X @ w; gx, gy = np.meshgrid(np.arange(U.min(), U.max(), .012), np.arange(Y.min(), Y.max(), .012)); O = gx.reshape(-1, 1) * u + gy.reshape(-1, 1) * w + D * ((X @ D).min() - .1); rays += len(O)
            a, i, _ = t.rays(O, D, 9.); k = (i >= 0); k[k] = t.N[i[k]] @ D > 0; O, a, i = O[k], a[k], i[k]; d = a.copy(); ok = np.zeros(len(O), bool); live = np.ones(len(O), bool)
            for _ in range(8):
                if not live.any(): break
                b, j, _ = t.rays(O[live] + D * (d[live] + 1e-5)[:, None], D, .025); q = np.where(live)[0]; got = (j >= 0) & (d[q] + b - a[q] < .025); fr_ = got & (t.N[np.maximum(j, 0)] @ D < 0); ok[q[fr_]] = True; d[q[got]] += b[got] + 1e-5; live[q[~got | fr_]] = False
            for x in np.where(~ok)[0]: s = tot.setdefault(FP[i[x]], [0, {}, []]); s[0] += 1; s[1][f'{n} f{f}'] = s[1].get(f'{n} f{f}', 0) + 1; s[2].append(V[FC[i[x]]].mean(0))
print(f'  see through: {rays} rays, {sum(x[0] for x in tot.values())} holes')
for k, s in sorted(tot.items(), key=lambda x: -x[1][0]): print(f'    {k:12s} {s[0]:5d} rest place {np.median(s[2], 0).round(2)} spread {np.std(s[2], 0).round(2)}', dict(sorted(s[1].items(), key=lambda x: -x[1])[:5]))
