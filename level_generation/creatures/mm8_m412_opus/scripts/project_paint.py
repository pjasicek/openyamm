"""Second paint, step 2: the painted straight views (references_repaint/<set>_<view>.png) projected onto the frozen UVs, seen surface only.
project_paint.py [set ...] -> work/repaint/proj_<set>.npz (col N*N*3, w N*N = how well seen 0..1) and an alignment report."""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; R = P / 'references_repaint'; N = 2048; V = dict(front=0, left=90, back=180, right=-90); info = json.loads((O / 'views.json').read_text())
g = np.load(P / 'work/geo_Body.npz'); names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; SASH = ['Sash', 'Knot', 'Tail_long', 'Tail_short', 'Belt', 'Buckle', 'Buckle_pin']
fp = np.array([names[i] for i in g['part'][g['f'][:, 0]]]); which = np.where(np.isin(fp, SASH), 'sash', np.where(fp == 'Hand', 'hand', 'cloth'))
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def tri_raster(p, H, W, grow=.02):
    """yields face, rows, cols, barycentrics of the covered pixels of 2D triangles p (F,3,2) in pixels"""
    for i, t in enumerate(p):
        lo = np.maximum(np.floor(t.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + 1).astype(int), [W, H])
        if (hi <= lo).any(): continue
        d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(d) < 1e-9: continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; u = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; v = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; m = (u > -grow) & (v > -grow) & (u + v < 1 + grow)
        if m.any(): r, c = np.nonzero(m); yield i, r + lo[1], c + lo[0], np.c_[1 - u[m] - v[m], u[m], v[m]]
def figure(im):                                            # foreground of a picture on plain grey: distance from the border's colour
    a = np.asarray(im.convert('RGB'), 'f4') / 255; b = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); m = np.abs(a - b).max(2) > .07; m = ndimage.binary_opening(m, iterations=1); return m
def warp(shape, x): cy = shape[0] / 2; return np.array([[1 / x[2], 0], [0, 1 / x[3]]]), np.array([cy - (cy + x[0]) / x[2], cy - (cy + x[1]) / x[3]])
for s in (sys.argv[1:] or ['cloth', 'sash', 'hand']):
    k = which == s; F, UV, NO = g['f'][k], g['uv'][k] * [1, -1] + [0, 1], g['n'][k]; pos = np.zeros((N, N, 3), 'f4'); nor = np.zeros((N, N, 3), 'f4'); own = np.zeros((N, N), bool)
    for i, r, c, b in tri_raster(UV * N, N, N): pos[r, c] = b @ g['v'][F[i]]; nor[r, c] = b @ NO[i]; own[r, c] = True
    X = pos[own]; Nn = nor[own] / np.maximum(np.linalg.norm(nor[own], axis=1), 1e-6)[:, None]; ctr, size = np.array(info[s]['centre']), info[s]['size']; C = np.zeros((len(X), 4, 3), 'f4'); W = np.zeros((len(X), 4), 'f4')
    for j, (view, az) in enumerate(V.items()):
        im = Image.open(R / f'{s}_{view}.png').convert('RGB'); S = 1254; im = im.resize((S, S), Image.LANCZOS); a = math.radians(az); d = np.array([math.sin(a), -math.cos(a), 0]); right = np.array([math.cos(a), math.sin(a), 0]); px = lambda p: np.stack([(.5 + (p - ctr) @ right / size) * S, (.5 - (p - ctr)[..., 2] / size) * S], -1)
        z = np.full((S, S), -9., 'f4'); q = px(g['v'][F]); dep = (g['v'][F] - ctr) @ d
        for i, r, c, b in tri_raster(q, S, S, 0): zz = b @ dep[i]; z[r, c] = np.maximum(z[r, c], zz)
        z = ndimage.grey_closing(z, (5, 5))      # cracks between triangles would read as edges and hand the spot to a side view or to the fill
        sil = z > -5; fig = figure(im); small = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]; A, B = small(fig), small(sil)
        def cost(x): M, t = warp(B.shape, [x[0] / 4, x[1] / 4, x[2], x[3]]); return ((ndimage.affine_transform(A, np.linalg.inv(M), -np.linalg.inv(M) @ t, order=1) - B) ** 2).mean()      # the painted picture moved by x onto the render
        best = min((minimize(cost, [dy, dx, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[dy, dx, 1, 1], [dy + 12, dx, 1, 1], [dy, dx + 12, 1, 1], [dy, dx, 1.02, 1], [dy, dx, 1, 1.02]], maxiter=220)) for dy, dx in ((0, 0),)), key=lambda o: o.fun).x
        M, t = warp((S, S), best); Mi = np.linalg.inv(M); arr = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(arr[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5; iou = lambda a, b: (a & b).sum() / (a | b).sum()
        print(f'{s}_{view}: outline overlap {iou(fig, sil):.3f} -> {iou(mf, sil):.3f} after shift {best[0]:.1f},{best[1]:.1f} px scale {best[2]:.4f},{best[3]:.4f}'); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{s}_{view}.png')
        e = ndimage.distance_transform_edt(sil & (mf | ndimage.binary_erosion(sil, iterations=6))); inner = ndimage.distance_transform_edt(np.abs(z - ndimage.minimum_filter(ndimage.median_filter(z, 3), 3)) < .012 * (size / .6 if s != 'hand' else .15)); u = px(X); co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='nearest'); vis = (X - ctr) @ d > smp(z) - {'cloth': .006, 'sash': .003, 'hand': .0015}[s]; face = Nn @ d
        for c in range(3): C[:, j, c] = smp(al[..., c])
        W[:, j] = vis * ss(.12, .6, face) * ss(1.5, 6, np.minimum(smp(e), smp(inner) + 1.5))
    np.savez(O / f'proj_{s}.npz', own=own, C=C, W=W, X=X, N=Nn); best = W.max(1); print(f'{s}: seen well {(best > .5).mean():.2f}, at all {(best > .05).mean():.2f}')
