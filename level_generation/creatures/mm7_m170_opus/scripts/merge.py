"""Paint, step 3: merge.py <Head|Body> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, band 0..1, best) and .png, and the share of texels that no view sees well. Such texels take
the nearest seen colour of their own material with that material's grain; the gold borders and ribs are cut exactly at the band's edge."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; base = np.array([n.split('.')[0].rstrip('0123456789') for n in names]); fam = np.where(own, base[part], ''); col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4')
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def put(s): z = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(z['idx'], (N, N)); col[r, c] = z['C']; best[r, c] = z['best']
stitch = np.zeros((N, N), 'f4')
if which == 'Body':
    [put(s) for s in ('robe', 'banner', 'gold', 'trim', 'handl', 'handr')]; b = np.load(P / 'work/Body_bd.npz'); sd = b['sd'].reshape(N, 2, N, 2).mean((1, 3)); px = np.linalg.norm(R['dx'], axis=2); band = np.clip(sd / np.maximum(px, 1e-5) + .5, 0, 1) * own; best[(sd > -.008) & (sd < .0012) & np.isin(fam, ('Skirt', 'ZHem'))] = 0
else:
    [put(s) for s in ('face', 'hat', 'collar')]; band = np.asarray(Image.open(P / 'work/Head_band.png').convert('L'), 'f4') / 255; band = band if len(band) == N else np.asarray(Image.fromarray(band).resize((N, N), Image.BOX))

if which == 'Head':                                        # collar: silk without the jagged step near the neck ring, ribs only where the paint is gold, silk only where it is black
    row = np.load(P / 'work/Head_zone.npz')['row']; k = fam == 'Collar'; mx, mn = col.max(2), col.min(2); goldish = (mx > .30) & (mx - mn > .35 * mx); best[k & (row >= 0) & (row < .42)] = 0; best[k & (band > .5) & ~goldish] = 0; best[k & (band <= .5) & ndimage.binary_dilation(goldish, iterations=2)] = 0
else:                                                      # banners: hard black slits (steps of the folds in the baked normals) are closed, the soft shade of the folds stays
    k = np.isin(fam, ('Banner', 'ZBanner')); lum = np.where(k, col @ L, 1.); cl = ndimage.grey_closing(lum, (11, 11)); g = np.where(k & (cl > 1.25 * lum), np.clip(cl * .9 / np.maximum(lum, .01), 1, 4), 1); g = ndimage.gaussian_filter(g, 1.2); col *= np.where(k, g, 1)[..., None]
grp = np.where(band > .5, 'band', fam); LIKE = dict(ZSleeve=('Tunic', .50), ZHem=('Skirt', .42), ZCap=('Cap', .4), Shin=('Shoe', .8)); weak = {}
wide = lambda a, s: ndimage.gaussian_filter(a, s)
for n in np.unique(grp[own]):
    m = own & (grp == n); seen = m & (best > .35); src, k = (seen, 1.) if n not in LIKE else (own & (grp == LIKE[n][0]) & (best > .5), LIKE[n][1]); bad = m if n in LIKE else m & ~seen
    if n not in LIKE: weak[n] = round(float(bad.sum() / m.sum()), 3)
    if src.sum() < 50: print('NO SOURCE', n, m.sum()); continue
    if bad.any():
        P0, C0 = pos[src][::4], col[src][::4]
        if n in LIKE: C1 = np.tile(np.median(C0, 0) * k, (bad.sum(), 1))
        else: d, i = cKDTree(P0).query(pos[bad], k=32, workers=6); q = 1 / (d + .006) ** 2; C1 = (C0[i] * q[..., None]).sum(1) / q.sum(1)[:, None]
        lum = col @ L; ok = src; mean = wide(lum * ok, 7) / np.maximum(wide(ok.astype('f4'), 7), 1e-3); g = np.where(ok & (wide(ok.astype('f4'), 7) > .6), lum / np.maximum(mean, .01), np.nan); r, c = np.nonzero(np.isfinite(g))      # grain: a clean patch of the same cloth, mirrored to tile
        if len(r) > 5000:
            H = 48; dens = ndimage.uniform_filter(np.isfinite(g).astype('f4'), 2 * H); y, x = np.unravel_index(np.argmax(dens), dens.shape); T = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .7, 1.35)[:, None]
        t = np.zeros(bad.sum()) if n in LIKE else ss(.12, .35, best[bad]); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
    print(f'{n:13s} texels {m.sum():7d} weak {bad.sum() / m.sum():.2f} colour {np.median(col[m], 0).round(3)}')
if which == 'Body': line = np.exp(-(sd / .0012) ** 2) * np.isin(fam, ('Skirt',)); col *= (1 - .55 * line)[..., None]; stitch = line
print('WEAK (no view sees it well)', which, weak); i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); col = col[tuple(i)]; lum = col @ L; h = (lum / np.maximum(ndimage.gaussian_filter(lum, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, band=band, stitch=stitch, best=best); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
