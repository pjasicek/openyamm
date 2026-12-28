"""Per-texel position, normal, part, face and tangent frame of the frozen UVs. load(set, N) -> dict (cached in work/raster_<set>_<N>.npz). Row 0 is the top of the picture."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; WD = P / 'work'
def tri_raster(p, H, W, grow=.02):
    """yields face, rows, cols, barycentrics of the pixels of 2D triangles p (F,3,2) in pixels"""
    for i, t in enumerate(p):
        lo = np.maximum(np.floor(t.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + 1).astype(int), [W, H])
        if (hi <= lo).any(): continue
        d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(d) < 1e-9: continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; u = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; v = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; m = (u > -grow) & (v > -grow) & (u + v < 1 + grow)
        if m.any(): r, c = np.nonzero(m); yield i, r + lo[1], c + lo[0], np.c_[1 - u[m] - v[m], u[m], v[m]]
def load(which, N):
    src = WD / f'frozen/geo_{which}.npz'; out = WD / f'raster_{which}_{N}.npz'
    if out.exists() and out.stat().st_mtime > src.stat().st_mtime: return dict(np.load(out))
    g = np.load(src); v, f, n = g['v'], g['f'], g['n'].reshape(-1, 3, 3); uv = g['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; pos = np.zeros((N, N, 3), 'f4'); nor = np.zeros((N, N, 3), 'f4'); face = np.full((N, N), -1, 'i4'); part = np.full((N, N), -1, 'i2')
    for i, r, c, b in tri_raster(uv * N, N, N): pos[r, c] = b @ v[f[i]]; nor[r, c] = b @ n[i]; part[r, c] = g['part'][i]; face[r, c] = i
    nor /= np.maximum(np.linalg.norm(nor, axis=2, keepdims=True), 1e-9); d = dict(pos=pos, nor=nor, part=part, face=face); np.savez_compressed(out, **d); return d
