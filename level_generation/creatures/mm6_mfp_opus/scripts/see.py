"""Look into every opening, on work/rig.npz + work/clips.npz (the rule of mm8_m412_opus/scripts/see_through.py): rays from 14 directions on several frames of every clip; a ray that meets a back face first and no front face within 25 mm looks through the model."""
import sys
from anim import *
d = np.load(P / 'work/clips.npz'); names = sys.argv[1:] or sorted({k.split('|')[0] for k in d.files if k.endswith('|R')}); G_ = [(q, e) for e in (-25, 15) for q in range(0, 360, 60)] + [(0, -60), (0, 60)]; tot = {}; rays = 0; per = {}
for c in names:
    R, p = d[c + '|R'], d[c + '|p']; n = len(R)
    for f in np.unique(np.linspace(0, n - 1, 5).round().astype(int)):
        X = r.skin(R[f:f + 1], p[f:f + 1])[0]; T = Tree(X, F); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
        for az, el in G_:
            z, e = math.radians(az), math.radians(el); D_ = np.array([-math.sin(z) * math.cos(e), math.cos(z) * math.cos(e), -math.sin(e)]); u = np.cross(D_, [0, 0, 1.]); u /= np.linalg.norm(u); w = np.cross(u, D_); U, V = X @ u, X @ w; s0 = (X @ D_).min() - .1; g = np.stack(np.meshgrid(np.arange(U.min(), U.max(), .014), np.arange(V.min(), V.max(), .014)), -1).reshape(-1, 2); O = u * g[:, :1] + w * g[:, 1:] + D_ * s0; rays += len(O); t, i, _ = T.ray(O, D_); k = (i >= 0) & np.isfinite(t); k[k] = (fn[i[k]] @ D_) > 0; O, t0, f0 = O[k], t[k], i[k]; ds = t0.copy(); ok = np.zeros(len(O), bool); go = np.ones(len(O), bool)
            for _ in range(8):
                if not go.any(): break
                j = np.nonzero(go)[0]; t, i, _ = T.ray(O[j] + D_ * (ds[j] + 1e-4)[:, None], D_); h = (i >= 0) & np.isfinite(t); go[j[~h]] = 0; j, t, i = j[h], t[h], i[h]; ds[j] += t + 1e-4; fr = (fn[i] @ D_) <= 0; ok[j[fr]] = (ds[j] - t0[j])[fr] < .025; go[j[fr]] = 0
            for q in f0[~ok]: nm = PT[F[q, 0]]; tot.setdefault(nm, []).append((r.V[F[q]].mean(0), (az, el), c, int(f))); per[c] = per.get(c, 0) + 1
print('SEE rays', rays, 'holes', sum(map(len, tot.values())), per)
for k, v in sorted(tot.items(), key=lambda x: -len(x[1])): q = np.array([x[0] for x in v]); a = {}; [a.__setitem__(x[1], a.get(x[1], 0) + 1) for x in v]; b = {}; [b.__setitem__(x[2:], b.get(x[2:], 0) + 1) for x in v]; print(f'   {k:15s}{len(v):5d} at rest {np.median(q, 0).round(2)}', sorted(a.items(), key=lambda x: -x[1])[:3], sorted(b.items(), key=lambda x: -x[1])[:3])
