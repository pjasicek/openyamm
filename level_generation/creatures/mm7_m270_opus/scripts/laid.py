"""Game-mesh bones laid by hand: few-sided lofts along the same lines and radii as the sculpted bones, no reduction, so no splinters."""
import numpy as np
from sdf import spline
un = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
def loft(pts, r, k=5, up=(0, 0, 1), n=0, caps=(.6, .6), turn=0.):
    """pts (N,3), r: N radii or (N,2) (along up, across it); k sides; n: spline resample; caps: how far the closing point stands out (None = open)."""
    p = np.asarray(pts, float); r = np.asarray(r, float); r = np.stack([r, r], 1) if r.ndim == 1 else r; q = np.c_[p, r]; q = spline(q, n) if n else q; p, r = q[:, :3], q[:, 3:]; N = len(p); t = np.gradient(p, axis=0); a = 2 * np.pi * (np.arange(k) + .5) / k + turn; g = 1.05 / np.cos(np.pi / k) ** .5; V = []
    for i in range(N): d = un(t[i]); u = un(np.asarray(up, float) - d * (np.asarray(up, float) @ d)); w = np.cross(d, u); V.append(p[i] + np.outer(np.cos(a) * r[i, 0] * g, u) + np.outer(np.sin(a) * r[i, 1] * g, w))
    V = np.concatenate(V); F = []
    for i in range(N - 1):
        for j in range(k): b = (j + 1) % k; A, B, C, D = i * k + j, i * k + b, (i + 1) * k + b, (i + 1) * k + j; F += [(A, B, C), (A, C, D)]
    for e, c in ((0, caps[0]), (N - 1, caps[1])):
        if c is None: continue
        d = un(t[e]) * (-1 if e == 0 else 1); V = np.vstack([V, p[e] + d * r[e].mean() * c]); o = len(V) - 1; F += [((e * k + (j + 1) % k), e * k + j, o) if e == 0 else (e * k + j, e * k + (j + 1) % k, o) for j in range(k)]
    return V, np.array(F)
def join(*vf):
    V, F, o = [], [], 0
    for v, f in vf: V.append(v); F.append(np.asarray(f) + o); o += len(v)
    return np.concatenate(V), np.concatenate(F)
