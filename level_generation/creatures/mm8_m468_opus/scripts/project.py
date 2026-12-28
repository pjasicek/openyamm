"""Paint, step 2: painted views (references_repaint/<set>_<view>.png) -> texels of the frozen UVs, front faces that the view really sees only; the views are first moved onto their render (shift and scale), then brought to one
tone where they overlap. project.py [set ...] -> work/repaint/proj_<set>.npz (idx flat texel, C mixed colour, best 0..1 how well seen) at 2048."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
import raster, sets
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; R = P / 'references_repaint'; N = 2048; S = 1254
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def figure(im):
    a = np.asarray(im, 'f4') / 255; b = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); g = np.abs(np.stack([ndimage.gaussian_filter(a[..., c], 1.) for c in range(3)], -1) - b).max(2) < .05; lab, _ = ndimage.label(g); e = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]); g = ndimage.binary_opening(np.isin(lab, e[e > 0]), iterations=2); return ~ndimage.binary_dilation(g, iterations=1)
def warp(h, x): c = h / 2; return np.array([[1 / x[2], 0], [0, 1 / x[3]]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
def heal(al, sil, head):
    """stuck-on looking white flakes, and on the head the thin brown skull seams, take the skin round them"""
    G = ndimage.gaussian_filter; mean = lambda m, sg: np.stack([G(al[..., c] * m, sg) for c in range(3)], -1) / np.maximum(G(m.astype('f4'), sg), 1e-3)[..., None]; loc = mean(sil, 14); mx = al.max(2); sat = (mx - al.min(2)) / np.maximum(mx, .05); lum = al.mean(2); ll = loc.mean(2); fl = ndimage.binary_opening(sil & (sat < .115) & (al[..., 2] < loc[..., 2] + .30) & (lum > ll * 1.06) & (al[..., 0] / al[..., 2] > loc[..., 0] / loc[..., 2] + .045), iterations=2); fl = ndimage.binary_dilation(fl, iterations=5) & sil; bad = fl
    if head:
        w = al[..., 0] / np.maximum(al[..., 2], .05); th = w - ndimage.grey_opening(G(w, .6), size=(11, 11)); y = np.arange(S)[:, None]; ln = sil & (th > .035) & (y < 370) & (lum > .22) & (al[..., 0] < al[..., 1] * 1.13); lb, n = ndimage.label(ndimage.binary_dilation(ln, iterations=2)); sl = ndimage.find_objects(lb); long = np.zeros(n + 1, bool); long[1:] = [max(a.stop - a.start for a in q_) > 34 for q_ in sl]; bad = bad | (ndimage.binary_dilation(long[lb], iterations=2) & sil)
    ok = sil & ~bad; f = mean(ok, 7); g = np.where(ok, lum / np.maximum(f.mean(2), .05), 1); g = np.roll(g, (23, 17), (0, 1)).clip(.8, 1.2); t = G(bad.astype('f4'), 1.5)[..., None].clip(0, 1); print('   healed share', round(float(bad.sum() / sil.sum()), 4)); return al * (1 - t) + f * g[..., None] * t
iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1)
for s in (sys.argv[1:] or list(sets.SETS)):
    D = sets.SETS[s]; which = D['which']; q = np.load(P / f'work/frozen/geo_{which}.npz'); Ra = raster.load(which, N); lab = sets.labels(q); item = np.full(len(lab), -1); [item.__setitem__(np.isin(lab, it), i) for i, it in enumerate(D['items'])]; item[q['inn']] = -1; Lo, size = sets.layout(s, q); fk = np.flatnonzero(item >= 0); T = q['v'][q['f'][fk]]; fi = item[fk]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    own = (Ra['face'] >= 0) & (item[Ra['face']] >= 0); X = Ra['pos'][own]; Nn = Ra['nor'][own]; xi = item[Ra['face'][own]]; C = np.zeros((len(X), len(Lo), 3), 'f4'); W = np.zeros((len(X), len(Lo)), 'f4'); zm = np.load(P / f'work/{which}_mat.npz'); mt = zm['names'][np.maximum(zm['mat'][own], 0)]
    for j, (view, A) in enumerate(Lo.items()):
        im = Image.open(R / f'{s}_{view}.png').convert('RGB').resize((S, S), Image.LANCZOS); d, r_, u_ = A['d'], A['r'], A['u']; co_, oo = np.array(A['c']), np.array(A['o'])
        px = lambda p, i: np.stack([(.5 + ((p - co_[i]) @ r_ + oo[i][..., 0]) / size) * S, (.5 - ((p - co_[i]) @ u_ + oo[i][..., 1]) / size) * S], -1)
        z = np.full((S, S), -9., 'f4'); k = np.flatnonzero(fn @ d > 0); gp = np.stack([px(T[k][:, c], fi[k]) for c in range(3)], 1); dep = T[k] @ d
        for i, r, c, b in raster.tri_raster(gp, S, S, 0): z[r, c] = np.maximum(z[r, c], b @ dep[i])
        z = ndimage.grey_closing(z, (3, 3)); sil = z > -5; fig = figure(im); small = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]; A_, B_ = small(fig), small(sil)
        def cost(x): M, t = warp(B_.shape[0], [x[0] / 4, x[1] / 4, x[2], x[3]]); Mi = np.linalg.inv(M); return ((ndimage.affine_transform(A_, Mi, -Mi @ t, order=1) - B_) ** 2).mean()
        best = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=220)).x
        M, t = warp(S, best); Mi = np.linalg.inv(M); arr = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(arr[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5
        print(f'{s}_{view}: outline {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}, shift {best[0]:.1f},{best[1]:.1f} px, scale {best[2]:.4f},{best[3]:.4f}', flush=True)
        i = ndimage.distance_transform_edt(~ndimage.binary_erosion(sil & mf, iterations=2), return_distances=False, return_indices=True); al = al[tuple(i)]      # never sample the ground
        if 'Arm.L' in sum(D['items'], []) or s in ('trunk', 'legs'): al = heal(al, sil, s == 'face')
        Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{s}_{view}.png')
        e = ndimage.distance_transform_edt(sil); step = ndimage.maximum_filter(z, 3) - ndimage.minimum_filter(z, 3); inn = ndimage.distance_transform_edt(step < .02 * size); u = px(X, xi); co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='nearest'); vis = np.abs(X @ d - smp(z)) < D['tol']; face = Nn @ d
        for c in range(3): C[:, j, c] = smp(al[..., c])
        W[:, j] = vis * ss(.10, .65, face) * ss(.8, 4, np.minimum(smp(e), smp(inn)))
    if s == 'face':                                        # round eyes, nose and mouth only the front picture counts: the side pictures draw them a little elsewhere
        k = (1 - ss(.050, .066, np.abs(X[:, 0]))) * ss(1.600, 1.615, X[:, 2]) * ss(1.835, 1.815, X[:, 2]) * (X[:, 1] < -.15) * ss(.03, .12, W[:, 0]); W[:, 1:] *= (1 - k)[:, None]
    gain = np.ones((len(Lo), 3)); skip = np.isin(mt, ['eye', 'lip', 'brow', 'mouth', 'tooth', 'gum', 'tongue']); vn = list(Lo); refs = [(1, [0]), (3, [0]), (2, [1, 3])] + [(4, [0, 2])] * (len(vn) == 5) if len(vn) in (4, 5) else [(0, [1]), (2, [1])] if len(vn) == 3 else []
    for j, ref in refs:       # one tone: every view is brought to the front view's colour where two views see the same texel
        num, den = [], []
        for r in ref:
            m = (np.minimum(W[:, j], W[:, r]) > .30) & ~skip
            if m.sum() > 300: num.append(np.median(C[m, r] * gain[r], 0) * m.sum()); den.append(np.median(C[m, j], 0) * m.sum())
        if num: gain[j] = np.clip(np.sum(num, 0) / np.maximum(np.sum(den, 0), 1e-4), .72, 1.35)
    print(s, 'gains', gain.round(2).tolist()); C *= gain[None]; w = W ** 4; best = W.max(1); out = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]; np.savez(O / f'proj_{s}.npz', idx=np.flatnonzero(own.ravel()), C=out.astype('f4'), best=best.astype('f4')); print(f'{s}: seen well {(best > .5).mean():.2f}, at all {(best > .05).mean():.2f}')
