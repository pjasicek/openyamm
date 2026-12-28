"""Paint, step 3: merge.py <Body|Head|Staff> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, best) and .png. Texels no view sees take the nearest seen colour of their own material with that
material's grain; linings take a darkened mail, steel or bone."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
from sets import S as SETS, FAM
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; q = np.load(P / f'work/frozen/geo_{which}.npz'); names = [str(x) for x in q['parts']]; R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; fam = np.where(own, np.array([FAM(n) for n in names])[part], ''); col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4')
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
for s in [k + e for k, d in SETS.items() if d['which'] == which for e in (('', '_r') if k.endswith('l') and k != 'skull' else ('',))]:
    z = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(z['idx'], (N, N)); a, b = z['best'], best[r, c]; t = (a ** 3 / np.maximum(a ** 3 + b ** 3, 1e-6))[:, None]; col[r, c] = col[r, c] * (1 - t) + z['C'] * t; best[r, c] = np.maximum(a, b)
wide = ndimage.gaussian_filter
for n in np.unique(fam[own]):
    m = own & (fam == n)
    if n == 'Dark': col[m] = np.array([26, 23, 24]) / 255; continue
    src = m & (best > .35); bad = m & ~src
    if src.sum() < 50: print('NO SOURCE', n, m.sum()); continue
    if bad.any():
        P0, C0 = pos[src][::4], col[src][::4]; d, i = cKDTree(P0).query(pos[bad], k=min(32, len(P0)), workers=4); w = 1 / (d + .004) ** 2; C1 = (C0[i] * w[..., None]).sum(1) / w.sum(1)[:, None]; lum = col @ L; ok = src.astype('f4'); mean = wide(lum * src, 7) / np.maximum(wide(ok, 7), 1e-3); g = np.where(src & (wide(ok, 7) > .6), lum / np.maximum(mean, .01), np.nan); r, c = np.nonzero(np.isfinite(g))      # grain: a clean patch of the same material, mirrored to tile
        if len(r) > 5000: H = 48; f = np.isfinite(g).astype('f4'); y, x = np.unravel_index(np.argmax(ndimage.uniform_filter(f, 2 * H)), f.shape); T = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .7, 1.35)[:, None]
        t = ss(.12, .35, best[bad]); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
    print(f'{n:9s} texels {m.sum():7d} filled {bad.sum() / m.sum():.2f} colour {(np.median(col[m], 0) * 255).round().astype(int)}')
i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); col = col[tuple(i)]; lum = col @ L; h = (lum / np.maximum(ndimage.gaussian_filter(lum, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, best=best); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
