"""Paint, step 3: merge.py <Head|Body> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, best, mat, lin) and .png. Texels no view sees take the nearest seen colour of their own material
and part with that material's grain; linings are plain cloth of their own; every texel keeps to its material's colours."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
P = Path(__file__).resolve().parents[1]; W_, FZ = raster.W_, raster.FZ; O = W_ / 'repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; names = np.array([str(x) for x in np.load(FZ / 'rig.npz')['parts']]); R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; q = np.load(W_ / f'geo_{which}.npz'); lin = own & q['lin'][R['face']]
z = np.load(W_ / f'{which}_mat.npz'); mn = [str(x) for x in z['names']]; mat = z['mat']; fam = np.array([n.split('.')[0] for n in names]); fam[np.isin(fam, ('Hand', 'Foot'))] = names[np.isin(fam, ('Hand', 'Foot'))]; col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4'); G = ndimage.gaussian_filter
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); SETS = dict(Head=('hair', 'face'), Body=('chest', 'top', 'collar', 'skirt', 'front', 'belt', 'cuffl', 'cuffr', 'handl', 'handr', 'footl', 'footr'))
for s in SETS[which]:                                      # the face picture also shows hair and brows: a texel keeps the picture that sees it best, the face's own skin always from the face set
    if not (O / f'proj_{s}.npz').exists(): print('MISSING', s); continue
    w = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(w['idx'], (N, N)); b = w['best']; k = b > best[r, c]; col[r[k], c[k]] = w['C'][k]; best[r[k], c[k]] = b[k]
key = np.where(own, mat * 100 + np.searchsorted(np.unique(fam), fam)[part], -1); key[lin] = 9000 + mat[lin]
for n in np.unique(key[own]):
    m = key == n; mt = mn[n % 9000 if n >= 9000 else n // 100]; seen = best > (.62 if mt == 'face' else .35); src = m & seen
    if mt == 'eye' or mt == 'iris': continue
    if n >= 9000: src = own & (mat == mn.index('robe')) & (best > .5); bad = m
    else: bad = m & ~seen
    if src.sum() < 200: src = own & (mat == mat[m][0]) & (best > .35)
    if src.sum() < 50: print('NO SOURCE', mt, int(m.sum())); continue
    if bad.any():
        st = max(1, int(src.sum() // 200000)); P0, C0 = pos[src][::st], col[src][::st]
        if n >= 9000: C1 = np.tile(np.median(C0, 0) * .34, (bad.sum(), 1))
        else: d, i = cKDTree(P0).query(pos[bad], k=32, workers=6); w = 1 / (d + .006) ** 2; C1 = (C0[i] * w[..., None]).sum(1) / w.sum(1)[:, None]
        lum = col @ L; mean = G(lum * src, 7) / np.maximum(G(src.astype('f4'), 7), 1e-3); g = np.where(src & (G(src.astype('f4'), 7) > .6), lum / np.maximum(mean, .01), np.nan); fin = np.isfinite(g)      # grain: a clean patch of the same cloth, mirrored to tile
        if fin.sum() > 5000:
            H = 48; dens = ndimage.uniform_filter(fin.astype('f4'), 2 * H); y, x = np.unravel_index(np.argmax(dens), dens.shape); T = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .7, 1.35)[:, None]
        t = np.zeros(bad.sum()) if n >= 9000 else ss(.12, .62 if mt == 'face' else .35, best[bad]); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
    print(f"{'lining' if n >= 9000 else np.unique(fam)[n % 100]:10s} {mt:7s} texels {m.sum():7d} filled {bad.sum() / m.sum():.2f} colour {np.median(col[m], 0).round(3)}")
i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); col = col[tuple(i)]; lum = col @ L; h = (lum / np.maximum(G(lum, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, best=best, mat=mat, lin=lin); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
