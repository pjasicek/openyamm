"""The hood: tall and narrow, rising to a soft point, the crown sloping forwards, the opening cut in one nearly straight line, gathered at the neck. Sheet coordinates: p from the collar's lower
edge (-.14) over the neck (0) to the ridge (1), q from the left rim (0) round the back (.5) to the right rim (1). In the side view the sheet is ruled between the neck ring and the ridge (so the rim is
straight); the width comes from the depth under the ridge. drape_hood.py keeps it off head and hair."""
import numpy as np
from clothlib import J, NZ, ring, P
def cr(pts, t):
    """Catmull-Rom by chord length, t in 0..1."""
    p = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; d /= d[-1]; q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = np.asarray(t, float); i = np.clip(np.searchsorted(d, t, 'right') - 1, 0, len(d) - 2); f = ((t - d[i]) / (d[i + 1] - d[i]))[..., None]; a, b, c, e = q[i], q[i + 1], q[i + 2], q[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - e) * f ** 2 + (3 * b - a - 3 * c + e) * f ** 3)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
RIDGE = np.array([(-.188, .243), (-.152, .270), (-.102, .296), (-.047, .315), (.010, .322), (.058, .312), (.098, .284), (.116, .244)])      # (y, z over the neck), from the brim's tip to the back corner
DEEP = np.array([[0, 0], [.010, .025], [.030, .056], [.060, .084], [.100, .106], [.150, .114], [.200, .120], [.250, .119], [.290, .111], [.33, .104]])      # depth under the ridge -> half width
def neck(q): a = np.pi * np.asarray(q) - np.pi / 2; b = (np.sin(a) + 1) / 2; return np.stack([.110 * np.cos(a), -.013 + .097 * np.sin(a), NZ - .004 + .016 * b + .008 * np.cos(a)], -1)
# creases: (sides, points (h, t) with h from the rim 0 to the back seam 1, half width, height); a groove with a roll above it
CREASE = [((1,), [(.66, .56), (.50, .42), (.30, .22), (.14, .06)], .040, -.0100), ((1,), [(.86, .40), (.66, .24), (.46, .10)], .034, -.0070), ((-1,), [(.58, .50), (.44, .34), (.24, .16), (.12, .05)], .038, -.0095), ((-1,), [(.90, .46), (.74, .28), (.56, .08)], .036, -.0080),
          ((1,), [(.70, .92), (.64, .78), (.66, .66)], .034, -.0050), ((-1,), [(.52, .93), (.50, .80), (.56, .70)], .032, -.0045), ((1, -1), [(1.0, .11), (.80, .10), (.62, .055)], .040, -.0030)]
def crease(h, t, k):
    o = np.zeros(h.shape)
    for sides, pts, w, amp in CREASE:
        c = cr(np.array(pts), np.linspace(0, 1, 40)); d = np.sqrt((((h[..., None] - c[:, 0]) * 1.05) ** 2 + (t[..., None] - c[:, 1]) ** 2)); i = d.argmin(-1); r = np.take_along_axis(d, i[..., None], -1)[..., 0]; up = np.sign(t - c[i, 1] + .6 * (h - c[i, 0])); f = np.sin(np.pi * np.clip((i + 3) / 45, 0, 1)) ** .6; o += np.isin(k, sides) * amp * f * (np.exp(-(r / w) ** 2) - .75 * np.exp(-((r - 1.7 * w) / (1.0 * w)) ** 2) * (up > 0))
    return o
def shape(p, q):
    """p, q: arrays of the same shape."""
    p, q = np.broadcast_arrays(np.asarray(p, float), np.asarray(q, float)); k = np.where(q <= .5, 1, -1); h = np.where(q <= .5, q, 1 - q) * 2; t = np.clip(p, 0, 1); a = np.pi * h - np.pi / 2; s = (np.sin(a) + 1) / 2; n0 = neck(h); top = cr(RIDGE, s)
    y = n0[..., 1] * (1 - t) + top[..., 0] * t; z = (n0[..., 2] - NZ) * (1 - t) + top[..., 1] * t; bag = ss(.45, 1, h) * (np.exp(-((t - .27) / .15) ** 2) * .013 + np.exp(-((t - .60) / .2) ** 2) * .006); y = y + bag; z = z - .3 * bag; y = y + .007 * np.sin(np.pi * t) * (1 - h) ** 4      # cloth sags into a bag over the neck's gathers
    deep = np.interp(np.interp(y, RIDGE[:, 0], RIDGE[:, 1]) - z, DEEP[:, 0], DEEP[:, 1]); ca = np.clip(np.cos(a), 0, 1); rim = .80; g = np.where(a > 0, ca ** .80, 1 - (1 - rim) * (1 - ca)); w0 = ss(0, .16, t); w0 = w0 + (np.sqrt(np.clip(t / .15, 0, 1)) * (1 - .35 * np.clip(t / .15, 0, 1) * (1 - np.clip(t / .15, 0, 1))) - w0) * (1 - h) ** 5; x = (.110 * ca) * (1 - w0) + deep * g * w0; x = np.where(p >= 1, 0, x)
    X = np.stack([x, y, z + NZ], -1); o = np.stack([ca, np.sin(a) * .95, 0 * a], -1); free = ss(0, .09, h) * ss(1, .90, t); gather = 0.0062 * np.sin(2 * np.pi * (h * 3.7 + .8 * k * .3 + .5 * t) + 1.3 * np.sin(5 * h + k)) * np.exp(-((t - .07) / .12) ** 2) * ss(.12, .35, h); X = X + o * ((crease(h, t, k) * free * np.where(t < .05, t / .05, 1) + gather)[..., None])
    m = np.clip(-p / .14, 0, 1); X = X + (m[..., None] * np.stack([np.cos(a), np.sin(a), 0 * a], -1)) * (.020 - .004 * np.sin(a))[..., None] + np.stack([0 * m, 0 * m, -.028 * m - (.013 - .003 * np.sin(a)) * m * m], -1); X[..., 0] = np.maximum(X[..., 0], 0) * k; return X
