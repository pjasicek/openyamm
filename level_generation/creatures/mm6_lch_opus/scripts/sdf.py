"""Sculpting with signed distances (metres) : primitives, smooth blends, noise, surface-nets meshing. Plain numpy.
Field(lo, hi, h) holds the grid; add/cut/both take a primitive and a blend radius k. Every primitive only touches its own box."""
import math
import numpy as np
F4 = np.float32
def v3(p): return np.asarray(p, float)
class Prim:
    def __init__(s, lo, hi, fn): s.lo, s.hi, s.fn = v3(lo), v3(hi), fn
def ball(c, r): c = v3(c); return Prim(c - r, c + r, lambda x, y, z: np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) - r)
def euler(rx=0, ry=0, rz=0):
    a, b, c = (math.radians(t) for t in (rx, ry, rz)); X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); return Z @ Y @ X
def ell(c, r, rot=None):
    """Ellipsoid (good approximation near the surface); rot: matrix or (rx, ry, rz) degrees."""
    c, r = v3(c), v3(np.broadcast_to(r, 3)); M = np.eye(3) if rot is None else (euler(*rot) if np.ndim(rot) == 1 else np.asarray(rot)); m = r.max()
    def fn(x, y, z):
        x, y, z = x - c[0], y - c[1], z - c[2]; q = [M[0, i] * x + M[1, i] * y + M[2, i] * z for i in range(3)]
        k0 = np.sqrt(sum((q[i] / r[i]) ** 2 for i in range(3))); k1 = np.sqrt(sum((q[i] / r[i] ** 2) ** 2 for i in range(3))); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
    return Prim(c - m, c + m, fn)
def box(c, h, rot=None, r=0.0):
    c, h = v3(c), v3(h) - r; M = np.eye(3) if rot is None else (euler(*rot) if np.ndim(rot) == 1 else np.asarray(rot)); m = np.linalg.norm(h) + r
    def fn(x, y, z):
        x, y, z = x - c[0], y - c[1], z - c[2]; q = [np.abs(M[0, i] * x + M[1, i] * y + M[2, i] * z) - h[i] for i in range(3)]
        return np.sqrt(sum(np.maximum(t, 0) ** 2 for t in q)) + np.minimum(np.maximum(q[0], np.maximum(q[1], q[2])), 0) - r
    return Prim(c - m, c + m, fn)
def spline(pts, n):
    p = np.asarray(pts, float)
    if len(p) < 3: return np.array([p[0] + (p[-1] - p[0]) * t for t in np.linspace(0, 1, n)])
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[1:-1, :3], axis=0), axis=1))]; out = []
    for x in np.linspace(0, d[-1], n):
        i = min(np.searchsorted(d, x, 'right') - 1, len(d) - 2); t = (x - d[i]) / (d[i + 1] - d[i]); a, b, c, e = p[i:i + 4]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return np.array(out)
def tube(pts, r, n=0, flat=None):
    """Chain of round cones through pts (N,3) with radii r; n: resample by a spline. flat=(axis, factor): cross-section squeezed along a world axis."""
    q = np.c_[np.asarray(pts, float), np.broadcast_to(np.asarray(r, float), len(pts))]; q = spline(q, n) if n else q; A = q[:, :3]; R = q[:, 3]; m = R.max(); ax = None if flat is None else v3(flat[0]) / np.linalg.norm(flat[0]); fk = 1 if flat is None else 1 / flat[1]
    if ax is not None: S = np.eye(3) + (fk - 1) * np.outer(ax, ax); B = A @ S.T
    else: B = A
    def fn(x, y, z):
        if ax is not None: X = [S[i, 0] * x + S[i, 1] * y + S[i, 2] * z for i in range(3)]
        else: X = [x, y, z]
        best = None
        for i in range(len(B) - 1):
            a, b = B[i], B[i + 1]; ab = b - a; l2 = ab @ ab + 1e-12; t = np.clip(((X[0] - a[0]) * ab[0] + (X[1] - a[1]) * ab[1] + (X[2] - a[2]) * ab[2]) / l2, 0, 1)
            d = np.sqrt(sum((X[j] - a[j] - ab[j] * t) ** 2 for j in range(3))) - (R[i] + (R[i + 1] - R[i]) * t); best = d if best is None else np.minimum(best, d)
        return best
    return Prim(A.min(0) - m, A.max(0) + m, fn)
def half(n, d): n = v3(n) / np.linalg.norm(n); return Prim((-9,) * 3, (9,) * 3, lambda x, y, z: n[0] * x + n[1] * y + n[2] * z - d)      # solid where n.p < d
def func(lo, hi, fn): return Prim(lo, hi, fn)
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
class Field:
    def __init__(s, lo, hi, h):
        s.lo, s.h = v3(lo), h; s.n = np.ceil((v3(hi) - s.lo) / h).astype(int) + 1; s.ax = [(s.lo[i] + np.arange(s.n[i]) * h).astype(F4) for i in range(3)]; s.d = np.full(s.n, .05, F4)
    def sl(s, p, m):
        a = np.clip(np.floor((p.lo - m - s.lo) / s.h).astype(int), 0, s.n); b = np.clip(np.ceil((p.hi + m - s.lo) / s.h).astype(int) + 1, 0, s.n); return tuple(slice(a[i], b[i]) for i in range(3))
    def ev(s, p, m):
        q = s.sl(p, m); x, y, z = s.ax[0][q[0]][:, None, None], s.ax[1][q[1]][None, :, None], s.ax[2][q[2]][None, None, :]; return q, np.broadcast_to(p.fn(x, y, z), s.d[q].shape).astype(F4)
    def add(s, *ps, k=0.0):
        for p in ps: q, e = s.ev(p, max(1.6 * k, .012) + 4 * s.h); s.d[q] = smin(s.d[q], e, k)
        return s
    def cut(s, *ps, k=0.0):
        for p in ps: q, e = s.ev(p, max(1.6 * k, .006) + 4 * s.h); s.d[q] = -smin(-s.d[q], e, k)
        return s
    def groove(s, p, depth, k=0.0):
        """Presses the surface in by `depth` where the primitive is (smooth over k)."""
        q, e = s.ev(p, k + 2 * s.h); t = np.clip(1 - np.maximum(e, 0) / max(k, 1e-6), 0, 1); s.d[q] += depth * t * t * (3 - 2 * t); return s
    def both(s, p, k=0.0): q, e = s.ev(p, 9); s.d[q] = -smin(-s.d[q], -e, k); return s
    def merge(s, o, k=0.0): s.d = smin(s.d, o.d, k); return s
    def noise(s, amp, size, seed, where=None):
        """Smooth random relief: amp metres, size = wavelength."""
        n = lattice(s.ax, size, seed) * amp; s.d += n if where is None else n * where; return s
    def shell(s, t): s.d = np.maximum(s.d, -(s.d + t)); return s
    def mesh(s): return nets(np.pad(s.d, 1, constant_values=.05), s.lo - s.h, s.h)
def nets(d, lo, h):
    """Surface nets: one vertex per crossed cell, quads across crossed grid edges. Returns vertices, quads (n,4), outward winding."""
    b = d < 0; c = np.zeros(np.array(d.shape) - 1, np.int8)
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1): c += b[x:b.shape[0] - 1 + x, y:b.shape[1] - 1 + y, z:b.shape[2] - 1 + z]
    I = np.argwhere((c > 0) & (c < 8)); ix = np.full(c.shape, -1, np.int32); ix[tuple(I.T)] = np.arange(len(I)); S = np.zeros((len(I), 3)); N = np.zeros(len(I)); D = [d[I[:, 0] + x, I[:, 1] + y, I[:, 2] + z] for x in (0, 1) for y in (0, 1) for z in (0, 1)]
    for a in range(8):
        for k in range(3):
            if a >> (2 - k) & 1: continue
            e = a | 1 << (2 - k); u, w = D[a], D[e]; m = (u < 0) != (w < 0); t = np.where(m, u / np.where(m, u - w, 1), 0); q = np.array([a >> 2 & 1, a >> 1 & 1, a & 1], float); v = np.tile(q, (len(I), 1)); v[:, k] = t; S[m] += v[m]; N += m
    V = (I + S / N[:, None]) * h + lo; Q = []
    for k in range(3):
        o = [slice(None)] * 3; p = list(o); o[k] = slice(None, -1); p[k] = slice(1, None); u, w = b[tuple(o)], b[tuple(p)]; E = np.argwhere(u != w); i1, i2 = (k + 1) % 3, (k + 2) % 3; E = E[(E[:, i1] > 0) & (E[:, i2] > 0) & (E[:, i1] < d.shape[i1] - 1) & (E[:, i2] < d.shape[i2] - 1)]; r = []
        for a1, a2 in ((-1, -1), (0, -1), (0, 0), (-1, 0)): t = E.copy(); t[:, i1] += a1; t[:, i2] += a2; r.append(ix[tuple(t.T)])
        r = np.stack(r, 1); inn = u[tuple(E.T)]; r[~inn] = r[~inn][:, ::-1]; Q.append(r)
    return V, np.concatenate(Q)
def lattice(ax, size, seed):
    rng = np.random.default_rng(seed); g = [a / size for a in ax]; i0 = [np.floor(a).astype(int) for a in g]; off = [i.min() for i in i0]; L = rng.uniform(-1, 1, [i.max() - i.min() + 2 for i in i0]).astype(F4); out = 0; fr = []
    for a, i in zip(g, i0): t = (a - i).astype(F4); fr.append(t * t * (3 - 2 * t))
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): w = (fr[0] if a else 1 - fr[0])[:, None, None] * (fr[1] if b else 1 - fr[1])[None, :, None] * (fr[2] if c else 1 - fr[2])[None, None, :]; out = out + w * L[np.ix_(i0[0] - off[0] + a, i0[1] - off[1] + b, i0[2] - off[2] + c)]
    return out
