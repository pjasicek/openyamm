"""Paint, step 4: compose.py [Body|Head|Sword ...] -> work/maps/ (m604_*.png body 2K, m604_head_*.png 1K, m604_sword_*.png 1K, ramps.json). Settings in paint_tune.json. Always starts from work/repaint/paint_<set>.npz, never
from an earlier result. The painted colour is brought to the target of its material; light and dark by the folds of the detailed mesh, by the bandage strip and by occlusion; gold carries a metal map."""
import json, sys
from geo import *
from PIL import Image
from scipy import ndimage
import raster, sets
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/paint_tune.json').read_text()); L = np.array([.2126, .7152, .0722]); N = 2048; G = ndimage.gaussian_filter; rgb = lambda k: np.array(k) / 255; REG = {}
def noise3(p, mm, seed):
    """smooth noise in space, cells of mm millimetres, about -1..1; mm may be three sizes"""
    r = G(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p / (np.asarray(mm, float) / 1000)).T % 64, order=1, mode='grid-wrap'), -1.2, 1.2)
def even(c, lum, p, own, k, mm):
    """large blotches of the painter's light out: the mean light in space, cells of mm"""
    lo = p.min(0) - .03; h = mm / 4000; sh = np.ceil((p.max(0) + .06 - lo) / h).astype(int) + 1; i = np.ravel_multi_index(tuple(((p[own] - lo) / h).astype(int).T), sh); b = lambda w: G(np.bincount(i, w, minlength=sh.prod()).reshape(sh).astype('f4'), mm / 1000 / h / 2); f = b(lum[own]) / np.maximum(b(np.ones(own.sum())), 1e-5); m = ndimage.map_coordinates(f, ((p - lo) / h - .5).T, order=1, mode='nearest'); return c * np.clip(np.median(lum[own]) / np.maximum(m, .01), .4, 2.5)[:, None] ** k
TURNS = ('Arm', 'Hand', 'Armlet', 'Leg', 'Foot', 'Knee', 'AnkleRing', 'Mantle', 'MantleIn', 'Belt', 'Chain', 'Hilt')      # parts that turn over or are seen from every side
def upright(c, n, lab, ko, bp):
    """no light from above in the colour: per part the log of the luminance is fitted by the direction of the face (second order) and that share is taken out; folds, dirt and strips stay"""
    n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-6)[:, None]; x, y, z = n.T; B = np.stack([np.ones_like(x), x, y, z, x * y, y * z, x * z, x * x - y * y, 3 * z * z - 1], 1); lg = np.log(np.maximum(c @ L, .02)); g = np.zeros(len(c))
    for q in np.unique(lab):
        k = np.flatnonzero(lab == q); f = k[ko[k]]
        if len(f) < 1500: continue
        f = f[::max(1, len(f) // 60000)]; w = np.ones(len(f)); reg = np.eye(9) * len(f) * .004; reg[0, 0] = 0; b0 = np.median(lg[f])
        for _ in range(6): A = B[f] * w[:, None]; be = np.linalg.solve(A.T @ B[f] + reg, A.T @ (lg[f] - b0)); r = lg[f] - b0 - B[f] @ be; w = 1 / np.maximum(np.abs(r), .08)
        d = B[k] @ be; base = np.median(B[f] @ be); g[k] = np.clip(d - base, -1.1, .6) * (1. if bp[k[0]] in TURNS else .5)
    return c * np.exp(-g)[:, None]
def scalp(c, h_, p, Q):
    """fine pale hair on the skull at the back and sides: single hairs along the meridians of the skull, thicker and thinner patches, a ragged hairline; the crown and the brow stay bald"""
    x, y, z = p[:, 0], p[:, 1] + .045, p[:, 2]; th = np.degrees(np.arctan2(np.abs(x), y)); ph = np.arctan2(x, y); rr = np.hypot(x, y); w = noise3(np.c_[ph * .1, z * .25, 0 * z], 14, 71); a = ph + .05 * w + .025 * noise3(np.c_[ph * .1, z, 0 * z], [6, 45, 9], 72); arc = a * .1
    rag = noise3(np.c_[arc * 1., z * .35, 0 * z], [5, 9, 9], 73); top = ss(1.992, 1.945, z + .010 * rag); low = ss(1.795, 1.835, z + .014 * rag); side = ss(112, 78, th + 14 * rag) ; zone = top * low * side * ss(.035, .055, rr)
    f0 = noise3(np.c_[arc, z, 0 * z], [.75, 38, 9], 78); f1 = noise3(np.c_[arc, z, 0 * z], [1.5, 60, 9], 74); f2 = noise3(np.c_[arc, z, 0 * z], [3.7, 80, 9], 75); clump = noise3(np.c_[arc + .004 * noise3(np.c_[z, arc, 0 * z], 40, 79), z, 0 * z], [16, 95, 9], 76); dens = Q['dens'] * np.clip(.50 + .62 * clump, 0, 1.1) * zone; al = np.clip(ss(.62, .10, 1 - dens - .42 * (f0 * .35 + f1 * .45 + f2 * .4) - .22) * zone ** .5, 0, 1) * Q['alpha']
    root = ss(1.985, 1.90, z + .02 * f2); tone = np.clip((.86 + .22 * f0 + .20 * f1 + .16 * f2 + .16 * clump) * (.62 + .38 * root), .25, 1.25); hc = rgb(Q['color'])[None] * tone[:, None] * (1 + .05 * f2[:, None] * np.array([1., .3, -1.])); sh = np.clip(-(f0 + f1 + f2) * .30, 0, .5) * zone; c = c * (1 - .5 * sh * (dens > .15))[:, None]; print('scalp', 'covered', round(float((al > .5).sum() / max((zone > .5).sum(), 1)), 2)); return c * (1 - al[:, None]) + hc * al[:, None], h_ * (1 - al) + al * .35 * (f0 * .5 + f1 * .5)
def duo(c, Q, ko):
    """metal: brown in the depths, warm gold in the middle, light yellow only on the points; `at` = share of the surface that is darker"""
    l = np.maximum(c @ L, 1e-3); e = np.interp(l, np.percentile(l[ko], np.linspace(0, 100, 201)), np.linspace(0, 1, 201)); k = np.array(Q['at']); tab = np.array([rgb(x) for x in Q['colors']]); hue = np.stack([np.interp(e, k, tab[:, j]) for j in range(3)], 1); return c * (1 - Q['w']) + hue * Q['w']
HZ = np.load(P / 'work/mantle_holes.npz')
FILES = dict(Body=('m604', 2048), Head=('m604_head', 1024), Sword=('m604_sword', 1024))
from scipy.spatial import cKDTree
def rims():
    """points along the torn holes of the mantle"""
    g = np.load(P / 'work/frozen/rig.npz'); pt = np.array([str(x).split('.')[0] for x in g['parts']])[g['part']]; f = g['f'][pt[g['f'][:, 0]] == 'Mantle']; v = g['v']; uv = HZ['uv']; mv = np.flatnonzero(pt == 'Mantle')[:len(uv)]; out = []; tr = cKDTree(uv * [.0052, .30])
    for i in range(8): q = HZ[f'h{i}']; q = np.c_[(q[:, 0] + 180) % 360 - 180, q[:, 1]]; U_ = np.c_[(uv[:, 0] + 180) % 360 - 180, uv[:, 1]]; d_, j = cKDTree(U_ * [.0052, .30]).query(q * [.0052, .30]); X = v[mv[j]]; print('hole', i, 'its points found within mm', (d_.max() * 1e3).round(2)); out += [X * (1 - k) + np.roll(X, -1, 0) * k for k in np.linspace(0, 1, 12, endpoint=False)]
    return cKDTree(np.vstack(out))
RIM = rims()
def tops():
    """height of the root of the lock a point belongs to"""
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
    g = np.load(P / 'work/frozen/rig.npz'); pt = np.array([str(x).split('.')[0] for x in g['parts']])[g['part']]; f = g['f'][pt[g['f'][:, 0]] == 'Hair']; v = g['v']; k, w = np.unique(np.round(v, 5), axis=0, return_inverse=True); w = w.ravel(); e_ = np.vstack([f[:, :2], f[:, 1:]]); lb = connected_components(sp.coo_matrix((np.ones(len(e_)), (w[e_[:, 0]], w[e_[:, 1]])), (len(k),) * 2), False)[1][w]; u = np.unique(f); hi = {q: v[u[lb[u] == q], 2].max() for q in np.unique(lb[u])}; print('locks', len(hi)); tr = cKDTree(v[u]); t_ = np.array([hi[q] for q in lb[u]]); return lambda p: t_[tr.query(p)[1]]
def teeth():
    """per point of a tooth: 0 at the root, 1 at the tip, and the tone of the tooth"""
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
    g = np.load(P / 'work/frozen/rig.npz'); pt = np.array([str(x).split('.')[0] for x in g['parts']])[g['part']]; f = g['f'][pt[g['f'][:, 0]] == 'Teeth']; v = g['v']; k, w = np.unique(np.round(v, 5), axis=0, return_inverse=True); w = w.ravel(); e_ = np.vstack([f[:, :2], f[:, 1:]]); lb = connected_components(sp.coo_matrix((np.ones(len(e_)), (w[e_[:, 0]], w[e_[:, 1]])), (len(k),) * 2), False)[1][w]; pts, zz, tt = [], [], []; mid = v[np.unique(f), 2].mean(); rn = np.random.default_rng(5)
    for q in np.unique(lb[np.unique(f)]):
        ff = f[lb[f[:, 0]] == q]; b = rn.dirichlet([1, 1, 1], (len(ff), 60)); x = np.einsum('fsk,fkc->fsc', b, v[ff]).reshape(-1, 3); lo, hi = x[:, 2].min(), x[:, 2].max(); t = (x[:, 2] - lo) / max(hi - lo, 1e-6); pts.append(x); zz.append(1 - t if x[:, 2].mean() > mid else t); tt.append(np.full(len(x), rn.random()))
    print('teeth', len(tt)); return cKDTree(np.vstack(pts)), np.concatenate(zz), np.concatenate(tt)
def locks():
    """per point of a lock: its number, share of its length from the root (0) to the tip (1), place across (-1..1)"""
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
    g = np.load(P / 'work/frozen/rig.npz'); pt = np.array([str(x).split('.')[0] for x in g['parts']])[g['part']]; f = g['f'][pt[g['f'][:, 0]] == 'Hair']; v = g['v'].astype(float); k, w = np.unique(np.round(v, 5), axis=0, return_inverse=True); w = w.ravel(); e_ = np.vstack([f[:, :2], f[:, 1:]]); lb = connected_components(sp.coo_matrix((np.ones(len(e_)), (w[e_[:, 0]], w[e_[:, 1]])), (len(k),) * 2), False)[1][w]; rn = np.random.default_rng(3); pts, no, tt, uu, front = [], [], [], [], []
    for i, q in enumerate(np.unique(lb[np.unique(f)])):
        ff = f[lb[f[:, 0]] == q]; b = rn.dirichlet([1, 1, 1], (len(ff), 80)); x = np.einsum('fsk,fkc->fsc', b, v[ff]).reshape(-1, 3); zt, zb = x[:, 2].max(), x[:, 2].min(); t = (zt - x[:, 2]) / (zt - zb); c = np.stack([np.poly1d(np.polyfit(t, x[:, k_], 3))(t) for k_ in (0, 1)], 1); r = np.array([c[:, 0].mean(), c[:, 1].mean() + .045]); r /= np.linalg.norm(r); s = (x[:, :2] - c) @ np.array([-r[1], r[0]]); bins = np.clip((t * 8).astype(int), 0, 7); hw = np.array([max(np.abs(s[bins == j_]).max() if (bins == j_).any() else .002, .0015) for j_ in range(8)]); pts.append(x); no.append(np.full(len(x), i)); tt.append(t); uu.append(s / np.interp(t * 8 - .5, np.arange(8), hw)); front.append(x[:, 1].mean() < -.07)
    print('locks before the ears', np.flatnonzero(front).tolist()); return cKDTree(np.vstack(pts)), np.concatenate(no), np.concatenate(tt), np.concatenate(uu), np.array(front)
LOCKS = locks()
TEETH = teeth()
TOPZ = tops()
for which in (sys.argv[1:] or list(FILES)):
    stem, S = FILES[which]; q = np.load(P / f'work/frozen/geo_{which}.npz'); R = raster.load(which, N); own0 = R['part'] >= 0; near = tuple(ndimage.distance_transform_edt(~own0, return_distances=False, return_indices=True)); part, pos, nor = R['part'][near], R['pos'][near].astype(float), R['nor'][near]; z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h = z['col'].astype(float).copy(), z['h'].copy(); zm = np.load(P / f'work/{which}_mat.npz'); mn = [str(x) for x in zm['names']]; mat = zm['mat'][near]; cf, cb, hh, idn = (zm[k][near] for k in ('fine', 'broad', 'h', 'idn'))
    ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; ao = ao[near]; pn = np.array(sets.NAMES)[part]; orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4'); nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; LINING = np.isin(pn, ('MantleIn', 'LoinFIn', 'LoinB'))
    if which == 'Body':
        rb = np.isin(pn, ('LoinB',)); ci, li = mn.index('cloth'), mn.index('clothin'); d_ = cb + .5 * cf; depth = np.percentile(d_[rb & own0], T['rear']['folds']); deep = ndimage.binary_opening(d_ < depth, iterations=2); mat = mat.copy(); k_ = rb & ~deep; mat[k_] = ci; fr = (mat == ci) & np.isin(pn, ('LoinF',)) & own0; mb_, mf_ = np.median(col[k_ & own0] @ L), np.median(col[fr] @ L); col[k_] *= mf_ / mb_; print('rear strip outside in the main colour', round(float(k_[own0].sum() / rb[own0].sum()), 3), 'light brought from', mb_.round(3), 'to', mf_.round(3))
    for i, n in enumerate(mn):
        m = mat == i
        if not (m & own0).any(): continue
        t = {**T['mats']['default'], **T['mats'].get(n, {})}; p = pos[m]; ko = own0[m]; tg = rgb(t['target']) if 'target' in t else None; bp = np.array([x.split('.')[0] for x in pn[m]]); c = col[m]
        if t.get('own') or c[ko].max() < .02:      # no picture shows it: its own colour with a grain in space
            g = 1 + t.get('n1', .12) * noise3(p, t.get('mm1', 9), 3) + t.get('n2', .10) * noise3(p, t.get('mm2', 2.2), 5); c = tg[None] * g[:, None]; h[m] = (g - 1) * .8
            if n == 'eye':      # blank, milky, dim, a little darker at the rim and under the brow
                e = np.sign(p[:, 0]); ce = np.array(T['eye']['centre']); r = np.hypot(np.abs(p[:, 0]) - ce[0], p[:, 2] - ce[1]) * 1e3; q_ = T['eye']; c = c * (1 - .93 * ss(q_['r0'], q_['r1'], r))[:, None] * (1 - .20 * ss(2., 11., (p[:, 2] - ce[1]) * 1e3))[:, None]      # round: the rim sinks into the dark of the socket before the corners of the mesh
            if which == 'Head' and n in ('hair', 'hole'):      # the flat locks: single hairs along the lock, the root goes over into the skull
                Q = T['mats']['hair']; tr_, no_, tt_, uu_, fr_ = LOCKS; dq, j_ = tr_.query(p, 4); wq = 1 / (dq + 2e-4); wq /= wq.sum(1)[:, None]; no = no_[j_[:, 0]]; tl = (tt_[j_] * wq).sum(1); u_ = (uu_[j_] * wq).sum(1); fr = fr_[no]
                # several strands side by side, each its own grey, dark lines between them, single hairs in them
                nz = noise3(np.c_[no * .037, tl * .05, 0 * tl], 14, 77); ns = np.where(fr, 2.0, 4.5); s_ = (u_ + 1) / 2 * ns + .30 * nz + no * 7; fs = s_ - np.floor(s_); rnd = np.modf(np.abs(np.sin((np.floor(s_) + 1) * 12.9898 + no * 78.233)) * 43758.5453)[0]; line = ss(.0, .20, fs) * ss(1., .80, fs); f1 = noise3(np.c_[s_ * .0045, p[:, 2], 0 * tl], [1.3, 60, 9], 74); f2 = noise3(np.c_[s_ * .0045, p[:, 2], 0 * tl], [3.6, 90, 9], 75)
                sk_ = rgb(T['mats']['skin']['target']); lk = rgb(Q['dark'])[None] * (1 - rnd[:, None]) + rgb(Q['light'])[None] * rnd[:, None]; lk = np.where(fr[:, None], rgb(Q['front'])[None] * (.75 + .45 * rnd[:, None]), lk); lk = lk * ((.42 + .58 * line) * np.clip(1 + .20 * f1 + .14 * f2, .5, 1.4))[:, None] * (1 + .04 * f2[:, None] * np.array([1., .3, -1.])); lk = lk * (1 - .55 * ss(.30, .06, tl + .05 * f1))[:, None]      # dark at the root
                fade = ss(.62, .97, tl + .04 * f1)[:, None]; lk = lk * (1 - fade) + sk_[None] * fade; k_ = np.clip(ss(.015, .11, tl + .035 * (rnd - .5) + .02 * f1), 0, 1)[:, None]; c = sk_[None] * .92 * (1 - k_) + lk * k_; h[m] = .3 * ((line - .7) + .4 * f1) * k_[:, 0]      # grows out of the scalp, the light goes before the tip
            if n == 'mouth': k_ = (ss(.034, .052, np.abs(p[:, 0])) * ss(1.76, 1.78, p[:, 2]))[:, None]; c = c * (1 - k_) + rgb([66, 62, 50])[None] * (.8 + .25 * noise3(p * [1, 1, .4], 4, 95))[:, None] * k_      # behind the cords of the cheek: dried flesh, not a black hole
            if n == 'tooth': tr_, zz_, tt_ = TEETH; j_ = tr_.query(p)[1]; k_ = np.clip(zz_[j_] + .10 * noise3(p, 2.0, 91), 0, 1); g_ = tt_[j_]; c = (rgb([44, 27, 15])[None] * ss(.92, .30, k_)[:, None] + rgb([172, 150, 104])[None] * (1 - ss(.92, .30, k_))[:, None]) * (.80 + .40 * g_)[:, None] * (1 + .30 * noise3(p * [1, 1, .25], 1.1, 92) * (.4 + .6 * (1 - k_)))[:, None] * np.stack([np.ones_like(g_), 1 - .10 * (1 - g_), 1 - .28 * (1 - g_)], 1) * (1 - .35 * ss(.30, -.8, cf[m]))[:, None]
        else:
            lum = c @ L; c = even(c, lum, p, ko, t['even'], t.get('even_mm', 90)) if t.get('even') else c; lum = c @ L; st = lum[ko]; mid = np.median(st)
            if tg is not None: c = c * (tg / np.maximum(np.median(c[ko], 0), .02)) ** t.get('hue', 1.); c = c * (tg @ L) / max(np.median(c[ko] @ L), .01)
            if t.get('parts'):      # belt, chains, rings and knees equally bright
                l_ = c @ L
                for b_ in np.unique(bp): k_ = bp == b_; ko_ = k_ & ko; c[k_] *= (max(np.median(l_[ko]), .01) / max(np.median(l_[ko_]), .01)) ** t['parts'] if ko_.sum() > 200 else 1.
            lum = c @ L; mid = np.median(lum[ko]); c = c * ((np.clip(lum / mid, .02, 6)) ** (t['contrast'] - 1))[:, None]; lum = c @ L; c = np.maximum(lum[:, None] + t['sat'] * (c - lum[:, None]), 0)
        if which == 'Head' and n == 'skin':      # cheeks: pale cords over black hollows read as a visor from the side; hollows up, cords down
            k_ = ss(.045, .065, np.abs(p[:, 0])) * ss(1.76, 1.78, p[:, 2]) * ss(1.895, 1.875, p[:, 2]) * ss(-.02, -.07, p[:, 1]); lum = np.maximum(c @ L, .01); mid = np.median(lum[ko]); c = c * ((mid * .66 / lum) ** (.86 * k_))[:, None]
        if which == 'Head' and n == 'skin' and 'scalp' in t: c, h[m] = scalp(c, h[m], p, t['scalp'])
        if n == 'band' and 'strip' in t:      # every strip of linen its own tone and tint, uneven along its length
            Q = t['strip']; u = (idn[m] * .6180339887) % 1; w = (idn[m] * .7548776662) % 1; g = 1 + Q['tone'] * (2 * u - 1) + Q['along'] * noise3(p, 70, 41); ti = (2 * w - 1)[:, None] * Q['tint']; c = c * g[:, None] * (1 + ti * np.array([.55, .10, -.9]))
        kf, kb = t.get('fine', .0), t.get('broad', .0); d = kf * np.clip(cf[m] / t.get('fmm', .5), -1.5, 1.) + kb * np.clip(cb[m] / t.get('bmm', 2.), -1.5, 1.1); c = c * np.clip(1 + d, .08, 1.9)[:, None]; dk = np.clip(-d, 0, .8)[:, None]; c = c * (1 - dk * np.array(t.get('fold_tint', [.0, .12, .20])))
        if t.get('hollow'): c = c * (1 - t['hollow'] * ss(-.15, -1.1, hh[m]))[:, None]      # under the edge of a strip
        a = np.clip(1 - t['ao'] * np.where(np.isin(bp, TURNS), .25, 1.) * (1 - ao[m]), .05, 1); c = c * a[:, None] ** np.array([.92, 1., 1.06])
        if n not in ('gap', 'hole', 'eye', 'mouth', 'hair'): c = upright(c, nor[m], pn[m], ko, bp)
        if 'duo' in t: c = duo(c, t['duo'], ko)
        if n == 'cloth' and which == 'Body': c = c * np.where(np.isin(pn[m], ('LoinF', 'LoinB')), t.get('front', 1.), 1.)[:, None]
        if n in ('cloth', 'clothin') and which == 'Body':      # frayed, dirty rim round every torn hole and edge of the mantle
            k_ = np.flatnonzero(np.isin(bp, ('Mantle', 'MantleIn'))); dd = RIM.query(p[k_], distance_upper_bound=.02)[0]; dd = np.where(np.isfinite(dd), dd, .02) * 1e3 + 1.6 * noise3(p[k_], 5, 81) + .8 * noise3(p[k_], 1.8, 82); c[k_] *= (1 - .62 * ss(5.5, .6, dd))[:, None]
        top = t.get('top')
        if top: lum = np.maximum(c @ L, 1e-3); h0, w0 = top; c = c * (np.where(lum > h0, h0 + w0 * (1 - np.exp(-(lum - h0) / w0)), lum) / lum)[:, None]
        fl = t.get('floor')
        if fl: lum = np.maximum(c @ L, 1e-3); c = c * (np.where(lum < 2 * fl, fl + lum ** 2 / (4 * fl), lum) / lum)[:, None]
        col[m] = c; orm[m] = np.c_[t['spec'] * np.clip(.35 + .65 * a, 0, 1), np.clip(t['rough'] - t.get('rh', .30) * h[m] - t.get('rc', 0) * np.clip(cf[m] / .5, -1, 1), .15, 1), np.full(m.sum(), t.get('metal', 0)) * (np.clip(1 + t.get('dirt', 0) * np.minimum(cf[m] / .4, 0), .3, 1) if t.get('metal') else 1)]; relief[m] = t['relief']
    if which == 'Body':
        for ch, (r, names_) in enumerate((('cloth', ('cloth',)), ('clothin', ('clothin',)))):
            m = np.isin(mat, [mn.index(x) for x in names_]); mask[..., ch] = m.astype('f4'); k = own0 & m; c = np.clip(col[k], 0, 1); REG[r] = luminance(c)
    nb[np.linalg.norm(nb, axis=2) < .5] = [0, 0, 1]; hg = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hg, 1), ndimage.sobel(hg, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6); nb[mat == mn.index('eye')] = [0, 0, 1]
    if which == 'Head': k_ = np.isin(mat, [mn.index('hair'), mn.index('hole')]); nb[k_] = [0, 0, 1]; nb /= np.linalg.norm(nb, axis=2, keepdims=True)
    cov = coverage(q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png'); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); which == 'Body' and save(mask, f'{stem}_region_mask.png', 2048)      # a mask of full size: hard tier edges
    for i, n in enumerate(mn):
        m = (mat == i) & own0
        if m.any(): c = np.clip(col[m], 0, 1); mx = c.max(1); print(f'{which} {n:8s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()} 5/95% {np.percentile(c @ L, [5, 95]).round(2).tolist()}')
if REG:
    TI = ('m604_a', 'm604_b', 'm604_c'); ramps = {v: [] for v in TI}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
    for r in ('cloth', 'clothin'):
        lum = REG[r]; lo, hi = np.percentile(lum, [.5, 99.5]); x = np.linspace(lo, hi, 16)
        for v in TI: t = srgb_to_linear(rgb(T['regions'][r][v])); q3 = np.percentile(lum, [8, 50, 93]); o = np.stack([np.interp(x, np.r_[0, q3, 1], np.r_[t[0, j] * .35, t[:, j], min(1, t[2, j] * 1.35)]) for j in range(3)], -1); ramps[v].append(dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())); print(r, v, (enc(np.array([np.interp(np.median(lum), x, o[:, j]) for j in range(3)])) * 255).round().tolist())
    json.dump(dict(variants=list(TI), materials=[dict(base='EtherKnight', prefix='EtherKnight', mask='m604_region_mask.png', ramps=ramps)]), open(OUT / 'ramps.json', 'w'))
