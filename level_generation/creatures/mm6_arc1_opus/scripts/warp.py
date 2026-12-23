"""Her proportions after the masters: the modelling scripts work on the plain MakeHuman build; this one smooth map gives the longer legs, narrower hips, shoulders and head.
Used by rig_mesh.py for the game mesh and the joints, by clips.py for its rest-pose points, and to be used on high.blend before the bake (warp_blend.py). Trunk, legs and head: height by a curve through
landmarks, width and depth by factors. Arms: moved with the shoulder and scaled as a whole, so that hands keep their shape."""
import json
from pathlib import Path
import numpy as np
J_ = json.loads((Path(__file__).resolve().parents[1] / 'work/body_joints.json').read_text()); ss_ = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def curve(x, y):                                           # monotone cubic through the landmarks (Fritsch-Carlson), plain numpy because Blender has no scipy
    x, y = np.array(x, float), np.array(y, float); h = np.diff(x); d = np.diff(y) / h; m = np.r_[d[0], [3 * (h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i]) for i in range(1, len(h))], d[-1]]
    def f(q): i = np.clip(np.searchsorted(x, q) - 1, 0, len(h) - 1); t = (q - x[i]) / h[i]; return (2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (3 * t ** 2 - 2 * t ** 3) * y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]
    return f
ZO = [-.1, 0, .09, .521, .822, 1.12, 1.372, 1.50, 1.7338, 1.9]; ZN = [-.1, 0, .093, .551, .886, 1.150, 1.384, 1.503, 1.7338, 1.9]; G = curve(ZO, ZN); SX, SY, ARM = .905, .93, .96
def trunk(p): q = np.asarray(p, float).reshape(-1, 3); sy = SY + (1 - SY) * ss_(1.45, 1.56, q[:, 2]); return np.c_[q[:, 0] * SX, -.01 + (q[:, 1] + .01) * sy, G(q[:, 2])]
FAT = 1.42                                                 # MakeHuman's fingers are barely 10 mm wide: in a fist they stood apart like a rake
def fingers_(q):
    """Widens the four fingers across their bones, from the first phalanx on; joints lie on the bones and stay."""
    q = q.copy()
    for s in 'LR':
        near = np.linalg.norm(q - np.array(J_[f'finger3-1.{s}'][0]), axis=1) < .16
        if not near.any(): continue
        x = q[near]; best = np.full(len(x), .016); mv = np.zeros_like(x); kn = [np.array(J_[f'finger{f}-1.{s}'][0]) for f in range(2, 6)]
        for f in range(4):
            c = [np.array(J_[f'finger{f + 2}-{i}.{s}'][0]) for i in (1, 2, 3)] + [np.array(J_[f'finger{f + 2}-3.{s}'][1])]; al = 0
            for i, (a, b) in enumerate(zip(c, c[1:])):
                d = b - a; L = np.linalg.norm(d); d = d / L; u = (x - a) @ d; t = np.clip(u, 0, L if i < 2 else 9); r_ = x - a - t[:, None] * d; r = np.linalg.norm(r_, axis=1); w = kn[0] - kn[3]; w = w - d * (w @ d); w /= np.linalg.norm(w); m = r < best
                best[m] = r[m]; mv[m] = (((FAT - 1) * ss_(.006, .026, al + t) * (r_ @ w))[:, None] * w)[m]; al += L
        q[near] = x + mv
    return q
def warp(p):
    p = np.asarray(p, float); q = fingers_(p.reshape(-1, 3)); o = trunk(q)
    for s, k in (('L', 1), ('R', -1)):
        a, b, c = (np.array(J_[f'{n}.{s}'][0]) for n in ('upperarm01', 'lowerarm01', 'wrist')); e = c + (c - b) / np.linalg.norm(c - b) * .26; rd = np.full(len(q), 9.); al = np.zeros(len(q)); l0 = 0
        for x, y in ((a, b), (b, e)):
            d = y - x; L = np.linalg.norm(d); d = d / L; u = (q - x) @ d; t = np.clip(u, 0 if l0 else -9, L); r = np.linalg.norm(q - x - t[:, None] * d, axis=1); n = r < rd; rd[n] = r[n]; al[n] = (l0 + u)[n]; l0 += L
        w = (ss_(-.05, .11, al) * (1 - ss_(.10, .14, rd)) * (q[:, 0] * k > 0))[:, None]; o = o * (1 - w) + (trunk(a) + ARM * (q - a)) * w
    return o.reshape(p.shape)
