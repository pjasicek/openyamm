"""Per-texel position, normal, part and tangent frame of the frozen UVs. load(set, N) -> dict(own, pos, nor, part, tan) (cached in work/raster_<set>_<N>.npz). Row 0 is the top of the picture."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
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
    src = P / f'work/geo_{which}.npz'; out = P / f'work/raster_{which}_{N}.npz'
    if out.exists() and out.stat().st_mtime > src.stat().st_mtime: return dict(np.load(out))
    g = np.load(src); v, f, n = g['v'], g['f'], g['n'].reshape(-1, 3, 3); uv = g['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; pos = np.zeros((N, N, 3), 'f4'); nor = np.zeros((N, N, 3), 'f4'); part = np.full((N, N), -1, 'i2'); dx = np.zeros((N, N, 3), 'f4'); dy = np.zeros((N, N, 3), 'f4')
    for i, r, c, b in tri_raster(uv * N, N, N):
        pos[r, c] = b @ v[f[i]]; nor[r, c] = b @ n[i]; part[r, c] = g['part'][i]; J = np.linalg.solve(np.c_[uv[i][1] - uv[i][0], uv[i][2] - uv[i][0]].T, np.stack([v[f[i][1]] - v[f[i][0]], v[f[i][2]] - v[f[i][0]]])); dx[r, c] = J[0] / N; dy[r, c] = J[1] / N      # metres per texel to the right and down
    nor /= np.maximum(np.linalg.norm(nor, axis=2, keepdims=True), 1e-9); d = dict(pos=pos, nor=nor, part=part, dx=dx, dy=dy); np.savez(out, **d); return d
def names():
    """part names (the skin under the hairline is its own part, Scalp) and each one's material family"""
    n = [str(x) for x in np.load(P / 'work/rig.npz')['parts']] + ['Scalp']; fam = lambda x: 'Lining_' + x.split('.')[0].split('_')[0] if x.endswith(('_in', '_disc', '_shelf')) or '_wall' in x else x.split('.')[0] if x.startswith('Hair') else x.split('.')[0].split('_')[0]; return n, np.array([fam(x) for x in n])
