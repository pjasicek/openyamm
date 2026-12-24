"""Skirt tabs whose frozen charts are small (about 400 texels per metre, the others have 1050): the fine painted scales blur there, so merge.py paints scales of 9 mm with clear dark edges instead."""
import numpy as np, sets
from scipy.spatial import cKDTree
def texels(q, R, lin):
    """texels of the outer and inner tab faces with small charts"""
    T = q['v'][q['f']]; A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); u = q['uv'].reshape(-1, 3, 2) * 2048; e, g = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; dens = np.sqrt(np.abs(e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0]) / np.maximum(A, 1e-12))
    low = (np.array(sets.NAMES)[q['part']] == 'Tabs') & (dens < 700); return (R['face'] >= 0) & low[R['face']] & ~lin
def scales(p, cell=.0092):
    """brightness factor per point: cells of a shaken brick pattern, dark edges, each scale its own tone, lit from above"""
    a = np.arctan2(p[:, 1], p[:, 0]); x = np.c_[a * .172, p[:, 2]]; lo = x.min(0) - .02; n = np.ceil((x.max(0) + .02 - lo) / [cell, cell * .86]).astype(int); i, j = np.meshgrid(np.arange(n[0]), np.arange(n[1])); r = np.random.default_rng(21); c = lo + np.c_[(i + .5 * (j % 2)).ravel() * cell, j.ravel() * cell * .86] + r.uniform(-.17, .17, (i.size, 2)) * cell
    d, k = cKDTree(c).query(x, k=2); e = (d[:, 1] - d[:, 0]) / cell; tone = r.uniform(.84, 1.18, len(c))[k[:, 0]]; up = np.clip((x[:, 1] - c[k[:, 0], 1]) / cell, -.5, .5); o = np.where(e < .12, .58, tone * (1.22 + .30 * up) * (1 - .16 * (e < .26)))
    s = np.sort(a); cut = (s[:-1] + s[1:])[np.diff(s) > .1] / 2; t = np.searchsorted(cut, a)             # the hem frame of each tab, as on the others
    for i in np.unique(t):
        m = t == i; b = np.minimum(np.minimum(x[m, 0] - x[m, 0].min(), x[m, 0].max() - x[m, 0]), x[m, 1] - x[m, 1].min()); o[m] = np.where(b < .0045, 1.25, np.where(b < .0075, .5, o[m]))
    return o
