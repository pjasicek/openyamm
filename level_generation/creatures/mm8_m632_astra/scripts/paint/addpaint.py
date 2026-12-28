"""Colour for what was added after the painting, laid over the finished maps in compose.py so that no median, ramp or neighbour of the accepted paint moves: shoulders in the cloth of their sleeve, nostrils and the turned-in edges of bracers and boot cuffs dark."""
import numpy as np
from scipy.spatial import cKDTree
import geo
NEW = ('Cap', 'Nostril'); L = np.array([.2126, .7152, .0722]); rgb = lambda k: np.array(list(bytes.fromhex(k))) / 255
def loose(g, name, wrap, N):
    """texels of a piece built as rings of `wrap` points: rows, columns, share round the ring, share along it, which of its bodies"""
    k = np.flatnonzero(g['part'] == name); ids, i = np.unique(g['f'][k], return_inverse=True); i = i.reshape(-1, 3); return k, i, g['uv'][k] * N
def param(g, name, wrap, rows, N):
    k, i, p = loose(g, name, wrap, N); body = i // (wrap * rows); j = i % (wrap * rows); c, r = (j % wrap).astype(float), j // wrap; c = np.where((c == 0) & (c.max(1) == wrap - 1)[:, None], wrap, c); R, C, X = [], [], []
    for t, y, x, b in geo.tri_raster(p, N, N): R.append(y); C.append(x); X.append(np.c_[b @ c[t] / wrap, b @ r[t] / (rows - 1), np.full(len(y), body[t, 0])])
    return np.concatenate(R), np.concatenate(C), np.vstack(X)
def strips(g):
    """triangles that now line the bracers (behind both rims) and the boot cuffs"""
    o = np.argsort(g['src']); out = []
    for name, per, dark in (('RimR', 84, None), ('RimL', 84, None), ('MailCuff', 144, (108, 144))):
        k = o[g['part'][o] == name]; assert len(k) == 2 * per, (name, len(k))
        for b in (0, 1): lo, hi = dark or ((56, 84) if b == 0 else (28, 84)); out.append(k[b * per + lo:b * per + hi])      # first the ring at the elbow, then the one at the wrist
    return np.concatenate(out)
def lay(which, g, face, own, col, orm, nb, relief, mask):
    N = len(face); part = g['part'][face]
    if which == 'Head': m = part == 'Nostril'; col[m] = rgb('1d0e0a'); orm[m] = [.02, .95, 0]; relief[m] = 0; nb[m] = [0, 0, 1]
    if which == 'Body':
        ys, xs, s = param(g, 'Sleeve', 12, 3, N); yc, xc, c = param(g, 'Cap', 11, 3, N); ring = lambda q, a, b: np.c_[np.cos(2 * np.pi * q[:, 0]), np.sin(2 * np.pi * q[:, 0]), a + b * q[:, 1], 9 * q[:, 2]]      # body 0 = his right, 1 = his left for both
        i = cKDTree(ring(s, 0, 1.2)).query(ring(c, .12, .9))[1]; m = part == 'Cap'; src = col[ys[i], xs[i]]; col[m] = np.median(src, 0) * .55; col[yc, xc] = src * .55; orm[m] = [.03, .92, 0]; relief[m] = 0; nb[m] = [0, 0, 1]; mask[m] = [0, 0, 1]
        k = np.isin(face, strips(g)); lum = col[k] @ L; col[k] = rgb('231a13') * np.clip(lum / max(np.median(lum), .02), .6, 1.5)[:, None]; orm[k] = [.03, .95, 0]; mask[k] = 0; print('dark linings', int((k & own).sum()), 'texels, shoulders', int((m & own).sum()))
