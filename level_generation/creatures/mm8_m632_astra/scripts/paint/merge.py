"""Paint, step 3: merge.py <Head|Body|Bow> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, best) and .png. Texels that no view sees take the nearest seen colour of their own piece with that piece's own grain."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import geo, sets
P = geo.P; O = P / 'work/repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; q = geo.load(which); R = geo.raster(which, N); own = R['face'] >= 0; pos = R['pos']; G = ndimage.gaussian_filter; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
um, mi = np.unique(q['mat'], return_inverse=True); fam = np.array([p[:-1] if p[-1] in 'LR' else p for p in q['part']]); uf, fi = np.unique(fam, return_inverse=True); mat = np.where(own, mi[R['face']], -1); key = np.where(own, mi[R['face']] * 100 + fi[R['face']], -1); col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4')
for s, D in sets.SETS.items():
    if D['which'] == which: w = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(w['idx'], (N, N)); col[r, c] = w['C']; best[r, c] = w['best']
lum = lambda: col @ L
for n in np.unique(key[key >= 0]):
    m = key == n; mt = um[n // 100]; nm = uf[n % 100]
    if nm in ('BeltStud', 'Stud', 'Rim', 'Boss', 'Tie', 'Iris', 'Pupil', 'Ring', 'Nock', 'Brow'):      # small pieces: at the border a texel may show the neighbour's paint: the middle of the piece counts
        l = lum(); g = m & (best > .3); md = np.median(l[g]) if g.any() else 0; off = m & ~ndimage.binary_erosion(m, iterations=2) & ((l > 1.9 * md) | (l < .4 * md)); best[off] = 0
    if nm == 'Eye': l = lum(); g = m & (best > .3); best[m & (l < .75 * np.percentile(l[g], 97))] = 0      # lid and lash paint on the eyeball: the white counts, its shade comes from the bake
    seen = best > .35; src = m & seen; bad = m & ~seen
    if src.sum() < 200: src = (mat == n // 100) & seen
    if src.sum() < 50: print('NO SOURCE', mt, nm, int(m.sum())); continue
    if bad.any():
        st = max(1, int(src.sum() // 200000)); P0, C0 = pos[src][::st], col[src][::st]; d, i = cKDTree(P0).query(pos[bad], k=32, workers=6); w = 1 / (d + .006) ** 2; C1 = (C0[i] * w[..., None]).sum(1) / w.sum(1)[:, None]; far = ss(.03, .12, d[:, 0])[:, None]; C1 = C1 * (1 - far) + np.median(C0, 0) * far
        l = lum(); sf = G(src.astype('f4'), 7); g = np.where(src & (sf > .6), l / np.maximum(G(l * src, 7) / np.maximum(sf, 1e-3), .01), np.nan); fin = np.isfinite(g)      # grain: a clean patch of the same stuff, mirrored to tile
        if fin.sum() > 5000: H = 48; dens = ndimage.uniform_filter(fin.astype('f4'), 2 * H); y, x = np.unravel_index(np.argmax(dens), dens.shape); T = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .6, 1.6)[:, None]
        t = ss(.12, .35, best[bad]); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
    print(f"{nm:10s} {mt:8s} texels {m.sum():7d} filled {bad.sum() / m.sum():.2f} colour {(np.median(col[m], 0) * 255).round().astype(int).tolist()}")
i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); col = col[tuple(i)]; l = col @ L; h = (l / np.maximum(G(l, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, best=best); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png'); print('MERGED', which)
