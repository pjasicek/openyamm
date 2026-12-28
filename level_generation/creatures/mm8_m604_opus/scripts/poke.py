"""What a viewer sees of cloth trouble: body showing in front of cloth that lies just under it. Rays from ten directions; a ray counts when it meets skin first and then cloth before it leaves the body again. cm2 per frame and view, worst views named. poke.py [clips] (CL=file)"""
import sys, os
from anim import *
d = np.load(P / os.environ.get('CL', 'work/clips.npz')); names = sys.argv[1:] or sorted({k.split('|')[0] for k in d.files if k.endswith('|R')}); fc = lambda *b: F[np.isin(BASE[F[:, 0]], b)]
BF = fc('Skin', 'Armlet', 'Head'); CLO = {'Mantle': fc('Mantle'), 'LoinF': fc('LoinF'), 'LoinB': fc('LoinB')}; VIEWS = [(a, e) for e in (5, 40) for a in (0, 60, 120, 180, 240, 300)]; G = float(os.environ.get('G', .006))  # spacing of the rays, not a tolerance
for c in names:
    R, p = d[c + '|R'], d[c + '|p']; out = {}
    for f in range(len(R)):
        X = r.skin(R[f:f + 1], p[f:f + 1])[0]; TB = Tree(X, BF)
        for k, cf in CLO.items():
            TC = Tree(X, cf); u = np.unique(cf); lo, hi = X[u].min(0), X[u].max(0); m = (lo + hi) / 2
            for az, el in VIEWS:
                a, e = math.radians(az), math.radians(el); D = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); x = np.array([math.cos(a), math.sin(a), 0]); y = np.cross(D, x); q = X[u] - m; r0, r1 = np.abs(q @ x).max(), np.abs(q @ y).max(); g = np.stack(np.meshgrid(np.arange(-r0, r0, G), np.arange(-r1, r1, G)), -1).reshape(-1, 2); O = m + g[:, :1] * x + g[:, 1:] * y + D * 3
                t, i, _ = TB.ray(O, -D, 6.); ok = np.isfinite(t) & ((TB.fn[np.maximum(i, 0)] @ D) > 0); O, t = O[ok], t[ok]; tc = np.nan_to_num(TC.ray(O, -D, 6.)[0], nan=99); h = O - D * t[:, None]; bk = np.nan_to_num(TB.ray(h - D * 1e-4, -D, 1.)[0], nan=0); bad = (tc > t) & (tc - t < np.minimum(bk, .045))
                if bad.sum() > 1: ar = bad.sum() * G * G * 1e4; w = r.V[TB.near(h[bad], .01)[1] * 0 + BF[TB.near(h[bad], .01)[1], 0]].mean(0).round(2).tolist(); out.setdefault(k, []).append((round(float(ar), 1), f, (az, el), w))
    for k, v in out.items(): v.sort(key=lambda z: -z[0]); per = {}; [per.__setitem__(z[1], max(per.get(z[1], 0), z[0])) for z in v]; print(c, k, 'cm2 worst', v[:3], '| frames over 3 cm2:', {f: per[f] for f in sorted(per) if per[f] > 3})
    if not out: print(c, 'nothing')
