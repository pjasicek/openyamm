"""Curves and filters in plain numpy: Blender on the second machine has no scipy."""
import numpy as np
class CubicSpline:
    """Not-a-knot replaced by natural ends; vector values."""
    def __init__(s, x, y):
        x = np.asarray(x, float); y = np.asarray(y, float); s.vec = y.ndim > 1; y = y.reshape(len(x), -1); n = len(x); h = np.diff(x); A = np.zeros((n, n)); r = np.zeros_like(y); A[0, 0] = A[-1, -1] = 1
        for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; r[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
        s.x, s.y, s.h, s.m = x, y, h, np.linalg.solve(A, r)
    def __call__(s, q):
        q = np.asarray(q, float); i = np.clip(np.searchsorted(s.x, q, 'right') - 1, 0, len(s.h) - 1); h = s.h[i][..., None]; a = (s.x[i + 1] - q)[..., None]; b = (q - s.x[i])[..., None]
        v = (s.m[i] * a ** 3 + s.m[i + 1] * b ** 3) / (6 * h) + (s.y[i] / h - s.m[i] * h / 6) * a + (s.y[i + 1] / h - s.m[i + 1] * h / 6) * b; return v if s.vec else v[..., 0]
class PchipInterpolator:
    def __init__(s, x, y):
        x = np.asarray(x, float); y = np.asarray(y, float); h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
        for i in range(1, len(x) - 1):
            if d[i - 1] * d[i] > 0: w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
        s.x, s.y, s.h, s.m = x, y, h, m
    def __call__(s, q):
        q = np.asarray(q, float); i = np.clip(np.searchsorted(s.x, q, 'right') - 1, 0, len(s.h) - 1); h = s.h[i]; t = (q - s.x[i]) / h; return (2 * t ** 3 - 3 * t ** 2 + 1) * s.y[i] + (t ** 3 - 2 * t ** 2 + t) * h * s.m[i] + (3 * t ** 2 - 2 * t ** 3) * s.y[i + 1] + (t ** 3 - t ** 2) * h * s.m[i + 1]
def gaussian_filter1d(a, sg, mode='wrap'): k = np.arange(-int(4 * sg + 1), int(4 * sg + 1) + 1); w = np.exp(-(k / sg) ** 2 / 2); w /= w.sum(); return sum(x * np.roll(a, i) for x, i in zip(w, k))
def maximum_filter1d(a, n, mode='wrap'): return np.max([np.roll(a, i) for i in range(-(n // 2), n // 2 + 1)], 0)
def near(A, B): return np.array([np.sqrt(((B - x) ** 2).sum(1).min()) for x in A])
