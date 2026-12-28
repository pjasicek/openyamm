"""Paint, step 3: merge.py <Head|Body|Sword> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, best) and .png. Texels no view sees take the nearest seen colour of their own material and part with that material's grain."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster, sets
P = Path(__file__).resolve().parents[2]; WD = P / 'work'; O = WD / 'repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; R = raster.load(which, N); pos = R['pos']; own = R['face'] >= 0; q = np.load(WD / f'frozen/geo_{which}.npz'); lin = own & q['lin'][R['face']]; uf, pi = np.unique(q['part'].astype(str), return_inverse=True); part = np.where(own, pi[R['face']], -1)
z = np.load(WD / f'{which}_mat.npz'); mn = [str(x) for x in z['names']]; mat = z['mat']; G = ndimage.gaussian_filter; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4'); wt = np.zeros((N, N), 'f4')
for s, D in sets.SETS.items():
    if D['which'] != which: continue
    w = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(w['idx'], (N, N)); C = w['C'].copy(); a = np.maximum(w['best'], 1e-4).astype('f4')
    if s == 'hands':                                       # the hands' own pictures take over from the arms' in front of the wrist, in the arms' tone
        y = pos[r, c, 1]; k = (w['best'] > .4) & (best[r, c] > .4) & (y > sets.HANDY - .05); g = np.median(col[r, c][k], 0) / np.median(C[k], 0); print('hands to arms', g.round(2)); C *= np.clip(g, .75, 1.33); f = ss(sets.HANDY - .004, sets.HANDY - .05, y).astype('f4'); f = np.maximum(f, ss(.35, .1, best[r, c])); f = f * (w['best'] > .05); col[r, c] = col[r, c] * (1 - f[:, None]) + C * f[:, None]; best[r, c] = np.maximum(best[r, c] * (1 - f), a * f); continue
    col[r, c] = C; best[r, c] = a
key = np.where(own & ~lin, mat * 100 + part, -1)
for n in np.unique(key[key >= 0]):
    m = key == n; mt = mn[n // 100]; seen = best > .30; src = m & seen; bad = m & ~seen
    if src.sum() < 200: src = (mat == n // 100) & seen & ~lin
    if src.sum() < 50: print('NO SOURCE', mt, uf[n % 100], int(m.sum())); continue
    if bad.any():
        st = max(1, int(src.sum() // 200000)); P0, C0 = pos[src][::st], col[src][::st]; d, i = cKDTree(P0).query(pos[bad], k=32, workers=6); w = 1 / (d + .006) ** 2; C1 = (C0[i] * w[..., None]).sum(1) / w.sum(1)[:, None]; far = ss(.03, .12, d[:, 0])[:, None]; C1 = C1 * (1 - far) + np.median(C0, 0) * far
        lum = col @ L; mean = G(lum * src, 7) / np.maximum(G(src.astype('f4'), 7), 1e-3); g = np.where(src & (G(src.astype('f4'), 7) > .6), lum / np.maximum(mean, .01), np.nan); fin = np.isfinite(g)      # grain: a clean patch of the same stuff, mirrored to tile
        if fin.sum() > 5000: H = 48; dens = ndimage.uniform_filter(fin.astype('f4'), 2 * H); y, x = np.unravel_index(np.argmax(dens), dens.shape); T = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .6, 1.6)[:, None]
        t = ss(.10, .30, best[bad]); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
    print(f"{uf[n % 100]:10s} {mt:8s} texels {m.sum():7d} filled {bad.sum() / m.sum():.2f} colour {(np.median(col[m], 0) * 255).round().astype(int).tolist()}")
ok = own & ~lin; i = ndimage.distance_transform_edt(~ok, return_distances=False, return_indices=True); col = col[tuple(i)]; lum = col @ L; h = (lum / np.maximum(G(lum, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, best=best); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
