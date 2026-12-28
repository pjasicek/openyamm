"""Step 7: rolls, cords, pockets, pouch, teeth, lacing, arm guard and the kept kit (bow, string, arrow, quiver body, feathers). add(...) collects pieces: mesh, material, part."""
from skin import *
import geom as G
Z_ = RIG.ix
def oneW(**k):
    w = np.zeros(len(Z_))
    for n, x in k.items(): w[Z_[n]] = x
    return w
def dome(S, o, n, r, h, k=5, W=None, lift=0.):
    """a low round button of 3 k triangles standing on the surface S under the point o"""
    p, A, _ = S.at(np.array([o])); n = unit(A[0, :3] if n is None else n); x = unit(np.cross(n, [.1, .2, 1.])); y = np.cross(n, x); a = np.arange(k) / k * 2 * np.pi; c = np.cos(a)[:, None] * x + np.sin(a)[:, None] * y; b = p[0] + n * lift; X = np.vstack([b + c * r - n * .002, b + c * r * .72 + n * h * .75, [b + n * h]]); B = np.repeat(A, len(X), 0)
    if W is not None: B[:, 3:] = W
    B[:, :3] = unit(np.vstack([c + .1 * n, c * .5 + n, [n]])); F = []
    for i in range(k): j = (i + 1) % k; F += [[i, j, k + j], [i, k + j, k + i], [k + i, k + j, 2 * k]]
    return G.Mesh(X, B, F)
def quiver(M, n=14):
    """the quiver of round 6 again with round rings of n points. Towards her back and away from it every ring keeps the old extent (she lies on it in Death, it hangs 0 to 3 mm off the vest); across that it is a
    smooth oval, the mouth a circle. The last two rings are the inner side"""
    q0 = RIG.pos[RIG.ix['B_Quiver']]; ax = unit(q0 - [.129, .134, 1.074]); e1 = np.array([0, 1., 0]); e1 = unit(e1 - ax * (e1 @ ax)); e2 = np.cross(ax, e1); d = M.X - q0; z = d @ ax; xy = np.c_[d @ e1, d @ e2]; o = np.argsort(z); g = np.split(o, np.flatnonzero(np.diff(z[o]) > .004) + 1)
    Z = np.array([z[k].mean() for k in g]); lo, hi = np.array([xy[k].min(0) for k in g]), np.array([xy[k].max(0) for k in g]); at = lambda y, A: np.array([np.interp(y, Z, A[:, i]) for i in (0, 1)]); a = np.arange(n) / n * 2 * np.pi; c_ = np.c_[np.cos(a), np.sin(a)]; X, B = [], []; W = np.zeros(68); W[RIG.ix['B_Quiver']] = 1; k74 = Z[np.argmin(abs(Z + .074))]; k12 = Z[np.argmin(abs(Z + .012))]
    for y, src, f in ((Z[0], Z[0], .92), (Z[0] + .009, Z[0] + .009, 1.), (Z[0] + .032, Z[0] + .032, 1.), (-.26, -.26, 1.), (-.10, -.10, 1.), (-.017, k74, 1.), (-.015, k12, 1.), (-.001, k12, 1.), (0., k12, .84), (-.10, k74, .88)):
        l, h = at(src, lo), at(src, hi); r = (h - l) / 2 * f; m = (h + l) / 2; t = np.clip((src + .11) / .04, 0, 1); r[1] = r[1] * (1 - t) + r[0] * t; mv = (at(y, (lo + hi) / 2) - at(src, (lo + hi) / 2)) if src == k74 else 0; p = m + mv + c_ * r; X.append(q0 + ax * y + p[:, :1] * e1 + p[:, 1:] * e2); k = -1. if len(X) == 10 else 1.; nz = {1: -.5, 2: -.2, 8: .7, 9: .8}.get(len(X), 0.); B.append(np.c_[unit(k * ((c_[:, :1] * e1) + c_[:, 1:] * e2) + nz * ax), np.tile(W, (n, 1))]); quiver.said = getattr(quiver, 'said', []) + [(round(float(y), 3), (1000 * r).round(1).tolist())]
    print('quiver rings: height, half widths mm', quiver.said); m = len(X); X, B = np.vstack(X), np.vstack(B); F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n] for i in range(m - 1) for j in range(n)] + [[i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)] + [[0, j + 1, j] for j in range(1, n - 1)] + [[(m - 1) * n, (m - 1) * n + j, (m - 1) * n + j + 1] for j in range(1, n - 1)]; F = np.array(F); c = X[F].mean(1); nf = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); F = F[:, ::-1] if ((nf * B[F, :3].sum(1)).sum(1) > 0).mean() < .5 else F; return G.Mesh(X, B, F)
def tube(P_, A, r, sides=3, cap=True, up=None, flat=1.):
    """a cord along the points P_"""
    n = len(P_); t = unit(np.gradient(P_, axis=0)); u = A[:, :3] if up is None else np.broadcast_to(up, P_.shape); u = unit(u - t * (u * t).sum(1)[:, None]); v = np.cross(t, u); a = np.arange(sides) / sides * 2 * np.pi + np.pi / 2 * (sides == 4) * .5; r = np.broadcast_to(r, n); X, B, F = [], [], []
    for q in a: d = np.cos(q) * u * flat + np.sin(q) * v; X.append(P_ + d * r[:, None]); b = A.copy(); b[:, :3] = unit(d); B.append(b)
    X, B = np.stack(X, 1).reshape(-1, 3), np.stack(B, 1).reshape(n * sides, -1)
    for i in range(n - 1):
        for g in range(sides): a_, b_, c_, d_ = i * sides + g, i * sides + (g + 1) % sides, (i + 1) * sides + (g + 1) % sides, (i + 1) * sides + g; F += [[a_, b_, c_], [a_, c_, d_]]
    if cap:
        for g in range(1, sides - 1): F += [[0, g + 1, g], [(n - 1) * sides, (n - 1) * sides + g, (n - 1) * sides + g + 1]]
    m = G.Mesh(X, B, F); nn = G.tri_normals(m.X, m.F); m.F = m.F if (nn * B[:, :3]).sum() > 0 else m.F[:, ::-1]; return m
def ribbon(S, pts, w, h, nrm=None):
    """a thong lying on the surface: a low ridge of two faces per side"""
    p, A, _ = S.at(np.array(pts)); N = A[:, :3]; t = unit(np.gradient(p, axis=0)); c = np.cross(N, t); X = np.stack([p - c * w, p + N * h, p + c * w], 1).reshape(-1, 3); B = np.repeat(A, 3, 0); B[0::3, :3] = unit(N - .8 * c); B[2::3, :3] = unit(N + .8 * c); F = []
    for i in range(len(p) - 1):
        for g in (0, 1): a, b, c_, d = 3 * i + g, 3 * i + g + 1, 3 * i + g + 4, 3 * i + g + 3; F += [[a, b, c_], [a, c_, d]]
    m = G.Mesh(X, B, F); nn = G.tri_normals(m.X, m.F); m.F = m.F if (nn * B[:, :3]).sum() > 0 else m.F[:, ::-1]; return m
def guard(K, S):
    """leather arm guard on her left forearm with a band at the top, open ends turned in"""
    a, b = RIG.pos[Z_['B_L_Forearm']], RIG.pos[Z_['B_L_Hand']]; d = unit(b - a); L = np.linalg.norm(b - a); x = unit(np.cross(d, [0, 0, 1.])); y = np.cross(d, x); n = 11; q = np.arange(n) / n * 2 * np.pi; D_ = np.cos(q)[:, None] * x + np.sin(q)[:, None] * y; f = tris(K.F); X = []; arm = K.of('lowerarm', 'upperarm', 'wrist') > .5; f = f[arm[f].all(1) & (K.X[f][:, :, 0] > 0).all(1)]
    rows = [(.158, -.0035), (.150, .0085), (.222, .0096), (.235, .0058), (.76, .0053), (.80, .0075), (.845, .0078), (.842, -.0035)]
    for t, o in rows: c = a + d * L * t; r = fast.cast(np.repeat((c)[None], n, 0) + D_ * .10, -D_, K.X, f, far=False); r = np.where(np.isfinite(r), .10 - r, .03); X.append(c + D_ * (r + o)[:, None])
    X = np.vstack(X); _, A, _ = S.at(X); B = A.copy(); B[:, :3] = np.tile(D_, (len(rows), 1)); F = []
    for i in range(len(rows) - 1):
        for j in range(n): p, q_, r_, s = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j; F += [[p, q_, r_], [p, r_, s]]
    m = G.Mesh(X, B, F); nn = G.tri_normals(m.X, m.F); m.F = m.F if (nn * B[:, :3]).sum() > 0 else m.F[:, ::-1]; return m
def kept(mats=None, parts=None):
    """pieces of round 6 that stay: [(Mesh, material, part)]"""
    g = RIG.g0; mt = g['mats'][g['mat']]; pt = g['parts'][g['part']]; o = []
    for m in np.unique(mt):
        for p in np.unique(pt):
            s = (mt == m) & (pt[g['f'][:, 0]] == p)
            if s.any() and (mats is None or m in mats) and (parts is None or p in parts): o.append((G.Mesh(g['v'], np.c_[g['n'], g['w']], g['f'][s]).compact(), str(m), str(p)))
    return o
