"""The ape's face: one change of form for everything on the head (skin, eyes, tusks, jaw joint), in the bind pose, millimetres. Eyes, brows and mouth go up to the rim of the helmet,
nose, lips and chin forward to one upright line with the front of the helmet, jaw angle and ear up. headform(points) -> points"""
import numpy as np
from scipy.interpolate import PchipInterpolator
A = np.array
def smooth(a, b, t): f = np.clip((t - a) / (b - a), 0, 1); return f * f * (3 - 2 * f)
def c1(rows): r = A(rows, float); r = r[np.argsort(r[:, 0])]; c = PchipInterpolator(r[:, 0], r[:, 1]); return lambda t: c(np.clip(t, r[0, 0], r[-1, 0]))
UP = c1([(1150, 0), (1200, -4), (1234, 22), (1262, 28), (1310, 32), (1361, 32), (1382, 29), (1402, 22), (1428, 12), (1470, 4), (1540, 0)])
OUT = c1([(1200, 4), (1240, 9), (1262, 14), (1285, 24), (1310, 29), (1330, 24), (1350, 18), (1362, 2), (1378, -13), (1405, -19), (1440, -4)])
CZ, HX, HZ, RIM, TOP = 264., 111., 139., 1412., 149.          # inner side of the helmet
def headform(p):
    p = A(p, float); one = p.ndim == 1; p = np.atleast_2d(p).copy(); x, y, z = p.T.copy(); u = abs(x)
    front = smooth(262, 350, z); p[:, 2] += OUT(y) * front * np.exp(-(u / 66) ** 4)
    p[:, 1] += UP(y) + 12 * smooth(330, 262, z) * smooth(1215, 1255, y) * smooth(1430, 1380, y)
    p[:, 0] *= 1 + .10 * smooth(1360, 1400, p[:, 1]) * smooth(230, 300, z) + .05 * smooth(1225, 1260, p[:, 1]) * smooth(1375, 1330, p[:, 1]) * front
    return p[0] if one else p
def underjaw(p):
    """the bottom of the jaw hangs lowest under the middle of the mouth, not only at the chin"""
    q = p.copy(); q[:, 1] -= 34 * np.exp(-((p[:, 2] - 345) / 42) ** 2) * smooth(1282, 1240, p[:, 1]) * smooth(95, 45, abs(p[:, 0])); return q
def skull(p, w):
    """what the helmet covers stays inside it"""
    k0 = 11 * np.clip((p[:, 2] - CZ) / HZ, -1, 1); k = np.clip((p[:, 1] - RIM) / TOP, 0, .985); s = np.sqrt(1 - k * k); k_ = 1 - .05 * smooth(RIM - 4, RIM + 14, p[:, 1] - k0); r = np.hypot(p[:, 0] / (HX * s), (p[:, 2] - CZ) / (HZ * s)) / k_; f = np.where(p[:, 1] > RIM + k0 - 36, np.minimum(1, 1 / np.maximum(r, 1e-6)), 1.); q = p.copy(); f = 1 + (f - 1) * w * smooth(RIM - 34, RIM - 14, p[:, 1] - k0)
    q[:, 0] *= f; q[:, 2] = CZ + (p[:, 2] - CZ) * f; q[:, 1] = np.minimum(q[:, 1], RIM + TOP * .985); return q
