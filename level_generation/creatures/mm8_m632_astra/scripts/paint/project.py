"""Paint, step 2: painted views (references_repaint/<set>_<view>.png) -> texels of the frozen UVs: only front faces that the view really sees; every picture is first moved onto its render (shift and scale), then every item in it (small shift),
then the views are brought to one tone where they overlap. project.py [set ...] -> work/repaint/proj_<set>.npz (idx flat texel, C colour, best 0..1 how well seen) at 2048."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
import geo, sets
P = geo.P; O = P / 'work/repaint'; R = P / 'references_repaint'; N = 2048; S = 1254; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def figure(im):
    a = np.asarray(im, 'f4') / 255; b = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); g = np.abs(np.stack([ndimage.gaussian_filter(a[..., c], 1.) for c in range(3)], -1) - b).max(2) < .07
    lab, _ = ndimage.label(g); e = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]); return ~ndimage.binary_dilation(ndimage.binary_opening(np.isin(lab, e[e > 0]), iterations=2), iterations=1)
def warp(h, x): c = h / 2; return np.diag([1 / x[2], 1 / x[3]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1); small = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]
for s in (sys.argv[1:] or list(sets.SETS)):
    D = sets.SETS[s]; which = D['which']; q = geo.load(which); Ra = geo.raster(which, N); item = np.full(len(q['f']), -1)
    for i, it in enumerate(D['items']): item[sets.pick(q, it)] = i
    Lo, size = sets.layout(s, q); fk = np.flatnonzero(item >= 0); T = q['v'][q['f'][fk]]; fi = item[fk]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    own = (Ra['face'] >= 0) & (item[Ra['face']] >= 0); X = Ra['pos'][own]; Nn = Ra['nor'][own]; xi = item[Ra['face'][own]]; mt = q['mat'][Ra['face'][own]]; K = len(Lo); C = np.zeros((len(X), K, 3), 'f4'); W = np.zeros((len(X), K), 'f4')
    for j, (view, A) in enumerate(Lo.items()):
        im = Image.open(R / f'{s}_{view}.png').convert('RGB').resize((S, S), Image.LANCZOS); d, r_, u_ = A['d'], A['r'], A['u']; co_, oo = np.array(A['c']), np.array(A['o'])
        px = lambda p, i: np.stack([(.5 + ((p - co_[i]) @ r_ + oo[i][..., 0]) / size) * S, (.5 - ((p - co_[i]) @ u_ + oo[i][..., 1]) / size) * S], -1)
        z = np.full((S, S), -9., 'f4'); wh = np.full((S, S), -1, 'i2'); k = np.flatnonzero(fn @ d > 0); gp = np.stack([px(T[k][:, c], fi[k]) for c in range(3)], 1); dep = T[k] @ d
        for i, r, c, b in geo.tri_raster(gp, S, S, 0): z[r, c] = np.maximum(z[r, c], b @ dep[i]); wh[r, c] = fi[k[i]]
        z = ndimage.grey_closing(z, (3, 3)); sil = z > -5; fig = figure(im); A_, B_ = small(fig), small(sil)
        def cost(x): M, t = warp(B_.shape[0], [x[0] / 4, x[1] / 4, x[2], x[3]]); return ((ndimage.affine_transform(A_, M, t, order=1) - B_) ** 2).mean()
        best = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=220)).x
        M, t = warp(S, best); arr = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(arr[..., c], M, t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), M, t, order=1) > .5; note = []
        if len(D['items']) > 1:                             # the painter may set the parts a little closer or wider: each part once more by itself
            near = ndimage.distance_transform_edt(wh < 0, return_distances=False, return_indices=True); zone = wh[tuple(near)]; out, om = al.copy(), mf.copy()
            for i in range(len(D['items'])):
                a_, b_ = small(mf & (zone == i)), small(wh == i); x = minimize(lambda x: ((ndimage.shift(a_, x / 4, order=1) - b_) ** 2).mean(), [0, 0], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0], [8, 0], [0, 8]], maxiter=90)).x; x = np.clip(x, -25, 25); m = zone == i; note.append(x.round(1).tolist())
                for c in range(3): out[..., c][m] = ndimage.shift(al[..., c], x, order=1, mode='nearest')[m]
                om[m] = (ndimage.shift(mf.astype('f4'), x, order=1) > .5)[m]
            al, mf = out, om
        print(f'{s}_{view}: outline {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}, shift {best[0]:.1f},{best[1]:.1f} px, scale {best[2]:.4f},{best[3]:.4f}', 'parts', note, flush=True); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{s}_{view}.png')
        i = ndimage.distance_transform_edt(~ndimage.binary_erosion(sil & mf, iterations=2), return_distances=False, return_indices=True); al = al[tuple(i)]      # never sample the ground
        e = ndimage.distance_transform_edt(sil); step = ndimage.maximum_filter(z, 3) - ndimage.minimum_filter(z, 3); inn = ndimage.distance_transform_edt(step < .02 * size); u = px(X, xi); co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='nearest'); vis = np.abs(X @ d - smp(z)) < D['tol']; face = Nn @ d
        for c in range(3): C[:, j, c] = smp(al[..., c])
        W[:, j] = vis * ss(.10, .65, face) * ss(.8, 4, np.minimum(smp(e), smp(inn)))
    vn = list(Lo)
    if s == 'face':                                        # round eyes, nose and mouth only the front picture counts: the others draw them a little elsewhere
        k = (1 - ss(.040, .056, np.abs(X[:, 0]))) * (X[:, 1] < -.05) * ss(.03, .12, W[:, 0]); W[:, 1:] *= (1 - k)[:, None]
    gain = np.ones((K, 3)); done = [0]; left = list(range(1, K))
    while left:                                             # one tone: the view that overlaps most with those already done comes next; per material, median of the ratio
        cnt = {j: sum(int((np.minimum(W[:, j], W[:, r]) > .25).sum()) for r in done) for j in left}; j = max(cnt, key=cnt.get); left.remove(j); num, den = np.zeros(3), np.zeros(3)
        for r in done:
            for n in np.unique(mt):
                m = (np.minimum(W[:, j], W[:, r]) > .25) & (mt == n)
                if m.sum() > 300: num += np.median(C[m, r] * gain[r], 0) * m.sum(); den += np.median(C[m, j], 0) * m.sum()
        done.append(j)
        if den.any(): gain[j] = np.clip(num / np.maximum(den, 1e-4), .9, 1.12)
    print(s, 'gains', dict(zip(vn, gain.round(2).tolist()))); C *= gain[None]; w = W ** 4; best = W.max(1); out = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]; np.savez(O / f'proj_{s}.npz', idx=np.flatnonzero(own.ravel()), C=out.astype('f4'), best=best.astype('f4')); print(f'{s}: seen well {(best > .5).mean():.2f}, at all {(best > .05).mean():.2f}')
