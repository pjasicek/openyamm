"""lines.py: the painted lines as exact functions of the place on the cloth, so that they meet the grooves of the detailed mesh. Per texel of the Body set:
mantle(R, q) -> w (0 on the gold, 1 in the orange groove); dress(R, q) -> w (0 red, 1 orange stripe in the pleat, wider toward the hem)."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from interp import PchipInterpolator
import mantle, sets
P = Path(__file__).resolve().parents[1]; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def corners(q, name, v, a):
    """a: value per vertex of the game part -> value per corner of the frozen faces of that part (by place)"""
    k = np.flatnonzero((np.array(sets.NAMES)[q['part']] == name) & ~q['lin']); d, i = cKDTree(v).query(q['v'][q['f'][k]].reshape(-1, 3)); assert d.max() < 1e-4, (name, d.max()); return k, a[i].reshape(-1, 3, a.shape[1])
def bary(R, q, m):
    """barycentric weights of texels m on their faces"""
    t = q['v'][q['f'][R['face'][m]]]; p = R['pos'][m].astype(float); a, b, c = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0], p - t[:, 0]; d00, d01, d11, d20, d21 = [(x * y).sum(1) for x, y in ((a, a), (a, b), (b, b), (c, a), (c, b))]; den = np.maximum(d00 * d11 - d01 * d01, 1e-18); v = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den; return np.c_[1 - v - w, v, w]
def mantle_lines(R, q):
    z = np.load(P / 'work/low_mantle.npz'); r, c = z['grid']; S_, U_ = np.meshgrid(z['s'], z['u'], indexing='ij'); us = np.c_[U_.ravel(), S_.ravel()]; out = np.zeros(R['face'].shape, 'f4')
    for n in ('Mantle.L', 'Mantle.R'):
        k, C = corners(q, n, z[n + '|v'][:2 * r * c], np.vstack([us, us])); at = np.full(len(q['f']), -1); at[k] = np.arange(len(k)); m = (R['face'] >= 0) & (at[R['face']] >= 0); x = (C[at[R['face'][m]]] * bary(R, q, m)[..., None]).sum(1); u, s = np.clip(x.T, 0, 1); c_ = np.cos(2 * np.pi * mantle.wave(u, s)); out[m] = ss(-.42 + .10 * ss(.25, 0, s), -.86, c_)
    return out
NP = 26; CY = -.043; rng = np.random.default_rng(11); PW = np.cumsum(rng.uniform(.80, 1.22, NP)); PW = np.r_[0, PW] / PW[-1]; rng.uniform(.75, 1.3, NP); ph = rng.uniform(0, 6.28, 4); ZW, ZH = 1.112, .010; ZK = [.010, .06, .12, .25, .47, .75, .95, 1.06, 1.14]      # as in garments.py
yf = PchipInterpolator(ZK, [-.325, -.272, -.242, -.212, -.190, -.176, -.166, -.154, -.146]); yb = PchipInterpolator(ZK, [.365, .296, .252, .206, .172, .150, .124, .082, .060]); hx = PchipInterpolator(ZK, [.340, .284, .252, .219, .196, .180, .168, .154, .150])
def dress_lines(R, q):
    nm = np.array(sets.NAMES)[np.maximum(R['part'], 0)]; own = (R['face'] >= 0) & ~q['lin'][np.maximum(R['face'], 0)]; out = np.zeros(R['face'].shape, 'f4'); m = own & (nm == 'Skirt'); X = R['pos'][m].astype(float); z = np.clip(X[:, 2], ZH, ZW); cy = (yf(z) + yb(z)) / 2; u = np.arctan2(X[:, 0], cy - X[:, 1]) / 2 / np.pi; v = (ZW - z) / (ZW - ZH); s = u + .006 * np.sin(2 * np.pi * u * 2 + ph[0] + 2.2 * v) * v; k = np.interp(s % 1., PW, np.arange(NP + 1)) % 1.
    w = .10 + .135 * v ** .9; d = np.abs(k - .5); e = .030; out[m] = ss(w + e, w - e, d); m = own & (nm == 'Bodice'); X = R['pos'][m].astype(float); u = np.arctan2(X[:, 0], -(X[:, 1] - CY)) / 2 / np.pi; k = np.interp(u % 1., PW, np.arange(NP + 1)) % 1.; out[m] = ss(.155, .085, np.abs(k - .5)); return out
def strip_line(R, q):
    """the green woven line down the middle of the two long cream strips"""
    m = (R['face'] >= 0) & (np.array(sets.NAMES)[np.maximum(R['part'], 0)] == 'Front') & (R['nor'][..., 1] < .3); X = R['pos'][m].astype(float); s = np.clip((1.112 - X[:, 2]) / (1.112 - .595), 0, 1); c = .0475 + (.0720 - .0475) * s; out = np.zeros(R['face'].shape, 'f4'); out[m] = ss(.0052, .0036, np.abs(np.abs(X[:, 0]) - c)) * (X[:, 2] < 1.105); return out
