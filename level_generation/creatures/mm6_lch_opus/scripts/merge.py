"""Paint, step 3: merge.py <Head|Body> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, best) and .png. Texels no view sees take the nearest seen colour of their own
material with that material's grain; linings, plugs and the inside of the wound take a darkened neighbour material."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
from fams import FAM
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; base = np.array([FAM(n) for n in names]); fam = np.where(own, base[part], ''); col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4')
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
for s in (('skull', 'crown') if which == 'Head' else ('neck', 'armour', 'strips', 'sleevel', 'sleever', 'legl', 'legr', 'arml', 'armr', 'platesl', 'platesr', 'bootl', 'bootr', 'handl', 'handr')):
    z = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(z['idx'], (N, N)); a, b = z['best'], best[r, c]; t = (a / np.maximum(a + b, 1e-6))[:, None]; col[r, c] = col[r, c] * (1 - t) + z['C'] * t; best[r, c] = np.maximum(a, b)
LIKE = dict(ClothIn=('Cloth', .55), SleeveIn=('Sleeve', .50), Niche=('Bone', .55), Inner=('Sinew', .22), Rib=('Bone', .80), Lip=('Cuirass', 1.15), PlugBoot=('Boot', .40), PlugBracer=('Sinew', .45), PlugBelt=('Belt', .6), PlugNeck=('Sinew', .30))
wide = lambda a, s: ndimage.gaussian_filter(a, s)
for n in np.unique(fam[own]):
    m = own & (fam == n); seen = m & (best > .35); src, k = (seen, 1.) if n not in LIKE else (own & (fam == LIKE[n][0]) & (best > .5), LIKE[n][1]); bad = m if n in LIKE else m & ~seen
    if src.sum() < 50: print('NO SOURCE', n, m.sum()); continue
    if bad.any():
        P0, C0 = pos[src][::4], col[src][::4]
        if n in LIKE: C1 = np.tile(np.median(C0, 0) * k, (bad.sum(), 1))
        else: d, i = cKDTree(P0).query(pos[bad], k=min(32, len(P0)), workers=6); q = 1 / (d + .004) ** 2; C1 = (C0[i] * q[..., None]).sum(1) / q.sum(1)[:, None]
        lum = col @ L; ok = src; mean = wide(lum * ok, 7) / np.maximum(wide(ok.astype('f4'), 7), 1e-3); g = np.where(ok & (wide(ok.astype('f4'), 7) > .6), lum / np.maximum(mean, .01), np.nan); r, c = np.nonzero(np.isfinite(g))      # grain: a clean patch of the same material, mirrored to tile
        if len(r) > 5000:
            H = 48; dens = ndimage.uniform_filter(np.isfinite(g).astype('f4'), 2 * H); rough = ndimage.uniform_filter(np.nan_to_num(g, nan=1.) ** 2, 2 * H) - ndimage.uniform_filter(np.nan_to_num(g, nan=1.), 2 * H) ** 2; y, x = np.unravel_index(np.argmax(dens - (6 * rough if n == 'Wing' else 0)), dens.shape); T = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .7, 1.35)[:, None]
        t = np.zeros(bad.sum()) if n in LIKE else ss(.12, .35, best[bad]); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
    print(f'{n:11s} texels {m.sum():7d} filled {bad.sum() / m.sum():.2f} colour {np.median(col[m], 0).round(3)}')
i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); col = col[tuple(i)]; lum = col @ L; h = (lum / np.maximum(ndimage.gaussian_filter(lum, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, best=best); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
