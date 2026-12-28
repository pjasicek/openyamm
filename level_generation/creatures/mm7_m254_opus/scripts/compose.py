"""Paint, step 4: compose.py -> work/maps/ (m254_*.png body 2K, m254_head_*.png 1K, ramps.json). Settings in tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result.
Gold: its broad light and dark come half from the form (bake.py: the light bands of the sprite) and half from the painting, all fine marks from the painting; colour by brightness, so every part has the same gold.
Regions for the tiers: the two stripes of the cloth; the thin line between them keeps one colour. Gold, leather, bracers, ivory are the same in all tiers."""
import json, math, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster, sets
P = Path(__file__).resolve().parents[1]; WD = P / 'work'; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = Path(os.environ.get('MAPS', WD / 'maps')); OUT.mkdir(parents=True, exist_ok=True); T = json.loads(Path(os.environ.get('TUNE', P / 'scripts/tune.json')).read_text()); names = sets.NAMES; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); N = 2048; G = ndimage.gaussian_filter
def wide3(c, m, k, pos, sig):
    """mean of c round each texel of m over the texels k, in space and not in the picture: chart borders stay invisible"""
    c = c if c.ndim == 3 else c[..., None]; lo = pos[m].min(0) - .03; h = min(.005, sig); sh = np.ceil((pos[m].max(0) + .03 - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(c.shape[2])], -1)
def even_sides(v, part_, pos, nor, own, target, e):
    """Limbs that turn over: the mean gold is the same on every side and along the whole limb; only what is smaller than a side (muscles, grooves) keeps its light and dark. A smooth fit of log brightness over direction and length is divided out."""
    for u in np.unique(part_):
        w = part_ == u; n, q = nor[w], pos[w]; c = q - q.mean(0); ax = np.linalg.svd(c[::50], full_matrices=False)[2][0]; s = c @ ax; s = (s - s.min()) / np.ptp(s); B = [np.ones(len(s))] + [n[:, i] for i in range(3)] + [n[:, i] * n[:, j] for i in range(3) for j in range(i, 3)][:5] + [n[:, i] * n[:, j] * n[:, k] for i, j, k in ((0, 0, 1), (0, 0, 2), (1, 1, 0), (1, 1, 2), (2, 2, 0), (2, 2, 1), (0, 1, 2))]; B = np.stack(B, 1); S_ = np.stack([np.exp(-((s - k) / .20) ** 2) for k in np.linspace(0, 1, 6)], 1); S_ /= S_.sum(1)[:, None]
        k = np.flatnonzero(own[w])[::7]; M = (B[:, :, None] * S_[:, None]).reshape(len(s), -1); y = np.log(np.maximum(v[w], .06)); a = M[k]; fit = M @ np.linalg.solve(a.T @ a + 3. * np.eye(a.shape[1]), a.T @ y[k]); x = v[w] * np.exp(np.clip(-e * fit, -1.5, 2.2)); v[w] = np.clip(x * target / x[own[w]].mean(), 0, 1.0)
        for _ in range(3): v[w] = np.clip(v[w] * target / v[w][own[w]].mean(), 0, 1.0)
    return v
def eyelids(v, q, pn_):
    """The statue's eyes are closed: smooth metal lids with one dark line at their lower edge, instead of the open eyes of the painting. Also gives how much of the painted relief stays there."""
    x, z = np.abs(q[:, 0]) * 1000, q[:, 2] * 1000; f = (pn_ == 'Head') & (q[:, 1] < -.05); E = np.array(T['lids']['line']); U = np.array(T['lids']['top']); from scipy.interpolate import PchipInterpolator as Pc; lo, up = Pc(*E.T)(np.clip(x, *E[[0, -1], 0])), Pc(*U.T)(np.clip(x, *U[[0, -1], 0])); a, b = E[0, 0], E[-1, 0]
    end = ss(a - 2., a + 5, x) * ss(b + 2., b - 5, x); s = (z - lo) / np.maximum(up - lo, 1.5); lid = .10 + (T['lids']['light'] - .10) * np.exp(-((s - .46) / .30) ** 2) * (.25 + .75 * end); under = z < lo; low = T['lids']['under'] - .10 * np.clip((lo - z) / 7, 0, 1); new = np.where(under, low, lid)
    k = f * ss(a - 4., a + 1, x) * ss(b + 4., b - 1, x) * np.where(under, ss(8.5, 3.0, lo - z), ss(1.35, .95, s)); v = v * (1 - k) + new * k; ln = f * np.exp(-((z - lo) / T['lids']['width']) ** 2) * ss(a - 1.5, a + 4, x) * ss(b + 1.5, b - 4, x); v = v * (1 - ln) + .03 * ln; return v, 1 - k
SEAMN = {}
def CUT(s, pn, pos, own, mw):
    """Where the shoulder cap dives into the arm: for the texels mw of cap and arm the share of the common look (1 at the cut, 0 from T['seam']['wide'] on), the texel (among mw) at the nearest place of the cut, and what is seen (cap above the arm, arm beside the cap)"""
    from scipy.spatial import cKDTree
    from nb import Tree
    r = np.load(WD / 'frozen/rig.npz'); nm = [str(x) for x in r['parts']]; pt = np.array(nm)[r['part']]; F, V = r['f'], r['v']; cap, arm = 'ShoulderCap.' + s, 'Arm.' + s; tr = {u: Tree(V, F[np.isin(pt[F[:, 0]], (u,) if u == cap else (arm, 'UpperArm.' + s))]) for u in (cap, arm)}; h = np.full(pn.shape, 9., 'f4')
    for u, o in ((cap, arm), (arm, cap)): q = own & (pn == u); c, i, d = tr[o].near(pos[q], 1.); x = ((pos[q] - c) * tr[o].N[i]).sum(1); h[q] = np.where((d < .03) & (np.abs(x) > .5 * d), x, .05)
    rim = cKDTree(RIM(s)); q = np.flatnonzero((own & mw & (np.abs(h) < .0005)).ravel()); P1 = pos.reshape(-1, 3); q = q[rim.query(P1[q])[0] < .035]; X = P1[q]
    from scipy.sparse.csgraph import connected_components
    from scipy.sparse import coo_matrix
    e = cKDTree(X).query_pairs(.004, output_type='ndarray'); lb = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(X),) * 2))[1]; big = [l for l in np.unique(lb) if np.ptp(X[lb == l], 0).max() > .045]; print('pieces mm', sorted((np.ptp(X[lb == l], 0).max() * 1000).round().astype(int).tolist() for l in np.unique(lb))[-8:]); q = q[np.isin(lb, big)]
    at = np.cumsum(mw.ravel()) - 1; d, i = cKDTree(P1[q]).query(pos[mw]); print('cut', s, len(q), 'texels, below the rim to', (rim.query(P1[q])[0].max() * 1000).round(1), 'mm'); return ss(T['seam']['wide'], T['seam']['core'], d), at[q][i], own & (h > -.0005)
RAMPS = {}
def RIM(s):
    """the open edge of the shoulder cap of side s, as points 1 mm apart"""
    r = np.load(WD / 'frozen/rig.npz'); nm = [str(x) for x in r['parts']]; f = r['f'][r['part'][r['f'][:, 0]] == nm.index('ShoulderCap.' + s)]; V = r['v']; k = np.round(V * 2e4).astype(int); u, i = np.unique(k, axis=0, return_inverse=True); i = i.reshape(-1); e = np.sort(i[np.vstack([f[:, :2], f[:, 1:], f[:, [2, 0]]])], 1); q, c = np.unique(e, axis=0, return_counts=True); q = q[c == 1]; P0 = np.zeros((len(u), 3)); P0[i] = V; a, b = P0[q[:, 0]], P0[q[:, 1]]; print('cap', s, 'open edges', len(q)); return np.vstack([a + (b - a) * t for t in np.linspace(0, 1, 30)])
for which, stem, S in (('Body', 'm254', 2048), ('Head', 'm254_head', 1024)):
    q = np.load(WD / f'frozen/geo_{which}.npz'); R = raster.load(which, N); own = R['part'] >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, nor = R['part'][near], R['pos'][near], R['nor'][near]; pn = np.array(names)[part]; z = np.load(WD / f'repaint/paint_{which}.npz'); b_ = np.load(WD / f'bake_{which}.npz'); mn = [str(x) for x in b_['names']]
    def full(a): o = np.zeros((N * N, *a.shape[1:]), 'f4'); o[b_['idx']] = a; return o.reshape(N, N, *a.shape[1:])[near]
    col, h, mat, lin = z['col'].copy(), z['h'].copy(), z['mat'][near].copy(), z['lin'][near]; mn = mn + ['brief', 'stud']; mat[(mat == mn.index('cuff')) & (pn == 'Pelvis')] = len(mn) - 2; mat[pn == 'Studs'] = len(mn) - 1; ao, cav, band = full(b_['ao']), full(b_['cav']), full(b_['band']); line = full(np.load(WD / f'line_{which}.npy')); is_ = lambda n: (mat == mn.index(n)) & ~lin
    if which == 'Body':                                    # where the two hems cross in the middle the paint was torn: there the stripes come from the hem's own line, 22 to the round
        from gear import LEG, curve
        zc = (np.abs(pos[..., 0]) < .075) & (pos[..., 1] < .03) & (pos[..., 2] < .875) & (np.char.startswith(pn, 'LegHem') | (pn == 'Pelvis') | (np.char.startswith(pn, 'Leg.') & np.isin(mat, [mn.index('clothA'), mn.index('clothB')]))) & ~lin; from scipy.spatial import cKDTree
        l_ = curve(LEG, 1100, True); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l_, axis=0), axis=1))]; mm_ = s_[-1] / 22; s_ = s_ / s_[-1] * 22; q_ = pos[zc] * [1, 1, 1]; side = np.where(np.char.endswith(pn[zc], '.R') | ((pn[zc] == 'Pelvis') & (q_[:, 0] < 0)), -1, 1); q_[:, 0] *= side; dc, ic = cKDTree(l_).query(q_); t_ = s_[ic]; bare = (pn[zc] == 'Pelvis') & (dc > .016); ref = (pn == 'Pelvis') & (mat == mn.index('brief')) & ~zc & own; A_ = np.floor(t_) % 2 < .5; d_ = np.abs(t_ - np.round(t_)) * mm_; rng = np.random.default_rng(3); wv_ = 1 + .10 * G(rng.normal(size=(N, N)), .8)[zc] / .35
        for n_, k_ in (('clothA', A_ & ~bare), ('clothB', ~A_ & ~bare)): ref = np.char.startswith(pn, 'LegHem') & (mat == mn.index(n_)) & ~lin & ~zc & own; md = np.median(col[ref], 0); u_ = np.zeros_like(zc); u_[zc] = k_; col[u_] = md * wv_[k_][:, None]
        u_ = np.zeros_like(zc); u_[zc] = bare; col[u_] = np.median(col[ref], 0) * wv_[bare][:, None]; mat[zc] = np.where(bare, mn.index('brief'), np.where(A_, mn.index('clothA'), mn.index('clothB'))); line[zc] = np.clip(1.6 - d_ / .0009, 0, 1) * ~bare; ao[zc], cav[zc] = .60, .85; h[zc] = np.median(h[np.char.startswith(pn, 'LegHem') & own]); print('hems redrawn', int((zc & own).sum()), 'line p95', np.percentile(line[zc], 95), 'elsewhere', np.percentile(line[(mat == mn.index('clothA')) & own], 95))
    # after panel 1, P14: the aprons have a painted reverse: the same stripes seen from behind, darker, with soft hanging folds and a turned hem
    rv = lin & np.isin(pn, ['ApronFront', 'ApronBack']); REV = np.ones((N, N), 'f4')
    if rv.any():
        from scipy.spatial import cKDTree
        rng = np.random.default_rng(7)
        for u in ('ApronFront', 'ApronBack'):
            m, k = rv & (pn == u), (pn == u) & ~lin & own & np.isin(mat, [mn.index('clothA'), mn.index('clothB')]) & (np.abs(nor[..., 1]) > .5); ys, xs = np.nonzero(k); i = cKDTree(pos[k][:, [0, 2]]).query(pos[m][:, [0, 2]])[1]; s_ = (ys[i], xs[i]); col[m], h[m], mat[m], line[m] = col[s_], h[s_] * .8, mat[s_], line[s_] * .6
            x, y = pos[m][:, 0], pos[m][:, 2]; e = pos[(pn == u) & own]; zb = e[:, 2].min(); bins = np.linspace(zb, e[:, 2].max(), 24); wd = np.interp(y, (bins[1:] + bins[:-1]) / 2, [np.abs(e[(e[:, 2] >= a) & (e[:, 2] <= b), 0]).max() for a, b in zip(bins, bins[1:])]); t_ = (y - zb) / np.ptp(e[:, 2]); f_ = np.sin(x / wd * 8.2 + 1.1 * np.sin(t_ * 3.1 + .6)) * .6 + np.sin(x / wd * 14.5 - 2.2 * t_ + 1.7) * .4      # folds run downwards, stronger towards the hem
            d = np.minimum(wd - np.abs(x), y - zb); hm = ss(.0165, .0150, d); st = np.exp(-((d - .0172) / .0012) ** 2); REV[m] = (T['reverse']['dark'] * (1 + T['reverse']['folds'] * f_ * (1 - .55 * t_))) * (1 + .30 * hm) * (1 - .55 * st) * (.70 + .30 * ss(1.0, .55, t_)); h[m] = h[m] + .8 * hm + .5 * f_
        ao[rv], cav[rv] = .8, .85; lin = lin & ~rv; is_ = lambda n: (mat == mn.index(n)) & ~lin
    # P15: a shallow plait inside the same bands: two rows of leaves that interlock in the middle; dark where it leaves the chin
    bd_ = pn == 'Beard'
    if bd_.any():
        o_, a_ = np.array([0, -.168, 1.415]), np.array([0, -.287, -.958]); q_ = pos[bd_] - o_; s_ = q_ @ a_ * 1000; fr_ = np.cross([1., 0, 0], a_); fr_ = fr_ * np.sign(fr_ @ [0, -1, 0]); cy = np.interp(s_, [-15, 115], [0, 0]); an = np.arctan2(q_[:, 0], q_ @ fr_ - 0); an2 = np.arctan2(np.abs(q_[:, 0]) / .024, (q_ @ fr_) / .018)      # 0 = in front, pi = behind
        PT_ = T['plait']['pitch']; w_ = np.abs((an2 + math.pi / 2) % math.pi - math.pi / 2) / (math.pi / 2); right = q_[:, 0] > 0; ph = (s_ + T['plait']['slope'] * (1 - w_) + PT_ * .5 * right) / PT_; u_ = ph % 1; leaf = np.sqrt(np.clip(1 - (2 * u_ - 1) ** 2, 0, 1)); mid = ss(.0, .14, w_ + .05 * (u_ - .5)); hp = leaf * (.55 + .45 * mid) * (1 - .45 * ss(.75, 1., w_)); end = ss(103, 107, s_); hp = hp * (1 - end) + end * (.75 + .25 * np.abs(np.sin(an * 7)));  tie = np.exp(-((s_ - 104) / 1.6) ** 2)
        h[bd_] = (h[bd_] - np.median(h[bd_])) * .25 + hp * (1 - .8 * tie); PL = np.ones((N, N), 'f4'); PL[bd_] = (T['plait']['dark'] + (1 - T['plait']['dark']) * np.clip(hp, 0, 1) ** .8) * 1.12 * (1 - .5 * tie) * (.42 + .58 * ss(-19, -4, s_)); line[bd_] *= .55
    orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); GRV = np.ones((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4'); REG = {}
    for n in mn:
        m = is_(n); k = m & own
        if not k.any(): continue
        if n == 'gold':
            K = {**T['gold'], **(T.get('gold_head', {}) if which == 'Head' else {})}; lum = np.maximum(col @ L, .02); b = np.maximum(wide3(lum, m, k, pos, K['fine_mm'] / 1000)[:, 0], .02); det = np.clip(lum[m] / b, K.get('det_lo', .55), K.get('det_hi', 1.6)) ** K['detail']; bd = np.clip(band[m], 0, 1.15); fam = np.array([x.split('.')[0] for x in pn[m]]); fam = np.where(fam == 'ShoulderCap', 'Arm', fam); pb = np.zeros(len(b)); om = own[m]
            for u in np.unique(fam):                       # one gold: in every part the painting spans the range that its form has
                w = fam == u; Q = [3, 15, 35, 50, 65, 85, 97]; pb[w] = np.interp(b[w], np.maximum.accumulate(np.percentile(b[w & om], Q) + np.arange(7) * 1e-5), np.percentile(bd[w & om], Q)) if (w & om).sum() > 500 else bd[w]
            v = (K['band'] * bd + (1 - K['band']) * pb) * det * K['gain']; v = np.clip(v, 0, 1.2) ** K['gamma']
            for u, e in T['turning'].items():              # arms and legs turn against the light: their under and inner sides may not stay dark, only the muscles' own bands do
                w = fam == u
                if w.any(): mw = np.zeros_like(m); mw[m] = w; f = np.zeros((N, N), 'f4'); f[mw] = v[w]; wv = np.maximum(wide3(f, mw, mw & own, pos, .028)[:, 0], .02); v[w] = np.clip(v[w] * np.clip((np.percentile(wv[om[w]], 68) / wv) ** e, .6, 5), 0, 1.15); print('  turning', u, 'broad light p5 p50 p95', np.percentile(wv, [5, 50, 95]).round(2), '-> v p5 p50 p95', np.percentile(v[w][om[w]], [5, 50, 95]).round(2))
            for u, (goal, e) in T['sides'].items():
                w = fam == u
                if w.any(): v[w] = even_sides(v[w], np.char.replace(pn[m][w].astype(str), 'ShoulderCap', 'Arm'), pos[m][w], nor[m][w], om[w], goal, e)
            # P16: grooves of the trunk are soft and of uneven width and depth, and the arm has no line where cap and arm meet
            for u in ('Trunk',):
                w = fam == u
                if w.any():
                    mw = np.zeros_like(m); mw[m] = w; f = np.zeros((N, N), 'f4'); f[mw] = v[w]; S1 = T['grooves']; b1 = np.maximum(wide3(f, mw, mw & own, pos, S1['wide'])[:, 0], .02); r_ = v[w] / b1; q_ = pos[m][w] * 1000; nz = .5 + .25 * (np.sin(q_[:, 0] / 17 + 1.3 * np.sin(q_[:, 2] / 23)) + np.sin(q_[:, 2] / 14 + 1.1 * np.sin(q_[:, 0] / 31 + 2))); keep_ = S1['keep'] * (.65 + .7 * nz); f[mw] = np.where(r_ < 1, 1 - (1 - r_) * keep_, r_); sf = wide3(f, mw, mw & own, pos, .0016)[:, 0]; v[w] = b1 * np.where(r_ < 1, f[mw] * (1 - .6 * nz) + sf * .6 * nz, r_); v[w] = np.maximum(v[w], S1['floor'] * (.8 + .4 * nz)); hf = np.zeros((N, N), 'f4'); hf[mw] = h[mw]; hs = wide3(hf, mw, mw & own, pos, .003)[:, 0]; h[mw] = hs + (h[mw] - hs) * .35; GRV[mw] = 1 - (1 - S1['relief']) * ss(1.02, .80, r_); cav[mw] = 1 - (1 - cav[mw]) * .45
            if which == 'Body':
                from scipy.spatial import cKDTree
                for s_ in 'LR':
                    mw = np.zeros_like(m); mw[m] = np.isin(pn[m], ['ShoulderCap.' + s_, 'Arm.' + s_]); w = mw[m]; k_, near_, see = CUT(s_, pn, pos, own, mw); S2 = T['seam']
                    def level(a, m2=mw, near_=near_, see=see, k_=k_):    # at the cut both surfaces have the mean of what lies beside it, inwards their own again
                        f = a if a.ndim == 3 else a[..., None]; z = [wide3(f, m2, see & (pn == u + s_), pos, S2['side']) for u in ('ShoulderCap.', 'Arm.')]; o = (z[0] + z[1]) / 2; o = o[near_]; r = f[m2] * (1 - k_[:, None]) + o * k_[:, None]; return r if a.ndim == 3 else r[:, 0]
                    f = np.zeros((N, N), 'f4'); f[mw] = v[w]; v[w] = level(f); f = np.zeros((N, N), 'f4'); f[mw] = h[mw]; h[mw] = level(f); f = np.zeros((N, N), 'f4'); f[mw] = cav[mw]; cav[mw] = level(f); f = np.zeros((N, N), 'f4'); f[mw] = ao[mw]; ao[mw] = level(f); col[mw] = level(np.where(mw[..., None], col, 0).astype('f4')); GRV[mw] = 1 - .92 * ss(.3, .9, k_); SEAMN[s_] = mw, k_, near_; print('seam', s_, int((k_ > .5).sum()))
            if which == 'Head' and bd_.any():
                from scipy.spatial import cKDTree
                top_ = pos[bd_ & own]; top_ = top_[top_[:, 2] > 1.405]; d = cKDTree(top_).query(pos[m])[0]; v = v * (1 - .55 * ss(.012, .001, d) * (pos[m][:, 2] < 1.445))
            if which == 'Head': v, lidh = eyelids(v, pos[m], pn[m])
            v *= 1 - np.where(pn[m] == 'Trunk', .7 * ss(1.300, 1.345, pos[m][:, 2]), 0) - np.where(pn[m] == 'Head', .6 * ss(1.385, 1.345, pos[m][:, 2]), 0);      # down in the opening of the collar it is dark
            for u, (k_f, lo_f) in T.get('flank', {}).items():          # sides and undersides of trunk and legs lie in the shade: {part: [how much, from which |x| of the normal]}
                w = fam == u; nn_ = nor[m][w] / np.maximum(np.linalg.norm(nor[m][w], axis=1), 1e-6)[:, None]; v[w] *= 1 - k_f * np.maximum(ss(lo_f, .98, np.abs(nn_[:, 0])), ss(.35, .9, -nn_[:, 2])) if w.any() else 1
            for u, c_ in T.get('shade', {}).items():       # tone curve per part [[in, out], ...]: deep shade and narrow lights on trunk and legs, gentler on arms that are raised, face as it is; the curve sees the tone without the brush marks (they would fray the edges), these come back weaker
                w = fam == u
                if w.any(): mw = np.zeros_like(m); mw[m] = w; f = np.zeros((N, N), 'f4'); f[mw] = v[w]; a_ = np.maximum(wide3(f, mw, mw & own, pos, T['shade_mm'] / 1000)[:, 0], .02); v[w] = np.interp(a_, *np.array(c_).T) * np.clip(v[w] / a_, .5, 1.6) ** T['shade_fine']
            RP = np.array(K['ramp']) / 255
            new = np.stack([np.interp(v, np.linspace(0, 1.1, len(RP)), RP[:, i]) for i in range(3)], 1); c = col[m]; own_hue = c / np.maximum(c @ L, .02)[:, None] * (new @ L)[:, None]; own_hue = own_hue if which == 'Body' else new + (own_hue - new) * lidh[:, None]; h[m] = h[m] if which == 'Body' else np.median(h[m]) + (h[m] - np.median(h[m])) * lidh; col[m] = new * (1 - K['chroma']) + np.clip(own_hue, 0, 1) * K['chroma']; gr = 1 - np.clip((cav[m] - .4) / .5, 0, 1)
            orm[m] = np.c_[K['spec'] * (.30 + .70 * np.clip(ao[m] * 1.15, 0, 1) * np.clip((cav[m] - .2) / .7, 0, 1)), np.clip(K['rough'] + K['rough_groove'] * gr - K['rough_wear'] * h[m], .14, .9), np.full(m.sum(), K['metal'])]; relief[m] = K['relief']; print(which, 'gold v p5 p50 p95', np.percentile(v[own[m]], [5, 50, 95]).round(2)); continue
        t = {**T['mats']['default'], **T['mats'].get(n, {})}; lum = np.maximum(col @ L, .01)
        if t['even']: b = np.maximum(wide3(col, m, k, pos, .02), .01); md = np.median(col[k], 0); col[m] *= np.clip((md / b) ** t['even'], .6, 1.7)
        c = col[m]; l_ = c @ L; c = l_[:, None] + t['sat'] * (c - l_[:, None]); c = c * (np.array(t['target']) / 255 / np.maximum(np.median(c[own[m]], 0), .01)) if 'target' in t else c; l_ = np.maximum(c @ L, 1e-4); mid = np.median(l_); new = mid * (l_ / mid) ** t['contrast']; new = np.where(new > .85, .85 + (new - .85) * .3, new); c = c * (new / l_)[:, None] * (1 - t['ao'] * (1 - np.clip(ao[m] * (.4 + .6 * np.clip((cav[m] - .2) / .7, 0, 1)) * 1.1, 0, 1)))[:, None]
        if n.startswith('cloth'):                          # one hue; the brightness is the painting's
            tg = np.array(T['tiers']['a'][n]) / 255; l_ = c @ L; rel = l_ / np.median(l_[own[m]]); c = tg * np.clip(rel, .12, 2.2)[:, None]; w = (line[m] * T['line']['strength'])[:, None]; r = 0 if n == 'clothA' else 1; mask[m, r] = 1 - w[:, 0]; kk = own[m] & (w[:, 0] < .05); REG[n] = (rel[kk],); c = c * (1 - w) + np.array(T['line']['color']) / 255 * np.clip(rel, .4, 1.5)[:, None] * w
        c = c * REV[m][:, None] * (PL[m][:, None] if bd_.any() else 1)
        col[m] = np.clip(c, 0, 1); orm[m] = np.c_[t['spec'] * (.4 + .6 * np.clip((cav[m] - .2) / .7, 0, 1)), np.clip(t['rough'] - .3 * h[m], .15, 1), np.full(m.sum(), t['metal'])]; relief[m] = np.where(bd_[m], T['plait']['relief'], t['relief']) if bd_.any() else np.where(rv[m], 1.6, t['relief'])
    col[lin] = np.array(T['lining']) / 255; col[lin & (pn == 'Collar')] = np.array(T['lining_collar']) / 255; orm[lin] = [.04, .95, 0]
    nb = np.asarray(Image.open(WD / f'{which}_normal.png').convert('RGB'), 'f4') / 127.5 - 1; nb[lin | rv] = [0, 0, 1]; nb[..., :2] *= GRV[..., None]; nb[zc if which == 'Body' else lin] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6); cov = coverage(q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1], S, S)
    if which == 'Body':                                    # the light runs over the cut: both surfaces turn to one normal there
        for s_, (m2, k_, near_) in SEAMN.items():
            n_ = nor[m2] / np.linalg.norm(nor[m2], axis=1)[:, None]; z = [wide3(np.where(m2[..., None], nor, 0), m2, own & (pn == u + s_), pos, T['seam']['side']) for u in ('ShoulderCap.', 'Arm.')]; o = [a / np.maximum(np.linalg.norm(a, axis=1), 1e-6)[:, None] for a in z]; c = (o[0] + o[1])[near_]; c /= np.linalg.norm(c, axis=1)[:, None]; print('seam normals', s_, 'cap against arm deg', np.percentile(np.degrees(np.arccos(np.clip((o[0] * o[1]).sum(1)[near_[k_ > .9]], -1, 1))), [50, 95]).round())
            g_ = n_ * (1 - k_[:, None]) + c * k_[:, None]; g_ /= np.linalg.norm(g_, axis=1)[:, None]; dx, dy = R['dx'][near][m2], R['dy'][near][m2]; t_ = dx - (dx * n_).sum(1)[:, None] * n_; t_ /= np.maximum(np.linalg.norm(t_, axis=1), 1e-12)[:, None]; b_2 = np.cross(n_, t_); b_2 *= np.sign((b_2 * -dy).sum(1))[:, None]; tn = np.stack([(g_ * t_).sum(1), (g_ * b_2).sum(1), np.maximum((g_ * n_).sum(1), .2)], 1); a = nb[m2]; a[:, :2] = a[:, :2] + tn[:, :2] / tn[:, 2:] * a[:, 2:]; nb[m2] = a / np.linalg.norm(a, axis=1)[:, None]
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', 1024); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); mask[..., 3] = 0; save(mask, f'{stem}_region_mask.png', S if which == 'Head' else 2048)
    RAMPS[which] = {v: [] for v in 'abc'}
    for n in ('clothA', 'clothB'):
        base = np.array(T['tiers']['a'][n]) / 255; rl = np.linspace(.12, 2.2, 400); lu = srgb_to_linear(np.clip(base * rl[:, None], 0, 1)) @ L; lo, hi = lu[0], np.interp(np.percentile(REG[n][0], 99.7), rl, lu); x = np.linspace(lo, hi, 16); rx = np.interp(x, lu, rl)
        for v in 'abc': c = np.array(T['tiers'][v][n]) / 255 * rx[:, None] ** T['tier_gamma']; c = np.where(c > .8, .8 + (c - .8) * .3, c); RAMPS[which][v].append(dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(srgb_to_linear(np.clip(c, 0, 1)), 6).tolist()))
    for n in mn:
        m = is_(n) & own
        if m.any(): c = col[m]; l_ = c @ L; print(f'{which} {n:8s} luma {l_.mean():.3f} sd {l_.std():.3f} p5 {np.percentile(l_, 5):.2f} p95 {np.percentile(l_, 95):.2f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
json.dump(RAMPS, open(OUT / 'ramps.json', 'w')); print('maps', sorted(x.name for x in OUT.iterdir()))
