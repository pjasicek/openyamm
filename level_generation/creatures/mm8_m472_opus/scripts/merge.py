"""Paint, step 3: merge.py <Head|Body> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, best, mat, lin) and .png. Texels no view sees take the nearest seen colours of their own material and part
with that material's grain. What patterns.py lays (robe, border, cords, linings, shoes) is left for compose.py."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; names = np.array([str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]); R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; q = np.load(P / f'work/geo_{which}.npz'); lin = own & q['lin'][R['face']]
z = np.load(P / f'work/{which}_mat.npz'); mn = [str(x) for x in z['names']]; mat = z['mat']; col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4'); G = ndimage.gaussian_filter; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); hair = mat == mn.index('hair')
for s in (('face', 'hair') if which == 'Head' else ('plate', 'skulls', 'handl', 'handr')):
    w = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(w['idx'], (N, N)); C, b = w['C'], w['best']
    if s == 'hair':                                        # the hair's own pictures over the face pictures, which only fill what those do not see
        k = (best[r, c] > .5) & (b > .5) & hair[r, c]; f = np.median(C[k], 0) / np.maximum(np.median(col[r, c][k], 0), .02) if k.sum() > 500 else np.ones(3); print('hair in the face pictures times', f.round(2)); t = ss(.05, .35, b)[:, None]; C = C * t + col[r, c] * f * (1 - t); b = np.maximum(b, best[r, c] * .8)
    col[r, c] = C; best[r, c] = b
key = np.where(own, mat * 100 + part, -1); key[lin] = -1
for n in np.unique(key[own & (key >= 0)]):
    m = key == n; mt = mn[n // 100]; nm = names[n % 100]; seen = best > .35; src = m & seen; bad = m & ~seen
    if src.sum() < 200: src = (mat == n // 100) & seen & ~lin
    if src.sum() < 50: continue
    if bad.any():
        st = max(1, int(src.sum() // 200000)); P0, C0 = pos[src][::st], col[src][::st]; d, i = cKDTree(P0).query(pos[bad], k=32, workers=6); w = 1 / (d + .006) ** 2; C1 = (C0[i] * w[..., None]).sum(1) / w.sum(1)[:, None]
        lum = col @ L; mean = G(lum * src, 7) / np.maximum(G(src.astype('f4'), 7), 1e-3); g = np.where(src & (G(src.astype('f4'), 7) > .6), lum / np.maximum(mean, .01), np.nan); fin = np.isfinite(g)
        if fin.sum() > 5000 and mt != 'hair':
            H = 40; dens = ndimage.uniform_filter(fin.astype('f4'), 2 * H); y, x = np.unravel_index(np.argmax(dens), dens.shape); T = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .7, 1.35)[:, None]
        t = ss(.10, .35, best[bad]); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
    print(f'{nm:9s} {mt:7s} texels {m.sum():7d} weak {bad.sum() / m.sum():.2f} colour {(np.median(col[m], 0) * 255).round()}')
i = ndimage.distance_transform_edt(~(own & (col.max(2) > 0)), return_distances=False, return_indices=True); col = col[tuple(i)]; lum = col @ L; h = (lum / np.maximum(G(lum, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, best=best, mat=mat, lin=lin); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
