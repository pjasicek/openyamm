"""Paint, step 2: the painted views (references_repaint/<set>_<view>.png) -> texels of the UVs of uvsets.py, only front faces that the view really sees. Every picture is first moved onto its render (shift and scale), then brought to one tone where two
views see the same place. project.py [set ...] -> <folder>/views/proj_<set>.npz (idx flat texel, C colour, best 0..1 how well seen) at 2048."""
import json, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
import raster
from uvsets import *
from views import SETS, frame, isin
O = Path(os.environ.get('PAINT_OUT', D / 'views')); R = Path(os.environ.get('PAINT_IN', P / 'references_repaint')); N = 2048; S = 1254; G_ = np.load((D if D.name == 'frozen' else P / 'work') / 'rig.npz'); names = [str(x) for x in G_['parts']]; L = np.array([.2126, .7152, .0722])
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def figure(im):
    a = np.asarray(im, 'f4') / 255; b = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); g = np.abs(np.stack([ndimage.gaussian_filter(a[..., c], 1.) for c in range(3)], -1) - b).max(2) < .06; lab, _ = ndimage.label(g); e = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]); cnt = np.bincount(lab.ravel()); g = np.isin(lab, e[e > 0]) | (cnt[lab] > 400) & (lab > 0); g = ndimage.binary_opening(g, iterations=2); return ~ndimage.binary_dilation(g, iterations=1)
def warp(h, x): c = h / 2; return np.array([[1 / x[2], 0], [0, 1 / x[3]]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1)
TOL = dict(face=.0025, hair=.006, body=.003, armour=.003, flapf=.004, flapb=.004, glovel=.0025, glover=.0025, boot=.004); SKIN = [i for i, n in enumerate(names) if material(n) == 'skin']; HAIR = [i for i, n in enumerate(names) if material(n) == 'hair']; EZ = float(np.mean([G_['v'][G_['part'] == names.index('Eye.' + k)].mean(0)[2] for k in 'LR']))
def soft(X, val, w, sig, h=.0025):
    """weighted mean of val in space round every texel, and how much weight is there"""
    lo = X.min(0) - .02; sh = np.ceil((X.max(0) + .02 - lo) / h).astype(int); i = np.ravel_multi_index(tuple(((X - lo) / h).astype(int).T), sh); u = ((X - lo) / h - .5).T; b = lambda q: ndimage.map_coordinates(ndimage.gaussian_filter(np.bincount(i, q, minlength=sh.prod()).reshape(sh), sig / h), u, order=1, mode='nearest'); d = b(w); return np.stack([b(w * val[:, c]) for c in range(val.shape[1])], -1) / np.maximum(d, 1e-9)[:, None], d / np.maximum(b(np.ones(len(X))), 1e-9)
for s in (sys.argv[1:] or list(TOL)):
    info = json.loads((O / f'views_{s}.json').read_text()); q = np.load(D / f"geo_{info['which']}.npz"); Ra = raster.load(info['which'], N); keep = isin(names, info['own']); shown = isin(names, info['show']); T = np.concatenate([z_['v'][z_['f'][shown[z_['part']] & ~z_['lin']]] for z_ in (np.load(D / f'geo_{w_}.npz') for w_ in ('Head', 'Body'))]); fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    own = (Ra['part'] >= 0) & keep[Ra['part']] & ~q['lin'][Ra['face']]; X = Ra['pos'][own]; Nn = Ra['nor'][own]; ctr, size = np.array(info['centre']), info['size']; nv = len(info['views']); C = np.zeros((len(X), nv, 3), 'f4'); W = np.zeros((len(X), nv), 'f4'); vn = list(info['views'])
    for j, (view, d) in enumerate(info['views'].items()):
        im = Image.open(R / f'{s}_{view}.png').convert('RGB').resize((S, S), Image.LANCZOS); d, right, up = frame(d); px = lambda p: np.stack([(.5 + (p - ctr) @ right / size) * S, (.5 - (p - ctr) @ up / size) * S], -1)
        z = np.full((S, S), -9., 'f4'); k = fn @ d > 0; g = px(T[k]); dep = (T[k] - ctr) @ d
        for i, r, c, b in raster.tri_raster(g, S, S, 0): z[r, c] = np.maximum(z[r, c], b @ dep[i])
        z = ndimage.grey_closing(z, (3, 3)); sil = z > -5; fig = figure(im); small = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]; A, B = small(fig), small(sil)
        def cost(x): M, t = warp(B.shape[0], [x[0] / 4, x[1] / 4, x[2], x[3]]); Mi = np.linalg.inv(M); return ((ndimage.affine_transform(A, Mi, -Mi @ t, order=1) - B) ** 2).mean()
        best = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=220)).x
        M, t = warp(S, best); Mi = np.linalg.inv(M); arr = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(arr[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5
        print(f'{s}_{view}: outline {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}, shift {best[0]:.1f},{best[1]:.1f} px, scale {best[2]:.4f},{best[3]:.4f}', flush=True); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{s}_{view}.png')
        i = ndimage.distance_transform_edt(~ndimage.binary_erosion(sil & mf, iterations=2), return_distances=False, return_indices=True); al = al[tuple(i)]      # never sample the plain ground
        e = ndimage.distance_transform_edt(sil); step = ndimage.maximum_filter(z, 3) - ndimage.minimum_filter(z, 3); inner = ndimage.distance_transform_edt(step < .02 * size); u = px(X); co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='nearest'); vis = np.abs((X - ctr) @ d - smp(z)) < TOL[s]; facing = Nn @ d
        for c in range(3): C[:, j, c] = smp(al[..., c])
        W[:, j] = vis * ss(.10, .65, facing) * ss(.8, 4, np.minimum(smp(e), smp(inner)))
    if s == 'face':                                        # round eyes, brows and mouth only the front picture counts: the side pictures draw them a little elsewhere
        k = (1 - ss(.044, .058, np.abs(X[:, 0]))) * ss(EZ - .100, EZ - .088, X[:, 2]) * (1 - ss(EZ + .050, EZ + .065, X[:, 2])) * (X[:, 1] < -.05) * ss(.03, .12, W[:, 0]); W[:, 1:] *= (1 - k)[:, None]; kf = k
    gain = np.ones((nv, 3))                                # one tone: every view is brought to the first view's colour where two views see the same texel
    if s in ('face', 'hair', 'body', 'glovel', 'glover', 'boot'):
        use = np.isin(Ra['part'][own], {'face': SKIN, 'body': SKIN}.get(s, np.arange(len(names)))); known = [0]
        for j in range(1, nv) if s != 'hair' else (1, 3, 4, 2):
            num, den = [], []
            for r in known:
                m = (np.minimum(W[:, j], W[:, r]) > .25) & use
                if m.sum() > 300: num.append(np.median(C[m, r] * gain[r], 0) * m.sum()); den.append(np.median(C[m, j], 0) * m.sum())
            if num: gain[j] = np.clip(np.sum(num, 0) / np.maximum(np.sum(den, 0), 1e-4), .86, 1.17); known.append(j)
    if s == 'face': gain[1:] = np.sqrt(gain[1:2] * gain[2:3])      # both cheeks alike
    print(s, 'gains', gain.round(2).tolist()); C *= gain[None]; w = W ** 4; best = W.max(1); out = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]; 
    if s == 'face':                                        # skin only: each view's tone goes over into the next within about 3 cm, only the fine detail changes sharply: no line down the cheek
        k = np.isin(Ra['part'][own], SKIN) & (best > .02); lo_, hw = [], []
        for j in range(nv): a_, d_ = soft(X[k], C[k, j], np.maximum(W[k, j], 1e-6) ** 2, .0045); lo_.append(a_); hw.append(soft(X[k], w[k, j:j + 1] / np.maximum(w[k].sum(1), 1e-9)[:, None], np.ones(k.sum()), .011)[0][:, 0] * ss(.004, .06, d_))
        lo_ = np.stack(lo_, 1); hw = np.stack(hw, 1); hw /= np.maximum(hw.sum(1), 1e-9)[:, None]; sharp = w[k] / np.maximum(w[k].sum(1), 1e-12)[:, None]; tone = (lo_ * hw[..., None]).sum(1); own_ = (lo_ * sharp[..., None]).sum(1); r_ = 1 + (np.clip(tone / np.maximum(own_, .02), .7, 1.4) - 1) * (1 - kf[k])[:, None]; print('face: tone changed by at most', round(float(np.abs(r_ - 1).max()), 2), 'median', round(float(np.median(np.abs(r_ - 1))), 3)); out[k] *= r_
    np.savez(O / f'proj_{s}.npz', idx=np.flatnonzero(own.ravel()), C=out.astype('f4'), best=best.astype('f4')); print(f'{s}: seen well {(best > .5).mean():.2f}, at all {(best > .05).mean():.2f}')
