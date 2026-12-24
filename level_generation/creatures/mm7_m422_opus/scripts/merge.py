"""Paint, step 3: merge.py <Head|Body> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, motif 0..1, band 0..1) and .png. Texels no view sees take the nearest seen colour of
their own material with that material's grain; borders are cut exactly at the band's edge with a stitched line; moons and stars are exact shapes in the cape's own unfolded cloth."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; base = np.array([n.split('.')[0] for n in names]); fam = np.where(own, base[part], ''); col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4')
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def put(s, w=None):
    z = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(z['idx'], (N, N)); k = np.ones(len(r)) if w is None else w(pos[r, c], fam[r, c]); a = z['best'] * k; b = best[r, c]; t = (a / np.maximum(a + b, 1e-6))[:, None]; col[r, c] = col[r, c] * (1 - t) + z['C'] * t; best[r, c] = np.maximum(a, b)
band = np.zeros((N, N), 'f4'); stitch = np.zeros((N, N), 'f4')
if which == 'Body':
    [put(s) for s in ('coat', 'cape', 'belt', 'boot', 'handl', 'handr')]; b = np.load(P / 'work/Body_bd.npz'); sd = b['sd'].reshape(N, 2, N, 2).mean((1, 3)); cloth = np.isin(fam, ('Skirt', 'Cape')); band = np.asarray(Image.open(P / 'work/Body_band.png').resize((N, N), Image.BOX), 'f4') / 255 * cloth
    def beside(what, r):                                    # texels of the cloth within r of a gold part: the painter's edge is never exactly the model's, gold paint lands on the cloth there
        k = own & np.isin(fam, ('Top', 'Skirt', 'Shirt', 'Band')); t = cKDTree(pos[own & np.isin(np.array(names)[part], what)][::2]); o = np.zeros((N, N), bool); o[k] = t.query(pos[k], distance_upper_bound=r, workers=6)[0] < r; return o
    best[ndimage.binary_dilation(np.isin(fam, ('Top', 'Skirt')) & (band < .5) & (col[..., 0] > .85 * col[..., 2]) & (best > 0), iterations=5) & np.isin(fam, ('Top', 'Skirt')) & (band < .5)] = 0      # the coat is blue: whatever is not blue on it is paint of the gold beside it
    best[beside(('Front', 'Brooch', 'Clasps', 'Buckle', 'Belt'), .0050) | beside(('Neck_rim',), .0065)] = 0; band = np.maximum(band, beside(('Neck_rim',), .0022) & (fam == 'Top'))      # where the coat's own edge shows beside its thin gold cord it is gold too
    best[cloth & (np.abs(sd) < .0030)] = 0                  # the painted edge is never exact to the texel: both sides are filled from beside it
else: put('face')
grp = np.where(band > .5, 'band', fam); LIKE = dict(SleeveIn=('Top', .42), SkirtIn=('Skirt', .40), Leg=('Shoe', .85), Shoe_sole=('Shoe', .55), Clasps=('Buckle', 1.), Brooch=('Buckle', 1.), Neck_rim=('Buckle', 1.), Collar_rim=('Buckle', 1.))
wide = lambda a, s: ndimage.gaussian_filter(a, s)
for n in np.unique(grp[own]):
    m = own & (grp == n); seen = m & (best > .35); src, k = (seen, 1.) if n not in LIKE else (own & (grp == LIKE[n][0]) & (best > .5), LIKE[n][1])
    bad = m if n in LIKE else m & ~seen
    if src.sum() < 50: print('NO SOURCE', n, m.sum()); continue
    if bad.any():
        P0, C0 = pos[src][::4], col[src][::4]
        if n in LIKE: C1 = np.tile(np.median(C0, 0) * k, (bad.sum(), 1))
        else: d, i = cKDTree(P0).query(pos[bad], k=32, workers=6); q = 1 / (d + .006) ** 2; C1 = (C0[i] * q[..., None]).sum(1) / q.sum(1)[:, None]
        lum = col @ L; ok = src; mean = wide(lum * ok, 7) / np.maximum(wide(ok.astype('f4'), 7), 1e-3); g = np.where(ok & (wide(ok.astype('f4'), 7) > .6), lum / np.maximum(mean, .01), np.nan); r, c = np.nonzero(np.isfinite(g))      # grain: a clean patch of the same cloth, mirrored to tile
        if len(r) > 5000:
            H = 48; dens = ndimage.uniform_filter(np.isfinite(g).astype('f4'), 2 * H); y, x = np.unravel_index(np.argmax(dens), dens.shape); T = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .7, 1.35)[:, None]
        t = np.zeros(bad.sum()) if n in LIKE else ss(.12, .35, best[bad]); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
    print(f'{n:11s} texels {m.sum():7d} filled {bad.sum() / m.sum():.2f} colour {np.median(col[m], 0).round(3)}')
if which == 'Body':
    line = np.exp(-(sd / .0011) ** 2) * cloth; along = pos[..., 2] * (np.abs(pos[..., 0]) < .05) + np.arctan2(pos[..., 0], -pos[..., 1]) * .25 * (np.abs(pos[..., 0]) >= .05); sew = np.exp(-((sd - .0030) / .0008) ** 2) * cloth * (np.sin(along * 2 * np.pi / .0085) > -.3); col *= (1 - .60 * line - .40 * sew)[..., None]; stitch = line + .6 * sew      # dark seam at the braid's edge, a row of stitches inside it
i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); col = col[tuple(i)]; lum = col @ L; h = (lum / np.maximum(ndimage.gaussian_filter(lum, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, band=band, stitch=stitch, best=best); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
