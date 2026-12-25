"""Muscles, bones and the finer lines of the face as strokes on the skin (her left side, mirrored): each stroke is a line given in a view (front, back), laid on the skin by
rays, with a height in mm (minus = groove) and a half width in mm. The same function shapes the cage (game mesh) and the finer mesh, so both agree."""
import numpy as np
import fast
from mh import *
# view, points (x, z), height mm, half width mm. f: front, b: back; 'n': the face, z measured from the eye
S = [# face: a thin arched brow, the crease over the lid; the cheek stays full
     ('n', [(.0095, .0120), (.019, .0156), (.030, .0186), (.040, .0186), (.0485, .0140)], .75, 2.6), ('n', [(.016, .0076), (.026, .0090), (.038, .0072)], -.6, 1.5),
     ('n', [(.030, -.017), (.042, -.014)], .3, 8),
     # the groove under the nose
     ('n', [(0, -.0485), (0, -.043)], -.25, 2.0),
     # neck, collar bones, shoulder
     ('f', [(.014, 1.318), (.028, 1.350), (.043, 1.395)], 1.6, 6), ('f', [(.020, 1.312), (.060, 1.317), (.110, 1.328)], 2.4, 6), ('f', [(.034, 1.330), (.070, 1.332)], -1.6, 7), ('f', [(0, 1.300), (0, 1.294)], -2.0, 7),
     # the bare strip of the waist: a trained belly, no more
     ('f', [(0, 1.110), (0, 1.050), (0, .990)], -1.6, 7.5), ('f', [(.050, 1.110), (.054, 1.050), (.046, .990)], -2.0, 9), ('f', [(.085, 1.050), (.095, 1.010)], 1.6, 13), ('b', [(0, 1.120), (0, 1.050), (0, .990)], -2.4, 10), ('b', [(.030, 1.110), (.032, 1.050), (.030, 1.000)], 2.2, 13),
     # upper arm and elbow, thigh and knee
     ('f', [(.205, 1.232), (.232, 1.202), (.258, 1.170)], 2.4, 12), ('f', [(.190, 1.215), (.222, 1.175)], -1.4, 6), ('b', [(.215, 1.215), (.248, 1.175)], 2.0, 12), ('b', [(.318, 1.112), (.326, 1.100)], 2.2, 7),
     ('f', [(.108, .800), (.120, .700), (.128, .590)], 2.4, 20), ('f', [(.105, .570), (.112, .530), (.122, .505)], 2.8, 13), ('f', [(.160, .600), (.156, .545), (.152, .510)], 2.2, 13), ('f', [(.137, .490), (.138, .466)], 2.8, 10), ('f', [(.116, .478), (.118, .455)], -2.2, 7), ('f', [(.158, .478), (.158, .455)], -2.2, 7),
     ('b', [(.112, .700), (.120, .580)], 2.0, 16), ('b', [(.150, .700), (.152, .590)], 2.0, 16), ('b', [(.137, .490), (.140, .450)], -2.4, 10)]
def lay(V, f, arm, EZ):
    """Strokes as dense lines on the skin V."""
    o = []
    for vw, p, h, w in S:
        p = np.array(p, float) + ([0, EZ] if vw == 'n' else [0, 0]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(s[-1] / .003) + 1); q = np.c_[np.interp(np.linspace(0, s[-1], n), s, p[:, 0]), np.interp(np.linspace(0, s[-1], n), s, p[:, 1])]; z0 = 0 * q[:, 0]; O, D = (np.c_[q[:, 0], z0 + 1, q[:, 1]], [0, -1., 0]) if vw == 'b' else (np.c_[q[:, 0], z0 - 1, q[:, 1]], [0, 1., 0])
        t = fast.cast(O, np.tile(D, (n, 1)), V, f, far=False); g = np.isfinite(t)
        if g.sum() < 1: print('stroke missed', vw, p.tolist()); continue
        o.append((O[g] + np.array(D) * t[g][:, None], h * .001, w * .001))
    return o
def shape(V, N, L, k=1.):
    """V moved along its normals by all strokes (both sides of the body)."""
    from scipy.spatial import cKDTree
    d = np.zeros(len(V)); m = V * [-1, 1, 1]
    for p, h, w in L:
        for X in (V, m): q = cKDTree(p).query(X, distance_upper_bound=3.2 * w)[0]; g = np.isfinite(q); e = np.zeros(len(V)); e[g] = h * np.exp(-.5 * (q[g] / w) ** 2); d = d + e if np.abs(p[:, 0]).max() > .002 or X is V else d
    return V + N * (k * d)[:, None], d
