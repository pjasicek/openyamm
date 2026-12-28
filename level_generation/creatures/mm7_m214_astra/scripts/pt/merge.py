"""Paint, step 3: merge.py [Head] [Body] -> work/pt/paint_<set>.npz: col (2048), best. Every part belongs to one paint set; the skin of trunk, arms and thighs is brought to the face's tone; texels no picture saw take the nearest seen colour of the same part
in space with that part's grain."""
import sys
import raster
from sets import *
from repaint_views import COL
from scipy import ndimage
from scipy.spatial import cKDTree
from PIL import Image
O = OUT; N = 2048; L = np.array([.2126, .7152, .0722]); SKIN = ('trunk', 'armL', 'armR', 'handL', 'handR', 'footL', 'footR')
def seen(which):
    R = raster.load(which); R['grp'] = np.where(R['face'] >= 0, GEO[which]['grp'][np.maximum(R['face'], 0)], -1); col = np.zeros((N, N, 3), 'f4'); best = np.zeros((N, N), 'f4')
    for s, d in SETS.items():
        if d['which'] == which: q = np.load(O / f'proj_{s}.npz'); r, c = np.unravel_index(q['idx'], (N, N)); col[r, c] = q['C']; best[r, c] = q['best']
    return R, col, best
def others(n):
    """points of all skin except group n, both atlases"""
    if not hasattr(others, 'P'):
        others.P = {}
        for w in ('Head', 'Body'):
            R = raster.load(w); g_ = np.where(R['face'] >= 0, GEO[w]['grp'][np.maximum(R['face'], 0)], -1)
            for x in ('face',) + SKIN: k = g_ == NAMES.index(x); others.P.setdefault(x, []).append(R['pos'][k][::5])
    return np.vstack([p for x, l in others.P.items() if x != n for p in l])
def run(which):
    R, col, best = seen(which); own = R['face'] >= 0
    if which == 'Body':
        H, hc, hb = seen('Head'); m = (H['grp'] == NAMES.index('face')) & (hb > .5) & (H['pos'][..., 2] < 1.53); ref = np.median(hc[m], 0) if m.sum() > 200 else None
        for n in SKIN:
            m = (R['grp'] == NAMES.index(n)); k = m & (best > .5)
            if ref is not None and k.sum() > 200: gain = np.clip(ref / np.median(col[k], 0), .75, 1.33); col[m] *= gain.astype('f4'); print('tone', n, gain.round(3).tolist())
    r_ = ndimage.gaussian_filter(np.random.default_rng(1).normal(size=(64, 64, 64)), .7, mode='wrap'); r_ /= r_.std()
    for i, n in enumerate(NAMES):
        m = own & (R['grp'] == i)
        if n in SKIN or n == 'face':                           # the outermost 5 mm at another skin group carry the painted cut edge: filled from inside
            rm = np.flatnonzero(m.ravel()); rim = cKDTree(others(n)).query(R['pos'].reshape(-1, 3)[rm], distance_upper_bound=.005, workers=6)[0] < .005; best.reshape(-1)[rm[rim]] = 0; print('rim', n, int(rim.sum()))
        if n in SKIN:                                          # fur painted over the edge of the skin: grey-white texels are filled from the plain skin beside them
            wh = m & ((col[..., 0] - col[..., 2]) < .27 * np.maximum(col[..., 0], .05)) & (best > .05); wh = ndimage.binary_dilation(wh, iterations=5) & m if n == 'trunk' else np.zeros_like(m); best[wh] = 0; print('fur on the skin', n, int(wh.sum()))
        ok = m & (best > .30); bad = m & ~ok
        if not m.any(): continue
        if ok.sum() < 200: print('NO SOURCE', n, int(m.sum())); col[m] = np.array(COL[n]) / 255; continue
        if bad.any():
            st = max(1, int(ok.sum() // 300000)); X, C0, N0 = R['pos'][ok][::st], col[ok][::st], R['nor'][ok][::st]; d, j = cKDTree(X).query(R['pos'][bad], k=24, workers=6); q = 1 / (d + .003) ** 2 * (1e-3 + np.clip((N0[j] * R['nor'][bad][:, None]).sum(-1), 0, 1)); c1 = (C0[j] * q[..., None]).sum(1) / q.sum(1)[:, None]; far = ss(.03, .12, d[:, 0])[:, None]; c1 = c1 * (1 - far) + np.median(C0, 0) * far
            sd = np.std(C0 @ L) / max(np.mean(C0 @ L), .01); c1 *= (1 + .35 * min(sd, .3) * ndimage.map_coordinates(r_, (R['pos'][bad] / .0016).T % 64, order=1, mode='grid-wrap'))[:, None]; t = ss(.10, .30, best[bad])[:, None]; col[bad] = c1 * (1 - t) + col[bad] * t
        print(f'{n:9s} texels {int(m.sum()):7d} filled {bad.sum() / m.sum():.3f} colour {(np.median(col[m], 0) * 255).round().astype(int).tolist()}')
    np.savez(O / f'paint_{which}.npz', col=col, best=best); Image.fromarray((col * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
def match():
    """skin over both atlases as one surface: on the border of two groups (neck and chest, chest and arm) both sides move to their common local mean, so no border shows; the local mean of the whole skin is stored for compose.py ("wide")"""
    D_ = {w: dict(np.load(O / f'paint_{w}.npz')) for w in ('Head', 'Body')}; Q, AO, NZ = [], [], []
    for w in D_:
        R = raster.load(w); g_ = np.where(R['face'] >= 0, GEO[w]['grp'][np.maximum(R['face'], 0)], -1); m = np.isin(g_, [NAMES.index(x) for x in ('face',) + SKIN]); Q.append((w, m, R['pos'][m].astype(float), g_[m])); AO.append(np.load(O / f'bake_{w}.npz')['ao'][m].astype(float)); NZ.append(R['nor'][m][:, 2].astype(float))
    X = np.vstack([q[2] for q in Q]); gr = np.concatenate([q[3] for q in Q]); dens = np.concatenate([np.full(len(q[2]), 1. if q[0] == 'Body' else .25) for q in Q]); C = np.vstack([D_[q[0]]['col'][q[1]] for q in Q]).astype(float); bs = np.concatenate([D_[q[0]]['best'][q[1]] for q in Q])
    def local(c, k, at, sig):
        h = sig / 3; lo = X.min(0) - 5 * h; sh = np.ceil((X.max(0) + 5 * h - lo) / h).astype(int); i = np.ravel_multi_index(tuple(((X[k] - lo) / h).astype(int).T), sh); bl = lambda v: ndimage.gaussian_filter(np.bincount(i, v, minlength=sh.prod()).reshape(sh), 3); d = bl(dens[k]); u = ((X[at] - lo) / h - .5).T; s = lambda a: ndimage.map_coordinates(a, u, order=1, mode='nearest'); dd = s(d); return np.stack([s(bl(dens[k] * c[k][:, j])) for j in range(3)], -1) / np.maximum(dd, 1e-9)[:, None], dd
    ao, nz = np.concatenate(AO), np.concatenate(NZ); is_ = lambda *n: np.isin(gr, [NAMES.index(x) for x in n]); z = X[:, 2]
    al_ = np.ones(len(X), bool); aom = local(np.repeat(ao[:, None], 3, 1), al_, al_, .007)[0][:, 0]; bsm = local(np.repeat(bs[:, None], 3, 1).astype(float), al_, al_, .007)[0][:, 0]      # means round each texel: the border of the region is a smooth line, not a row of teeth
    pit = (is_('armL', 'armR') & (z > 1.12) | is_('trunk') & (np.abs(X[:, 0]) > .085) & (z > 1.18)) & (z < 1.48) & ((aom < .70) | (bsm < .42)); bone = is_('trunk') & (np.abs(X[:, 0]) < .085) & (z > 1.10) & (z < 1.40) & (X[:, 1] < -.03) & ((aom < .74) | (bsm < .55)); pit |= bone          # armpit and inner arm: the painter saw the shade of the hanging arm there, with hard edges; in the shot the arm is up
    lz = g['lip4'][:, 2].min(); mouth = is_('face') & (z > lz - .010) & (z < EYE[2] - .03) & (np.abs(X[:, 0]) < .045) & (X[:, 1] < g['lip4'][:, 1].max() + .02); jaw = is_('face') & (z < lz - .014) & (np.abs(X[:, 0]) < .07) & (nz < -.25) & (bs < .6)
    for s in (pit, jaw):
        if s.any(): a = np.flatnonzero(s); near_ = cKDTree(X[a[::3]]).query(X, distance_upper_bound=.007, workers=6)[0] < .007; s |= near_ & (is_('face') & (z < lz - .012) if s is jaw else is_('armL', 'armR', 'trunk'))
    print('laid anew: armpit and inner arm', int(pit.sum()), 'of it breastbone', int(bone.sum()), 'under the jaw', int(jaw.sum()))
    lum = C @ L; good = ~pit & ~jaw & (bs > .3) & (lum > .5 * np.median(lum)) & (lum < 1.6 * np.median(lum))
    for sig in (.022, .010):
        al, _ = local(C, good, slice(None), sig); f = np.ones_like(C)
        for g_ in np.unique(gr): at = gr == g_; ow, dd = local(C, good & at, at, sig); f[at] = np.where(dd[:, None] > 1e-4, np.clip(al[at] / np.maximum(ow, .02), .6, 1.6), 1)
        C = C * f; print('skin borders, sigma', sig, 'largest change', np.percentile(abs(f - 1), 99.5).round(3))
    weak = np.zeros(len(X), bool)                              # cut edges at another skin group and the under side of the jaw: tone from the surroundings, detail mirrored from the good skin next to it
    for g_ in np.unique(gr): at = np.flatnonzero(gr == g_); weak[at] = cKDTree(others(NAMES[g_])).query(X[at], distance_upper_bound=.006, workers=6)[0] < .006
    weak |= (gr == NAMES.index('face')) & (bs < .3) & (X[:, 2] < EYE[2] - .045) & (np.abs(X[:, 0]) < .06); weak |= pit | jaw; src = good & ~weak & ~mouth; print('mouth never a source', int(mouth.sum())); low, dd = local(C, src, slice(None), .007)
    for s in (.015, .03, .06): l2, d2 = local(C, src, slice(None), s); k = ss(.02, .5, dd / np.median(dd[src]))[:, None]; low = low * k + l2 * (1 - k); dd = np.maximum(dd, np.where(k[:, 0] > .99, dd, d2))
    T_ = cKDTree(X[src]); si = np.flatnonzero(src); wk = np.flatnonzero(weak); _, a_ = T_.query(X[wk], workers=6); _, b_ = T_.query(2 * X[si[a_]] - X[wk] + 1e-4, workers=6); q_ = si[b_]; C[wk] = low[wk] * np.clip(C[q_] / np.maximum(low[q_], .02), .7, 1.3); print('skin borders: edge texels laid anew', len(wk))
    pw = np.flatnonzero(pit); gn = ndimage.gaussian_filter(np.random.default_rng(4).normal(size=(64, 64, 64)), .8, mode='wrap'); gn /= gn.std(); sm = local(C, src | pit, pw, .009)[0]; C[pw] = sm * (1 + .009 * ndimage.map_coordinates(gn, (X[pw] / .0011).T % 64, order=1, mode='grid-wrap'))[:, None]      # plain skin with fine pores: no mirrored strokes in the armpit and on the breastbone
    soft = np.clip(local(np.repeat(pit[:, None].astype(float), 3, 1), al_, al_, .006)[0][:, 0], 0, 1)
    wide, _ = local(C, good, slice(None), .030); o = 0
    for w, m, x, _ in Q: n = len(x); D_[w]['col'][m] = C[o:o + n]; q = np.zeros((N, N, 3), 'f4'); q[m] = wide[o:o + n]; D_[w]['wide'] = q; q = np.zeros((N, N), 'f4'); q[m] = soft[o:o + n]; D_[w]['plain'] = q; o += n; np.savez(O / f'paint_{w}.npz', **D_[w])
if __name__ == '__main__': [run(w) for w in sys.argv[1:] or ('Head', 'Body')]; match()
