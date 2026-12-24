"""Paint, step 3: merge.py <Head|Body|Sword> -> work/repaint/paint_<set>.npz (col 2048, h fine relief, best, mat) and .png. Texels no view sees take the
nearest seen colour of their own material and part with that material's grain; linings are plain cloth of their own; every texel keeps to its material's colours (no green on leather or steel, no leather on the cloth)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; N = 2048; L = np.array([.2126, .7152, .0722]); which = sys.argv[1]; names = np.array([str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]); R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; q = np.load(P / f'work/geo_{which}.npz'); lin = own & q['lin'][R['face']]
z = np.load(P / f'work/{which}_mat.npz'); mn = [str(x) for x in z['names']]; mat = z['mat']; fam = np.array([n.split('.')[0].split('_')[0].rstrip('0123456789') for n in names]); col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4'); G = ndimage.gaussian_filter
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
SETS = dict(Head=('face', 'tail'), Body=('jerkin', 'trousers', 'cowl', 'plate', 'bootl', 'bootr', 'bracerl', 'bracerr', 'belt', 'sheath', 'handl', 'handr'), Sword=('grip',))
for s in SETS[which]:
    w = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(w['idx'], (N, N)); k = np.ones(len(r), bool) if s != 'grip' else (pos[r, c, 2] < .066) & (w['best'] > .3); r, c = r[k], c[k]; col[r, c] = w['C'][k]; best[r, c] = w['best'][k]
if which == 'Sword':                                       # the blade above the painted hilt: brushed steel made here (the picture service refused the falchion), grain along the blade, bright bevel, dark roots
    nor = R['nor']; m = own & (pos[..., 2] >= .066); rg = np.random.default_rng(226); X, Y, Z = pos[m].T; nx = nor[m][:, 0]; bend = X - np.interp(Z, [.05, .15, .30, .50, .70, .84], [0, 0, .012, .046, .010, -.05])
    def noise(sx, sz, seed): n = G(np.random.default_rng(seed).normal(size=(900, 900)), (sz, sx), mode='wrap'); n /= n.std(); return ndimage.map_coordinates(n, [(Z * 1000) % 900, ((bend * 4000) + 450 * (Y < 0)) % 900], order=1, mode='wrap')
    fine, broad, cloud = noise(.45, 9, 1), noise(5, 90, 2), noise(26, 26, 3); zb = np.clip(((Z - .066) / .004).astype(int), 0, None); lo, hi = np.full(zb.max() + 1, 9.), np.full(zb.max() + 1, -9.); np.minimum.at(lo, zb, X); np.maximum.at(hi, zb, X); lo, hi = ndimage.median_filter(lo, 9, mode='nearest'), ndimage.median_filter(hi, 5, mode='nearest'); at = lambda a: np.interp(Z, .068 + .004 * np.arange(len(a)), a); w_ = np.maximum(at(hi) - at(lo), .01); t = (X - at(lo)) / w_      # 0 = back, 1 = cutting edge
    sm = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1)); body = .50 + .10 * sm(.45, .80, t) - .05 * sm(.25, 0, t); lum = body * (1 + .05 * fine + .015 * broad + .035 * cloud); bevel = sm(.805, .82, t); lum = lum * (1 - bevel) + (.79 + .025 * fine) * bevel; lum -= .12 * np.exp(-((t - .80) / .012) ** 2)      # the ground bevel and the line above it
    gr = sm(.09, .11, Z) * (1 - sm(.56, .62, Z)); lum -= gr * (.17 * sm(.17, .19, t) * (1 - sm(.29, .31, t)) - .16 * np.exp(-((t - .315) / .010) ** 2)); lum += .16 * sm(.045, .02, t); lum += .08 * np.clip(1 - np.abs(Y) / .0007, 0, 1) * (t > .5)      # fuller with a lit lower lip, a light line along the back
    lum *= 1 - .30 * np.exp(-np.clip(Z - .066, 0, 1) / .010); 
    col[m] = np.clip(lum, .1, .95)[:, None] * np.array([.985, 1., 1.035]); best[m] = 1; print('blade texels', int(m.sum()))
is_ = lambda *n: np.isin(mat, [mn.index(x) for x in n if x in mn])
if which == 'Body':                                        # studs, eyelets, clasps and laces: near them the painted colour says which material it is, not the ragged edge of the bake
    lum = col @ L; sat = np.ptp(col, axis=2) / np.maximum(col.max(2), .02); d = col[..., 1] - np.maximum(col[..., 0], col[..., 2]); base = {'Jerkin': 'green', 'Trousers': 'breeches', 'Bracer': 'leather', 'Yoke': 'leather', 'Belt': 'belt', 'Hangbelt': 'belt', 'Boot': 'boot'}; look = {n: i for i, n in enumerate(mn)}; pf = fam[part]
    for f_, b_ in base.items():
        me_ = own & (pf == f_) & ~np.char.startswith(np.char.partition(names[part], '_')[..., 2], 'buckle'); st_ = me_ & (mat == look['steel']); zone = ndimage.binary_dilation(st_, iterations=5) & me_ & (best > .35); is_st = zone & (sat < .24) & (lum > .34); n0 = int(st_.sum())
        near_ = ndimage.distance_transform_edt(~(me_ & (mat != look['steel'])), return_distances=False, return_indices=True); mat = np.where(zone & ~is_st & (mat == look['steel']), mat[tuple(near_)], mat); mat = np.where(is_st, look['steel'], mat); print('steel on', f_, n0, '->', int((me_ & (mat == look['steel'])).sum()))
if which == 'Body':                                        # a painted seam never lies exactly on the model's: another material's colour counts as unseen
    d = col[..., 1] - np.maximum(col[..., 0], col[..., 2]); lum = col @ L; sat = np.ptp(col, axis=2) / np.maximum(col.max(2), .02); leath = is_('leather', 'belt', 'boot', 'breeches', 'cord', 'sole', 'bone', 'gold', 'steel', 'skin')
    wrong = (is_('green') & (ndimage.minimum_filter(d, 3) < .012)) | (leath & (ndimage.maximum_filter(d, 3) > .045)) | (is_('steel') & ((sat > .34) | (lum < .16))) | (is_('leather', 'belt', 'boot', 'cord', 'breeches') & (lum > .62) & (sat < .14))
    print('texels of another material', {n: int((wrong & own & is_(n) & (best > .35)).sum()) for n in mn if is_(n).any()}); best[wrong] = 0
if which == 'Head':                                        # hair texels that show skin (the forelock hangs before the forehead: the face picture has no lock), and the locks, which no picture shows
    hm = (is_('hair') & own).astype('f4'); cs = np.stack([G(col[..., i] * hm, 6) for i in range(3)], -1) / np.maximum(G(hm, 6), .02)[..., None]; w_ = (hm > 0) & (((cs @ L) > .33) | ((cs[..., 0] - cs[..., 2] > .13) & ((cs @ L) > .24))); w_ = ndimage.binary_dilation(w_, iterations=2) & is_('hair'); lock = own & np.char.startswith(names[part], 'Lock'); print('hair texels with skin on them', int((w_ & (best > .35)).sum())); best[w_ | lock] = 0
key = np.where(own, mat * 100 + np.searchsorted(np.unique(fam), fam)[part], -1); key[lin] = 9000 + mat[lin]
def strands(m):
    """strands made here where no picture sees the hair: round the axis of a lock, front to back over the crown"""
    x, y, z_ = pos[m].T; nm = names[part[m]]; n2 = G(np.random.default_rng(7).normal(size=(256, 4096)), (22, 1.6), mode='wrap'); n2 /= n2.std(); s_, l_ = np.zeros(len(x)), np.zeros(len(x))
    for u in np.unique(nm):
        k = nm == u
        if u.startswith('Lock'):
            e = np.linspace(z_[k].min(), z_[k].max() + 1e-6, 30); b = np.digitize(z_[k], e) - 1; f = [np.array([v[k][b == i].mean() if (b == i).any() else np.nan for i in range(29)]) for v in (x, y)]; c_ = (e[1:] + e[:-1]) / 2; cx, cy = (np.interp(z_[k], c_[np.isfinite(v)], v[np.isfinite(v)]) for v in f); s_[k] = np.arctan2(y[k] - cy, x[k] - cx) / (2 * np.pi) * 300; l_[k] = z_[k] * 1500
        else: hw = np.interp(y[k], [-.15, -.10, -.03, .03, .07], [.055, .070, .078, .062, .020]); s_[k] = x[k] / hw * 190; l_[k] = y[k] * 1000
    return np.clip(1 + .30 * ndimage.map_coordinates(n2, [l_ % 256, s_ % 4096], order=1, mode='wrap'), .45, 1.8)
for n in np.unique(key[own]):
    m = key == n; mt = mn[n % 9000 if n >= 9000 else n // 100]; plain = n >= 9000 or mt in ('sole',); src = m & (best > .35) if n < 9000 else (mat == n - 9000) & (best > .5); bad = m & (True if plain and n >= 9000 else best <= .35)
    if src.sum() < 200: src = (mat == mat[m][0]) & (best > .35)
    if src.sum() < 50: print('NO SOURCE', mt, int(m.sum())); continue
    if bad.any():
        st = max(1, int(src.sum() // 200000)); P0, C0 = pos[src][::st], col[src][::st]
        if n >= 9000: C1 = np.tile(np.median(C0, 0) * .40, (bad.sum(), 1))
        else: d, i = cKDTree(P0).query(pos[bad], k=32, workers=6); w = 1 / (d + .006) ** 2; C1 = (C0[i] * w[..., None]).sum(1) / w.sum(1)[:, None]
        lum = col @ L; mean = G(lum * src, 7) / np.maximum(G(src.astype('f4'), 7), 1e-3); g = np.where(src & (G(src.astype('f4'), 7) > .6), lum / np.maximum(mean, .01), np.nan); fin = np.isfinite(g)      # grain: a clean patch of the same cloth, mirrored to tile
        if mt == 'hair' and which == 'Head': C1 = np.tile(np.median(C0, 0), (bad.sum(), 1)) * strands(bad)[:, None]
        elif fin.sum() > 5000:
            H = 48; dens = ndimage.uniform_filter(fin.astype('f4'), 2 * H); y, x = np.unravel_index(np.argmax(dens), dens.shape); T = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(1 + (T[rr % T.shape[0], cc % T.shape[1]] - 1) * (.5 if mt == 'green' else 1.), .7, 1.35)[:, None]
        t = np.zeros(bad.sum()) if n >= 9000 else ss(.12, .35, best[bad]); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
    print(f"{'lining' if n >= 9000 else np.unique(fam)[n % 100]:9s} {mt:9s} texels {m.sum():7d} filled {bad.sum() / m.sum():.2f} colour {np.median(col[m], 0).round(3)}")
if which == 'Body':                                        # the painter's engraved lozenges on the sheath read as thin black seams in the game: thin lines darker than what lies round them are filled
    m = own & (fam[part] == 'Sheath') & (mat == mn.index('bone')) & ~lin; q_ = np.stack([ndimage.grey_closing(np.where(m, col[..., c], 0), size=(9, 9)) for c in range(3)], -1); ref = G((q_ @ L) * m, 1.5) / np.maximum(G(m.astype('f4'), 1.5), .05); t = ss(.90, .80, (col @ L) / np.maximum(ref, .02)); t = np.clip(G(t * m, 1.0) * 1.6, 0, 1) * m; q_ = np.stack([G(q_[..., c] * m, 2) / np.maximum(G(m.astype('f4'), 2), .05) for c in range(3)], -1); col = col * (1 - t[..., None]) + q_ * .95 * t[..., None]; print('sheath line texels filled', int((t > .5).sum()), 'of', int(m.sum()))
i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); col = col[tuple(i)]; lum = col @ L; h = (lum / np.maximum(G(lum, 5), .03) - 1).clip(-.4, .4); np.savez(O / f'paint_{which}.npz', col=col, h=h, best=best, mat=mat, lin=lin); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
