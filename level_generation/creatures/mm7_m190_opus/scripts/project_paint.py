"""Step 6b: the painted sheets (references_paint/<name>.png) back onto the frozen UVs, seen surface only, cell by cell with a small fit of shift and size.
project_paint.py [names] -> work/paint/p_<name>.npz (face mask texels: idx, col, w) and the overlap of the outlines."""
import sys
from tex import *
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
from concurrent.futures import ProcessPoolExecutor
R = P / 'references_paint'; O = P / 'work/paint'; srgb = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def smooth_normals(s, face, pos):
    """Normals averaged over two rings of the part, so that two views cross-fade over the surface and never along triangle edges."""
    q = geo(s); f, v = q['f'], q['v']; _, k = np.unique(np.c_[np.round(v, 5), q['part'] if len(q['part']) == len(v) else np.zeros(len(v))], axis=0, return_inverse=True); k = k.reshape(-1); g = k[f]; e = v[f]; fn = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); n = np.zeros((k.max() + 1, 3)); [np.add.at(n, g[:, i], fn) for i in range(3)]; un = lambda x: x / np.maximum(np.linalg.norm(x, axis=1), 1e-9)[:, None]; n = un(n)
    for _ in range(2):
        m = n.copy(); [np.add.at(m, g[:, i], n[g[:, j]] * .5) for i in range(3) for j in range(3) if i != j]; n = un(m)
    own = face >= 0; t = face[own]; a, b, c = e[t, 0], e[t, 1] - e[t, 0], e[t, 2] - e[t, 0]; x = pos[own] - a; bb, bc, cc, xb, xc = [(p * r).sum(1) for p, r in ((b, b), (b, c), (c, c), (x, b), (x, c))]; d = np.maximum(bb * cc - bc * bc, 1e-16); w1 = (cc * xb - bc * xc) / d; w2 = (bb * xc - bc * xb) / d; o = np.zeros_like(pos); o[own] = un(n[g[t, 0]] * (1 - w1 - w2)[:, None] + n[g[t, 1]] * w1[:, None] + n[g[t, 2]] * w2[:, None]); return o
def one(name):
    if not (R / f'{name}.png').exists(): return f'{name}: no picture'
    L = layout(name); s = L['set']; face, pos, nor = raster(s); q = geo(s); nor = smooth_normals(s, face, pos); F = np.full(len(q['f']), -1); F[L['k']] = np.arange(len(L['k'])); own = (face >= 0) & (F[np.maximum(face, 0)] >= 0); fi = F[face[own]]; shift = L['X'][:, 0] - q['v'][q['f'][L['k']]][:, 0]; X = pos[own] + shift[fi]; Nn = nor[own]
    im = np.asarray(Image.open(R / f'{name}.png').convert('RGB').resize((CANVAS, CANVAS), Image.LANCZOS), 'f4') / 255; ren = np.asarray(Image.open(O / f'in_{name}.png').convert('RGB'), 'f4') / 255; C = np.zeros((len(X), len(L['cells']), 3), 'f4'); W = np.zeros((len(X), len(L['cells'])), 'f4'); rep = []; al = np.full_like(im, .5)
    for c, cell in enumerate(L['cells']):
        x0, y0, w, h = cell[:4]; d = cell[6]; uv, dep = project(L['X'].reshape(-1, 3), cell, L['scale']); uv = uv.reshape(-1, 3, 2) - [x0, y0]; dep = dep.reshape(-1, 3); z = np.full((h, w), -9., 'f4')
        for i, r, k, b in triangles(uv, h, w): z[r, k] = np.maximum(z[r, k], b @ dep[i])
        z = ndimage.grey_closing(z, (3, 3)); sil = z > -8; a = im[y0:y0 + h, x0:x0 + w]; bg = np.median(np.r_[a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)], 0); fig = ndimage.binary_opening(np.abs(a - bg).max(2) > .08); fig = ndimage.binary_closing(np.pad(fig, 4), iterations=2)[4:-4, 4:-4]
        small = lambda m: ndimage.gaussian_filter(m.astype('f4'), 2.5)[::3, ::3]; A, B = small(fig), small(sil); cy, cx = B.shape[0] / 2, B.shape[1] / 2
        def warp(x, k=1.): return np.array([1 / x[2], 1 / x[3]]), np.array([cy * k - (cy * k + x[0] * k / 3) / x[2], cx * k - (cx * k + x[1] * k / 3) / x[3]])      # output pixel -> input pixel
        cost = lambda x: ((ndimage.affine_transform(A, *warp(x), order=1) - B) ** 2).mean() + 1e-4 * ((x[2] - 1) ** 2 + (x[3] - 1) ** 2) * 100
        t = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [8, 0, 1, 1], [0, 8, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=260)).x; M, o = warp(t, 3.); a2 = np.stack([ndimage.affine_transform(a[..., i], M, o, order=1, mode='nearest') for i in range(3)], -1); f2 = ndimage.affine_transform(fig.astype('f4'), M, o, order=1) > .5; iou = lambda m, n: (m & n).sum() / max((m | n).sum(), 1); rep.append(f'{iou(fig, sil):.3f}->{iou(f2, sil):.3f} ({t[0]:.1f},{t[1]:.1f} x{t[2]:.3f},{t[3]:.3f})'); al[y0:y0 + h, x0:x0 + w] = a2
        e = ndimage.distance_transform_edt(np.pad(sil & (f2 | ndimage.binary_erosion(sil, iterations=5)), 1))[1:-1, 1:-1]; jump = .010 if name not in ('hands', 'face', 'head', 'braidL', 'braidR') else .006; step = z - ndimage.minimum_filter(z, 3) > jump; near = ndimage.distance_transform_edt(~step); u, dx = project(X, cell, L['scale']); co = [u[:, 1] - y0 - .5, u[:, 0] - x0 - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='nearest'); vis = dx > smp(z) - {'hands': .003, 'face': .003, 'head': .003, 'braidL': .003, 'braidR': .003, 'moustache': .003, 'beard': .004, 'hair': .004}.get(name, .005); fc = Nn @ d
        for i in range(3): C[:, c, i] = smp(a2[..., i])
        w_ = vis * ss(.10, .65, fc) * ss(.8, 4, np.minimum(smp(e), smp(near) + 1.)); r_ = 1 if name in ('hands', 'belt', 'braidL', 'braidR', 'bracers') else 2 if s == 'Head' else 3; m = np.full(own.shape, np.inf, 'f4'); m[own] = w_; m = ndimage.minimum_filter(m, 2 * r_ + 1); m[~own] = 0; k_ = ndimage.gaussian_filter(own.astype('f4'), r_); W[:, c] = np.minimum(w_, (ndimage.gaussian_filter(m, r_) / np.maximum(k_, 1e-3))[own] * 1.15)      # runs out softly before a place it cannot see
    Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{name}.png'); p = W ** 4; den = p.sum(1); col = (C * p[..., None]).sum(1) / np.maximum(den, 1e-9)[:, None]; np.savez(O / f'p_{name}.npz', idx=np.flatnonzero(own.ravel()), col=col, w=W.max(1)); return f'{name}: ' + '; '.join(rep) + f' | well seen {(W.max(1) > .5).mean():.2f}, at all {(W.max(1) > .05).mean():.2f}'
if __name__ == '__main__':
    with ProcessPoolExecutor(6) as ex:
        for r in ex.map(one, sys.argv[1:] or SHEETS): print(r, flush=True)
