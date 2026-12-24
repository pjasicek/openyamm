"""Far levels against LOD0, front faces only, as the game draws them: farcheck.py <1|2|3> [clip ...] [pic]. A mark is a pixel (8 mm) where LOD0 shows one material in the whole 5 x 5
neighbourhood and the far level shows another one or nothing. Lining, leg or nothing in place of outer cloth or skin is the bad kind. 'pic' writes the worst views to review/farcheck_<n>.png."""
import os, sys, ctypes; from pathlib import Path; import numpy as np; import fast; from pose import Fig; from scipy import ndimage
G = Fig(); a = sys.argv[1:]; l = int(a[0]); pic = 'pic' in a; a = [x for x in a[1:] if x != 'pic']; clips = a or [c for c in G.names if c != 'Dead']; PX = .008; R = 352; VIEWS = [(r, 12) for r in range(0, 360, 45)] + [(r, -20) for r in range(30, 360, 60)]
z = np.load(Path(os.environ.get('LOD_DIR', fast.H_.parent / 'work/lod')) / f'lod{l}.npz'); GR = dict(Top='coat', Skirt='coat', Cape='cape', Collar='cape', Band='cape', Belt='gold', Buckle='gold', Brooch='gold', Clasps='gold', Front='gold', Collar_rim='gold', Neck_rim='gold', Skin='skin', Hand='skin', Nails='skin', Eye='skin', Teeth='mouth', Cavity='mouth', Hair='hair', Shirt='white', Shirt_rim='white', Cuff='white', SkirtIn='lining', SleeveIn='lining', CapeIn='lining', Leg='lining', Shoe='boot', Shoe_sole='boot')
gr = lambda n: GR.get(n) or GR.get(n.split('.')[0]); KEY = sorted(set(GR.values())); g0 = np.array([KEY.index(gr(str(x))) for x in G.fp]); g1 = np.array([KEY.index(gr(str(G.PT[p]))) for p in z['part']])
def mesh(c, f): A = G.c[c + '|R'][f] @ G.B.transpose(0, 2, 1); t = G.c[c + '|p'][f] - np.einsum('jab,jb->ja', A, G.p0); return np.einsum('vj,jab,vb->va', z['W'], A, z['X'], optimize=True) + z['W'] @ t
def buf(X, F, az, el, at):
    r, u, d = fast.view_axes(az, el); q = X - at; s = 1 / PX; P = np.c_[R / 2 + q @ r * s, R / 2 - q @ u * s, -(q @ d)].astype('f4'); t = P[F[:, [0, 2, 1]]].reshape(-1, 9).copy(order='C'); one = np.ones_like(t); c = np.ones((len(F), 3), 'f4'); zb = np.full(R * R, 1e9, 'f4'); im = np.zeros((R * R, 3), 'f4'); idb = np.full(R * R, -1, 'i4'); L = np.ones(9, 'f4')
    fast.C.raster(len(F), fast.pf(t), fast.pf(one), fast.pf(c), R, R, fast.pf(zb), fast.pf(im), fast.pi(idb), fast.pf(L), 1); return idb.reshape(R, R)
F1 = z['f'].astype(G.F.dtype).copy(order='C'); worst = []; LIN = KEY.index('lining')
for c in clips:
    n = G.n(c); tot = {}; px = 0; bad = 0
    for f in sorted({0, n // 4, n // 2, 3 * n // 4, n - 1}) + ([18, 21] if c == 'Attack' else []):
        X0, X1 = G.mesh(c, f), mesh(c, f); at = (X0.min(0) + X0.max(0)) / 2
        for az, el in VIEWS:
            if c == 'Death' and f > n // 2 and el < 0: continue
            i0, i1 = buf(X0, G.F, az, el, at), buf(X1, F1, az, el, at); m0 = np.where(i0 < 0, -1, g0[i0]); m1 = np.where(i1 < 0, -1, g1[i1]); same = (ndimage.maximum_filter(m0, 5) == ndimage.minimum_filter(m0, 5)) & (m0 >= 0) & (m0 != LIN); mk = same & (m0 != m1); b = same & ((m1 == LIN) | (m1 < 0)); px += int((m0 >= 0).sum()); bad += int(b.sum())
            for p, k in zip(*np.unique(np.c_[m0[mk], m1[mk]], axis=0, return_counts=True)) if mk.any() else []: q = (KEY[p[0]], KEY[p[1]] if p[1] >= 0 else 'nothing'); tot[q] = tot.get(q, 0) + int(k)
            worst.append((int(b.sum()), c, f, az, el, mk))
    print(f'LOD{l} {c:9s} lining or nothing {bad:5d} ({100 * bad / px:.2f} %), all marks {100 * sum(tot.values()) / px:.2f} %', {f'{p[0]}>{p[1]}': k for p, k in sorted(tot.items(), key=lambda x: -x[1])[:5]}, 'worst', max((w[0], w[2], w[3], w[4]) for w in worst if w[1] == c), flush=True)
if pic:
    rows = []; col1 = G.col[[np.flatnonzero(G.fp == G.PT[p])[0] for p in range(len(G.PT))]][z['part']] if 0 else np.array([np.median(G.col[G.fp == G.PT[p]], 0) if (G.fp == G.PT[p]).any() else [.5] * 3 for p in range(len(G.PT))])[z['part']]
    for w, c, f, az, el, m in sorted(worst, key=lambda x: -x[0])[:4]:
        X0, X1 = G.mesh(c, f), mesh(c, f); at = (X0.min(0) + X0.max(0)) / 2; p0 = fast.draw(X0, G.F, G.col, az, el, at, R * PX, R * 2); p1 = fast.draw(X1, F1, col1, az, el, at, R * PX, R * 2); p1[np.kron(m, np.ones((2, 2), bool))] = [1, 0, 1]; rows.append([p0, p1]); print('PIC', c, f, az, el, w)
    fast.save([rows[0] + rows[1], rows[2] + rows[3]], os.environ.get('FAR_PIC', str(fast.H_.parent / 'review/farcheck_')) + f'{l}.png')
