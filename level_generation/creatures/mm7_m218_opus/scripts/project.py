"""Paint, step 2: painted views (references_repaint/<set>_<view>.png) -> texels of the frozen UVs. Each view is first moved onto its render (shift and scale of the outline), sampled only where the view really sees the surface, then brought to one tone
where views overlap. project.py [set ...] -> work/repaint/proj_<set>.npz (idx flat texel, C colour, best 0..1 how well seen)."""
import sys
import bvh, raster, sets
from sets import *
from repaint_views import depth, S_
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
O = P / 'work/repaint'; REF = P / 'references_repaint'; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1)
def figure(im):
    """what is not the plain background that touches the picture's edge"""
    a = np.asarray(im, 'f4') / 255; b = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); g = np.abs(np.stack([ndimage.gaussian_filter(a[..., c], 1.) for c in range(3)], -1) - b).max(2) < .06; lab, _ = ndimage.label(g); e = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]); g = ndimage.binary_opening(np.isin(lab, e[e > 0]), iterations=2); return ~ndimage.binary_dilation(g, iterations=1)
def warp(h, x): c = h / 2; return np.array([[1 / x[2], 0], [0, 1 / x[3]]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
def run(s):
    D = SETS[s]; which = D['which']; q = GEO[which]; R = raster.load(which); L, size = layout(s); item = np.full(len(q['f']), -1); [item.__setitem__(m, i) for i, (m, _) in enumerate(D['items'])]; own = (R['face'] >= 0) & (item[R['face']] >= 0); X, Nn, it = R['pos'][own], R['nor'][own], item[R['face'][own]]; nv = len(L); C = np.zeros((len(X), nv, 3), 'f4'); W = np.zeros((len(X), nv), 'f4')
    for j, view in enumerate(L):
        im = Image.open(REF / f'{s}_{view}.png').convert('RGB').resize((S_, S_), Image.LANCZOS); face, b, itp = depth(s, view, L, size); sil = (face >= 0).reshape(S_, S_); r_, u_, d_, c_, o_ = (np.stack([np.atleast_1d(l[k]) for l in L[view]]) for k in ('r', 'u', 'd', 'c', 'o')); z = np.full(S_ * S_, -9., 'f4'); k = face >= 0; pt = (q['v'][q['f'][face[k]]] * b[k][..., None]).sum(1); z[k] = (pt * d_[itp[k]]).sum(1); z = z.reshape(S_, S_); idm = itp.reshape(S_, S_)
        fig = figure(im); small = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]; A_, B_ = small(fig), small(sil)
        def cost(x): M, t = warp(B_.shape[0], [x[0] / 4, x[1] / 4, x[2], x[3]]); Mi = np.linalg.inv(M); return ((ndimage.affine_transform(A_, Mi, -Mi @ t, order=1) - B_) ** 2).mean()
        best = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=240)).x; best = best if cost([0, 0, 1, 1]) > 1.15 * cost(best) and np.abs(best[:2]).max() < 10 else np.array([0, 0, 1, 1.]); M, t = warp(S_, best); Mi = np.linalg.inv(M); arr = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(arr[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5
        print(f'{s}_{view}: outline {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}, shift {best[0]:.1f},{best[1]:.1f} px, scale {best[2]:.4f},{best[3]:.4f}', flush=True); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{s}_{view}.png')
        i = ndimage.distance_transform_edt(~ndimage.binary_erosion(sil & mf, iterations=2), return_distances=False, return_indices=True); al = al[tuple(i)]; e = ndimage.distance_transform_edt(sil); step = ndimage.maximum_filter(z, 3) - ndimage.minimum_filter(z, 3); inn = ndimage.distance_transform_edt(step < .02 * size)
        rr, uu, dd = r_[it], u_[it], d_[it]; v = X - c_[it]; co = [(.5 - (v * uu).sum(1) / size) * S_ - .5, (.5 + ((v * rr).sum(1) + o_[it, 0]) / size) * S_ - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='nearest'); zz = ndimage.map_coordinates(z, co, order=0, mode='nearest'); vis = np.abs((X * dd).sum(1) - zz) < D['tol'] * (1 + 1.5 / np.maximum((Nn * dd).sum(1), .3) / 3)
        for c in range(3): C[:, j, c] = smp(al[..., c])
        W[:, j] = vis * ss(.10, .65, (Nn * dd).sum(1)) * ss(.8, 4, np.minimum(smp(e), smp(inn)))
        if s == 'face' and view in ('left', 'right'):      # leaf paint and brows of the side pictures stay out: they never lie exactly on those of the front picture
            sm = ndimage.gaussian_filter(al, (1.5, 1.5, 0)); g_ = (sm[..., 1] > sm[..., 0] * .87) & sil; w_ = smp(ndimage.gaussian_filter(ndimage.binary_dilation(g_, iterations=14).astype('f4'), 2)); dk = smp(ndimage.gaussian_filter(ndimage.binary_dilation((sm.mean(-1) < .30) & sil, iterations=6).astype('f4'), 2)) * (X[:, 2] > 1.560) * (X[:, 2] < 1.612) * (X[:, 1] < -.052); W[:, j] *= np.where(R['part'][own] == NAMES.index('skin'), 1 - np.clip(1.4 * np.maximum(w_ * (X[:, 1] < -.03), dk), 0, 1), 1)
    if s == 'face': wd = .016 * ss(1.490, 1.512, X[:, 2]) * ss(1.615, 1.605, X[:, 2]); k = (1 - ss(.040 + wd, .056 + wd, np.abs(X[:, 0]))) * ss(1.44, 1.46, X[:, 2]) * (X[:, 1] < -.025) * ss(.03, .12, W[:, 0]); W[:, 1:] *= (1 - k)[:, None]      # round eyes, nose and mouth only the front picture counts
    kind = R['part'][own] if s == 'face' else np.zeros(len(X), int); G_ = []
    for kn in np.unique(kind):
     km = kind == kn; gain = np.ones((nv, 3)); grn = (C[..., 1] > C[..., 0]) if s == 'face' else np.zeros(C.shape[:2], bool)
     for j, ref in ((1, [0]), (3, [0]), (2, [1, 3])) if nv == 4 else ():
        num, den = [], []
        for r in ref:
            m = (np.minimum(W[:, j], W[:, r]) > .30) & km & ~grn[:, j] & ~grn[:, r]
            if m.sum() > 300: num.append(np.median(C[m, r] * gain[r], 0) * m.sum()); den.append(np.median(C[m, j], 0) * m.sum())
        if num: gain[j] = np.clip(np.sum(num, 0) / np.maximum(np.sum(den, 0), 1e-4), .75, 1.33)
     C[km] *= gain[None]; G_.append(gain.round(2).tolist())
    w = W ** 4; best = W.max(1); out = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]; np.savez(O / f'proj_{s}.npz', idx=np.flatnonzero(own.ravel()), C=out.astype('f4'), best=best.astype('f4')); print(f'{s}: gains {G_} seen well {(best > .5).mean():.2f}, at all {(best > .05).mean():.2f}', flush=True)
if __name__ == '__main__': [run(s) for s in sys.argv[1:] or SETS]
