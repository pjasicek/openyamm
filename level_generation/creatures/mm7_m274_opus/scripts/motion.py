"""Motion checks on the posed mesh: planted feet in standing, attack, hit and fidget; stance speed and stride of the gaits; collar, mantle and beard against the
head in the engine's look range (neck and head share the turn)."""
import numpy as np; import fast; from pose import Fig
G = Fig(); vb = np.array([p.split('.')[0] for p in G.vp]); b = np.array([p.split('.')[0] for p in G.fp]); L = np.char.find(G.vp.astype(str), '.L') >= 0; sole = vb == 'Shoe_sole'; sole = np.char.startswith(G.vp.astype(str), 'Shoe') & (G.V[:, 2] < .03); K = 1.087
for c in ('Standing', 'Attack', 'Strike', 'Cast', 'Hit', 'Fidget'):
    P = np.array([G.mesh(c, f)[0][sole] for f in range(G.n(c))]); l = L[sole]; o = [np.linalg.norm((P[:, m].mean(1) - P[0, m].mean(0))[:, :2], axis=1).max() * 1000 for m in (l, ~l)]; print(f'{c:9s} feet slide L {o[0]:.1f} R {o[1]:.1f} mm; lowest sole {P[..., 2].min() * 1000:.1f} mm; highest stand {P[:, :, 2].min(1).max() * 1000:.1f} mm; first to last pose {np.abs(G.c[c + "|p"][0] - G.c[c + "|p"][-1]).max() * 1000:.1f} mm, against Standing {np.abs(G.c[c + "|p"][0] - G.c["Standing|p"][0])[:G.ix["B_L_Toe0"]].max() * 1000:.1f} mm')
for c in ('Walking', 'Jog'):
    n = G.n(c); P = np.array([G.mesh(c, f)[0][sole] for f in range(n)]); T = (n - 1) / 30; out = []
    for m in (L[sole], ~L[sole]):
        y = P[:, m]; dy, on = [], []
        for f in range(n - 1):
            k = (y[f][:, 2] < .012) & (y[f + 1][:, 2] < .012); on.append(k.any())
            if k.sum() > 1: dy.append((y[f + 1][k, 1] - y[f][k, 1]).mean() * 30)
        out.append((np.median(dy), np.std(dy), np.mean(on), y[..., 2].min() * 1000))
    v = np.mean([x[0] for x in out]); print(f'{c:9s} cycle {T:.3f} s; stance speed {v:.2f} m/s (spread {np.mean([x[1] for x in out]):.2f}), at scale 108.7 {v * K:.2f}; stride {v * T:.3f} m, scaled {v * T * K:.3f}; on the ground {out[0][2]:.0%} / {out[1][2]:.0%}; lowest sole {min(x[3] for x in out):.1f} mm')
HF = G.F[np.isin(b, ('Skin', 'Hair', 'Beard', 'Brow')) & (G.V[G.F][:, :, 2].min(1) > 1.60)]; coll = np.isin(vb, ('Collar', 'Collar_rim', 'Roll', 'Mantle', 'Mantle_rim')); BE = np.isin(vb, ('Beard', 'Braid', 'Tassel', 'Ring')); nb = fast.vnormals(G.V, G.F)[:, 1] < -.4; BODY = G.F[np.isin(b, ('Mantle', 'Collar', 'Roll', 'Belt'))]
for yaw in (0, 15, 25, 35, -15, -25, -35):
    X, S = G.mesh('Standing', 0, yaw); d, h = fast.nearest(X[coll], X, HF, .05); e = np.where(h >= 0, -d, 0); ce = X[HF].mean(1); near = np.min(np.abs(d[h >= 0])) if (h >= 0).any() else 9; E = fast.edges(G.F[np.isin(b, ('Collar', 'Collar_rim'))]); hit = fast.pierce(X, E, X, HF).sum(); d2, h2 = fast.nearest(X[BE & nb], X, BODY, .05); q = -d2[h2 >= 0]
    print(f'look {yaw:4d} deg: collar edges through head or beard {hit}, nearest {near * 1000:.0f} mm; front of beard and braids in the mantle {max(0, q.max() if len(q) else 0) * 1000:.0f} mm')
