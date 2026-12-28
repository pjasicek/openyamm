"""Paint, step 2: project.py [set ...]: painted views (references_repaint/<set>_<view>.png) -> texels of the frozen UVs, only surface the view really sees; each picture is first moved onto its render
(shift and scale), the views of a set are brought to one tone where they overlap. -> work/repaint/proj_<set>.npz (idx flat texel, C colour, best 0..1 how well seen) at 2048. Sets ending in l also fill the right side."""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
import raster
from sets import S as SETS, FAM
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; R = P / 'references_repaint'; N = 2048; S = 1254; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def figure(im): a = np.asarray(im, 'f4') / 255; e = np.r_[a[:8, :300].reshape(-1, 3), a[:8, -300:].reshape(-1, 3), a[-8:, :300].reshape(-1, 3), a[-8:, -300:].reshape(-1, 3)]; return ndimage.binary_opening(np.abs(a - np.median(e, 0)).max(2) > .07, iterations=1)
def warp(h, x): c = h / 2; return np.array([[1 / x[2], 0], [0, 1 / x[3]]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1)
for s in (sys.argv[1:] or [k + e for k in SETS for e in (('', '>r') if k.endswith('l') and k not in ('skull',) else ('',))]):
    mir = s.endswith('>r'); src = s.replace('>r', ''); info = json.loads((O / f'views_{src}.json').read_text()); MR = np.array([-1., 1, 1]) if mir else np.ones(3); q = np.load(P / f"work/frozen/geo_{info['which']}.npz"); names = [str(x) for x in q['parts']]; want = [n[:-2] + '.R' if mir else n for n in info['parts']]; keep = np.array([n in want for n in names]); Ra = raster.load(info['which'], N); m_ = keep[q['part']] & ~q['lin']; T = q['v'][q['f'][m_]] * MR; T = T[:, ::-1] if mir else T; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    own = (Ra['part'] >= 0) & keep[Ra['part']]; X = Ra['pos'][own] * MR; Nn = Ra['nor'][own] * MR; ctr, size = np.array(info['centre']), info['size']; K = len(info['views']); C = np.zeros((len(X), K, 3), 'f4'); W = np.zeros((len(X), K), 'f4'); fam = np.array([FAM(n) for n in names])[Ra['part'][own]]
    for j, (view, (az, el)) in enumerate(info['views'].items()):
        im = Image.open(R / f'{src}_{view}.png').convert('RGB').resize((S, S), Image.LANCZOS); a, e_ = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e_), -math.cos(a) * math.cos(e_), math.sin(e_)]); right = np.array([math.cos(a), math.sin(a), 0]); up = np.cross(right, -d) * -1; up = np.cross(d, right); px = lambda p: np.stack([(.5 + (p - ctr) @ right / size) * S, (.5 - (p - ctr) @ up / size) * S], -1)
        z = np.full((S, S), -9., 'f4'); k = fn @ d > 0; g = px(T[k]); dep = (T[k] - ctr) @ d
        for i, r, c, b in raster.tri_raster(g, S, S, 0): z[r, c] = np.maximum(z[r, c], b @ dep[i])
        z = ndimage.grey_closing(z, (3, 3)); sil_ = z > -5; sil = ndimage.binary_fill_holes(sil_); fig = figure(im); fig = ndimage.binary_opening(ndimage.binary_fill_holes(ndimage.binary_closing(np.pad(fig, 8), iterations=4))[8:-8, 8:-8], iterations=2);          # filled outlines: steel is as grey as the ground, only its rim is found
        small = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]; A, B = small(fig), small(sil)
        def cost(x): M, t = warp(B.shape[0], [x[0] / 4, x[1] / 4, x[2], x[3]]); Mi = np.linalg.inv(M); return ((ndimage.affine_transform(A, Mi, -Mi @ t, order=1) - B) ** 2).mean()
        best = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=220)).x
        M, t = warp(S, best); Mi = np.linalg.inv(M)
        if iou(ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5, sil) < .975: best = np.array([0, 0, 1, 1.]); print(f'{s}_{view}: outline not found well enough, picture used unshifted')          # grey steel on grey ground: the mask is wrong, not the picture
        M, t = warp(S, best); Mi = np.linalg.inv(M); arr = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(arr[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5; print(f'{s}_{view}: outline {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}, shift {best[0]:.1f},{best[1]:.1f} px, scale {best[2]:.4f},{best[3]:.4f}', flush=True)
        sil = sil_; i = ndimage.distance_transform_edt(~(ndimage.binary_erosion(mf & ndimage.binary_dilation(sil, iterations=2), iterations=2) | ndimage.binary_erosion(sil, iterations=3)), return_distances=False, return_indices=True); al = al[tuple(i)]      # never sample the ground
        e = ndimage.distance_transform_edt(np.pad(sil, 1))[1:-1, 1:-1]; e = ndimage.distance_transform_edt(sil); step = ndimage.maximum_filter(z, 3) - ndimage.minimum_filter(z, 3); inner = ndimage.distance_transform_edt(step < .02 * size); u = px(X); inside = ((u > 3) & (u < S - 3)).all(1); co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='nearest'); vis = inside & (np.abs((X - ctr) @ d - smp(z)) < .0035 * max(size, .4)); face = Nn @ d
        for c in range(3): C[:, j, c] = smp(al[..., c])
        W[:, j] = vis * ss(.10, .65, face) * ss(.8, 4, np.minimum(smp(e), smp(inner)))
    gain = np.ones((K, 3)); base = ~np.isin(fam, ('Pearl', 'Crystal', 'Teeth', 'Sinew'))
    for j in range(1, K):                                    # one tone, in the order of the views: each is brought to those before it where both see the same texel
        num, den = [], []
        for r in range(j):
            m = (np.minimum(W[:, j], W[:, r]) > .30) & base
            if m.sum() > 300: num.append(np.median(C[m, r] * gain[r], 0) * m.sum()); den.append(np.median(C[m, j], 0) * m.sum())
        if num: gain[j] = np.clip(np.sum(num, 0) / np.maximum(np.sum(den, 0), 1e-4), .82, 1.22)
    print(s, 'gains', gain.round(2).tolist()); C *= gain[None]; w = W ** np.where(np.isin(fam, ('Mail', 'Gold')), 10, 4)[:, None]; best = W.max(1); out = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]; np.savez(O / f"proj_{s.replace('>r', '_r')}.npz", idx=np.flatnonzero(own.ravel()), C=out.astype('f4'), best=best.astype('f4')); print(f'{s}: seen well {(best > .5).mean():.2f}, weak (under .35) {(best < .35).mean():.2f}', {str(n): round(float((best[fam == n] < .35).mean()), 2) for n in np.unique(fam)}, flush=True)
