"""Look into every opening as the game shows it (front faces only): holes.py [clip ...] [pic]. From 14 directions a pixel whose first surface is a
BACK face, with no front face within 25 mm behind it, looks through the model. Same rule as mm8_m412_opus/scripts/see_through.py, but on the posed
rig, so it runs before there is a GLB. A pixel is 8 mm. 'pic' writes the worst views to review/holes.png with the holes in white."""
import sys, ctypes; import numpy as np; import fast; from pose import Fig
G = Fig(); a = sys.argv[1:]; pic = 'pic' in a; a = [x for x in a if x != 'pic']; clips = a or [c for c in G.names if c != 'Dead']; VIEWS = [(r, e) for e in (-25, 15) for r in range(0, 360, 60)] + [(0, -60), (0, 60)]; PX = .008; R = 352
def buf(X, F, az, el, at):
    r, u, d = fast.view_axes(az, el); q = X - at; s = 1 / PX; P = np.c_[R / 2 + q @ r * s, R / 2 - q @ u * s, -(q @ d)].astype('f4'); t = P[F[:, [0, 2, 1]]].reshape(-1, 9).copy(order='C'); one = np.ones_like(t); c = np.ones((len(F), 3), 'f4'); zb = np.full(R * R, 1e9, 'f4'); im = np.zeros((R * R, 3), 'f4'); idb = np.full(R * R, -1, 'i4'); L = np.ones(9, 'f4')
    fast.C.raster(len(F), fast.pf(t), fast.pf(one), fast.pf(c), R, R, fast.pf(zb), fast.pf(im), fast.pi(idb), fast.pf(L), 1); return zb, idb
back = G.F[:, [0, 2, 1]]; worst = []; ALL = {}
for c in clips:
    n = G.n(c); tot = {}; px = 0
    for f in sorted({0, n // 4, n // 2, 3 * n // 4, n - 1}) if n > 1 else [0]:
        X, S = G.mesh(c, f); at = (X.min(0) + X.max(0)) / 2
        for az, el in ([w for w in VIEWS if w[1] > 0] if c == 'Death' and f > n // 2 else VIEWS):      # nobody looks at a dead man through the floor
            zf, _ = buf(X, G.F, az, el, at); zb, ib = buf(X, back, az, el, at); m = (zb < zf - 1e-4) & (zf - zb > .025) & (ib >= 0); px += int(((zf < 1e8) | (zb < 1e8)).sum()); k = ib[m]
            for p, q in zip(*np.unique(G.fp[k], return_counts=True)): r = tot.setdefault(str(p), [0, {}]); r[0] += int(q); r[1][(az, el)] = r[1].get((az, el), 0) + int(q)
            worst.append((int(m.sum()), c, f, az, el, m.reshape(R, R)))
    ALL[c] = sum(r[0] for r in tot.values()); print(f'HOLES {c:9s} {ALL[c]:6d} of {px} pixels', {p: (r[0], max(r[1], key=r[1].get)) for p, r in sorted(tot.items(), key=lambda x: -x[1][0])[:7]})
print('HOLES total', sum(ALL.values()))
if pic:
    rows = []
    for w, c, f, az, el, m in sorted(worst, key=lambda x: -x[0])[:8]:
        X, S = G.mesh(c, f); at = (X.min(0) + X.max(0)) / 2; im = fast.draw(X, G.F, G.col, az, el, at, R * PX, R * 2); im[np.kron(m, np.ones((2, 2), bool))] = 1; rows.append(im); print('PIC', c, f, az, el, w)
    fast.save([rows[:4], rows[4:]], str(fast.H_.parent / 'review/holes.png'))
