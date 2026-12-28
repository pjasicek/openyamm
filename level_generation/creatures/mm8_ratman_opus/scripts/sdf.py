"""Shapes as signed distance fields and their surface as a quad mesh (numpy only). Negative inside, metres.
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_k, "1")
A shape is a function of points (n, 3). surface() evaluates only near the skin and lays one vertex per crossed cell (surface nets)."""
import numpy as np
from scipy.spatial import cKDTree
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def ss(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def smin(a, b, k):
    """Union with a fillet of about k."""
    h = np.clip(k - np.abs(a - b), 0, None) / k
    return np.minimum(a, b) - h * h * h * k / 6


def smax(a, b, k):
    return -smin(-a, -b, k)


def cut(a, b, k):
    """a without b, edge rounded by k."""
    return smax(a, -b, k)


def ball(p, c, r):
    return np.linalg.norm(p - c, axis=1) - r


def square(a):
    """first two rows made unit and square to each other, third by cross product (sign kept)"""
    a = np.asarray(a, float); x = unit(a[0]); y = unit(a[1] - (a[1] @ x) * x); z = np.cross(x, y); return np.stack([x, y, z])


def egg(p, c, r, axes=None):
    """Ellipsoid with half axes r along the rows of axes."""
    q = p - np.asarray(c, float)
    if axes is not None:
        q = q @ square(axes).T
    r = np.asarray(r, float)
    k0 = np.linalg.norm(q / r, axis=1)
    k1 = np.linalg.norm(q / r ** 2, axis=1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)


def cone(p, a, b, ra, rb):
    """Capsule from a to b with two radii."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    t = np.clip((p - a) @ d / (d @ d), 0, 1)
    return np.linalg.norm(p - a - t[:, None] * d, axis=1) - (ra + (rb - ra) * t)


def spline(pts, n):
    """Catmull-Rom through pts (any width), n samples evenly spaced along the first three columns."""
    p = np.asarray(pts, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[1:-1, :3], axis=0), axis=1))]
    x = np.linspace(0, d[-1], n)
    i = np.clip(np.searchsorted(d, x, 'right') - 1, 0, len(d) - 2)
    t = ((x - d[i]) / (d[i + 1] - d[i]))[:, None]
    a, b, c, e = p[i], p[i + 1], p[i + 2], p[i + 3]
    return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3)


class Tube:
    """A tube along a curve with a cross-section that changes: rows (x, y, z, half width, up radius, down radius[, power]).
    'up' is the given direction made square to the curve; width runs across. Ends are round."""
    def __init__(s, rows, up, n=140, power=2.):
        r = np.asarray(rows, float)
        if r.shape[1] == 6:
            r = np.c_[r, np.full(len(r), power)]
        q = spline(r, n)
        s.c, s.w, s.u, s.d, s.p = q[:, :3], q[:, 3], q[:, 4], q[:, 5], q[:, 6]
        t = unit(np.gradient(s.c, axis=0))
        up = np.broadcast_to(np.asarray(up, float), t.shape)
        s.t = t
        s.n = unit(up - (up * t).sum(1)[:, None] * t)
        s.b = np.cross(s.t, s.n)
        s.k = cKDTree(s.c)
        s.step = np.linalg.norm(np.diff(s.c, axis=0), axis=1).mean()

    def frame(s, p):
        i = s.k.query(p)[1]
        q = p - s.c[i]
        a = np.clip((q * s.t[i]).sum(1) / s.step, -1, 1)
        j = np.clip(i + np.where(a >= 0, 1, -1), 0, len(s.c) - 1)
        w = np.abs(a)
        w = np.where(j == i, 0, w)[:, None]
        mix = lambda v: v[i] * (1 - w if v.ndim > 1 else 1 - w[:, 0]) + v[j] * (w if v.ndim > 1 else w[:, 0])
        return i, w[:, 0], mix

    def __call__(s, p):
        i, w, mix = s.frame(p)
        q = p - mix(s.c)
        t, n, b = unit(mix(s.t)), unit(mix(s.n)), unit(mix(s.b))
        x, y, z = (q * b).sum(1), (q * n).sum(1), (q * t).sum(1)
        hw, hu, hd, pw = mix(s.w), mix(s.u), mix(s.d), mix(s.p)
        hh = np.where(y >= 0, hu, hd)
        e = np.minimum(hw, hh)
        r = ((np.abs(x) / hw) ** pw + (np.abs(y) / hh) ** pw + (np.abs(z) / e) ** pw + 1e-12) ** (1 / pw)
        g = np.sqrt((x / hw ** 2) ** 2 + (y / hh ** 2) ** 2 + (z / e ** 2) ** 2) / np.maximum(np.sqrt((x / hw) ** 2 + (y / hh) ** 2 + (z / e) ** 2), 1e-9)
        return (r - 1) / np.maximum(g, 1e-9) * np.minimum(1, .35 + .65 * r) if False else (r - 1) / np.maximum(g, 1 / np.maximum(hw, hh))

    def param(s, p):
        """Share along the curve and angle round it (0 = up, positive to the b side)."""
        i, w, mix = s.frame(p)
        q = p - mix(s.c)
        return (i + 0.) / (len(s.c) - 1), np.arctan2((q * mix(s.b)).sum(1), (q * mix(s.n)).sum(1))


def local(f, p, lo, hi, margin=.07, far=.06):
    """f evaluated only inside a box (grown by margin); elsewhere a safe distance"""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); g = np.linalg.norm(np.maximum(np.maximum(lo - p, p - hi), 0), axis=1); o = np.maximum(g, far); i = np.nonzero(g < margin)[0]
    if len(i): o[i] = f(p[i])
    return o


_F = None
def _ev(x): return _F(x)
def pev(f, p, n=5):
    """f in n processes side by side (fork)"""
    global _F
    if len(p) < 60000: return f(p)
    import multiprocessing as mp
    _F = f; b = np.array_split(p, max(n, len(p) // 150000 + 1))
    with mp.get_context('fork').Pool(n) as q: r = q.map(_ev, b, 1)
    return np.concatenate(r)


def surface(f, lo, hi, h, sym=False, coarse=6, slack=1.9, verbose=''):
    """Quad mesh of f = 0 inside the box. h: edge length. sym: f is even in x; the lattice then has a plane at x = 0 and the mesh is exactly mirror-symmetric."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    if sym:
        lo[0] = 0.
    H = h * coarse
    n = np.ceil((hi - lo) / H).astype(int)
    if sym:
        base = lo - [0, 0, 0]
    else:
        base = lo
    g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3)
    c = base + (g + .5) * H
    d = pev(f, c)
    g = g[np.abs(d) < H * slack * .87]
    o = np.stack(np.meshgrid(*[np.arange(coarse)] * 3, indexing='ij'), -1).reshape(-1, 3)
    cells = (g[:, None] * coarse + o).reshape(-1, 3)
    N = n * coarse + 3
    key = lambda q: ((q[..., 0] + 1) * N[1] + q[..., 1] + 1) * N[2] + q[..., 2] + 1
    cor = np.stack(np.meshgrid([0, 1], [0, 1], [0, 1], indexing='ij'), -1).reshape(-1, 3)
    ck = key(cells[:, None] + cor)
    uk, inv = np.unique(ck, return_inverse=True)
    inv = inv.reshape(-1, 8)
    q = np.stack([uk // (N[1] * N[2]) - 1, uk // N[2] % N[1] - 1, uk % N[2] - 1], 1)
    P = base + q * h
    v = pev(f, P)
    v = np.where(np.abs(v) < 1e-9, 1e-9, v)
    cv = v[inv]
    on = (cv < 0).any(1) & (cv > 0).any(1)
    cells, inv, cv = cells[on], inv[on], cv[on]
    E = [(a, b) for a in range(8) for b in range(a + 1, 8) if np.abs(cor[a] - cor[b]).sum() == 1]
    acc, cnt = np.zeros((len(cells), 3)), np.zeros(len(cells))
    for a, b in E:
        va, vb = cv[:, a], cv[:, b]
        m = (va < 0) != (vb < 0)
        t = va[m] / (va[m] - vb[m])
        acc[m] += cor[a] + (cor[b] - cor[a]) * t[:, None]
        cnt[m] += 1
    V = base + (cells + acc / cnt[:, None]) * h
    ids = key(cells)
    order = np.argsort(ids)
    ids_s = ids[order]
    def look(c):
        k = key(c)
        j = np.clip(np.searchsorted(ids_s, k), 0, len(ids_s) - 1)
        return np.where(ids_s[j] == k, order[j], -1)
    F = []
    for ax in range(3):                                    # an edge along ax from corner (0,0,0) is shared by four cells
        a = cv[:, 0]
        b = cv[:, [4, 2, 1][ax]]
        m = np.nonzero((a < 0) != (b < 0))[0]
        u, w = np.eye(3, dtype=int)[(ax + 1) % 3], np.eye(3, dtype=int)[(ax + 2) % 3]
        c = cells[m]
        q4 = np.stack([look(c), look(c - u), look(c - u - w), look(c - w)], 1)
        ok = (q4 >= 0).all(1)
        fl = a[m] < 0
        q4 = np.where(fl[:, None], q4, q4[:, ::-1])
        F.append(q4[ok])
    F = np.vstack(F)
    if sym:                                                # the lattice has a plane at x = 0: snap the first layer of cells to a seam and mirror
        n0 = len(V)
        A = np.nonzero(cv[:, 0] * 0 + cells[:, 0] == 0)[0]
        # vertices of cells touching x = 0 are joined to their mirror images over the edges lying in the plane
        M = V * [-1, 1, 1]
        V2 = np.vstack([V, M])
        Fm = F[:, ::-1] + n0
        c = cells[A]
        inA = np.full(n0, -1)
        extra = []
        for ax in (1, 2):
            a = cv[A, 0]
            b = cv[A, [4, 2, 1][ax]]
            m = np.nonzero((a < 0) != (b < 0))[0]
            w = np.eye(3, dtype=int)[3 - ax]
            i0, i1 = A[m], look(c[m] - w)
            ok = i1 >= 0
            i0, i1, neg = i0[ok], i1[ok], (a[m] < 0)[ok]
            q4 = np.stack([i0, i0 + n0, i1 + n0, i1], 1)
            if ax == 1:                                    # x-z ring
                q4 = np.where(neg[:, None], q4[:, ::-1], q4)
            else:
                q4 = np.where(neg[:, None], q4, q4[:, ::-1])
            extra.append(q4)
        V, F = V2, np.vstack([F, Fm] + extra)
    if verbose:
        print(verbose, len(V), 'points', len(F), 'quads', flush=True)
    return V, F


def relax(V, F, it=2, w=.5):
    """Taubin smoothing: takes the lattice steps off without shrinking."""
    E = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1), axis=0)
    n = np.bincount(E.ravel(), minlength=len(V))[:, None]
    from scipy.sparse import coo_matrix
    A = coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(len(V),) * 2).tocsr()
    for _ in range(it):
        for k in (w, -w * 1.04):
            V = V + k * (A @ V / np.maximum(n, 1) - V)
    return V
