"""Panel 2, point 24: a light tongue of cloth with a rounded end on the inner left thigh, from a picture that saw another fold there. Its paint is replaced: broad light and dark spread in from outside the edge, weave from the same leg further down, faded over 14 mm."""
import numpy as np
from scipy.spatial import cKDTree
C = np.array([.085, -.004]); RAD = .075
AREAS = [((-104, .985), (39, .125)), ((-104, 1.09), (42, .11)), ((28, .910), (5, .022))]     # middle (degrees round the thigh, 0 in front, minus inside; height), half size
def flat(X): return np.c_[np.radians(np.degrees(np.arctan2(X[:, 0] - C[0], -(X[:, 1] - C[1])))) * RAD, X[:, 2]]
def fix(col, h, X, mine, own):
    """col (n,n,3) and h (n,n) in place; X: rest place per texel; mine: texels of the left breeches"""
    m = mine & own; u = flat(X[m]); f = np.full(len(u), 9.)
    for (a, z), (ra, rz) in AREAS: c = np.array([np.radians(a) * RAD, z]); r = np.array([np.radians(ra) * RAD, rz]); q = np.abs((u - c) / r); f = np.minimum(f, (((q ** 2.6).sum(1)) ** (1 / 2.6) - 1) * r.min())
    w = np.clip(1 - f / .014, 0, 1); w = w * w * (3 - 2 * w); t = np.nonzero(w > 0)[0]; clean = np.nonzero(f > .016)[0]; c = col[m]; H = h[m]; T = cKDTree(u[clean])
    per = np.array([2 * np.pi * RAD, 0]); wrap = lambda p: np.c_[(p[:, 0] + per[0] / 2) % per[0] - per[0] / 2, p[:, 1]]
    sub = clean[np.random.default_rng(0).permutation(len(clean))[:60000]]; S = cKDTree(u[sub]); B = S.query(u[sub], 60)[1]; broad = c[sub][B].mean(1)       # broad tone of the clean cloth
    d, k = S.query(u[t], 400, workers=4); g = 1 / (d + .004) ** 2; low = (broad[k] * g[..., None]).sum(1) / g.sum(1)[:, None]; hl = (H[sub][k] * g).sum(1) / g.sum(1)
    s = wrap(u[t] - [0, .24]); s[:, 1] = np.maximum(s[:, 1], .60); i = clean[T.query(s, workers=4)[1]]; b2 = broad[S.query(u[i], 1)[1]]; new = low * np.clip(c[i] / np.maximum(b2, .02), .55, 1.6); hn = hl + H[i] - H[sub][B][S.query(u[i], 1)[1]].mean(1)
    c[t] = c[t] * (1 - w[t, None]) + new * w[t, None]; H[t] = H[t] * (1 - w[t]) + hn * w[t]; col[m] = c; h[m] = H; print('tongue on the inner thigh:', len(t), 'texels new, broad tone', new.mean(0).round(3).tolist())
def band_shadow(ao, X, pn, own, up=.017):
    """The lower thigh band lies 17 mm higher since panel 2 (23): its baked shadow goes with it."""
    c = np.array([-.085, .003]); m = (pn == 'Breeches.R') & own & (X[..., 2] > .63) & (X[..., 2] < .83); x = X[m]; g = ao[m]; q = lambda z: np.c_[np.arctan2(x[:, 0] - c[0], -(x[:, 1] - c[1])) * .07, z]; w = np.clip(np.minimum((x[:, 2] - .655) / .035, (.805 - x[:, 2]) / .035), 0, 1); d, k = cKDTree(q(x[:, 2])).query(q(x[:, 2] - up * w), 4); ao[m] = g[k].mean(1)
def shade(ao, X, pn, own, v, f, parts):
    """The cause: at rest the thighs overlap, and the baked shade is white where one leg lies inside the other. There it is taken from the cloth outside the overlap. v, f, parts: the frozen mesh the shade was baked on."""
    from shape3 import outer
    for a, b, cb in (('Breeches.L', 'Breeches.R', (-.085, .003)), ('Breeches.R', 'Breeches.L', (.085, -.004))):
        m = (pn == a) & own; x = X[m]; g = ao[m]; cb = np.array(cb); fb = f[parts == b]; A = np.linspace(-np.pi, np.pi, 121); Z = np.arange(.70, 1.13, .01); R = np.array([outer(v, fb, cb, np.c_[np.sin(A), -np.cos(A)], np.full(len(A), z))[:, 0] for z in Z]); 
        for c_ in range(121): g_ = np.isfinite(R[:, c_]); R[:, c_] = np.interp(Z, Z[g_], R[g_, c_]) if g_.any() else 0.
       
        q = x[:, :2] - cb; an = np.arctan2(q[:, 0], -q[:, 1]); r = np.linalg.norm(q, axis=1); i = np.clip((x[:, 2] - Z[0]) / .01, 0, len(Z) - 1.001); j = (an + np.pi) / (2 * np.pi) * 120; j = np.clip(j, 0, 119.999); i0, j0 = i.astype(int), j.astype(int); u, w = i - i0, j - j0
        rb = (R[i0, j0] * (1 - w) + R[i0, j0 + 1] * w) * (1 - u) + (R[i0 + 1, j0] * (1 - w) + R[i0 + 1, j0 + 1] * w) * u; zone = (x[:, 2] > .72) & (rb > .03); deep = np.where(zone, rb - r, -1.); bad = deep > -.0015; own_a = np.degrees(np.arctan2(x[:, 0] - C[0], -(x[:, 1] - C[1]))); bad |= (a == 'Breeches.L') & (np.abs(own_a - 28) < 5) & (np.abs(x[:, 2] - .912) < .019); ok = np.nonzero(~bad & (x[:, 2] > .70) & (deep > -.05))[0]
        if not bad.any() or len(ok) < 500: print(a, 'no overlap'); continue
        s = ok[np.random.default_rng(1).permutation(len(ok))[:40000]]; t = np.nonzero(bad)[0]; d, k = cKDTree(x[s]).query(x[t], 300, workers=4); g_ = 1 / (d + .006) ** 2; new = (g[s][k] * g_).sum(1) / g_.sum(1); old = g[t].mean(); g[t] = new; ao[m] = g; print(a, 'shade inside the other leg:', len(t), 'texels, mean', round(float(old), 2), '->', round(float(new.mean()), 2))
