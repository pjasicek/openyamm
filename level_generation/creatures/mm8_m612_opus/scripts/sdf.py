"""Signed distances of round cones, smooth unions and surface nets (quads) in numpy."""
from geo import *
def cone(p, a, b, ra, rb, flat=None):
    """distance to a segment with a radius that runs from ra to rb (good enough near the surface); flat=(axis, factor): squeezed along an axis"""
    a, b = np.asarray(a, float), np.asarray(b, float); q = p - a; d = b - a; t = np.clip((q @ d) / (d @ d), 0, 1); e = q - t[..., None] * d
    if flat is not None: n = un(flat[0]); e = e + ((1 / flat[1] - 1) * (e @ n))[..., None] * n
    return np.linalg.norm(e, axis=-1) - (ra + (rb - ra) * t)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k / 4
def smax(a, b, k): return -smin(-a, -b, k)
def nets(fn, lo, hi, h, chunk=2000000):
    """surface nets of fn(points)<0 inside; returns vertices, quads (outward)"""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); n = np.ceil((hi - lo) / h).astype(int) + 1; ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); D_ = np.concatenate([fn(G[i:i + chunk]) for i in range(0, len(G), chunk)]).reshape(n); I = D_ < 0
    c = np.zeros(n - 1); w = np.zeros(tuple(n - 1) + (3,)); cs = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)]; sl = lambda o: tuple(slice(o[i], n[i] - 1 + o[i]) for i in range(3))
    for i, a in enumerate(cs):
        for k in range(3):
            if a[k]: continue
            b = tuple(a[j] + (j == k) for j in range(3)); da, db = D_[sl(a)], D_[sl(b)]; x = (da < 0) != (db < 0); t = np.where(x, da / np.where(x, da - db, 1), 0); c += x; w += x[..., None] * (np.array(a) + t[..., None] * np.eye(3)[k])
    act = c > 0; idx = np.full(n - 1, -1); idx[act] = np.arange(act.sum()); cell = np.stack(np.nonzero(act), 1); v = lo + h * (cell + w[act] / c[act][:, None]); F = []
    for k in range(3):
        i, j = (k + 1) % 3, (k + 2) % 3; s0 = [slice(None)] * 3; s1 = [slice(None)] * 3; s0[k] = slice(0, -1); s1[k] = slice(1, None); x = I[tuple(s0)] != I[tuple(s1)]; e = np.stack(np.nonzero(x), 1); e = e[(e[:, i] > 0) & (e[:, j] > 0) & (e[:, i] < n[i] - 1) & (e[:, j] < n[j] - 1)]; ei, ej = np.eye(3, dtype=int)[i], np.eye(3, dtype=int)[j]; q = np.stack([idx[tuple((e - o).T)] for o in (ei * 0, ei, ei + ej, ej)], 1); ins = I[tuple(e.T)]; q[~ins] = q[~ins][:, ::-1]; F.append(q)
    F = np.vstack(F); return v, F[(F >= 0).all(1)]
