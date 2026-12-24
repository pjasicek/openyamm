"""Paint, step 2: painted views (references_repaint/<set>_<view>.png) -> texels of the frozen UVs, front faces that the view really sees only; the views of a set are first moved onto their
render (shift and scale), then brought to one tone where they overlap. project.py [set ...] -> work/repaint/proj_<set>.npz (idx flat texel, C mixed colour, best 0..1 how well seen) at 2048."""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
from scipy.spatial import cKDTree
import raster
from sets import axes
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; R = P / 'references_repaint'; N = 2048; S = 1254; names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; base = np.array([n.split('.')[0] for n in names]); L = np.array([.2126, .7152, .0722])
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def figure(im):
    a = np.asarray(im, 'f4') / 255; b = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); return ndimage.binary_fill_holes(ndimage.binary_opening(np.abs(a - b).max(2) > .035, iterations=2))
def warp(h, x): c = h / 2; return np.array([[1 / x[2], 0], [0, 1 / x[3]]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1)
def two_bands(C, W, w, X, Nn, part, r):
    """detail from the view that sees a texel best, broad tone mixed over the surface (radius r), so no edge shows where the views change over"""
    out = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]
    for n in np.unique(part):
        m = np.flatnonzero((part == n) & (W.max(1) > .05))
        if n in ('Eye', 'Fletching', 'Arrows', 'Stud', 'Rivets') or len(m) < 500: continue
        key, inv = np.unique(np.floor(np.c_[X[m] / (r / 3), Nn[m] * .99 + 1]).astype(int), axis=0, return_inverse=True); inv = inv.reshape(-1); k = len(key); cnt = np.bincount(inv, minlength=k); av = lambda a: np.bincount(inv, a, k) / cnt; P3 = np.stack([av(X[m, i]) for i in range(3)], 1); N3 = np.stack([av(Nn[m, i]) for i in range(3)], 1)
        vw = np.stack([av(W[m, j] * cnt.max() ** 0) for j in range(4)], 1) * cnt[:, None]; vc = np.stack([[np.bincount(inv, W[m, j] * C[m, j, c], k) for c in range(3)] for j in range(4)]).transpose(2, 0, 1); d, i = cKDTree(np.c_[P3, N3 * r]).query(np.c_[P3, N3 * r], k=min(90, k), distance_upper_bound=2.2 * r); ok = i < k; i = np.where(ok, i, 0); g = np.exp(-(d / r) ** 2 * 1.2) * ok
        sw = np.einsum('ab,abj->aj', g, vw[i]); low = np.einsum('ab,abjc->ajc', g, vc[i]) / np.maximum(sw, 1e-6)[..., None]; bw = (sw / np.maximum(sw.sum(1, keepdims=True), 1e-9)) ** 2; mix = (low * bw[..., None]).sum(1) / np.maximum(bw.sum(1), 1e-12)[:, None]
        d, i = cKDTree(np.c_[P3, N3 * r]).query(np.c_[X[m], Nn[m] * r], k=min(6, k), workers=6); g = 1 / np.maximum(d, r * .05) ** 2; g /= g.sum(1, keepdims=True); shift = np.einsum('ab,abjc->ajc', g, (mix[:, None] - low)[i]); out[m] += (shift * w[m][..., None]).sum(1) / np.maximum(w[m].sum(1), 1e-12)[:, None]
    return np.clip(out, 0, 1)
TOL = dict(face=.0025, helm=.0025, tunic=.006, collar=.003, plates=.0025, belt=.003, boot=.004, handl=.0014, handr=.0014, quiver=.003)
for s in (sys.argv[1:] or list(TOL)):
    info = json.loads((O / f'views_{s}.json').read_text()); q = np.load(P / f"work/geo_{info['which']}.npz"); Ra = raster.load(info['which'], N); keep = np.array([names[i] in info['parts'] or base[i] in info['parts'] for i in range(len(names))]); F = q['f'][keep[q['part']]]; T = q['v'][F]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    own = (Ra['part'] >= 0) & keep[Ra['part']]; X = Ra['pos'][own]; Nn = Ra['nor'][own]; ctr, size = np.array(info['centre']), info['size']; C = np.zeros((len(X), 4, 3), 'f4'); W = np.zeros((len(X), 4), 'f4')
    for j, (view, (az, el)) in enumerate(info['views'].items()):
        im = Image.open(R / f'{s}_{view}.png').convert('RGB').resize((S, S), Image.LANCZOS); d, right, up = axes(az, el); px = lambda p: np.stack([(.5 + (p - ctr) @ right / size) * S, (.5 - (p - ctr) @ up / size) * S], -1)
        z = np.full((S, S), -9., 'f4'); k = fn @ d > 0; g = px(T[k]); dep = (T[k] - ctr) @ d
        for i, r, c, b in raster.tri_raster(g, S, S, 0): z[r, c] = np.maximum(z[r, c], b @ dep[i])
        z = ndimage.grey_closing(z, (3, 3)); sil = z > -5; fig = figure(im); own_ = figure(Image.open(O / f'{s}_{view}.png').convert('RGB').resize((S, S), Image.LANCZOS))      # the outline of the render it was painted over: the mesh may have changed since
        small = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]; A, B = small(fig), small(own_)
        def cost(x): M, t = warp(B.shape[0], [x[0] / 4, x[1] / 4, x[2], x[3]]); Mi = np.linalg.inv(M); return ((ndimage.affine_transform(A, Mi, -Mi @ t, order=1) - B) ** 2).mean()
        best = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=220)).x
        M, t = warp(S, best); Mi = np.linalg.inv(M); arr = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(arr[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5
        print(f'{s}_{view}: outline {iou(fig, own_):.3f} -> {iou(mf, own_):.3f}, shift {best[0]:.1f},{best[1]:.1f} px, scale {best[2]:.4f},{best[3]:.4f}', flush=True); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{s}_{view}.png')
        mf |= ndimage.binary_erosion(own_, iterations=4)      # pale skin is nearly the ground's grey: inside the outline nothing is ground
        i = ndimage.distance_transform_edt(~ndimage.binary_erosion(mf, iterations=2), return_distances=False, return_indices=True); al = al[tuple(i)]      # never sample the grey ground
        e = ndimage.distance_transform_edt(sil); step = ndimage.maximum_filter(z, 3) - ndimage.minimum_filter(z, 3); inner = ndimage.distance_transform_edt(step < .02 * size); u = px(X); co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='nearest'); vis = np.abs((X - ctr) @ d - smp(z)) < TOL[s]; face = Nn @ d
        for c in range(3): C[:, j, c] = smp(al[..., c])
        W[:, j] = vis * ss(.10, .65, face) * ss(.8, 4, np.minimum(smp(e), smp(inner)))
    gain = np.ones((4, 3))                                 # one tone: every view is brought to the front view's colour where two views see the same texel (side views first)
    skip = np.isin(base[Ra['part'][own]], ('Eye', 'Fletching', 'Arrows', 'Stud', 'Socket', 'Horn')); b0 = 0
    for j, ref in ((1, [0]), (2, [0]), (3, [0])) if s == 'face' else ((1, [0]), (3, [0]), (2, [1, 3])):
        num, den = [], []
        for r in ref:
            m = (np.minimum(W[:, j], W[:, r]) > .30) & ~skip
            if m.sum() > 300: num.append(np.median(C[m, r] * gain[r], 0) * m.sum()); den.append(np.median(C[m, j], 0) * m.sum())
        if num: gain[j] = np.clip(np.sum(num, 0) / np.maximum(np.sum(den, 0), 1e-4), .85, 1.2)
    print(s, 'gains', gain.round(2).tolist()); C *= gain[None]; w = W ** 4; best = W.max(1); out = two_bands(C, W, w, X, Nn, base[Ra['part'][own]], dict(face=.012, handl=.006, handr=.006, belt=.010, boot=.012, helm=.012).get(s, .020)); np.savez(O / f'proj_{s}.npz', idx=np.flatnonzero(own.ravel()), C=out.astype('f4'), best=best.astype('f4')); print(f'{s}: seen well {(best > .5).mean():.2f}, at all {(best > .05).mean():.2f}')
