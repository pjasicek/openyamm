"""Paint, step 2: painted views (references_repaint/<set>_<view>.png) -> texels of the frozen UVs, front faces that the view really sees only; the views are first moved onto their render (shift and scale), then brought to one
tone where they overlap. project.py [set ...] -> work/repaint/proj_<set>.npz (idx flat texel, C mixed colour, best 0..1 how well seen) at 2048."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
import raster, sets
P = Path(__file__).resolve().parents[1]; WD = P / 'work'; O = WD / 'repaint'; R = P / 'references_repaint'; N = 2048; S = 1254
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def figure(im):
    a = np.asarray(im, 'f4') / 255; b = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); g = np.abs(np.stack([ndimage.gaussian_filter(a[..., c], 1.) for c in range(3)], -1) - b).max(2) < .05; lab, _ = ndimage.label(g); e = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]); g = ndimage.binary_opening(np.isin(lab, e[e > 0]), iterations=2); return ~ndimage.binary_dilation(g, iterations=1)
def ground(a, b):                                          # every bit of the painter's ground, also inside openings (figure() counts those as body)
    return ndimage.binary_dilation(ndimage.binary_opening(np.abs(a - b).max(2) < .07, iterations=1), iterations=2)
def warp(h, x): c = h / 2; return np.array([[1 / x[2], 0], [0, 1 / x[3]]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
isred = lambda c: (c[:, 0] - c[:, 1]) / np.maximum(c[:, 0], .03) > .42
iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1)
for s in (sys.argv[1:] or list(sets.SETS)):
    D = sets.SETS[s]; which = D['which']; q = np.load(WD / f'frozen/geo_{which}.npz'); Ra = raster.load(which, N); lab = sets.labels(q); item = np.full(len(lab), -1); [item.__setitem__(np.isin(lab, it), i) for i, it in enumerate(D['items'])]; item[q['lin']] = -1; Lo, size = sets.layout(s, q); fk = np.flatnonzero(item >= 0); T = q['v'][q['f'][fk]]; fi = item[fk]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    own = (Ra['face'] >= 0) & (item[Ra['face']] >= 0); X = Ra['pos'][own]; Nn = Ra['nor'][own]; xi = item[Ra['face'][own]]; C = np.zeros((len(X), 4, 3), 'f4'); W = np.zeros((len(X), 4), 'f4'); mt = np.array(sets.MATS)[sets.mats(q)][Ra['face'][own]]
    for j, (view, A) in enumerate(Lo.items()):
        im = Image.open(R / f'{s}_{view}.png').convert('RGB').resize((S, S), Image.LANCZOS); d, r_, u_ = A['d'], A['r'], A['u']; co_, oo = np.array(A['c']), np.array(A['o'])
        px = lambda p, i: np.stack([(.5 + ((p - co_[i]) @ r_ + oo[i][..., 0]) / size) * S, (.5 - ((p - co_[i]) @ u_ + oo[i][..., 1]) / size) * S], -1)
        z = np.full((S, S), -9., 'f4'); k = np.flatnonzero(fn @ d > 0); gp = np.stack([px(T[k][:, c], fi[k]) for c in range(3)], 1); dep = T[k] @ d
        for i, r, c, b in raster.tri_raster(gp, S, S, 0): z[r, c] = np.maximum(z[r, c], b @ dep[i])
        z = ndimage.grey_closing(z, (3, 3)); sil = z > -5; fig = figure(im); small = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]; A_, B_ = small(fig), small(sil)
        def cost(x): M, t = warp(B_.shape[0], [x[0] / 4, x[1] / 4, x[2], x[3]]); Mi = np.linalg.inv(M); return ((ndimage.affine_transform(A_, Mi, -Mi @ t, order=1) - B_) ** 2).mean()
        best = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=220)).x
        gain = cost([0, 0, 1, 1]) - cost(best); print(f'   {s}_{view}: best {np.round(best, 3)}, cost {cost([0, 0, 1, 1]):.4f} -> {cost(best):.4f}')
        if (np.abs(best[2:] - 1).max() > .03 or np.abs(best[:2]).max() > 15) and not (gain > .35 * cost([0, 0, 1, 1]) and np.abs(best[2:] - 1).max() < .08 and np.abs(best[:2]).max() < 40): best = np.array([0., 0., 1., 1.])      # the painter closed an opening of the render: the picture stays where it is
        M0, t0 = warp(S, best); Mi0 = np.linalg.inv(M0)
        if iou(ndimage.affine_transform(fig.astype('f4'), Mi0, -Mi0 @ t0, order=1) > .5, sil) < iou(fig, sil) - .003: best = np.array([0., 0., 1., 1.])      # never worse than as painted
        M, t = warp(S, best); Mi = np.linalg.inv(M); arr = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(arr[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5; gr = ground(al, np.median(np.r_[arr[:8].reshape(-1, 3), arr[-8:].reshape(-1, 3)], 0))
        print(f'{s}_{view}: outline {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}, shift {best[0]:.1f},{best[1]:.1f} px, scale {best[2]:.4f},{best[3]:.4f}', flush=True); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{s}_{view}.png')
        i = ndimage.distance_transform_edt(~ndimage.binary_erosion(sil & mf & ~gr, iterations=2), return_distances=False, return_indices=True); al = al[tuple(i)]      # never sample the ground
        e = ndimage.distance_transform_edt(sil); step = ndimage.maximum_filter(z, 3) - ndimage.minimum_filter(z, 3); inn = ndimage.distance_transform_edt(step < .02 * size); u = px(X, xi); co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='nearest'); vis = np.abs(X @ d - smp(z)) < D['tol']; face = Nn @ d
        for c in range(3): C[:, j, c] = smp(al[..., c])
        W[:, j] = vis * ss(.10, .65, face) * ss(.8, 4, np.minimum(smp(e), smp(inn)))
    ms = np.isin(mt, ('steel', 'steeldark', 'plate'))                  # the painter's sheen on metal: what depends only on the way the plate faces the painter is light, not steel; the engine makes its own
    for j, A in enumerate(Lo.values()):
        m = ms & (W[:, j] > .02); lum = np.log(np.maximum(C[:, j] @ [.2126, .7152, .0722], .01)); warm = (C[:, j, 0] - C[:, j, 2]) / np.maximum(C[:, j, 0], .03) < .28
        if m.sum() < 3000: continue
        a, b = Nn @ A['r'], Nn @ A['u']; B = np.stack([np.ones(len(a)), a, b, a * a, a * b, b * b, a ** 3, a * a * b, a * b * b, b ** 3, a ** 4, a * a * b * b, b ** 4], 1); k = m & warm & (W[:, j] > .10)
        for _ in range(3): co = np.linalg.lstsq(B[k], lum[k], rcond=None)[0]; r = lum - B @ co; k = m & warm & (W[:, j] > .10) & (np.abs(r) < .45)
        f = B @ co; lo, hi = np.percentile(f[k], [3, 97]); f = np.clip(f, lo, hi) - np.median(f[k]); C[m, j] *= np.exp(-.85 * f[m])[:, None]; print(f'  sheen taken out of view {j}: {np.exp(lo - np.median((B @ co)[k])):.2f} to {np.exp(hi - np.median((B @ co)[k])):.2f}')
    gain = np.ones((4, 3)); skip = np.zeros(len(mt), bool)
    for j, ref in ((1, [0]), (3, [0]), (2, [1, 3])):       # one tone: every view is brought to the front view's colour where two views see the same texel
        num, den = [], []
        for r in ref:
            m = (np.minimum(W[:, j], W[:, r]) > .30) & ~skip & ~isred(C[:, j]) & ~isred(C[:, r]) & (C[:, j].max(1) > .12) & (C[:, r].max(1) > .12)      # the same clean stuff in both pictures, texel by texel
            if m.sum() > 300: num.append(np.median(np.log(np.maximum(C[m, r] * gain[r], .01)) - np.log(np.maximum(C[m, j], .01)), 0) * m.sum()); den.append(m.sum())
        if num: gain[j] = np.clip(np.exp(np.sum(num, 0) / np.sum(den)), .72, 1.35)
    print(s, 'gains', gain.round(2).tolist()); C *= gain[None]; w = W ** np.where(mt == 'mail', 24, 10)[:, None]; best = W.max(1)      # wounds and rust sit a little differently in two paintings: the best view counts nearly alone
    out = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]; np.savez(O / f'proj_{s}.npz', idx=np.flatnonzero(own.ravel()), C=out.astype('f4'), best=best.astype('f4')); print(f'{s}: seen well {(best > .5).mean():.2f}, at all {(best > .05).mean():.2f}')
