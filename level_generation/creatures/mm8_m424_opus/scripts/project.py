"""Paint, step 2: painted views (references_repaint/<set>_<view>.png) -> texels of the frozen UVs, front faces that the view really sees only; the views of a set are first moved onto their
render (shift and scale), then brought to one tone where they overlap. project.py [set ...] -> work/repaint/proj_<set>.npz (idx flat texel, C mixed colour, best 0..1 how well seen) at 2048."""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
import raster
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; R = P / 'references_repaint'; N = 2048; S = 1254; names = [str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]; base = np.array([n.split('.')[0] for n in names]); L = np.array([.2126, .7152, .0722])
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def figure(im):
    a = np.asarray(im, 'f4') / 255; b = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); g = np.abs(np.stack([ndimage.gaussian_filter(a[..., c], 1.) for c in range(3)], -1) - b).max(2) < .035; lab, _ = ndimage.label(g); e = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]); g = ndimage.binary_opening(np.isin(lab, e[e > 0]), iterations=3); return ~ndimage.binary_dilation(g, iterations=1)      # the ground is what hangs together with the border: silver hair is as grey as the ground
def warp(h, x): c = h / 2; return np.array([[1 / x[2], 0], [0, 1 / x[3]]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1)
TOL = dict(face=.0025, shirt=.004, trousers=.004, bootl=.003, bootr=.003, vest=.004, belt=.003, handl=.0012, handr=.0012)
for s in (sys.argv[1:] or list(TOL)):
    info = json.loads((O / f'views_{s}.json').read_text()); q = np.load(P / f"work/geo_{info['which']}.npz"); Ra = raster.load(info['which'], N); keep = np.array([names[i] in info['parts'] or base[i] in info['parts'] for i in range(len(names))]); F = q['f'][keep[q['part']] & ~q['lin']]; T = q['v'][F]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    own = (Ra['part'] >= 0) & keep[Ra['part']] & ~q['lin'][Ra['face']]; X = Ra['pos'][own]; Nn = Ra['nor'][own]; ctr, size = np.array(info['centre']), info['size']; C = np.zeros((len(X), 4, 3), 'f4'); W = np.zeros((len(X), 4), 'f4')
    for j, (view, (az, _)) in enumerate(info['views'].items()):
        im = Image.open(R / f'{s}_{view}.png').convert('RGB').resize((S, S), Image.LANCZOS); a = math.radians(az); d = np.array([math.sin(a), -math.cos(a), 0]); right = np.array([math.cos(a), math.sin(a), 0]); px = lambda p: np.stack([(.5 + (p - ctr) @ right / size) * S, (.5 - (p - ctr)[..., 2] / size) * S], -1)
        z = np.full((S, S), -9., 'f4'); k = fn @ d > 0; g = px(T[k]); dep = (T[k] - ctr) @ d
        for i, r, c, b in raster.tri_raster(g, S, S, 0): z[r, c] = np.maximum(z[r, c], b @ dep[i])
        z = ndimage.grey_closing(z, (3, 3)); sil = z > -5; fig = figure(im); small = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]; A, B = small(fig), small(sil)
        def cost(x): M, t = warp(B.shape[0], [x[0] / 4, x[1] / 4, x[2], x[3]]); Mi = np.linalg.inv(M); return ((ndimage.affine_transform(A, Mi, -Mi @ t, order=1) - B) ** 2).mean()
        best = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=220)).x
        M, t = warp(S, best); Mi = np.linalg.inv(M); arr = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(arr[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5
        print(f'{s}_{view}: outline {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}, shift {best[0]:.1f},{best[1]:.1f} px, scale {best[2]:.4f},{best[3]:.4f}', flush=True); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{s}_{view}.png')
        i = ndimage.distance_transform_edt(~ndimage.binary_erosion(sil & mf, iterations=2), return_distances=False, return_indices=True); al = al[tuple(i)]      # never sample the grey ground
        e = ndimage.distance_transform_edt(sil); step = ndimage.maximum_filter(z, 3) - ndimage.minimum_filter(z, 3); inner = ndimage.distance_transform_edt(step < .02 * size); u = px(X); co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='nearest'); vis = np.abs((X - ctr) @ d - smp(z)) < TOL[s]; face = Nn @ d
        for c in range(3): C[:, j, c] = smp(al[..., c])
        W[:, j] = vis * ss(.10, .65, face) * ss(.8, 4, np.minimum(smp(e), smp(inner)))
    if s == 'face':                                        # round the eyes only the front picture counts: the side pictures draw the eye a little elsewhere and leave a second white beside it
        k = 1 - ss(.052, .070, np.abs(X[:, 0])) * 1.; k *= ss(1.612, 1.626, X[:, 2]) * (1 - ss(1.690, 1.704, X[:, 2])) * (X[:, 1] < -.06) * ss(.03, .12, W[:, 0]); W[:, 1:] *= (1 - k)[:, None]
        zk = np.load(P / 'work/Head_mat.npz'); sk_ = (zk['names'][np.maximum(zk['mat'][own], 0)] == 'skin') & (Ra['part'][own] == names.index('Skin'))
        lum = C @ L; k = (np.abs(X[:, 0]) > .054) & (np.abs(X[:, 0]) < .086) & (X[:, 2] > 1.645) & (X[:, 2] < 1.684) & (X[:, 1] < -.095) & sk_      # the side pictures' own brow tail, a finger's width behind the front picture's
        def put(v): g_ = np.zeros((N, N), 'f4'); g_[own] = v; return g_
        for j in (1, 3):
            h_ = k & (W[:, j] > .05); rb = C[:, j, 0] / np.maximum(C[:, j, 2], .02); d_ = h_ & ((lum[:, j] < .86 * np.median(lum[h_, j])) | (rb < .86 * np.median(rb[h_]))); g_ = np.zeros((N, N), 'f4'); g_[own] = d_; d_ = h_ & (ndimage.gaussian_filter((ndimage.gaussian_filter(g_, 4) > .55).astype('f4'), 7)[own] > .10); gg = lambda v, w, q: ndimage.gaussian_filter(put(v * w), q)[own] / np.maximum(ndimage.gaussian_filter(put(w), q)[own], 1e-3)
            sm = np.clip(ndimage.gaussian_filter(put(d_.astype('f4')), 5)[own] * 1.6, 0, 1); ok_ = ((W[:, j] > .02) & ~d_ & (rb > .8 * np.median(rb[h_]))).astype('f4'); al_ = (W[:, j] > .02).astype('f4'); low = gg(lum[:, j], al_, 5); tone = np.stack([gg(C[:, j, c], ok_, 26) for c in range(3)], -1); C[:, j] = C[:, j] * (1 - sm[:, None]) + sm[:, None] * tone * np.clip(lum[:, j] / np.maximum(low, .02), .75, 1.3)[:, None]      # its fine grain stays, the broad tone is the skin's round it: cutting it out left a pale patch with an edge
            print('brow tail toned down', int(d_.sum()), 'of', int(h_.sum()))
        # temple: where the front picture ends and the side picture begins the broad tones differ and left a curved edge: both take the common broad tone there, each keeps its fine grain
        rg = ss(.044, .058, np.abs(X[:, 0])) * ss(1.655, 1.668, X[:, 2]) * (X[:, 1] < -.05) * sk_; vw = [(W[:, j] > .02) & sk_ for j in range(4)]; gg = lambda v, w, q: ndimage.gaussian_filter(put(v * w), q)[own] / np.maximum(ndimage.gaussian_filter(put(w), q)[own], 1e-3)
        lows = [np.stack([gg(C[:, j, c], vw[j].astype('f4'), 12) for c in range(3)], -1) for j in range(4)]; wide = [ndimage.gaussian_filter(put(W[:, j] * sk_), 40)[own] * vw[j] for j in range(4)]; tot = sum(wide); common = sum(l * w[:, None] for l, w in zip(lows, wide)) / np.maximum(tot, 1e-4)[:, None]
        for j in range(4): g_ = np.clip(common / np.maximum(lows[j], .02), .6, 1.6); m_ = vw[j] & (tot > 1e-3); C[m_, j] *= (1 + (g_ - 1) * rg[:, None])[m_]
        print('temple toned, texels', int((rg > .5).sum()))
    gain = np.ones((4, 3))                                 # one tone: every view is brought to the front view's colour where two views see the same texel (side views first)
    zm = np.load(P / f"work/{info['which']}_mat.npz"); mt = zm['names'][np.maximum(zm['mat'][own], 0)]; skip = ~np.isin(mt, dict(face=['skin'], vest=['vest'], bootl=['boot'], bootr=['boot'], shirt=['shirt']).get(s, list(zm['names']))); b0 = 0
    for j, ref in (((1, [2]), (3, [2]), (0, [1, 3])) if b0 else ((1, [0]), (3, [0]), (2, [1, 3]))):
        num, den = [], []
        for r in ref:
            m = (np.minimum(W[:, j], W[:, r]) > .30) & ~skip
            if m.sum() > 300: num.append(np.median(C[m, r] * gain[r], 0) * m.sum()); den.append(np.median(C[m, j], 0) * m.sum())
        if num: gain[j] = np.clip(np.sum(num, 0) / np.maximum(np.sum(den, 0), 1e-4), .72, 1.35)
    print(s, 'gains', gain.round(2).tolist()); C *= gain[None]; w = W ** 4; best = W.max(1); out = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]; np.savez(O / f'proj_{s}.npz', idx=np.flatnonzero(own.ravel()), C=out.astype('f4'), best=best.astype('f4')); print(f'{s}: seen well {(best > .5).mean():.2f}, at all {(best > .05).mean():.2f}')
