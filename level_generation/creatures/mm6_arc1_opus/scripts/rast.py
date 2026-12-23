"""rast.py: small z-buffer pictures for the head work. raster(v, f, dr, up, centre, size, S, attr): attr per corner (F x 3 x k) interpolated where the surface looks at the camera's side; front faces only."""
import numpy as np
def frame(dr, up=(0, 0, 1)): dr = np.array(dr, float); dr /= np.linalg.norm(dr); y = np.array(up, float); y -= dr * (y @ dr); y /= np.linalg.norm(y); return dr, np.cross(y, dr), y
def raster(v, f, dr, centre, size, S, attr, up=(0, 0, 1), cull=True):
    """returns picture (S x S x k), depth along dr (nan where empty), triangle index"""
    dr, rt, u = frame(dr, up); q = v - centre; p = np.stack([(.5 + q @ rt / size) * S, (.5 - q @ u / size) * S], -1); d = q @ dr; T = p[f]; D = d[f]; ar = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 2, 0] - T[:, 0, 0]) * (T[:, 1, 1] - T[:, 0, 1])
    keep = np.nonzero((ar < -1e-9 if cull else np.abs(ar) > 1e-9) & (T.max(1) > 0).all(1) & (T.min(1) < S).all(1))[0]; z = np.full((S, S), -np.inf); idx = np.full((S, S), -1); out = np.zeros((S, S, attr.shape[-1]), 'f4')
    for i in keep:
        t = T[i]; lo = np.maximum(np.floor(t.min(0) - .5).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + .5).astype(int), S)
        if (hi <= lo).any(): continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; a = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / ar[i]; b = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / ar[i]; m = (a >= -1e-6) & (b >= -1e-6) & (a + b <= 1 + 1e-6)
        if not m.any(): continue
        dd = D[i, 0] * (1 - a - b) + D[i, 1] * a + D[i, 2] * b; zz = z[lo[1]:hi[1], lo[0]:hi[0]]; m &= dd > zz
        if m.any(): zz[m] = dd[m]; idx[lo[1]:hi[1], lo[0]:hi[0]][m] = i; w = np.stack([1 - a[m] - b[m], a[m], b[m]], -1); out[lo[1]:hi[1], lo[0]:hi[0]][m] = w @ attr[i]
    z[~np.isfinite(z)] = np.nan; return out, z, idx
