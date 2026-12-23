"""Mends the boots' paint (2026-12-23): worn holes that the picture model painted black into the cuffs' hems, and pale flat slivers on the inner side, where no painted view reached and the old fill had
taken the hem's colour. Such a texel gets the median colour of the good leather round it (3D distance, same part) and that leather's own grain. Only surface that looks outwards; linings stay.
Called by compose.py: boots(col, h, see, part, q, PARTS) -> col, h."""
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
L = np.array([.2126, .7152, .0722], 'f4')
def raster(q, faces, N):
    """Place and outward share (normal along the way from the leg's axis) of every texel of these faces."""
    pos = np.zeros((N, N, 3), 'f4'); nor = np.zeros((N, N, 3), 'f4'); hit = np.zeros((N, N), bool)
    for i in faces:
        p = (q['uv'][i] * [1, -1] + [0, 1]) * N; a, b, c = q['v'][q['f'][i]]; lo = np.maximum(np.floor(p.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(p.max(0) + 1).astype(int), N); y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
        if abs(d) < 1e-9: continue
        u = ((x - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (y - p[0, 1])) / d; v = ((p[1, 0] - p[0, 0]) * (y - p[0, 1]) - (x - p[0, 0]) * (p[1, 1] - p[0, 1])) / d; m = (u > -.02) & (v > -.02) & (u + v < 1.02); s = (slice(lo[1], hi[1]), slice(lo[0], hi[0])); pos[s][m] = (a + u[..., None] * (b - a) + v[..., None] * (c - a))[m]; n = np.cross(b - a, c - a); nor[s][m] = n / (np.linalg.norm(n) + 1e-12); hit[s] |= m
    return pos, nor, hit
def boots(col, h, see, q, PARTS, log=print):
    col, h = col.copy(), h.copy(); N = len(col); fp = np.array(PARTS)[q['part'][q['f'][:, 0]]]
    for s in 'LR':
        for name in (f'Boot.{s}_cuff', f'Boot.{s}'):
            F = np.flatnonzero(fp == name); pos, nor, hit = raster(q, F, N); axis = pos[hit].reshape(-1, 3); e = np.linspace(axis[:, 2].min(), axis[:, 2].max(), 9); mid = np.array([[np.interp(z, e, [axis[np.abs(axis[:, 2] - x) < .03][:, k].mean() for x in e]) for k in (0, 1)] for z in e])
            out = pos[..., :2] - np.stack([np.interp(pos[..., 2], e, mid[:, k]) for k in (0, 1)], -1); face = hit & ((nor[..., :2] * out).sum(-1) > .15 * np.linalg.norm(out, axis=-1)) & ((pos[..., 2] > .05) | (name[-1] == 'f')); r, c = np.nonzero(face); X = pos[face]; lum = col @ L
            k = face.astype('f4'); soft = (ndimage.gaussian_filter(lum * k, 1.6) / np.maximum(ndimage.gaussian_filter(k, 1.6), 1e-3))[face]; wide = (ndimage.gaussian_filter(lum * k, 4) / np.maximum(ndimage.gaussian_filter(k, 4), 1e-3))[face]; sure = see[face] > .5
            pick = np.flatnonzero(sure)[::11]; d, i = cKDTree(X[pick]).query(X, k=250, workers=4); C = col[face][pick]; med = np.empty((len(X), 3), 'f4')
            for a in range(0, len(X), 20000): med[a:a + 20000] = np.median(C[i[a:a + 20000]], 1)
            ml = med @ L; cuff = name[-1] == 'f'; mu = ndimage.uniform_filter(lum, 7); flat = (np.sqrt(np.maximum(ndimage.uniform_filter(lum * lum, 7) - mu * mu, 0)) < .012)[face]; dark = (soft < .62 * ml) & (X[:, 2] < X[:, 2].min() + .045) & cuff; pale = (see[face] < .35) & (wide > 1.16 * ml) & (cuff | flat | (wide > 1.35 * ml));      # a shaft keeps its dark folds
            M = np.zeros((N, N), bool); M[face] = dark; M = ndimage.binary_dilation(M, iterations=6) & face; Q = np.zeros((N, N), bool); Q[face] = pale; Q = ndimage.binary_dilation(ndimage.binary_opening(Q, iterations=1), iterations=3) & face; bad = M | Q; w = np.clip(ndimage.gaussian_filter(bad.astype('f4'), 1.5) * 1.6, 0, 1) * face
            # grain: a clean patch of this leather, mirrored into a tile
            ok = face & ~ndimage.binary_dilation(bad, iterations=4) & (see > .6); y, x = np.unravel_index(ndimage.distance_transform_edt(ok).argmax(), ok.shape); R = max(12, int(ndimage.distance_transform_edt(ok)[y, x] * .7)); g = lum[y - R:y + R, x - R:x + R]; g = g / np.maximum(ndimage.gaussian_filter(g, 9, mode='reflect'), .02); g = np.r_[g, g[::-1]]; g = np.c_[g, g[:, ::-1]]; t = np.clip(g[r % len(g), c % len(g)], .7, 1.35)
            base = np.zeros((N, N, 3), 'f4'); base[face] = med; b = np.stack([ndimage.gaussian_filter(base[..., j], 5) / np.maximum(ndimage.gaussian_filter(k, 5), 1e-3) for j in range(3)], -1)[face]; u = w[face][:, None]; col[face] = col[face] * (1 - u) + b * t[:, None] * u; h[face] = h[face] * (1 - u[:, 0]) + (t - 1) * u[:, 0]
            log(f'mend {name:12s} outward texels {face.sum()} nicks {M.sum()} slivers {Q.sum()} grain patch {2 * R} px')
    return col, h
