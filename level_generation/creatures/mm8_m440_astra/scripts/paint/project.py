"""Paint, step 7: project.py [set ...]: painted views (references_repaint/<set>_<view>.png) -> texels, only faces the view really sees; each picture is first moved onto its render (shift, scale), then all four are brought
to one tone where they overlap. -> work/t/proj/<set>.npz: per atlas idx (flat texel), C, best (0..1 how well seen)"""
import sys
from base import *
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
O = WD / 'proj'; O.mkdir(exist_ok=True); S = 1254; m = load(); lab = m['part'].astype(str); MATS = json.loads((WD / 'mats.json').read_text())
def figure(im):
    a = np.asarray(im, 'f4') / 255; b = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); g = np.abs(np.stack([ndimage.gaussian_filter(a[..., c], 1.) for c in range(3)], -1) - b).max(2) < .05; l, _ = ndimage.label(g); e = np.unique(np.r_[l[0], l[-1], l[:, 0], l[:, -1]]); g = ndimage.binary_opening(np.isin(l, e[e > 0]), iterations=2); return ~ndimage.binary_dilation(g, iterations=1)
def warp(h, x): c = h / 2; return A([[1 / x[2], 0], [0, 1 / x[3]]]), A([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1); HAIR = ('Fur', 'Hide', 'Mail', 'Green', 'Oak')
for s in (sys.argv[1:] or list(SETS)):
    L, size = layout(s, m); item, take = items_of(s, m)
    fk = np.flatnonzero(item >= 0); T = m['V'][m['F'][fk]]; fi = item[fk]; fn = unit(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); at = [w for w in ATL if np.isin(w, m['atlas'][fk])]; X, Nn, xi, mt, ia, fam = [], [], [], [], [], []
    for w in at:
        R = raster(w); own = (R['face'] >= 0) & (item[np.maximum(R['face'], 0)] >= 0) & take[np.maximum(R['face'], 0)]; f = R['face'][own]; X.append(R['pos'][own]); Nn.append(R['nor'][own]); xi.append(item[f]); mt.append(A(MATS)[np.load(WD / f'{w}_mat.npz')['mat'][own]]); ia.append(np.flatnonzero(own.ravel())); fam.append(lab[f])
    cut = np.cumsum([0] + [len(i) for i in ia]); X, Nn, xi, mt, fam = (np.concatenate(x) for x in (X, Nn, xi, mt, fam)); nv = len(L); C = np.zeros((len(X), nv, 3), 'f4'); W = np.zeros((len(X), nv), 'f4')
    for j, (view, V_) in enumerate(L.items()):
        pic = REF / f'{s}_{view}.png'
        if not pic.exists(): print('MISSING', pic.name); continue
        im = Image.open(pic).convert('RGB').resize((S, S), Image.LANCZOS); d, r_, u_ = V_['d'], V_['r'], V_['u']; co_, oo = A(V_['c']), A(V_['o'])
        px = lambda p, i: np.stack([(.5 + (((p - co_[i]) @ r_) + oo[i][..., 0]) / size) * S, (.5 - (((p - co_[i]) @ u_) + oo[i][..., 1]) / size) * S], -1)
        z = np.full((S, S), -9., 'f4'); k = np.flatnonzero(fn @ d > 0); gp = np.stack([px(T[k][:, c], fi[k]) for c in range(3)], 1); dep = T[k] @ d
        for i, r, c, b in tri_raster(gp, S, S, 0): z[r, c] = np.maximum(z[r, c], b @ dep[i])
        z = ndimage.grey_closing(z, (3, 3)); sil = z > -5; fig = figure(im); small = lambda q: ndimage.gaussian_filter(q.astype('f4'), 3)[::4, ::4]; A_, B_ = small(fig), small(sil)
        def cost(x): M, t = warp(B_.shape[0], [x[0] / 4, x[1] / 4, x[2], x[3]]); Mi = np.linalg.inv(M); return ((ndimage.affine_transform(A_, Mi, -Mi @ t, order=1) - B_) ** 2).mean()
        best = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=220)).x; note = ''
        if np.abs(best[2:] - 1).max() > (.06 if s.startswith('club') else .04) or np.abs(best[:2]).max() > 20: note = ' REFUSED ' + str(best.round(3)); best = A([0., 0., 1., 1.])
        M, t = warp(S, best); Mi = np.linalg.inv(M); arr = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(arr[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5
        print(f'{s}_{view}: outline {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}, shift {best[0]:.1f},{best[1]:.1f} px, scale {best[2]:.4f},{best[3]:.4f}{note}', flush=True)
        i = ndimage.distance_transform_edt(~ndimage.binary_erosion(sil & mf, iterations=2), return_distances=False, return_indices=True); al = al[tuple(i)]; e = ndimage.distance_transform_edt(sil); step = ndimage.maximum_filter(z, 3) - ndimage.minimum_filter(z, 3); inn = ndimage.distance_transform_edt(step < .02 * size); u = px(X, xi); co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda q: ndimage.map_coordinates(q, co, order=1, mode='nearest'); face = Nn @ d
        for c in range(3): C[:, j, c] = smp(al[..., c])
        W[:, j] = (np.abs(X @ d - smp(z)) < .008) * ss(.10, .65, face) * ss(.8, 4, np.minimum(smp(e), smp(inn)))
    if s == 'face':                                        # eyes, nose and mouth come from the front picture alone: the side pictures draw them a little elsewhere
        ex = np.r_[[X[np.char.startswith(fam, 'Eye')]]][0]; zt = X[np.char.startswith(fam, 'Tusk')][:, 2].min(); k = (1 - ss(.075, .10, np.abs(X[:, 0]))) * ss(zt - .05, zt - .02, X[:, 2]) * ss(.03, .15, W[:, 0]); W[:, 1:] *= (1 - k)[:, None]
    gain = np.ones((nv, 3))
    vn = list(L)
    for j, ref in [(vn.index(a), [vn.index(b) for b in B_ if b in vn]) for a, B_ in ((('left', ['front' if 'front' in vn else 'back']), ('right', ['front' if 'front' in vn else 'back'])) + ((('back', ['left', 'right'] if 'left' in vn else ['front']),) if 'front' in vn else ()) + (('top', ['front', 'left', 'back', 'right']), ('under', ['front', 'left', 'right']))) if a in vn]:
        num, den = [], []
        for r in ref:
            for q in np.unique(mt):                        # colour is only compared within one material
                k = (np.minimum(W[:, j], W[:, r]) > .25) & (mt == q)
                if k.sum() > 300: num.append(np.median(C[k, r] * gain[r], 0) * k.sum()); den.append(np.median(C[k, j], 0) * k.sum())
        if num: gain[j] = np.clip(np.sum(num, 0) / np.maximum(np.sum(den, 0), 1e-4), .7, 1.4)
    C *= gain[None]; w = W ** np.where(np.isin(mt, HAIR), 24, 5)[:, None]; b = W.max(1); out = ((C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]).astype('f4'); print(f'{s}: gains {gain.round(2).tolist()} seen well {(b > .5).mean():.2f}, at all {(b > .05).mean():.2f}', flush=True)
    sv = dict(atlas=A(at))
    for i, w_ in enumerate(at): q = slice(cut[i], cut[i + 1]); sv.update({f'{w_}_idx': ia[i], f'{w_}_C': out[q], f'{w_}_best': b[q].astype('f4')})
    np.savez(O / f'{s}.npz', **sv)
