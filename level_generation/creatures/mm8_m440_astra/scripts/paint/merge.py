"""Paint, step 8: all sets -> work/t/paint_<atlas>.npz (col, h fine relief, best) and .png. Skin sets are first brought to one tone over their common places, then blended over 45 mm across the joints;
what no view sees takes the nearest seen colour of its own material with that material's grain."""
import sys
from base import *
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
m = load(); lab = m['part'].astype(str); MATS = json.loads((WD / 'mats.json').read_text()); LU = A([.2126, .7152, .0722]); G = ndimage.gaussian_filter; Z = {s: dict(np.load(WD / f'proj/{s}.npz')) for s in SETS}; own_of = {p: s for s, D in SETS.items() for i in D['items'] for p in i}; SK = ['breast', 'belly', 'back', 'hips', 'arms', 'hands', 'legs', 'feet', 'face']
R = {w: raster(w) for w in ATL}; MT = {w: np.load(WD / f'{w}_mat.npz')['mat'] for w in ATL}; full = {}
def grid(s, w):
    if (s, w) not in full:
        c = np.zeros((N * N, 3), 'f4'); b = np.zeros(N * N, 'f4'); z = Z[s]
        if f'{w}_idx' in z: c[z[f'{w}_idx']] = z[f'{w}_C']; b[z[f'{w}_idx']] = z[f'{w}_best']
        full[s, w] = c.reshape(N, N, 3), b.reshape(N, N)
    return full[s, w]
sk = MATS.index('Skin'); med = {}; pairs = []
for i, s in enumerate(SK):
    v = [];
    for w in ('Skin', 'Head'): c, b = grid(s, w); k = (b > .5) & (MT[w] == sk) & (R[w]['face'] >= 0); v.append(c[k][::7])
    med[s] = np.median(np.concatenate(v), 0)
    for t in SK[i + 1:]:
        n = [(np.median(cs[k], 0), np.median(ct[k], 0), k.sum()) for w in ('Skin', 'Head') for (cs, bs), (ct, bt) in [(grid(s, w), grid(t, w))] for k in [(np.minimum(bs, bt) > .4) & (MT[w] == sk)] if k.sum() > 1500]
        for x in n: pairs.append((s, t, np.log(np.maximum(x[0], .02)), np.log(np.maximum(x[1], .02))))
M_, B_ = [], []                                            # log gains: common places agree; every set drawn to the common middle tone
all_ = np.log(np.mean([med[s] for s in SK], 0))
for s, t, a, b in pairs: r = np.zeros(len(SK)); r[SK.index(s)] = 3; r[SK.index(t)] = -3; M_.append(r); B_.append(3 * (b - a))
for i, s in enumerate(SK): r = np.zeros(len(SK)); r[i] = 1; M_.append(r); B_.append(all_ - np.log(med[s]))
g = np.exp(np.linalg.lstsq(A(M_), A(B_), rcond=None)[0]).clip(.7, 1.45); gain = {s: g[i] for i, s in enumerate(SK)}; print('common places', [(p[0], p[1]) for p in pairs]); print('skin gains', {s: g[i].round(2).tolist() for i, s in enumerate(SK)})
trees = {s: cKDTree(np.concatenate([m['V'][m['F'][np.isin(lab, sum(D['items'], []))]].reshape(-1, 3), m['V'][m['F'][np.isin(lab, sum(D['items'], []))]].mean(1)])) for s, D in SETS.items() if s in SK}
for w in ATL:
    f = R[w]['face']; own = f >= 0; pos = R[w]['pos']; part = np.where(own, lab[np.maximum(f, 0)], ''); mat = MT[w]; col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4')
    for p in np.unique(part[own]):
        k = part == p; s = own_of[p]; c, b = grid(s, w); issk = (mat[k] == sk)[:, None]; num = c[k] * np.where(issk, gain.get(s, 1.), 1.); wt = b[k].copy() + 1e-4; bb = b[k].copy(); num = num * wt[:, None]
        for t in SK:
            if t == s or p not in SETS[t].get('also', []): continue
            c2, b2 = grid(t, w); d = trees[t].query(pos[k], distance_upper_bound=.07)[0]; v = b2[k] * (1 - ss(0, .06, np.minimum(d, .07))); num += c2[k] * np.where(issk, gain[t], 1.) * v[:, None]; wt += v; bb = np.maximum(bb, v)
        col[k] = num / wt[:, None]; best[k] = bb
    # places where the picture is wrong and the surrounding paint takes over (metres, Blender axes): ivory of the tusks that fell on the cheek behind them, the neck's strip beside the shoulder straps, brown skin on the straps
    ax_ = np.abs(pos[..., 0]); skin_ = own & (mat == sk); isn = part == 'Nape'
    if w == 'Head':
        for q in ((.0481, -.3829, 1.312), (.0483, -.3820, 1.302), (.0491, -.3803, 1.292), (.0488, -.3806, 1.283), (.0483, -.3813, 1.274), (.0470, -.3830, 1.265)): dd = np.sqrt((ax_ - q[0]) ** 2 + (pos[..., 1] - q[1]) ** 2 + (pos[..., 2] - q[2]) ** 2); best = np.where(skin_, best * ss(.006, .009, dd), best)
    if w == 'Skin': best = np.where(skin_ & isn, best * (1 - ss(.165, .185, ax_) * (pos[..., 1] < -.02)), best)
    if w == 'Gear':
        q = own & (part == 'Vest'); c_ = np.stack([G(col[..., j] * q, 4) for j in range(3)], -1); brown = ndimage.binary_dilation(q & (c_[..., 0] > 1.28 * c_[..., 1]) & (c_[..., 0] > 1.5 * c_[..., 2]), iterations=5) & q; print('brown on the straps', brown.sum(), 'of', q.sum()); best = np.where(brown, 0, best)
    fam = np.char.partition(part.astype(str), '.')[..., 0]; fam = np.where((mat == sk) & own & (w == 'Skin'), 'Body', fam); uf = np.unique(fam[own]); key = np.where(own, mat.astype(int) * 100 + np.searchsorted(uf, fam), -1)
    for n in np.unique(key[key >= 0]):
        k = key == n; mt = MATS[n // 100]; seen = best > .30; src = k & seen; bad = k & ~seen
        if src.sum() < 200: src = (mat == n // 100) & seen & own
        if src.sum() < 50: print('NO SOURCE', w, mt, uf[n % 100], int(k.sum())); continue
        if bad.any():
            st = max(1, int(src.sum() // 200000)); base_ = col if mt != 'Skin' else np.where(src[..., None], np.stack([G(col[..., j] * src, 5) for j in range(3)], -1) / np.maximum(G(src.astype('f4'), 5), 1e-3)[..., None], col); P0, C0 = pos[src][::st], base_[src][::st]; d, i = cKDTree(P0).query(pos[bad], k=32, workers=6); q = 1 / (d + .004) ** 2; C1 = (C0[i] * q[..., None]).sum(1) / q.sum(1)[:, None]; far = ss(.04, .15, d[:, 0])[:, None]; C1 = C1 * (1 - far) + np.median(C0, 0) * far
            lum = col @ LU; mean = G(lum * src, 7) / np.maximum(G(src.astype('f4'), 7), 1e-3); gr = np.where(src & (G(src.astype('f4'), 7) > .6), lum / np.maximum(mean, .01), np.nan); fin = np.isfinite(gr)
            if fin.sum() > 5000: H = 48; dens = ndimage.uniform_filter(fin.astype('f4'), 2 * H); v = np.nan_to_num(gr, nan=1.); spot = ndimage.uniform_filter(np.abs(G(v, 3) - 1), 2 * H) + .02 * ndimage.maximum_filter(np.abs(G(v, 3) - 1), 2 * H)[()]; y, x = np.unravel_index(np.argmin(np.where(dens > .97 * dens.max(), spot, 9)), dens.shape); T = np.nan_to_num(gr[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); T = np.r_[T, T[::-1]]; T = np.c_[T, T[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(T[rr % T.shape[0], cc % T.shape[1]], .7, 1.35)[:, None]      # from the most even patch: a wart or a fold would repeat as a pattern
            t = ss(.10, .30, best[bad])[:, None]; col[bad] = C1 * (1 - t) + col[bad] * t
        print(f'{w} {uf[n % 100]:14s} {mt:9s} texels {k.sum():7d} filled {bad.sum() / k.sum():.2f} colour {(np.median(col[k], 0) * 255).round().astype(int).tolist()}')
    if w == 'Skin':          # shadow that the painter put where a limb covered the skin (armpit, groin): the broad tone of a part never falls under .68 of its middle; hair, creases and scars are finer than 14 texels and stay
        for p in np.unique(part[own]):
            if p.split('.')[0] not in ('Arm', 'Breast', 'Belly', 'Back', 'Hips', 'Leg', 'Nape'): continue
            k = (part == p) & (mat == sk)
            if not k.any(): continue                                       # the hips are all breeches
            L = col @ LU; q = k.astype('f4'); lo = G(L * q, 14) / np.maximum(G(q, 14), 1e-3); g_ = (.68 * np.median(L[k]) / np.maximum(lo, .02)).clip(1, 3.2); col[k] *= g_[k][:, None]; print(f'painted shadow lifted {p:8s} on {(g_[k] > 1.05).mean():.3f} of its skin, most {g_[k].max():.2f}')
    i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); col = col[tuple(i)]; lum = col @ LU; h = (lum / np.maximum(G(lum, 5), .03) - 1).clip(-.4, .4); np.savez(WD / f'paint_{w}.npz', col=col, h=h.astype('f4'), best=best); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(WD / f'paint_{w}.png')
