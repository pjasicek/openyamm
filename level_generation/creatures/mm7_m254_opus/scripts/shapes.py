"""Muscles as solids. A limb is a union of swept ellipses round its axis, the trunk and the shoulder caps are unions of ellipsoids; a soft maximum joins them, so that every belly keeps its own round face and a crisp groove runs between two of them."""
from nb import *
from scipy.interpolate import PchipInterpolator
class Muscle:
    """keys: (s along the axis, angle in degrees, distance of the centre, half thickness outwards, half width round the limb)"""
    def __init__(s, *keys): k = np.array(keys, float); s.a, s.b = k[0, 0], k[-1, 0]; s.f = PchipInterpolator(k[:, 0], k[:, 1:])
    def r(s, th, x, core=0.):
        a, c, wr, wt = s.f(np.clip(x, s.a, s.b)).T; d = th - np.radians(a); d = (d + np.pi) % TAU - np.pi; cs, sn = np.cos(d), np.sin(d); wr, wt = np.maximum(wr, 1e-4), np.maximum(wt, 1e-4); A = cs ** 2 / wr ** 2 + sn ** 2 / wt ** 2; B = c * cs / wr ** 2; C = c ** 2 / wr ** 2 - 1; q = B ** 2 - A * C
        o = np.where(q > 0, (B + np.sqrt(np.maximum(q, 0))) / A, -1.); e = min(.070, .4 * (s.b - s.a)); f = ss(s.a, s.a + e, x) * ss(s.b, s.b - e, x); return np.where((o > 0) & (f > 0), core + (o - core) * f, 0) if np.ndim(core) else o
def soft(R, k):
    """soft maximum of the rows of R"""
    m = R.max(0); return m + k * np.log(np.exp(np.clip((R - m) / k, -40, 0)).sum(0))
class Limb:
    """core: (s, half thickness front to back, half width) of the bone and tendons under the muscles"""
    def __init__(s, frame, core, muscles, k=.0030): s.o, s.R = frame; c = np.array(core, float); s.core = PchipInterpolator(c[:, 0], c[:, 1:], extrapolate=True); s.m = muscles; s.k = k; s.c0, s.c1 = c[0, 0], c[-1, 0]
    def r(s, th, x):
        th, x = np.broadcast_arrays(np.asarray(th, float), np.asarray(x, float)); sh = th.shape; th, x = th.ravel(), x.ravel(); a, b = s.core(np.clip(x, s.c0, s.c1)).T; c_ = 1 / np.sqrt((np.cos(th) / a) ** 2 + (np.sin(th) / b) ** 2); R = [c_] + [m.r(th, x, c_ - .002) for m in s.m]; return soft(np.array(R), s.k).reshape(sh)
    def p(s, th, x, r): th, x, r = np.broadcast_arrays(np.asarray(th, float), np.asarray(x, float), np.asarray(r, float)); return s.o + x[..., None] * s.R[:, 0] + (r * np.cos(th))[..., None] * s.R[:, 1] + (r * np.sin(th))[..., None] * s.R[:, 2]
    def skin(s, th, x): return s.p(th, x, s.r(th, x))
def euler(rx=0, ry=0, rz=0):
    x, y, z = np.radians([rx, ry, rz]); c, n = np.cos, np.sin; X = np.array([[1, 0, 0], [0, c(x), -n(x)], [0, n(x), c(x)]]); Y = np.array([[c(y), 0, n(y)], [0, 1, 0], [-n(y), 0, c(y)]]); Z = np.array([[c(z), -n(z), 0], [n(z), c(z), 0], [0, 0, 1]]); return Z @ Y @ X
class Ell:
    """ellipsoid: centre, half axes, turn (degrees about x, y, z)"""
    def __init__(s, c, r, turn=(0, 0, 0), R=None): s.c, s.r = np.array(c, float), np.array(r, float); s.R = euler(*turn) if R is None else R
    def hit(s, o, d):
        q = (o - s.c) @ s.R / s.r; u = d @ s.R / s.r; A = (u * u).sum(-1); B = (q * u).sum(-1); C = (q * q).sum(-1) - 1; D = B * B - A * C; return np.where(D > 0, (-B + np.sqrt(np.maximum(D, 0))) / A, 0.)
def union(E, o, d, k): return soft(np.array([np.maximum(e.hit(o, d), 0) for e in E]), k)
def grid(v, wrap=True, flip=False):
    """(rings, columns, 3) points to vertices and quads"""
    n, m = v.shape[:2]; f = [];
    for i in range(n - 1):
        for j in range(m if wrap else m - 1): a, b = i * m + j, i * m + (j + 1) % m; f.append((a, b, b + m, a + m) if not flip else (a, a + m, b + m, b))
    return v.reshape(-1, 3), np.array(f)
def join(*pp):
    V, F, M, o = [], [], [], 0
    for v, f, m in pp: f = pad(f).copy(); f[f >= 0] += o; V.append(v); F.append(f); M.append(np.full(len(f), m) if isinstance(m, str) else np.asarray(m)); o += len(v)
    return np.vstack(V), np.vstack(F), np.concatenate([np.asarray(m, 'U12') for m in M])
def mirror(v, f): return np.asarray(v) * [-1, 1, 1], flip(f)
def outward(v, f, c=None): return flip(f) if volume(v, f, c) < 0 else pad(f)
def weld(v, f, m, eps=1e-6):
    k = np.round(np.asarray(v) / eps).astype('i8'); _, i, j = np.unique(k, axis=0, return_index=True, return_inverse=True); j = j.ravel(); f = pad(f); g = np.where(f >= 0, j[np.maximum(f, 0)], -1); v = v[i]; t, src = tris(g); ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2]); return v, np.c_[t[ok], np.full(ok.sum(), -1)], np.asarray(m)[src[ok]]
