"""Mail for coif and sleeves, computed on the texels of the frozen UVs: rings of 13 mm in staggered rows, every row leaning against the next, laid in the cloth's own unfolded coordinates (round and along the limb),
so that no seam of the texture layout cuts a ring. make(R, sel) -> colour factor (0 dark hole .. 1 crest) and the slope of the relief to the right and down."""
import json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; J = {k: np.array(a) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}; TAU = 2 * np.pi; CY = -.015
def limb(p, s):
    """round (in ring widths, a whole number of rings) and along (metres) of points p of one sleeve"""
    k = [J['upperarm01.' + s], J['lowerarm01.' + s], J['wrist.' + s]]; k[0] = k[0] * 1.3 - k[1] * .3; T = []; best = np.full(len(p), 9.); ln = np.zeros(len(p)); rad = np.zeros((len(p), 3)); ax = np.zeros((len(p), 3)); at = 0.
    a1, a2 = (k[1] - k[0]) / np.linalg.norm(k[1] - k[0]), (k[2] - k[1]) / np.linalg.norm(k[2] - k[1])
    L1 = np.linalg.norm(k[1] - k[0]); s1 = (p - k[0]) @ a1; w = np.clip((s1 - L1 + .04) / .08, 0, 1); w = w * w * (3 - 2 * w); l1, l2 = s1, L1 + (p - k[1]) @ a2; ln = l1 * (1 - w) + l2 * w; c = (k[0] + s1[:, None] * a1) * (1 - w)[:, None] + (k[1] + ((p - k[1]) @ a2)[:, None] * a2) * w[:, None]; q = p - c; e1 = np.array([0, -1., 0]); e1 = e1 - a2 * (e1 @ a2); e1 /= np.linalg.norm(e1); return np.arctan2(q @ np.cross(a2, e1), q @ e1) / TAU, ln
def coif(p, s): return np.arctan2(p[:, 0], p[:, 1] - CY) / TAU, -p[:, 2]
def rings(u, v, n, pit=.0130):
    """height of the wire at u (0..1 round) and v (metres along)"""
    row = pit * .56; x, y = u * n, v / row; h = np.full(len(u), -1.); jy = np.floor(y)
    for a in (-1, 0, 1, 2):
        j = jy + a; off = .5 * (j % 2)
        for b in (-1, 0, 1):
            i = np.round(x - off) + b; dx, dy = (x - off - i) * pit, (y - j) * row; r = np.hypot(dx, dy * .96); R_, w = pit * .47, pit * .115; t = 1 - ((r - R_) / w) ** 2; tilt = .55 * dy / R_ * np.where(j % 2 == 0, 1, -1) + .25 * dx / R_; z = np.where(t > 0, np.sqrt(np.maximum(t, 0)) * .6 + tilt * .35 + .35, -1.); h = np.maximum(h, z)
    return np.clip(h, -.35, 1.3)
def make(pos, dx, dy, kind, n):
    f = coif if kind == 'coif' else limb; s = kind[-1]; H = lambda p: rings(*f(p, s), n); c = np.zeros(len(pos))
    for a, b in ((-.25, -.25), (.25, -.25), (-.25, .25), (.25, .25)): c += H(pos + a * dx + b * dy) / 4
    gx = H(pos + .5 * dx) - H(pos - .5 * dx); gy = H(pos + .5 * dy) - H(pos - .5 * dy); return c, gx, gy
