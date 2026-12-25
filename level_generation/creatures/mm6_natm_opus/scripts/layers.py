"""layers.py: what the hanging sheets do to each other, before (work/frozen/clips.npz) and now (work/calm/clips.npz), every frame and half frame: cape inside the hip fur, front and back flap of the loin cloth through each other, loin cloth through the cape; mm, and how many points deeper than 6 mm at the worst frame; stretch of the loin cloth and the cape."""
from sim import *
S0, S1 = np.load(P / 'work/frozen/clips.npz'), np.load(P / 'work/calm/clips.npz'); fam = lambda *k: np.nonzero(np.char.startswith(np.array(NM)[r.W.argmax(1)].astype(str), k))[0]; CA, LF, LB = fam('B_Cape'), fam('B_LoinF'), fam('B_LoinB'); fa = lambda i: F[np.isin(F, i).all(1)]; FCA, FF, FB = fa(CA), fa(LF), fa(LB)
def dep(X, i, f, lim): dd, j, q, _, n = Tree(X, f).near(X[i], lim); so = ((X[i] - q) * n).sum(1); return np.where((j < 0) | (so > 0) | (-so < .6 * dd), 0, dd) * 1000
E = np.unique(np.sort(np.vstack([np.vstack([FCA, FF, FB])[:, k] for k in ([0, 1], [1, 2], [2, 0])]), 1), axis=0); L0 = np.linalg.norm(r.V[E[:, 0]] - r.V[E[:, 1]], axis=1); E, L0 = E[L0 > .006], L0[L0 > .006]
for c in ('Standing', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Cast', 'Hit', 'Fidget', 'Death'):
    o = []
    for S in (S0, S1):
        R, p = S[c + '|R'], S[c + '|p']; V = r.skin(R, p); H = pskin(R, p); V = np.concatenate([V, (V[1:] + V[:-1]) / 2]); H = np.concatenate([H, (H[1:] + H[:-1]) / 2]); w = []
        for i, f, lim, hull in ((CA, PHIP + len(r.V), .05, True), (LF, FB, .03, False), (LB, FF, .03, False), (np.r_[LF, LB], FCA, .03, False)): a = np.array([[(d_ := dep(np.vstack([x, h]), i, f, lim)).max(), (d_ > 6).sum()] for x, h in zip(V, H)]); k = a[:, 0].argmax(); w.append(f'{a[k, 0]:3.0f} mm {int(a[:, 1].max()):3d} pts')
        q = np.linalg.norm(V[:, E[:, 0]] - V[:, E[:, 1]], axis=2) / L0; o.append(w + [f'{q.max():.2f}'])
    print(f'{c:9s}', ' | '.join(f'{n}: {a} -> {b}' for n, a, b in zip(('cape in hip fur', 'front in back', 'back in front', 'loin in cape', 'stretch'), *o)), flush=True)
