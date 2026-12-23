"""headclear.py <clip> <clips file> ...: head, beard and braids against collar, mantle and staff on every frame. Counts edges that pass through a surface (depths mean nothing on open cloth), next to the modelled stand."""
import sys, numpy as np, fast; from pose import Fig
clip = sys.argv[1]
for cf in sys.argv[2:]:
    G = Fig(clips=cf); b = np.array([p.split('.')[0] for p in G.fp]); vb = np.array([p.split('.')[0] for p in G.vp]); at = lambda *n: G.F[np.isin(b, n)]
    HF = G.F[np.isin(b, ('Skin', 'Hair', 'Beard', 'Brow')) & (G.V[G.F][:, :, 2].min(1) > 1.60)]; CE = fast.edges(at('Collar', 'Collar_rim')); BE = fast.edges(at('Beard', 'Braid', 'Tassel', 'Ring')); GO = at('Mantle', 'Mantle_rim', 'Belt', 'Medal'); TO = at('Top'); H = np.isin(vb, ('Beard', 'Skin', 'Hair', 'Braid', 'Tassel')) & (G.V[:, 2] > 1.2)
    def count(c, f, look): X, S = G.mesh(c, f, look); return fast.pierce(X, CE, X, HF).sum(), fast.pierce(X, BE, X, GO).sum(), fast.pierce(X, BE, X, TO).sum(), np.sqrt(((S[:, None] - X[H][None, ::5]) ** 2).sum(-1)).min() * 1000 if not look else 999
    for look in (0, 25, -25):
        q = np.array([count(clip, f, look) for f in range(G.n(clip))]); s = count('Standing', 0, look); print(f'{cf:9} look {look:3}: collar through head {q[:, 0].max():.0f} (standing {s[0]}), beard through gold {q[:, 1].max():.0f} (standing {s[1]}), beard through robe {q[:, 2].max():.0f} (standing {s[2]})' + (f', staff to head or beard at least {q[:, 3].min():.0f} mm' if not look else ''))
