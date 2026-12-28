"""lining(X, MF, outer, io, ii): the lining laid under the outer layer of the mantle at rest: 5 mm behind it everywhere, also in sharp folds (30 of its points had come out in front). Points of a torn edge stay on the edge."""
from anim import *
def lining(X, MF, io, ii):
    X = X.copy(); out = np.isin(MF, io).all(1); FO = MF[out]; T = Tree(X, FO); edge = np.linalg.norm(X[io] - X[ii], axis=1) < .002; n = np.zeros_like(X); c = np.cross(X[FO[:, 1]] - X[FO[:, 0]], X[FO[:, 2]] - X[FO[:, 0]]); [np.add.at(n, FO[:, k], unit(c)) for k in range(3)]; n = unit(n); FI = MF[np.isin(MF, ii).all(1)]; E = np.unique(np.sort(np.vstack([FI[:, :2], FI[:, 1:]]), 1), axis=0); Y = X[ii].copy(); Y0 = Y.copy(); lut = np.full(len(X), -1); lut[ii] = np.arange(len(ii)); E = lut[E]
    d = T.signed(Y, .05); bad = (d > -.003) & ~edge; Y[bad] = X[io][bad] - .0055 * n[io][bad]
    for it in range(60):
        dd, i, near, bw, nn = T.near(Y, .05); w = Y - near; so = np.where((w * nn).sum(1) < 0, -1., 1.); s = so * dd; k = (i >= 0) & (s > -.0045) & ~edge; dr = np.where((dd > 4e-4)[:, None], so[:, None] * w / np.maximum(dd, 1e-9)[:, None], nn); Y[k] -= .5 * (dr * (s + .0045)[:, None])[k]
    X[ii] = Y; T2 = Tree(X, FI); m = X[FO].mean(1); fn = unit(c); t, i, _ = T2.ray(m + fn * 1e-4, fn, .05); print('lining: points in front before', int((d > 0).sum()), 'now', int((T.signed(Y, .05) > 0).sum()), 'moved most mm', round(float(np.linalg.norm(Y - Y0, axis=1).max() * 1e3), 1), 'outer faces behind the lining', int((np.isfinite(t) & (i >= 0)).sum())); return X
