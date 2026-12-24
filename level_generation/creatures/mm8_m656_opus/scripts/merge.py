"""Paint, step 3: merge.py <Head|Body> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, best, mat, lin) and .png. Texels no view sees take the nearest seen colour of their own material and part with that
material's grain; linings get a plain dark cloth in compose.py; every texel keeps to its material (no olive on a stud, no brass on the leather)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import coarse, raster, sets
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; names = np.array(sets.NAMES); R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; q = np.load(P / f'work/frozen/geo_{which}.npz'); lin = own & q['lin'][R['face']]
z = np.load(P / f'work/{which}_mat.npz'); mn = [str(x) for x in z['names']]; mat = z['mat']; fam = np.array([n.split('.')[0] for n in names]); col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4'); G = ndimage.gaussian_filter
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
for s, D in sets.SETS.items():
    if D['which'] == which: w = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(w['idx'], (N, N)); col[r, c] = w['C']; best[r, c] = w['best']
uf = np.unique(fam); key = np.where(own & ~lin, mat * 100 + np.searchsorted(uf, fam)[part], -1)
for n in np.unique(key[key >= 0]):
    m = key == n; mt = mn[n // 100]; seen = best > .35; src = m & seen; bad = m & ~seen
    if mt == 'steel':                                      # copper and leather of the neighbour painted onto the arm steel
        mx = np.maximum(col.max(2), .02); off = ndimage.binary_dilation(m & ((mx - col.min(2)) / mx > .24) & (col[..., 0] > col[..., 2]), iterations=4) & m & (uf[n % 100] in ('UpperArm', 'Forearm')); best[off] = 0; seen = best > .35; src = m & seen; bad = m & ~seen
    if mt == 'shirt': off = ndimage.binary_dilation(m & (col @ L > .24), iterations=5) & m; best[off] = 0; seen = best > .35; src = m & seen; bad = m & ~seen      # pale picture background painted onto the dark undershirt (left armpit)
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
if which == 'Body': k = coarse.texels(q, R, lin) & (mat == mn.index('tunic')); ref = np.isin(names[np.maximum(part, 0)], ['Tabs']) & own & ~lin & ~k & (mat == mn.index('tunic')) & (best > .9); col[k] = np.median(col[ref], 0) * coarse.scales(pos[k])[:, None]; print('coarse scales on', int(k.sum()), 'texels')
lum = col @ L; h = (lum / np.maximum(G(lum, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, best=best, mat=mat, lin=lin); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
