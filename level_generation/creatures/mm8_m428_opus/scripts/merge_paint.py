"""Paint, step 3: merge_paint.py <Head|Body> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, best) and .png. Texels no view sees take the nearest seen colour of their own
material with that material's grain; linings take a darker plain cloth of their own kind."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; names, base = raster.names(); R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; fam = np.where(own, base[part], ''); col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4')
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def put(s):
    z = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(z['idx'], (N, N)); a = z['best']; b = best[r, c]; t = (a / np.maximum(a + b, 1e-6))[:, None]; col[r, c] = col[r, c] * (1 - t) + z['C'] * t; best[r, c] = np.maximum(a, b)
[put(s) for s in (('skin', 'hairf', 'hairb') if which == 'Head' else ('bodice', 'skirt', 'under', 'sleeves', 'belt', 'handl', 'handr'))]
if which == 'Body':                                        # the laces stand in front of the blouse: their brown and their shadow must not land on it
    k = fam == 'Chemise'; mx = col.max(2); stain = k & (best > 0) & (((mx - col.min(2)) / np.maximum(mx, .01) > .19) | (col @ L < .44)) & (pos[..., 2] < 1.372); stain = ndimage.binary_dilation(stain, iterations=5) & k; best[stain] = 0; print('blouse: lace stain, share', round(float(stain.sum() / k.sum()), 2))
brass = np.zeros((N, N), bool)
if which == 'Body': brass = own & (np.asarray(Image.open(P / 'work/Body_brass.png').convert('L').resize((N, N), Image.BOX)) > 110) & (fam == 'Bodice')
grp = np.where(brass, 'Eyelet', fam)
LIKE = dict(Lining_Overskirt=('Overskirt', .42), Lining_Bodice=('Bodice', .42), Lining_Underskirt=('Underskirt', .48), Lining_Chemise=('Chemise', .5), Leg=('Shoe', .8), Sole=('Shoe', .6), Welt=('Bodice', 1.12)); wide = lambda a, s: ndimage.gaussian_filter(a, s)
for n in np.unique(grp[own]):
    m = own & (grp == n); seen = m & (best > .35); src, k = (seen, 1.) if n not in LIKE else (own & (grp == LIKE[n][0]) & (best > .5), LIKE[n][1]); bad = m if n in LIKE else m & ~seen
    if src.sum() < 50: print('NO SOURCE', n, m.sum()); continue
    if bad.any():
        P0, C0 = pos[src][::4], col[src][::4]
        if n in LIKE: C1 = np.tile(np.median(C0, 0) * k, (bad.sum(), 1))
        else: d, i = cKDTree(P0).query(pos[bad], k=min(32, len(P0)), workers=6); q = 1 / (d + .006) ** 2; C1 = (C0[i] * q[..., None]).sum(1) / q.sum(1)[:, None]
        lum = col @ L; ok = src if n != 'Chemise' else own & (grp == 'Sleeve') & (best > .5); mean = wide(lum * ok, 7) / np.maximum(wide(ok.astype('f4'), 7), 1e-3); g = np.where(ok & (wide(ok.astype('f4'), 7) > .6), lum / np.maximum(mean, .01), np.nan); r, c = np.nonzero(np.isfinite(g))      # grain: a clean patch of the same cloth, mirrored to tile
        if len(r) > 5000:
            H = 48; dens = ndimage.uniform_filter(np.isfinite(g).astype('f4'), 2 * H); y, x = np.unravel_index(np.argmax(dens), dens.shape); T = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .7, 1.35)[:, None]
        t = np.zeros(bad.sum()) if n in LIKE else ss(.12, .35, best[bad]); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
    if n == 'Eye': b = 1 - ss(.02, .3, best[bad]); col[bad] = col[bad] * (1 - b)[:, None] + np.float32([.74, .70, .66]) * b[:, None]      # the ball behind the lids: plain white of the eye
    print(f'{n:16s} texels {m.sum():7d} filled {bad.sum() / m.sum():.2f} colour {np.median(col[m], 0).round(3)}')
i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); col = col[tuple(i)]; lum = col @ L; h = (lum / np.maximum(ndimage.gaussian_filter(lum, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, brass=brass, best=best); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
