"""Paint, step 2: painted views (references_repaint/<set>_<view>.png) -> texels of the frozen UVs, front faces that the view really sees only; the views of a set are first moved onto their
render (shift and scale), then brought to one tone where they overlap. project.py [set ...] -> work/repaint/proj_<set>.npz (idx flat texel, C mixed colour, best 0..1 how well seen) at 2048."""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
import raster
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; R = P / 'references_repaint'; N = 2048; S = 1254; names, base = raster.names(); L = np.array([.2126, .7152, .0722])
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def figure(im):
    a = np.asarray(im, 'f4') / 255; b = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); return ndimage.binary_opening(np.abs(a - b).max(2) > .07, iterations=1)
def warp(h, x): c = h / 2; return np.array([[1 / x[2], 0], [0, 1 / x[3]]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1)
TOL = dict(skin=.0025, hairf=.004, hairb=.006, bodice=.0025, skirt=.007, under=.006, sleeves=.005, belt=.0025, handl=.0012, handr=.0012)
# painted detail that sits beside its shape: (set, view): [(target x, y, radius x, y, shift x, y)] in view pixels; the shift is full inside the ellipse and fades out round it
NUDGE = {('skin', 'front'): [(545, 388, 50, 25, 1, 11), (709, 388, 50, 25, -1, 11)], ('skin', 'left'): [(342, 387, 26, 24, 0, 9)], ('skin', 'right'): [(912, 387, 26, 24, 0, 9)]}
def nudge(im, key):
    if key not in NUDGE: return im
    a = np.asarray(im, 'f4'); y, x = np.mgrid[0:S, 0:S].astype('f4'); dx, dy = np.zeros((S, S), 'f4'), np.zeros((S, S), 'f4')
    for cx, cy, rx, ry, sx, sy in NUDGE[key]: w = np.exp(-(np.maximum(np.hypot((x - cx) / rx, (y - cy) / ry) - 1, 0) / .75) ** 2); dx += sx * w; dy += sy * w
    return Image.fromarray(np.stack([ndimage.map_coordinates(a[..., c], [y - dy, x - dx], order=1, mode='nearest') for c in range(3)], -1).clip(0, 255).astype('u1'))
PALE = ('under', 'sleeves')      # linen as grey as the ground: the outline cannot be found, and the painting was measured to sit on the clay view within 2 px: used as it is
for s in (sys.argv[1:] or list(TOL)):
    info = json.loads((O / f'views_{s}.json').read_text()); q = np.load(P / f"work/geo_{info['which']}.npz"); Ra = raster.load(info['which'], N); keep = np.array([names[i] in info['parts'] or base[i] in info['parts'] for i in range(len(names))]); F = q['f'][keep[q['part']]]; T = q['v'][F]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    own = (Ra['part'] >= 0) & keep[Ra['part']]; X = Ra['pos'][own]; Nn = Ra['nor'][own]; ctr, size = np.array(info['centre']), info['size']; C = np.zeros((len(X), 4, 3), 'f4'); W = np.zeros((len(X), 4), 'f4')
    for j, (view, (az, _)) in enumerate(info['views'].items()):
        im = Image.open(R / f'{s}_{view}.png').convert('RGB').resize((S, S), Image.LANCZOS); im = nudge(im, (s, view)); a = math.radians(az); d = np.array([math.sin(a), -math.cos(a), 0]); right = np.array([math.cos(a), math.sin(a), 0]); px = lambda p: np.stack([(.5 + (p - ctr) @ right / size) * S, (.5 - (p - ctr)[..., 2] / size) * S], -1)
        z = np.full((S, S), -9., 'f4'); k = fn @ d > 0; g = px(T[k]); dep = (T[k] - ctr) @ d
        for i, r, c, b in raster.tri_raster(g, S, S, 0): z[r, c] = np.maximum(z[r, c], b @ dep[i])
        z = ndimage.grey_closing(z, (3, 3)); sil = z > -5; fig = sil if s in PALE else figure(im); small = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]; A, B = small(fig), small(sil)
        def cost(x): M, t = warp(B.shape[0], [x[0] / 4, x[1] / 4, x[2], x[3]]); Mi = np.linalg.inv(M); return ((ndimage.affine_transform(A, Mi, -Mi @ t, order=1) - B) ** 2).mean()
        best = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=220)).x if s not in PALE else np.array([0, 0, 1, 1.])
        M, t = warp(S, best); Mi = np.linalg.inv(M); arr = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(arr[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5
        print(f'{s}_{view}: ' + (f'as painted' if s in PALE else f'outline {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}') + f', shift {best[0]:.1f},{best[1]:.1f} px, scale {best[2]:.4f},{best[3]:.4f}', flush=True); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{s}_{view}.png')
        i = ndimage.distance_transform_edt(~(ndimage.binary_erosion(mf, iterations=2) | ndimage.binary_erosion(sil, iterations=4)), return_distances=False, return_indices=True); al = al[tuple(i)]      # never sample the grey ground (well inside the outline nothing is ground, however grey)
        e = ndimage.distance_transform_edt(sil); step = ndimage.maximum_filter(z, 3) - ndimage.minimum_filter(z, 3); inner = ndimage.distance_transform_edt(step < .02 * size); u = px(X); co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='nearest'); vis = np.abs((X - ctr) @ d - smp(z)) < TOL[s]; face = Nn @ d
        for c in range(3): C[:, j, c] = smp(al[..., c])
        W[:, j] = vis * ss(.10, .65, face) * ss(.8, 4, np.minimum(smp(e), smp(inner)))
    gain = np.ones((4, 3))                                 # one tone: every view is brought to the front view's colour where two views see the same texel (side views first)
    skip = np.isin(base[Ra['part'][own]], ('Eye', 'Lace', 'Slide', 'Buckle', 'Sole', 'Heel')); b0 = 2 if s == 'hairb' else 0
    for j, ref in (((1, [2]), (3, [2]), (0, [1, 3])) if b0 else ((1, [0]), (3, [0]), (2, [1, 3]))):
        num, den = [], []
        for r in ref:
            m = (np.minimum(W[:, j], W[:, r]) > .30) & ~skip
            if m.sum() > 300: num.append(np.median(C[m, r] * gain[r], 0) * m.sum()); den.append(np.median(C[m, j], 0) * m.sum())
        if num: gain[j] = np.clip(np.sum(num, 0) / np.maximum(np.sum(den, 0), 1e-4), .85, 1.2)
    print(s, 'gains', gain.round(2).tolist()); C *= gain[None]; w = W ** 4; best = W.max(1); out = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]; np.savez(O / f'proj_{s}.npz', idx=np.flatnonzero(own.ravel()), C=out.astype('f4'), best=best.astype('f4')); print(f'{s}: seen well {(best > .5).mean():.2f}, at all {(best > .05).mean():.2f}')
