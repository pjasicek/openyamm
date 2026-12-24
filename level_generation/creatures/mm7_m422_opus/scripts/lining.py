"""Where a lining lies outside its own outer cloth: lining.py [pic]. It is not drawn there (it faces away), but it can block light. Per clip: share of the outer cloth's pixels covered, depth in mm (median, 95 %, most)."""
import sys; import numpy as np, fast; from pose import Fig
G = Fig(); R = 352; PX = .006; VIEWS = [(r, 6) for r in range(0, 360, 30)]
def buf(X, F, az, at):
    r, u, d = fast.view_axes(az, 6); q = X - at; s = 1 / PX; P = np.c_[R / 2 + q @ r * s, R / 2 - q @ u * s, -(q @ d)].astype('f4'); t = P[F[:, [0, 2, 1]]].reshape(-1, 9).copy(order='C'); one = np.ones_like(t); c = np.ones((len(F), 3), 'f4'); zb = np.full(R * R, 1e9, 'f4'); im = np.zeros((R * R, 3), 'f4'); ib = np.full(R * R, -1, 'i4'); L = np.ones(9, 'f4'); fast.C.raster(len(F), fast.pf(t), fast.pf(one), fast.pf(c), R, R, fast.pf(zb), fast.pf(im), fast.pi(ib), fast.pf(L), 1); return ib, zb
for lin, out in (('SkirtIn', 'Skirt'), ('CapeIn', 'Cape'), ('SleeveIn', 'Top')):
    FI = G.F[G.fp == lin][:, ::-1].copy(order='C'); FO = G.F[G.fp == out].copy(order='C')
    for c in G.names:
        d = []; px = 0; w = (0, 0, 0)
        for f in range(0, G.n(c), max(1, G.n(c) // 10)):
            X = G.mesh(c, f); at = X[np.unique(FO)].mean(0)
            for az, _ in VIEWS:
                i0, z0 = buf(X, FO, az, at); i1, z1 = buf(X, FI, az, at); m = (i0 >= 0) & (i1 >= 0) & (z1 < z0 - 1e-4) & (z0 - z1 < .05); px += int((i0 >= 0).sum()); k = int(m.sum()); w = max(w, (k, f, az)); d.append(1000 * (z0 - z1)[m])
        d = np.concatenate(d); print(f'{lin:8s} {c:9s} {100 * len(d) / px:5.2f} %', 'depth mm', np.percentile(d, [50, 95, 100]).round(1) if len(d) else '-', 'worst (pixels, frame, view)', w)
