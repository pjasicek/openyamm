"""Paint, step 3: merge.py <Head|Body|Dagger> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, best, mat, lin) and .png. Texels no view sees take the nearest seen colour of their own material and part with that
material's grain; linings get a plain dark cloth in compose.py; every texel keeps to its material."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster, sets
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; names = np.array(sets.NAMES); R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; q = np.load(P / f'work/frozen/geo_{which}.npz'); lin = own & q['inner'][R['face']]
z = np.load(P / f'work/{which}_mat.npz'); mn = [str(x) for x in z['names']]; mat = z['mat']; fam = np.array(sets.FAM); col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4'); G = ndimage.gaussian_filter
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
for s, D in sets.SETS.items():
    if D['which'] == which: w = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(w['idx'], (N, N)); col[r, c] = w['C']; best[r, c] = w['best']
# painted marks that are no part of the design count as unseen and are filled from around: the two short seam lines beside the front piping, and the fold mark on each index knuckle
v_ = mn.index('vest'); seam = (mat == mn.index('cord')) & (fam[np.maximum(part, 0)] == 'Vest') & own if which == 'Body' else np.zeros((N, N), bool)
if which == 'Body':
    ve = own & ~lin & (fam[np.maximum(part, 0)] == 'Vest') & (pos[..., 1] < 0); ax = np.abs(pos[..., 0]); mat = np.where(seam, v_, mat); seam = ve & (mat == v_) & (seam | (ax > .0055) & (ax < .0120)); good = ve & (mat == v_) & (best > .6) & (ax > .0125) & (ax < .030)
    d, i = cKDTree(pos[good]).query(pos[seam] + np.c_[np.sign(pos[seam][:, 0]) * .0072, np.zeros((seam.sum(), 2))]); col[seam] = col[good][i]; best[seam] = 1; print('front seam: cloth from beside it,', int(seam.sum()), 'texels')      # the same scale rows, 7 mm further out
    for s in (-1, 1): best[own & (fam[np.maximum(part, 0)] == 'Arm') & (np.linalg.norm(pos - np.array([s * .518, -.109, .902]), axis=2) < .009)] = 0
uf = np.unique(fam); key = np.where(own & ~lin, mat * 100 + np.searchsorted(uf, fam)[part], -1)
for n in np.unique(key[key >= 0]):
    m = key == n; mt = mn[n // 100]; seen = best > .35; src = m & seen; bad = m & ~seen
    if src.sum() < 200: src = (mat == n // 100) & seen & ~lin
    if src.sum() < 50: print('NO SOURCE', mt, uf[n % 100], int(m.sum())); continue
    if bad.any():
        st = max(1, int(src.sum() // 200000)); P0, C0 = pos[src][::st], col[src][::st]; d, i = cKDTree(P0).query(pos[bad], k=32, workers=6); w = 1 / (d + .006) ** 2; C1 = (C0[i] * w[..., None]).sum(1) / w.sum(1)[:, None]
        far = ss(.03, .12, d[:, 0])[:, None]; C1 = C1 * (1 - far) + np.median(C0, 0) * far
        lum = col @ L; mean = G(lum * src, 7) / np.maximum(G(src.astype('f4'), 7), 1e-3); g = np.where(src & (G(src.astype('f4'), 7) > .6), lum / np.maximum(mean, .01), np.nan); fin = np.isfinite(g)      # grain: a clean patch of the same stuff, mirrored to tile
        if fin.sum() > 5000:
            H = 48; dens = ndimage.uniform_filter(fin.astype('f4'), 2 * H); y, x = np.unravel_index(np.argmax(dens), dens.shape); T = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .6, 1.6)[:, None]
        t = ss(.12, .35, best[bad]); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
    print(f"{uf[n % 100]:10s} {mt:8s} texels {m.sum():7d} filled {bad.sum() / m.sum():.2f} colour {(np.median(col[m], 0) * 255).round().astype(int).tolist()}")
ok = own & ~lin; i = ndimage.distance_transform_edt(~ok, return_distances=False, return_indices=True); col = col[tuple(i)]
lum = col @ L; h = (lum / np.maximum(G(lum, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, best=best, mat=mat, lin=lin); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
