"""Paint, step 3: merge.py <Head|Body> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, best, mat, line = seam between vest and white cloth) and .png. Texels no view sees take the
nearest seen colour of their own material and part with that material's grain; linings are plain cloth of their own; every texel keeps to its material's colours (no dye on the white, no white on the dye)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; names = np.array([str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]); R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; q = np.load(P / f'work/geo_{which}.npz'); lin = own & q['lin'][R['face']]
z = np.load(P / f'work/{which}_mat.npz'); mn = [str(x) for x in z['names']]; mat = z['mat']; fam = np.array([n.split('.')[0].split('_')[0] for n in names]); fam[fam == 'Skirt'] = 'Vest'; col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4'); G = ndimage.gaussian_filter
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
for s in (('face', 'hair') if which == 'Head' else ('cloak', 'hood', 'jerkin', 'shirt', 'trousers', 'bootl', 'bootr', 'gear', 'bits', 'handl', 'handr', 'dagl', 'dagr')): w = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(w['idx'], (N, N)); col[r, c] = w['C']; best[r, c] = w['best']
is_ = lambda *n: np.isin(mat, [mn.index(x) for x in n if x in mn])
key = np.where(own, mat * 100 + np.searchsorted(np.unique(fam), fam)[part], -1); lm = np.where(np.isin(fam[part], ('Cloak', 'Hood')), mn.index('cloak'), 0); [lm.__setitem__(np.isin(fam[part], n_), mn.index(m_)) for n_, m_ in ((('Vest', 'Skirt'), 'jerkin'), (('Tunic', 'Under', 'Sleeve'), 'green'), (('Trousers',), 'black'), (('Boot', 'BootCuff'), 'boot'), (('Bracer', 'Strap', 'SheathLoop', 'PouchTongue'), 'leather'), (('Belt', 'Sheath'), 'belt'), (('Pouch',), 'pouch'), (('Skin',), 'skin'), (('Cap', 'Fringe', 'Strand', 'Beard'), 'hair'))]; key[lin] = 9000 + lm[lin]; mat[lin] = lm[lin]
for n in np.unique(key[own]):
    m = key == n; mt = mn[n % 9000 if n >= 9000 else n // 100]; plain = n >= 9000 or mt in ('sole',); seen = np.where((mat == (mn.index('skin') if 'skin' in mn else -1)) & (which == 'Head') & (R['nor'][..., 2] > .55) & (pos[..., 2] > 1.80), best > .62, best > .35); src = m & seen if n < 9000 else (mat == n - 9000) & (best > .5); bad = m & (True if plain and n >= 9000 else ~seen)
    if src.sum() < 200: src = (mat == mat[m][0]) & (best > .35)
    if src.sum() < 50: print('NO SOURCE', mt, int(m.sum())); continue
    if bad.any():
        st = max(1, int(src.sum() // 200000)); P0, C0 = pos[src][::st], col[src][::st]
        if n >= 9000: C1 = np.tile(np.median(C0, 0) * (.62 if mt == 'cloak' else .5), (bad.sum(), 1))
        else: d, i = cKDTree(P0).query(pos[bad], k=32, workers=6); w = 1 / (d + .006) ** 2; C1 = (C0[i] * w[..., None]).sum(1) / w.sum(1)[:, None]
        if mt == 'skin' and which == 'Head':              # the crown, which no side view sees: a smooth field of the well seen skin round it (the nearest texels alone jump half way between two views)
            Q = np.flatnonzero((best[src] > .5))[::max(1, int((best[src] > .5).sum() // 3000))]; Ps, Cs = pos[src][Q], col[src][Q]; X = pos[bad]; near = cKDTree(Ps).query(X)[0]; far = np.zeros_like(C1)
            for a in range(0, len(X), 4000): sg = np.maximum(.012, 1.1 * near[a:a + 4000])[:, None]; e = ((X[a:a + 4000, None] - Ps[None]) ** 2).sum(2); ww = np.exp(-(e - e.min(1, keepdims=True)) / (2 * sg ** 2)); far[a:a + 4000] = ww @ Cs / ww.sum(1)[:, None]
            up = ss(.35, .6, R['nor'][bad][:, 2])[:, None] * (X[:, 2:] > 1.80); C1 = C1 * (1 - up) + far * up
        lum = col @ L; mean = G(lum * src, 7) / np.maximum(G(src.astype('f4'), 7), 1e-3); g = np.where(src & (G(src.astype('f4'), 7) > .6), lum / np.maximum(mean, .01), np.nan); fin = np.isfinite(g)      # grain: a clean patch of the same cloth, mirrored to tile
        if fin.sum() > 5000:
            H = 48; dens = ndimage.uniform_filter(fin.astype('f4'), 2 * H); y, x = np.unravel_index(np.argmax(dens), dens.shape); T = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .7, 1.35)[:, None]
        t = np.zeros(bad.sum()) if n >= 9000 else ss(.12, .35, best[bad]); t = np.where((mt == 'skin') & (which == 'Head') & (R['nor'][bad][:, 2] > .55) & (pos[bad][:, 2] > 1.80), ss(.25, .62, best[bad]), t); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
    print(f"{'lining' if n >= 9000 else np.unique(fam)[n % 100]:9s} {mt:9s} texels {m.sum():7d} filled {bad.sum() / m.sum():.2f} colour {np.median(col[m], 0).round(3)}")
i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); col = col[tuple(i)]; lum = col @ L; h = (lum / np.maximum(G(lum, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, best=best, mat=mat, lin=lin); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
