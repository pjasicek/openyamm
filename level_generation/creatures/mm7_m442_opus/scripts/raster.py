"""tri(p, H, W, grow): pixels of every triangle; load(set, N): part, position and normal of every texel of a frozen set (cached in work/repaint/)."""
import os
import numpy as np
from geo import P, G, PT, load as geo
def tri(p, H, W, grow=.02):
    for i, t in enumerate(p):
        lo = np.maximum(np.floor(t.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + 1).astype(int), [W, H])
        if (hi <= lo).any(): continue
        d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(d) < 1e-9: continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; u = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; v = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; m = (u > -grow) & (v > -grow) & (u + v < 1 + grow)
        if m.any(): r, c = np.nonzero(m); yield i, r + lo[1], c + lo[0], np.c_[1 - u[m] - v[m], u[m], v[m]]
def load(which, N, d='work'):
    f = P / f'work/repaint/raster_{which}_{N}.npz'; src = P / d / f'geo_{which}.npz'
    if f.exists() and f.stat().st_mtime > src.stat().st_mtime: return dict(np.load(f))
    q = geo(which, d); V = q['v']; pt = G['part'] if which != 'Sickle' else np.zeros(len(V), int); pos, nor = np.zeros((N, N, 3), 'f4'), np.zeros((N, N, 3), 'f4'); part = np.full((N, N), -1, 'i2'); face = np.full((N, N), -1, 'i4')
    for i, r, c, b in tri((q['uv'] * [1, -1] + [0, 1]) * N, N, N): f_ = q['f'][i]; pos[r, c] = b @ V[f_]; nor[r, c] = b @ q['n'][i]; part[r, c] = pt[f_[0]]; face[r, c] = i
    nor /= np.maximum(np.linalg.norm(nor, axis=2), 1e-6)[..., None]; np.savez(f, pos=pos, nor=nor, part=part, face=face); return dict(pos=pos, nor=nor, part=part, face=face)
