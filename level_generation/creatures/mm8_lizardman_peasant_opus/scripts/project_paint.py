"""Paint, step 2: the painted views of one or more sets projected onto the frozen UVs, seen surface only; a mirrored set also paints the other side of the body.
project_paint.py <set ...> -> work/repaint/proj_<set>.npz, aligned views al_<set>_<view>.png and an alignment report."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); from sets import *; O = P / 'work/repaint'; R = P / 'references_repaint'; names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def tri_raster(p, H, W, grow=.02):
    for i, t in enumerate(p):
        lo = np.maximum(np.floor(t.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + 1).astype(int), [W, H])
        if (hi <= lo).any(): continue
        d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(d) < 1e-9: continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; u = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; v = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; m = (u > -grow) & (v > -grow) & (u + v < 1 + grow)
        if m.any(): r, c = np.nonzero(m); yield i, r + lo[1], c + lo[0], np.c_[1 - u[m] - v[m], u[m], v[m]]
def figure(im, pale=False):
    a = np.asarray(im.convert('RGB'), 'f4') / 255; b = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); g = np.abs(a - b).max(2)
    if pale: h = ndimage.gaussian_filter(np.ptp(a, axis=2) + g, 1.2); return ndimage.binary_opening(ndimage.binary_fill_holes(ndimage.binary_closing(h > .055, iterations=3)), iterations=2)      # feathers are nearly as grey as the ground: their tint and grain tell them apart
    return ndimage.binary_opening(g > .07, iterations=1)
def warp(shape, x): cy = shape[0] / 2; return np.array([[1 / x[2], 0], [0, 1 / x[3]]]), np.array([cy - (cy + x[0]) / x[2], cy - (cy + x[1]) / x[3]])
THICK = dict(fin=.0022, fringe=.003, band=.004, apron=.004, gorget=.003, cloth=.008, head=.006, hand=.004, foot=.005, arm=.008, leg=.008)
for s in (sys.argv[1:] if __name__ == "__main__" else []):
    uvs, mirror, views, sheet = SETS[s]; N = 1024 if uvs == 'Head' else 2048; info = json.loads((O / f'{s}.json').read_text()); q = np.load(P / f'work/geo_{uvs}.npz'); st = assign(q, names) == s; cx = q['v'][q['f']].mean(1)[:, 0]; ctr, size = np.array(info['centre']), info['size']; S = 1254 if not sheet else 1024; pics = {}; out = []
    if sheet:
        im = Image.open(R / f'{s}_sheet.png').convert('RGB').resize((2 * S, 2 * S), Image.LANCZOS)
        for i, v in enumerate(views): x0, y0 = panel(i, S); pics[v] = im.crop((x0, y0, x0 + S, y0 + S))
    else: pics = {v: Image.open(R / f'{s}_{v}.png').convert('RGB').resize((S, S), Image.LANCZOS) for v in views}
    fits = {}
    for side in ((1, -1) if mirror else (0,)):
        k = st & ((cx * side > 0) if side and s != 'head' else True); mir = np.array([side or 1, 1, 1]); F, UV = q['f'][k], q['uv'][k] * [1, -1] + [0, 1]; VV = q['v'] * mir; NO = q['n'][k] * mir; own = np.zeros((N, N), bool); pos = np.zeros((N, N, 3), 'f4'); nor = np.zeros((N, N, 3), 'f4')
        if s == 'head': half = cx[k] * side; keep = half >= -.004      # the skull is painted from its own left side; the other half is its mirror picture
        for i, r, c, b in tri_raster(UV * N, N, N):
            if s == 'head' and not keep[i]: continue
            pos[r, c] = b @ VV[F[i]]; nor[r, c] = b @ NO[i]; own[r, c] = True
        X = pos[own]; Nn = nor[own] / np.maximum(np.linalg.norm(nor[own], axis=1), 1e-6)[:, None]; C = np.zeros((len(X), len(views), 3), 'f4'); W = np.zeros((len(X), len(views)), 'f4')
        for j, view in enumerate(views):
            d, right, up = axes(view); px = lambda p: np.stack([(.5 + (p - ctr) @ right / size) * S, (.5 - (p - ctr) @ up / size) * S], -1); z = np.full((S, S), -9., 'f4'); dep = (VV[F] - ctr) @ d
            for i, r, c, b in tri_raster(px(VV[F]), S, S, 0): z[r, c] = np.maximum(z[r, c], b @ dep[i])
            z = ndimage.grey_closing(z, (5, 5)); sil = z > -5; im = pics[view]
            if view not in fits:
                fig = figure(im, s in ('fringe', 'band', 'gorget')); small = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]; A, B = small(fig), small(sil)
                def cost(x): M, t = warp(B.shape, [x[0] / 4, x[1] / 4, x[2], x[3]]); return ((ndimage.affine_transform(A, np.linalg.inv(M), -np.linalg.inv(M) @ t, order=1) - B) ** 2).mean()
                best = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=220)).x; M, t = warp((S, S), best); Mi = np.linalg.inv(M); arr = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(arr[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5; iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1)
                print(f'{s}_{view}: outline overlap {iou(fig, sil):.3f} -> {iou(mf, sil):.3f} after shift {best[0]:.1f},{best[1]:.1f} px scale {best[2]:.4f},{best[3]:.4f}'); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{s}_{view}.png')
                mf = mf | ndimage.binary_erosion(sil, iterations=2) if s in ('fringe', 'band', 'gorget') else mf; i_ = ndimage.distance_transform_edt(~ndimage.binary_erosion(mf, iterations=2), return_distances=False, return_indices=True); al = al[tuple(i_)]; fits[view] = (al, mf)      # the background never bleeds onto a rim
            al, mf = fits[view]; e = ndimage.distance_transform_edt(sil); th = THICK[s]; inner = ndimage.distance_transform_edt(np.abs(z - ndimage.minimum_filter(ndimage.median_filter(z, 3), 3)) < 2.2 * th * size / .6 + .004); u = px(X); co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='nearest'); vis = (X - ctr) @ d > smp(z) - th; face = Nn @ d
            for c in range(3): C[:, j, c] = smp(al[..., c])
            W[:, j] = vis * ss(.10, .6, face) * ss(.8, 4, np.minimum(smp(e), smp(inner) + 1.0))
        full = np.zeros((N, N), bool); full |= own; out.append((np.flatnonzero(own.ravel()), C, W, X * mir, Nn * mir)); print(f'{s} side {side}: seen well {(W.max(1) > .5).mean():.2f}, at all {(W.max(1) > .05).mean():.2f}')
    ids = np.concatenate([o[0] for o in out]); _, first = np.unique(ids, return_index=True); np.savez(O / f'proj_{s}.npz', ids=ids[first], C=np.concatenate([o[1] for o in out])[first], W=np.concatenate([o[2] for o in out])[first], X=np.concatenate([o[3] for o in out])[first].astype('f4'), N=np.concatenate([o[4] for o in out])[first].astype('f4'))
