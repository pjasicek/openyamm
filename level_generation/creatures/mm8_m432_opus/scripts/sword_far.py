"""sword_far.py: the light levels of the dark elf's sword, laid out by hand (called by props_glb.py): a collapse loses the wide spot before the tip, the spike of the pommel and the star of the guard.
Blade along +y, flat faces +-z. Every corner takes UV and normal of the nearest place of the detailed sword on the chart that faces the same way, so the texture stays the one of LOD0."""
import numpy as np
un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)
def closest(p, T):
    """nearest point on each triangle of T (m,3,3) to p: barycentric, distance"""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; ab, ac, ap = b - a, c - a, p - a; d00, d01, d11 = (ab * ab).sum(1), (ab * ac).sum(1), (ac * ac).sum(1); d20, d21 = (ap * ab).sum(1), (ap * ac).sum(1); D = np.maximum(d00 * d11 - d01 ** 2, 1e-24); v = (d11 * d20 - d01 * d21) / D; w = (d00 * d21 - d01 * d20) / D; B = np.stack([1 - v - w, v, w], 1); best = np.where((B >= 0).all(1), np.linalg.norm((B[..., None] * T).sum(1) - p, axis=1), 1e9)
    for i, j in ((0, 1), (1, 2), (2, 0)): e = T[:, j] - T[:, i]; t = np.clip(((p - T[:, i]) * e).sum(1) / np.maximum((e * e).sum(1), 1e-24), 0, 1); q = np.zeros_like(B); q[:, i], q[:, j] = 1 - t, t; d = np.linalg.norm((q[..., None] * T).sum(1) - p, axis=1); m = d < best; best[m] = d[m]; B[m] = q[m]
    return B, best
def level(l, V, N, U, F):
    k = .001; parts = []      # (name, triangles, outward test: point -> direction)
    # blade: from edge to edge over two ridges (LOD1) or one (LOD2, LOD3); y, half width, half width and height of the ridge
    row = {1: ((.064, 26.5, 11, 5.1), (.96, 20.4, 8.7, 3.6), (1.045, 26.6, 11.4, 3.5), (1.104, 17.4, 9.3, 2.5)), 2: ((.064, 26.5, 0, 5), (.96, 20.6, 0, 3.6), (1.045, 26.6, 0, 3.5), (1.104, 17.4, 0, 2.8)), 3: ((.064, 26.5, 0, 5), (.96, 21, 0, 3.6), (1.05, 26.6, 0, 3.5))}[l]; tip = np.array([0, 1.16712, 0]); blade = []
    for sz in (-1, 1):
        g = [np.array([[-w, y / k, 0], [-r, y / k, sz * h], [r, y / k, sz * h], [w, y / k, 0]] if r else [[-w, y / k, 0], [0, y / k, sz * h], [w, y / k, 0]]) * k for y, w, r, h in row]; m = len(g[0]) - 1
        for a, b in zip(g, g[1:]):
            for i in range(m): blade += [(a[i], a[i + 1], b[i]), (b[i], a[i + 1], b[i + 1])] if 2 * i < m - 1 + (m % 2 == 0) * .5 else [(a[i], a[i + 1], b[i + 1]), (a[i], b[i + 1], b[i])]
        blade += [(g[-1][i], g[-1][i + 1], tip) for i in range(m)]
    parts.append(('blade', blade, None))
    # guard: the twelve corners of the star's rim as they are; below a cone to the grip, above a shallow one to the middle
    q = V[((V[:, 1] > .0679) & (V[:, 1] < .0685) & (np.hypot(V[:, 0], V[:, 2]) > .04)) | ((V[:, 1] > .0600) & (V[:, 1] < .0610) & (np.hypot(V[:, 0], V[:, 2]) > .028))]; q = q[np.unique(np.round(np.degrees(np.arctan2(q[:, 2], q[:, 0])) / 15) % 24, return_index=True)[1]]; q = q[np.argsort(np.arctan2(q[:, 2], q[:, 0]))]; tips = q[:, 1] > .0670; assert len(q) == 12 and tips.sum() == 6 and (tips != np.roll(tips, 1)).all(), (len(q), tips)
    if l == 3: q = q[tips]
    n = len(q); under = []
    if l == 1:
        a = np.arctan2(q[tips][:, 2] / 26, q[tips][:, 0] / 28); c = np.c_[13 * np.cos(a), np.full(6, 38), 11 * np.sin(a)] * k; o = np.flatnonzero(tips)[0]
        for i in range(6): t, d, e = q[(o + 2 * i) % 12], q[(o + 2 * i + 1) % 12], q[(o + 2 * i + 2) % 12]; under += [(t, d, c[i]), (d, e, c[(i + 1) % 6]), (c[i], d, c[(i + 1) % 6])]
    else: under = [(q[i], q[(i + 1) % n], np.array([0, .030, 0])) for i in range(n)]
    parts += [('under', under, np.array([0, .10, 0])), ('top', [(q[i], q[(i + 1) % n], np.array([0, .077, 0])) for i in range(n)], None)]
    m = {1: 6, 2: 4, 3: 3}[l]; a = np.arange(m) * 2 * np.pi / m + {1: 0, 2: np.pi / 4, 3: np.pi / 6}[l]; r = {1: 13.6, 2: 14.2, 3: 15}[l]; c = [np.c_[r * np.cos(a), np.full(m, y), .9 * r * np.sin(a)] * k for y in (-194, 44)]; parts.append(('grip', [t for i in range(m) for t in ((c[0][i], c[0][(i + 1) % m], c[1][i]), (c[1][i], c[0][(i + 1) % m], c[1][(i + 1) % m]))], np.array([0, None, 0], object)))
    m = {1: 6, 2: 5, 3: 4}[l]; a = np.arange(m) * 2 * np.pi / m; ring = lambda y, r: np.c_[r * np.cos(a), np.full(m, y), .9 * r * np.sin(a)] * k; p = {1: ((-222, 16), (-201, 26), (-186.5, 12.5)), 2: ((-203, 26), (-187, 12)), 3: ((-202, 27), (-184, 0))}[l]; g = [ring(*x) for x in p]; t = [(np.array([0, -.2512, 0]), g[0][i], g[0][(i + 1) % m]) for i in range(m)]
    for a_, b_ in zip(g, g[1:]): t += [t_ for i in range(m) for t_ in ((a_[i], a_[(i + 1) % m], b_[i]), (b_[i], a_[(i + 1) % m], b_[(i + 1) % m])) if np.linalg.norm(np.cross(t_[1] - t_[0], t_[2] - t_[0])) > 1e-9]
    parts.append(('pommel', t, np.array([0, -.205, 0])))
    T0 = V[F]; n0 = un(np.cross(T0[:, 1] - T0[:, 0], T0[:, 2] - T0[:, 0])); g_, j = np.unique(U.round(5), axis=0, return_inverse=True); j = j.ravel(); par = np.arange(len(g_))
    def find(x):
        while par[x] != x: x = par[x]
        return x
    for t in j[F]: par[find(t[1])] = find(t[0]); par[find(t[2])] = find(t[0])
    chart = np.array([find(j[t[0]]) for t in F]); X, NN, UU, cnt = [], [], [], {}
    for name, tris, mid in parts:
        for f in tris:
            f = np.array(f, float); n = un(np.cross(f[1] - f[0], f[2] - f[0])); c = f.mean(0); want = np.array([0, 1., 0]) if name == 'top' else np.array([0, 0, np.sign(c[2])]) if name == 'blade' else (c - np.array([0, c[1], 0]) if name == 'grip' else c - mid)
            if n @ want < 0: f = f[[0, 2, 1]]; n = -n
            ok = n0 @ n > .35; d = closest(c, T0)[1] + np.where(ok, 0, 1); i = d.argmin(); own = np.flatnonzero((chart == chart[i]) & (n0 @ n > -.1)); cnt[name] = cnt.get(name, 0) + 1
            for p in f:
                B, d = closest(p, T0[own]); z = d.argmin(); v = F[own[z]]; X.append(p); UU.append(B[z] @ U[v]); m_ = un(B[z] @ N[v]); NN.append(un(n0[own][d.argmin()] * 0 + (m_ if m_ @ n > .5 else n)))
    X, NN, UU = map(np.array, (X, NN, UU)); key, inv = np.unique(np.c_[X.round(6), NN.round(3), UU.round(6)], axis=0, return_inverse=True); print('sword', l, cnt); return key[:, :3], un(key[:, 3:6]), key[:, 6:], inv.reshape(-1, 3)
