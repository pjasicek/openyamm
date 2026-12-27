"""Paint, step 3: merge.py <Head|Body|Gear> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, best, mat, lin) and .png. Texels no view sees take the nearest seen colour of their own material and part with that
material's grain; inner sides and backs take the colour of the outside nearest to them; what no picture shows at all stays black and gets its colour in compose.py."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster, sets
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; names = np.array(sets.NAMES); R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; q = np.load(P / f'work/frozen/geo_{which}.npz'); lin = own & q['inn'][R['face']]
z = np.load(P / f'work/{which}_mat.npz'); mn = [str(x) for x in z['names']]; mat = z['mat']; fam = np.array([n.split('.')[0].rstrip('0123') for n in names]); col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4'); G = ndimage.gaussian_filter
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
for s, D in sets.SETS.items():
    if D['which'] == which and (O / f'proj_{s}.npz').exists(): w = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(w['idx'], (N, N)); col[r, c] = w['C']; best[r, c] = w['best']
uf = np.unique(fam); key = np.where(own, mat * 100 + np.searchsorted(uf, fam)[part], -1)
for n in np.unique(key[key >= 0]):
    m = key == n; mt = mn[n // 100]; mx = np.maximum(col.max(2), .02); sat = (mx - col.min(2)) / mx
    if mt in ('skin', 'lip', 'brow', 'fur', 'edge', 'hide', 'rim', 'strap'): off = ndimage.binary_dilation(m & (col[..., 2] > col[..., 0] * (.70 if mt == 'skin' else 1.02)) & (best > .05), iterations=3) & m; best[off] = 0      # the picture's blue ground at an outline
    if mt in ('cape', 'collar'): off = ndimage.binary_dilation(m & (col[..., 2] > col[..., 0] * 1.45) & (best > .05), iterations=2) & m; best[off] = 0
    seen = best > .35; src = m & seen; bad = m & ~seen
    if src.sum() < 200: src = (mat == n // 100) & seen
    if src.sum() < 50: print('NO SOURCE', mt, uf[n % 100], int(m.sum())); continue
    if uf[n % 100] == 'Leg' and mt == 'skin':      # the thighs have no picture: the skin of the upper arms (even colour, its own pores), soft blotches, darker at the knees
        arm_ = (key == next(k for k in np.unique(key) if k >= 0 and uf[k % 100] == 'Arm' and mn[k // 100] == 'skin')) & seen & (pos[..., 2] > 1.12) & (pos[..., 2] < 1.36); lum = col @ L; lo_ = G(lum * arm_, 9) / np.maximum(G(arm_.astype('f4'), 9), 1e-3); g = np.where(ndimage.binary_erosion(arm_, iterations=10), lum / np.maximum(lo_, .01), np.nan); fin = np.isfinite(g).astype('f4'); H = 40; dens = ndimage.uniform_filter(fin, 2 * H); g0 = np.nan_to_num(g, nan=1.); var = ndimage.uniform_filter((g0 - 1) ** 2, 2 * H); sc_ = np.where(dens > .97 * dens.max(), var, 9); y, x = np.unravel_index(np.argmin(sc_), sc_.shape); T = g0[y - H:y + H, x - H:x + H]; T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(m); p = pos[m]
        rn = np.random.default_rng(5).normal(size=(48, 48, 48)); rn = G(rn, 1., mode='wrap'); rn /= rn.std(); nz = lambda mm: ndimage.map_coordinates(rn, (p / mm).T % 48, order=1, mode='grid-wrap').clip(-1.6, 1.6); kn = np.exp(-((p[:, 2] - .50) / .045) ** 2) * ss(.02, -.03, p[:, 1]); c = np.median(col[arm_], 0)[None] * (1 + .035 * nz(.013) + .025 * nz(.0045) - .16 * kn)[:, None]; c = c * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .75, 1.3)[:, None]; col[m] = c * (1 - (.05 * nz(.02))[:, None] * np.array([0, .5, 1.])); print('Leg skin from the upper arms, patch at', y, x, 'grain sd', round(float(T.std()), 3)); continue
    if bad.any():
        st = max(1, int(src.sum() // 200000)); P0, C0 = pos[src][::st], col[src][::st]; d, i = cKDTree(P0).query(pos[bad], k=32, workers=6); w = 1 / (d + .006) ** 2; C1 = (C0[i] * w[..., None]).sum(1) / w.sum(1)[:, None]
        far = ss(.03, .12, d[:, 0])[:, None]; C1 = C1 * (1 - far) + np.median(C0, 0) * far
        lum = col @ L; mean = G(lum * src, 7) / np.maximum(G(src.astype('f4'), 7), 1e-3); g = np.where(src & (G(src.astype('f4'), 7) > .6), lum / np.maximum(mean, .01), np.nan); fin = np.isfinite(g)      # grain: a clean patch of the same stuff, mirrored to tile
        if fin.sum() > 5000:
            H = 48; dens = ndimage.uniform_filter(fin.astype('f4'), 2 * H); y, x = np.unravel_index(np.argmax(dens), dens.shape); T = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .6, 1.6)[:, None]
        t = ss(.12, .35, best[bad]); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
    print(f"{uf[n % 100]:10s} {mt:8s} texels {m.sum():7d} filled {bad.sum() / m.sum():.2f} colour {(np.median(col[m], 0) * 255).round().astype(int).tolist()}")
ok = own; i = ndimage.distance_transform_edt(~ok, return_distances=False, return_indices=True); col = col[tuple(i)]
lum = col @ L; h = (lum / np.maximum(G(lum, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, best=best, mat=mat, lin=lin); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
