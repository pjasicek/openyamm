"""Paint, step 3: merge.py <Head|Body> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, best) and .png. Texels no view sees take the nearest seen colour of their own material and part with that material's grain;
every texel keeps to its material: checks, laces and borders come from the detailed mesh (matcol.py), the paint only gives colour variation and grain."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import geo, sets
P = geo.P; O = P / 'work/repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; q = geo.load(which); R = geo.raster(which, N); own = R['face'] >= 0; z = np.load(geo.U / f'{which}_mat.npz'); mn = [str(x) for x in z['names']]; mat, lin = z['mat'], z['lin']; pos = R['pos']
fam = np.array([p.split('.')[0].split('_')[0] for p in q['part']]); uf = np.unique(fam); col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4'); G = ndimage.gaussian_filter; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
for s, D in sets.SETS.items():
    if D['which'] == which: w = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(w['idx'], (N, N)); col[r, c] = w['C']; best[r, c] = w['best']
key = np.where(own & ~lin, mat * 100 + np.searchsorted(uf, fam)[R['face']], -1); lum = lambda: col @ L
for n in np.unique(key[key >= 0]):
    m = key == n; mt = mn[n // 100]
    if mt in ('eye', 'iris', 'pupil'): continue
    if mt in ('trimL', 'trimD', 'lace', 'gold', 'steel') or (mt == 'cuff' and uf[n % 100] == 'Boot'):      # small pieces: a texel at the border may show the neighbour's paint: the middle of the piece counts
        inn = ndimage.binary_erosion(m, iterations=1); l = lum(); md = np.median(l[m & (best > .3)]) if (m & (best > .3)).any() else 0; off = m & ~inn & ((l > 1.7 * md) | (l < .45 * md)); best[off] = 0
    seen = best > .35; src = m & seen; bad = m & ~seen
    if src.sum() < 200: src = (mat == n // 100) & seen & ~lin
    if src.sum() < 50: print('NO SOURCE', mt, uf[n % 100], int(m.sum())); continue
    if bad.any():
        st = max(1, int(src.sum() // 200000)); P0, C0 = pos[src][::st], col[src][::st]; d, i = cKDTree(P0).query(pos[bad], k=32, workers=6); w = 1 / (d + .006) ** 2; C1 = (C0[i] * w[..., None]).sum(1) / w.sum(1)[:, None]; far = ss(.03, .12, d[:, 0])[:, None]; C1 = C1 * (1 - far) + np.median(C0, 0) * far
        l = lum(); sf = G(src.astype('f4'), 7); g = np.where(src & (sf > .6), l / np.maximum(G(l * src, 7) / np.maximum(sf, 1e-3), .01), np.nan); fin = np.isfinite(g)      # grain: a clean patch of the same stuff, mirrored to tile
        if fin.sum() > 5000: H = 48; dens = ndimage.uniform_filter(fin.astype('f4'), 2 * H); y, x = np.unravel_index(np.argmax(dens), dens.shape); T = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .6, 1.6)[:, None]
        t = ss(.12, .35, best[bad]); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
    print(f"{uf[n % 100]:10s} {mt:8s} texels {m.sum():7d} filled {bad.sum() / m.sum():.2f} colour {(np.median(col[m], 0) * 255).round().astype(int).tolist()}")
if lin.any():                                              # the inside of the cloth: the plain cloth colour with the grain of the outside
    m = (key >= 0) & (mat == mn.index('cloth')) & (best > .5); c = np.median(col[m], 0); g = G(np.random.default_rng(3).normal(size=(N, N)), 1.2); col[lin] = (c * (1 + .12 * g / g.std() * .6)[..., None])[lin]
ok = own; i = ndimage.distance_transform_edt(~ok, return_distances=False, return_indices=True); col = col[tuple(i)]; l = col @ L; h = (l / np.maximum(G(l, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, best=best); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png'); print('MERGED', which)
