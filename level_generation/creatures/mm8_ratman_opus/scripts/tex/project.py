"""Paint, step 2: the painted pictures (references_repaint/<set>_<view>.png) -> texels of the frozen UVs, only front faces that the view really sees. Each picture is first moved onto its render (shift and scale), then brought to one tone where two see the same texel.
project.py [set ...] -> work/repaint/proj_<set>.npz (idx flat texel, C colour, best 0..1 how well seen)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
import raster, sets
P = Path(__file__).resolve().parents[2]; WD = P / 'work'; O = WD / 'repaint'; R = P / 'references_repaint'; N, S = 2048, 1254
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def figure(im):
    a = np.asarray(im, 'f4') / 255; b = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); g = np.abs(np.stack([ndimage.gaussian_filter(a[..., c], 1.) for c in range(3)], -1) - b).max(2) < .05; lab, _ = ndimage.label(g); e = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]); g = ndimage.binary_opening(np.isin(lab, e[e > 0]), iterations=2); return ~ndimage.binary_dilation(g, iterations=1)
def warp(h, x): c = h / 2; return np.array([[1 / x[2], 0], [0, 1 / x[3]]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1)
for s in (sys.argv[1:] or list(sets.SETS)):
    D = sets.SETS[s]; which = D['which']; q = np.load(WD / f'frozen/geo_{which}.npz'); Ra = raster.load(which, N); item = np.full(len(q['f']), -1); [item.__setitem__(sets.keep(q, it), i) for i, it in enumerate(D['items'])]; Lo = sets.layout(s, q); V_ = list(Lo); nv = len(V_); fk = np.flatnonzero(item >= 0); T = q['v'][q['f'][fk]]; fi = item[fk]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    own = (Ra['face'] >= 0) & (item[Ra['face']] >= 0); X = Ra['pos'][own]; Nn = Ra['nor'][own]; xi = item[Ra['face'][own]]; C = np.zeros((len(X), nv, 3), 'f4'); W = np.zeros((len(X), nv), 'f4'); zm = np.load(WD / f'{which}_mat.npz'); mt = zm['names'].astype(str)[np.maximum(zm['mat'][own], 0)]
    for j, (view, A) in enumerate(Lo.items()):
        f = R / f'{s}_{view}.png'
        if not f.exists(): print('MISSING', f.name); continue
        im = Image.open(f).convert('RGB').resize((S, S), Image.LANCZOS); size, d, r_, u_ = A['size'], A['d'], A['r'], A['u']; co_, oo = np.array(A['c']), np.array(A['o']); px = lambda p, i: np.stack([(.5 + ((p - co_[i]) @ r_ + oo[i][..., 0]) / size) * S, (.5 - ((p - co_[i]) @ u_ + oo[i][..., 1]) / size) * S], -1)
        z = np.full((S, S), -9., 'f4'); k = np.flatnonzero(fn @ d > 0); gp = np.stack([px(T[k][:, c], fi[k]) for c in range(3)], 1); dep = T[k] @ d
        for i, r, c, b in raster.tri_raster(gp, S, S, 0): z[r, c] = np.maximum(z[r, c], b @ dep[i])
        z = ndimage.grey_closing(z, (3, 3)); sil = z > -5; fig = figure(im); small = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]; A_, B_ = small(fig), small(sil)
        def cost(x): M, t = warp(B_.shape[0], [x[0] / 4, x[1] / 4, x[2], x[3]]); Mi = np.linalg.inv(M); return ((ndimage.affine_transform(A_, Mi, -Mi @ t, order=1) - B_) ** 2).mean()
        best = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=220)).x
        if np.abs(best[2:] - 1).max() > .04 or np.abs(best[:2]).max() > 25: best = np.array([0., 0., 1., 1.])
        if 'win' in D: best = np.array([0., 0., 1., 1.]); fig = sil      # a blade that runs out of the picture gives no hold, and it is as grey as the ground
        M, t = warp(S, best); Mi = np.linalg.inv(M); arr = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(arr[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5
        print(f'{s}_{view}: outline {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}, shift {best[0]:.1f},{best[1]:.1f} px, scale {best[2]:.4f},{best[3]:.4f}', flush=True); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{s}_{view}.png')
        i = ndimage.distance_transform_edt(~ndimage.binary_erosion(sil & mf, iterations=2), return_distances=False, return_indices=True); al = al[tuple(i)]      # never sample the ground
        e = ndimage.distance_transform_edt(sil); step = ndimage.maximum_filter(z, 3) - ndimage.minimum_filter(z, 3); inn = ndimage.distance_transform_edt(step < .02 * size); u = px(X, xi); co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='nearest'); vis = np.abs(X @ d - smp(z)) < D['tol']; face = Nn @ d
        for c in range(3): C[:, j, c] = smp(al[..., c])
        W[:, j] = vis * ss(.10, .65, face) * ss(.8, 4, np.minimum(smp(e), smp(inn)))
    if s == 'head':                                        # the eyes and their lids from the side pictures alone, the nose from the front alone: the pictures draw them a little elsewhere
        k = np.isin(mt, ('lid', 'eye')); W[k, V_.index('front')] *= .02; W[k, V_.index('top')] *= .02; k = mt == 'nose'; W[k, V_.index('left')] *= .1; W[k, V_.index('right')] *= .1
    gain = np.ones((nv, 3)); done = [0]
    for j in range(1, nv):                                 # one tone: every view is brought to those before it where both see the same texel
        num, den = [], []
        for r in done:
            m = np.minimum(W[:, j], W[:, r]) > .22
            if m.sum() > 300: num.append(np.median(C[m, r] * gain[r], 0) * m.sum()); den.append(np.median(C[m, j], 0) * m.sum())
        if num: gain[j] = np.clip(np.sum(num, 0) / np.maximum(np.sum(den, 0), 1e-4), .75, 1.33)
        done.append(j)
    print(s, 'gains', dict(zip(V_, gain.round(2).tolist()))); C *= gain[None]; w = W ** np.where(np.isin(mt, ('fur', 'ear', 'eye', 'lid', 'lace')), 20, 5)[:, None]; best = W.max(1)      # hair comes from the best view alone: two paintings of it do not mix
    out = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-20)[:, None]; np.savez(O / f'proj_{s}.npz', idx=np.flatnonzero(own.ravel()), C=out.astype('f4'), best=best.astype('f4')); print(f'{s}: seen well {(best > .5).mean():.2f}, at all {(best > .05).mean():.2f}')
