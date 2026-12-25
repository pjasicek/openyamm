"""sword_far.py: the light levels of the dragon hunter's sword, laid out by hand (called by props_glb.py): a collapse loses the saw edge, the horns of the guard and at last the tip.
Blade along +y, flat faces +-z. Every corner takes UV and normal of the nearest place of the detailed sword on the chart that faces the same way, so the texture stays the one of LOD0."""
import numpy as np
un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)
def closest(p, T):
    """nearest point on each triangle of T (m,3,3) to p: barycentric, distance"""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; ab, ac, ap = b - a, c - a, p - a; d00, d01, d11 = (ab * ab).sum(1), (ab * ac).sum(1), (ac * ac).sum(1); d20, d21 = (ap * ab).sum(1), (ap * ac).sum(1); D = np.maximum(d00 * d11 - d01 ** 2, 1e-24); v = (d11 * d20 - d01 * d21) / D; w = (d00 * d21 - d01 * d20) / D; B = np.stack([1 - v - w, v, w], 1); best = np.where((B >= 0).all(1), np.linalg.norm((B[..., None] * T).sum(1) - p, axis=1), 1e9)
    for i, j in ((0, 1), (1, 2), (2, 0)): e = T[:, j] - T[:, i]; t = np.clip(((p - T[:, i]) * e).sum(1) / np.maximum((e * e).sum(1), 1e-24), 0, 1); q = np.zeros_like(B); q[:, i], q[:, j] = 1 - t, t; d = np.linalg.norm((q[..., None] * T).sum(1) - p, axis=1); m = d < best; best[m] = d[m]; B[m] = q[m]
    return B, best
def polygon(o, i, flip=False):
    """strip between an outer line o and an inner line i that share their first and last height or point; both run along y: triangles by the shorter diagonal"""
    t = []; a = b = 0
    while a < len(o) - 1 or b < len(i) - 1:
        if b == len(i) - 1 or (a < len(o) - 1 and np.linalg.norm(o[a + 1] - i[b]) <= np.linalg.norm(i[b + 1] - o[a])): t.append((o[a], o[a + 1], i[b])); a += 1
        else: t.append((o[a], i[b + 1], i[b])); b += 1
    return [x for x in t if np.linalg.norm(np.cross(x[1] - x[0], x[2] - x[0])) > 1e-9]
def level(l, V, N, U, F):
    k = .001; parts = []      # (triangles, outward test: point -> direction)
    # blade: four quarters between the edge (z 0) and the ridge
    q = V[(V[:, 1] > .0599) & (np.abs(V[:, 2]) < 1e-4) & (np.abs(V[:, 0]) < .036)]; ys = np.unique(q[:, 1].round(4)); blade = []
    for sx in (-1, 1):
        e = np.array([[sx * np.abs(q[(np.abs(q[:, 1] - y) < 2e-4) & (q[:, 0] * sx >= -1e-6), 0]).max(initial=0), y, 0] for y in ys]); e = e[(np.abs(e[:, 0]) > .012) | (e[:, 1] > 1.07)]
        full = e; e = np.array([[sx * x * k, y, 0] for x, y in (((27, .06), (29.5, .10), (28.5, .59), (24.5, .66), (20.7, .92), (13.4, 1.03), (0, 1.0737)) if l == 2 else ((22.6, .06), (24.5, .12), (23.7, .6216), (25, .654), (20.7, .92), (13.4, 1.03), (0, 1.0737)) if l == 1 else ((28.5, .06), (28, .59), (20.7, .92), (0, 1.0737)))])
        for sz in (-1, 1): blade += polygon(e, np.array([[0, y, sz * z * k] for y, z in ((.06, 6.2), (.92, 4.3), (1.03, 2.7), (1.0737, 0))][: 4] if l < 3 else [[0, .06, sz * 6.2 * k], [0, .92, sz * 4.3 * k], [0, 1.0737, 0]]))
        if l == 1:      # the saw: one thin triangle per tooth, front and back, its foot a little under the flat of the blade
            t = full[(np.abs(full[:, 0]) > .030) & (full[:, 1] < .6)]; n = full[(np.abs(full[:, 0]) < .0246) & (full[:, 1] > .13)]
            for p in t: top = n[n[:, 1] > p[1]][0]; blade += [(np.array([sx * .0225, p[1] - (.005 if p[1] > .11 else .040), sz * 3e-4]), p, np.array([sx * .0225, top[1], sz * 3e-4])) for sz in (-1, 1)]
    parts.append(('blade', blade, None))
    def slab(o, z):      # a flat outline (counter-clockwise from the front), front, back and rim
        o = np.array(o) * k; a, b = np.c_[o, np.full(len(o), z * k)], np.c_[o, np.full(len(o), -z * k)]; n = len(o); return [(a[0], a[i], a[i + 1]) for i in range(1, n - 1)] + [(b[0], b[i], b[i + 1]) for i in range(1, n - 1)] + [t for i in range(n) for t in ((a[i], b[i], b[(i + 1) % n]), (a[i], b[(i + 1) % n], a[(i + 1) % n]))]
    parts.append(('guard', slab([(-60, 57), (-25, 51), (25, 51), (60, 57), (60, 73), (25, 77), (-25, 77), (-60, 73)] if l == 1 else [(-60, 55.5), (60, 55.5), (60, 74.5), (-60, 74.5)], 10), np.array([0, .064, 0])))
    for sx in (-1, 1):
        for h in (((-54, 58), (-54, 70), (-76, 71), (-70.5, 77.5), (-84.5, 95.5)), ((-54, 71), (-54, 59), (-71.5, 60), (-66.5, 53.5), (-78.2, 41.5))):
            h = np.array([[-sx * x, y, 0] for x, y in h]) * k; t = [(h[0], h[1], h[2]), (h[1], h[2], h[3]), (h[2], h[3], h[4])] if l == 1 else [(h[0], h[1], h[4])]; parts.append(('front', t, None)); parts.append(('back', t, None))
    m = {1: 6, 2: 4, 3: 3}[l]; a = np.arange(m) * 2 * np.pi / m + (0 if l < 3 else np.pi / 6); r = 11.8 if l < 3 else 13; c = [np.c_[r * np.cos(a), np.full(m, y), r * np.sin(a)] * k for y in (-70, 56)]; parts.append(('grip', [t for i in range(m) for t in ((c[0][i], c[0][(i + 1) % m], c[1][i]), (c[1][i], c[0][(i + 1) % m], c[1][(i + 1) % m]))], np.array([0, None, 0], object)))
    m = {1: 8, 2: 6, 3: 5}[l]; a = np.arange(m) * 2 * np.pi / m + np.pi / 2; g = lambda r: np.c_[r * np.cos(a), -92 + r * np.sin(a), 0 * a] * k; o, i = g(24.5 if l == 1 else 25), g(15 if l == 1 else 14); t = [t for j in range(m) for t in ((o[j], o[(j + 1) % m], i[j]), (i[j], o[(j + 1) % m], i[(j + 1) % m]))]; lift = lambda t, s: [tuple(x + np.array([0, 0, s * (4 if np.hypot(x[0], x[1] + .092) < .020 else 0) * k]) for x in f) for f in t]; parts += [('front', lift(t, 1), None), ('back', lift(t, -1), None)]
    T0 = V[F]; n0 = un(np.cross(T0[:, 1] - T0[:, 0], T0[:, 2] - T0[:, 0])); g_, j = np.unique(U.round(5), axis=0, return_inverse=True); j = j.ravel(); par = np.arange(len(g_))
    def find(x):
        while par[x] != x: x = par[x]
        return x
    for t in j[F]: par[find(t[1])] = find(t[0]); par[find(t[2])] = find(t[0])
    chart = np.array([find(j[t[0]]) for t in F]); X, NN, UU, cnt = [], [], [], {}
    for name, tris, mid in parts:
        for f in tris:
            f = np.array(f, float); n = un(np.cross(f[1] - f[0], f[2] - f[0])); c = f.mean(0); want = np.array([0, 0, 1.]) if name == 'front' else np.array([0, 0, -1.]) if name == 'back' else np.array([0, 0, np.sign(c[2])]) if name == 'blade' else (c - np.array([0, c[1], 0]) if name == 'grip' else c - mid)
            if name == 'guard': w = np.abs(n).argmax(); want = np.eye(3)[w] * np.sign((c - mid)[w])
            if n @ want < 0: f = f[[0, 2, 1]]; n = -n
            ok = n0 @ n > .35; d = closest(c, T0)[1] + np.where(ok, 0, 1); i = d.argmin(); own = np.flatnonzero((chart == chart[i]) & (n0 @ n > -.1)); cnt[name] = cnt.get(name, 0) + 1
            for p in f:
                B, d = closest(p, T0[own]); z = d.argmin(); v = F[own[z]]; X.append(p); UU.append(B[z] @ U[v]); m_ = un(B[z] @ N[v]); NN.append(un(n0[own][d.argmin()] * 0 + (m_ if m_ @ n > .5 else n)))
    X, NN, UU = map(np.array, (X, NN, UU)); key, inv = np.unique(np.c_[X.round(6), NN.round(3), UU.round(6)], axis=0, return_inverse=True); print('sword', l, cnt); return key[:, :3], un(key[:, 3:6]), key[:, 6:], inv.reshape(-1, 3)
