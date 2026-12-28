"""merge.py <Head|Body|Bill>: the sets of one atlas together -> work/tex/paint_<set>.npz (col, best, tag, lin). Texels no picture sees take the nearest seen colour of their own part (in space) with that part's grain."""
from tx import *
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
G = ndimage.gaussian_filter; LU = np.array([.2126, .7152, .0722]); which = sys.argv[1]; g, t = texels(which); N = SIZE[which]; own = t['face'] >= 0; F = np.maximum(t['face'], 0); lin = own & g['lin'][F]; pos = t['pos']; tag = np.where(own, g['tag'][F], ''); col = np.zeros((N * N, 3), 'f4'); acc = np.zeros(N * N, 'f4'); best = np.zeros(N * N, 'f4'); who = np.zeros(N * N, 'i2'); no = 0
for s in [s for s in ('face', 'arms', 'chest', 'hands') if SETS[s]['at'] == which] + [s for s in SETS if SETS[s]['at'] == which and s not in ('face', 'arms', 'chest', 'hands')]:
    if not (W / f'proj_{s}.npz').exists(): print('NO SET', s); continue
    w = np.load(W / f'proj_{s}.npz'); i, c, b = w['idx'], w['C'], w['best']; o = (np.minimum(best[i], b) > .2)
    if o.sum() > 300: q = (np.median(col[i][o] / acc[i][o][:, None], 0) / np.maximum(np.median(c[o], 0), .01)).clip(.7, 1.4); c = c * q; print(s, 'brought to its neighbours', q.round(2), int(o.sum()))
    k = b ** 4 + 1e-9; col[i] += c * k[:, None]; acc[i] += k; no += 1; who[i] = np.where(b > best[i], no, who[i]); best[i] = np.maximum(best[i], b)
col = (col / np.maximum(acc, 1e-12)[:, None]).reshape(N, N, 3); best = best.reshape(N, N); who = np.where(best < .35, 0, who.reshape(N, N)); FAM = lambda x: 'Skin' if x == 'Skin' else x.rstrip('LR') if x[-1:] in 'LR' else x; tags = [x for x in np.unique(tag) if x]
for n in tags:
    m = (tag == n) & ~lin; src = m & (best > .35); bad = m & ~src
    if src.sum() < 200: src = np.isin(tag, [x for x in tags if FAM(x) == FAM(n)]) & (best > .35) & ~lin
    if src.sum() < 50: print('NO SOURCE', n, int(m.sum())); continue
    if bad.any():
        st = max(1, int(src.sum() // 150000)); P0, C0 = pos[src][::st], col[src][::st]; d, i = cKDTree(P0).query(pos[bad], k=24, workers=4); w = 1 / (d + .005) ** 2; C1 = (C0[i] * w[..., None]).sum(1) / w.sum(1)[:, None]; far = ss(.03, .12, d[:, 0])[:, None]; C1 = C1 * (1 - far) + np.median(C0, 0) * far
        if n in ('Lock', 'Root'): C1 = C0[i[:, 0]] * .8      # inside the tail: the nearest strand, a little darker; a tiled grain would run across the hair
        lum = col @ LU; mean = G(lum * src, 7) / np.maximum(G(src.astype('f4'), 7), 1e-3); gr = np.where(src & (G(src.astype('f4'), 7) > .6), lum / np.maximum(mean, .01), np.nan); fin = np.isfinite(gr)
        if fin.sum() > 3000 and n not in ('Lock', 'Root'):
            H = 40; y, x = np.unravel_index(np.argmax(ndimage.uniform_filter(fin.astype('f4'), 2 * H)), fin.shape); Q = np.nan_to_num(gr[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); Q = np.r_[Q, Q[::-1]]; Q = np.c_[Q, Q[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(Q[rr % Q.shape[0], cc % Q.shape[1]], .55, 1.7)[:, None]
        a = ss(.10, .35, best[bad])[:, None]; col[bad] = C1 * (1 - a) + col[bad] * a
    print(f'{n:9s} texels {m.sum():7d} filled {(m & (best < .1)).sum() / m.sum():.2f} median {(np.median(col[m], 0) * 255).round().astype(int).tolist()}')
def wideP(c, p, q, sig):
    lo = np.minimum(p.min(0), q.min(0)) - .03; h = min(.005, sig * .6); sh = np.ceil((np.maximum(p.max(0), q.max(0)) + .03 - lo) / h).astype(int); i = np.ravel_multi_index(tuple(((p - lo) / h).astype(int).clip(0, sh - 1).T), sh); bl = lambda w: G(np.bincount(i, w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(bl(np.ones(len(p))), 1e-6); u = ((q - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(bl(c[:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
sk = (tag == 'Skin') & ~lin                                   # where two sets (or a set and filled skin) meet, both take the common tone; no edge along a triangle
if sk.any():
    for sig in (.020, .009, .004):
        c0, p0, w0 = col[sk].astype(float), pos[sk].astype(float), who[sk]; al = wideP(c0, p0, p0, sig); new = c0.copy()
        for l in np.unique(w0): m = w0 == l; new[m] *= (al[m] / np.maximum(wideP(c0[m], p0[m], p0[m], sig), .02)).clip(.6, 1.6)
        print('skin sets levelled at', sig, 'largest change', round(float(np.abs(new / np.maximum(c0, .02) - 1).max()), 2)); col[sk] = new
i = ndimage.distance_transform_edt(~(own & ~lin), return_distances=False, return_indices=True); col = col[tuple(i)]; np.savez(W / f'paint_{which}.npz', col=col, best=best, tag=tag, lin=lin); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(W / f'paint_{which}.png'); print('MERGED', which)
