"""Every texel of the frozen UVs: load(set, N) -> dict(pos, nor, face, part, tu, tv), cached in work/raster_<set>_<N>.npz. Row 0 is the top of the picture. tu, tv: the vectors the game's shader multiplies the normal map's x and -y with
(fs_model.sc: gradient of u and of v, down the picture, in the plane of the interpolated normal, both divided by the longer one), so the bake inverts exactly what the game does."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; F_ = P / 'work/frozen'
def tris2d(p, H, W, grow=.02):
    """yields triangle, rows, columns, corner weights of the pixels of 2D triangles p (F,3,2), in pixels"""
    for i, t in enumerate(p):
        lo = np.maximum(np.floor(t.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + 1).astype(int), [W, H]); d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if (hi <= lo).any() or abs(d) < 1e-9: continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; u = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; v = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; m = (u > -grow) & (v > -grow) & (u + v < 1 + grow)
        if m.any(): r, c = np.nonzero(m); yield i, r + lo[1], c + lo[0], np.c_[1 - u[m] - v[m], u[m], v[m]]
def frame(v, uv, n):
    """v (3,3) corners, uv (3,2) v down, n (k,3) unit normals -> tu, tv (k,3)"""
    M = np.empty((len(n), 3, 3)); M[:, 0] = v[1] - v[0]; M[:, 1] = v[2] - v[0]; M[:, 2] = n; b = np.zeros((len(n), 3, 2)); b[:, 0] = uv[1] - uv[0]; b[:, 1] = uv[2] - uv[0]
    M[np.abs(np.linalg.det(M)) < 1e-16] = np.eye(3); g = np.linalg.solve(M, b); return (g / np.maximum(np.linalg.norm(g, axis=1).max(1), 1e-9)[:, None, None]).transpose(2, 0, 1)
def load(s, N=2048):
    src = F_ / f'geo_{s}.npz'; out = P / f'work/raster_{s}_{N}.npz'
    if out.exists() and out.stat().st_mtime > src.stat().st_mtime: return dict(np.load(out))
    g = np.load(src); v, f, n = g['v'], g['f'], g['n']; uv = g['uv'] * [1, -1] + [0, 1]; z = lambda: np.zeros((N, N, 3), 'f4'); d = dict(pos=z(), nor=z(), tu=z(), tv=z(), face=np.full((N, N), -1, 'i4'), part=np.full((N, N), -1, 'i2'))
    tw = list(np.load(F_ / 'rig.npz')['parts']).index('twigs'); lv = np.nonzero(g['part'] == tw)[0][32:]; sk = np.zeros(len(f), bool); sk[lv] = True      # the leaves that use the sixteen painted ones again
    for i, r, c, b in tris2d(np.where(sk[:, None, None], 0, uv) * N, N, N): b = np.clip(b, 0, 1); b /= b.sum(1)[:, None]; m = b @ n[i]; m /= np.linalg.norm(m, axis=1)[:, None]; d['pos'][r, c] = b @ v[f[i]]; d['nor'][r, c] = m; d['face'][r, c] = i; d['part'][r, c] = g['part'][i]; d['tu'][r, c], d['tv'][r, c] = frame(v[f[i]], uv[i], m)
    np.savez(out, **d); return d
def encode(n, R, m):
    """wanted unit normals n of the texels m -> normal map x, y, z (-1..1) for the game's shader"""
    N = R['nor'][m]; A = np.stack([R['tu'][m], -R['tv'][m], N], -1).astype(float); bad = np.abs(np.linalg.det(A)) < 1e-6; A[bad] = np.eye(3); q = np.linalg.solve(A, n[..., None])[..., 0]; q[bad] = [0, 0, 1]; q[:, 2] = np.maximum(q[:, 2], .05); return q / np.linalg.norm(q, axis=1)[:, None]
if __name__ == '__main__':
    import sys
    for s in sys.argv[1:] or ('Head', 'Body'): R = load(s); print(s, 'texels in use', round(float((R['face'] >= 0).mean()), 3))
