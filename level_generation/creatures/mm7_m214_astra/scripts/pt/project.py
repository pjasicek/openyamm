"""Paint, step 2: painted views (references_repaint/<set>_<view>.png) -> texels of the frozen UVs. Each view is first moved onto its render (shift and scale of the outline), sampled only where the view really sees the surface, then brought to one tone
where views overlap. project.py [set ...] -> work/pt/proj_<set>.npz (idx flat texel, C colour, best 0..1 how well seen)."""
import sys
import raster
from sets import *
from repaint_views import depth, S_
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
O = OUT; REF = P / 'references_repaint'; iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1)
def figure(im):
    """what is not the plain background that touches the picture's edge"""
    a = np.asarray(im, 'f4') / 255; b = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); g = np.abs(np.stack([ndimage.gaussian_filter(a[..., c], 1.) for c in range(3)], -1) - b).max(2) < .06; lab, _ = ndimage.label(g); e = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]); g = ndimage.binary_opening(np.isin(lab, e[e > 0]), iterations=2); return ~ndimage.binary_dilation(g, iterations=1)
E_ = EYE
def warp(h, x): c = h / 2; return np.array([[1 / x[2], 0], [0, 1 / x[3]]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
def run(s):
    D = SETS[s]; which = D['which']; q = GEO[which]; A_ = ALL_; R = raster.load(which); L, size = layout(s); size = float(size); item = np.full(len(q['f']), -1); [item.__setitem__(m[CUT[which]], i) for i, m in enumerate(D['own'])]; own = (R['face'] >= 0) & (item[R['face']] >= 0); kind_ = q['grp'][R['face'][own]]; X, Nn, it = R['pos'][own], R['nor'][own], item[R['face'][own]]; nv = len(L); C = np.zeros((len(X), nv, 3), 'f4'); W = np.zeros((len(X), nv), 'f4')
    for j, view in enumerate(L):
        im = Image.open(REF / f'{s}_{view}.png').convert('RGB').resize((S_, S_), Image.LANCZOS); face, b, itp = depth(s, view, L, size); sil = (face >= 0).reshape(S_, S_); r_, u_, d_, c_, o_, k_ = (np.stack([np.atleast_1d(l[k]) for l in L[view]]) for k in ('r', 'u', 'd', 'c', 'o', 'k')); z = np.full(S_ * S_, -9., 'f4'); k = face >= 0; pt = (A_['v'][A_['f'][face[k]]] * b[k][..., None]).sum(1); z[k] = (pt * d_[itp[k]]).sum(1); z = z.reshape(S_, S_); idm = itp.reshape(S_, S_)
        fig = figure(im); small = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]; SA, SB = small(fig), small(sil)
        def cost(x): M, t = warp(SB.shape[0], [x[0] / 4, x[1] / 4, x[2], x[3]]); Mi = np.linalg.inv(M); return ((ndimage.affine_transform(SA, Mi, -Mi @ t, order=1) - SB) ** 2).mean()
        best = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=240)).x; best = best if cost([0, 0, 1, 1]) > 1.15 * cost(best) and np.abs(best[:2]).max() < 10 else np.array([0, 0, 1, 1.]); M, t = warp(S_, best); Mi = np.linalg.inv(M); arr = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(arr[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5
        print(f'{s}_{view}: outline {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}, shift {best[0]:.1f},{best[1]:.1f} px, scale {best[2]:.4f},{best[3]:.4f}', flush=True); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / 'in' / f'al_{s}_{view}.png')
        i = ndimage.distance_transform_edt(~ndimage.binary_erosion(sil & mf, iterations=2), return_distances=False, return_indices=True); al = al[tuple(i)]; e = ndimage.distance_transform_edt(sil); step = ndimage.maximum_filter(z, 3) - ndimage.minimum_filter(z, 3); inn = ndimage.distance_transform_edt(step < .02 * size)
        rr, uu, dd = r_[it], u_[it], d_[it]; v = X - c_[it]; co = [(.5 - k_[it, 0] * (v * uu).sum(1) / size) * S_ - .5, (.5 + (k_[it, 0] * (v * rr).sum(1) + o_[it, 0]) / size) * S_ - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='nearest'); zz = ndimage.map_coordinates(z, co, order=0, mode='nearest'); vis = np.abs((X * dd).sum(1) - zz) < D['tol'] * (1 + 1.5 / np.maximum((Nn * dd).sum(1), .3) / 3)
        for c in range(3): C[:, j, c] = smp(al[..., c])
        W[:, j] = vis * ss(.10, .65, (Nn * dd).sum(1)) * (np.maximum(ss(.8, 4, np.minimum(smp(e), smp(inn))) * .30, ss(4, 18, np.minimum(smp(e), smp(inn)))) * np.where(kind_ == NAMES.index('face'), 1, 0) + ss(.8, 4, np.minimum(smp(e), smp(inn))) * (kind_ != NAMES.index('face')) if s == 'face' else ss(.8, 4, np.minimum(smp(e), smp(inn))))
    RAW = W.copy()
    if s == 'face':                                        # round eyes, nose and mouth only the front picture counts
        ez = E_[2]; k = (1 - ss(.040, .054, np.abs(X[:, 0]))) * ss(ez - .100, ez - .085, X[:, 2]) * (X[:, 1] < E_[1] + .025) * ss(.03, .12, W[:, 0]) * (kind_ == NAMES.index('face')); W[:, 1:] *= (1 - k)[:, None]
    kind = kind_; G_ = []
    for kn in np.unique(kind):
     km = kind == kn; gain = np.ones((nv, 3)); grn = np.zeros(C.shape[:2], bool)
     for j, ref in ((1, [0]), (3, [0]), (2, [1, 3])) if nv >= 4 else ():
        num, den = [], []
        for r in ref:
            m = (np.minimum(W[:, j], W[:, r]) > .30) & km & ~grn[:, j] & ~grn[:, r]
            if m.sum() > 300: num.append(np.median(C[m, r] * gain[r], 0) * m.sum()); den.append(np.median(C[m, j], 0) * m.sum())
        if num: gain[j] = np.clip(np.sum(num, 0) / np.maximum(np.sum(den, 0), 1e-4), .75, 1.33)
     C[km] *= gain[None]; G_.append(gain.round(2).tolist())
    fine = [NAMES.index(x) for x in ('hair', 'fur', 'trousers', 'pocket', 'fletch', 'feather', 'cord', 'live_fletch') if x in NAMES]; w = np.where(np.isin(kind, fine)[:, None], (W / np.maximum(W.max(1, keepdims=True), 1e-6)) ** 30, W ** 4); best = W.max(1);      # hairs, threads, barbs: one picture wins, two laid over each other are mush
    if s == 'face':                                        # the outer cheek (war paint, scar) comes from the side pictures alone, with one even change-over 12 mm wide: two pictures of one brush stroke never lie on each other, and no weight jumps
        ez = E_[2]; side = RAW[:, [1, 3]].max(1); K = ss(.036, .048, np.abs(X[:, 0])) * ss(.03, .25, side); rg = ss(ez - .135, ez - .120, X[:, 2]) * ss(ez - .004, ez - .016, X[:, 2]) * ss(E_[1] + .062, E_[1] + .045, X[:, 1]) * ss(.02, .15, RAW[:, 0] + side) * (kind == NAMES.index('face')); w = w / np.maximum(w.sum(1, keepdims=True), 1e-12)
        w2 = np.zeros_like(w); w2[:, 0] = 1 - K; q_ = RAW[:, [1, 3]] ** 4; w2[:, [1, 3]] = q_ / np.maximum(q_.sum(1, keepdims=True), 1e-12) * K[:, None]; w = w * (1 - rg)[:, None] + w2 * rg[:, None]; best = np.maximum(best, rg * np.maximum(RAW[:, 0] * (1 - K), side * K))
    out = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]
    if s in ('face', 'arms', 'hands', 'feet', 'trousers'):  # two bands: the soft tone of the views is mixed over about 1 cm, only the fine detail over the sharp border; without this the edge of a view shows as a line on the cheek
        h = .003; lo = X.min(0) - 6 * h; sh = np.ceil((X.max(0) + 6 * h - lo) / h).astype(int); ix = np.ravel_multi_index(tuple(((X - lo) / h).astype(int).T), sh); up = ((X - lo) / h - .5).T
        for kn in np.unique(kind):
            km = kind == kn; bl = lambda v: ndimage.gaussian_filter(np.bincount(ix[km], v, minlength=sh.prod()).reshape(sh), 3); at = lambda g_: ndimage.map_coordinates(g_, up[:, km], order=1, mode='nearest'); wn = w[km] / np.maximum(w[km].sum(1, keepdims=True), 1e-12) * (w[km].sum(1, keepdims=True) > 1e-9); d1 = np.maximum(at(bl(np.ones(km.sum()))), 1e-9); low = np.zeros((km.sum(), 3)); den = np.zeros(km.sum()); mix = np.zeros((km.sum(), 3))
            for j in range(nv):
                g_ = np.minimum(RAW[km, j], 1) ** 2; q_ = bl(g_); dj = at(q_); lj = np.stack([at(bl(g_ * C[km, j, c])) for c in range(3)], -1) / np.maximum(dj, 1e-9)[:, None]; ok_ = ss(.004, .04, dj / d1); wj = at(bl(wn[:, j])) / d1 * ok_; low += lj * wj[:, None]; den += wj; mix += lj * wn[:, j:j + 1]
            low /= np.maximum(den, 1e-9)[:, None]; good_ = (den > 1e-3) & (wn.sum(1) > .5); r_f = np.where(good_[:, None], np.clip(low / np.maximum(mix, .02), .7, 1.4), 1); out[km] *= r_f
    out = out.astype('f4'); np.savez(O / f'proj_{s}.npz', idx=np.flatnonzero(own.ravel()), C=out.astype('f4'), best=best.astype('f4')); print(f'{s}: gains {G_} seen well {(best > .5).mean():.2f}, at all {(best > .05).mean():.2f}', flush=True)
if __name__ == '__main__': [run(s) for s in sys.argv[1:] or SETS]
