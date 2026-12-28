"""Paint, step 4a: compose.py -> work/stage/ (all fields per texel, before the skin is laid on); step 4b is skinlay.py -> work/maps/. Settings in paint_tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result.
The detail comes from the pictures (every painted set divided by its own wide tone), the wide tone from three target colours placed by zones.py, light and dark from the form."""
import colorsys, json, os, sys
from geo import *
from PIL import Image
from scipy import ndimage
import raster, sets
from zones import belly, ear, groove, joints, quiet, zones; import detail, broad
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/paint_tune.json').read_text()); L = np.array([.2126, .7152, .0722]); N = 2048; G = ndimage.gaussian_filter; rgb = lambda k: np.array(k) / 255
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space and not in the picture: chart borders stay invisible"""
    lo = pos[m].min(0) - .03; h = .005; sh = np.ceil((pos[m].max(0) + .03 - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
def noise(p, cell, seed):
    """smooth random field in space, about -1..1"""
    lo = p.min(0) - 3 * cell; sh = np.ceil((p.max(0) - lo) / cell).astype(int) + 4; sh = np.minimum(sh, 400); return ndimage.map_coordinates(np.random.default_rng(seed).normal(size=sh), (((p - lo) / cell) % (sh - 1)).T, order=1) * 1.1
d_ = np.load(P / 'work/frozen/skin.npz'); sv, sf = d_['v'], d_['f']; e_ = edges(sf); vn_ = vnorm(sv, sf); cvx = {it: ((sv - smooth(sv, e_, it, .6)) * vn_).sum(1) * 1e3 for it in (12, 90)}; ST = Tree(sv, sf); BL = broad.light(sv, sf)      # mm by which the skin stands out (+) or lies in a fold (-)
REG = {}; SAVE = {}; TI_ = {}; BR_ = {}; ZT = T['zones']; SEAM = {}
_g = {}; [_g.setdefault(w, (lambda R, z: (R, (R['part'] >= 0) & (z['mat'] == [str(x) for x in z['names']].index('skin'))))(raster.load(w, N), np.load(P / f'work/{w}_mat.npz'))) for w in ('Body', 'Head')]; _f = np.array([x.split('.')[0] for x in sets.NAMES]); _d = detail.seams(np.concatenate([R['pos'][k] for R, k in _g.values()]).astype(float), np.concatenate([_f[R['part'][k]] for R, k in _g.values()]), None); _n = 0
for w, (R, k) in _g.items(): SEAM[w] = np.full((N, N), .08); SEAM[w][k] = _d[_n:_n + k.sum()]; _n += k.sum()      # metres to the next painted part
del _g
for which, stem, S in (('Body', 'gog', 2048), ('Head', 'gog_head', 1024)):
    if os.environ.get('ONLY', which) != which: continue
    q = np.load(P / f'work/paint_base/geo_{which}.npz'); R = raster.load(which, N); own0 = R['part'] >= 0; near = tuple(ndimage.distance_transform_edt(~own0, return_distances=False, return_indices=True)); part, pos, nor = R['part'][near], R['pos'][near].astype(float), R['nor'][near].astype(float); z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h = z['col'].astype(float).copy(), z['h'].copy(); zm = np.load(P / f'work/{which}_mat.npz'); mn = [str(x) for x in zm['names']]; mat = zm['mat'][near]
    ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; ao = ao[near]; pn = np.array(sets.NAMES)[part]; fam = np.array([x.split('.')[0] for x in sets.NAMES])[part]; px = 1 / np.maximum(np.linalg.norm(R['dx'][near], axis=2), 1e-5); seam = SEAM[which][near]; h *= .15 + .85 * ss(.004, .04, seam); shade = np.zeros((N, N), 'f4'); bel = np.zeros((N, N), 'f4'); bh = np.zeros((N, N), 'f4'); tone = np.zeros((N, N, 3), 'f4'); orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); Qt = np.zeros((N, N), 'f4'); emit = np.zeros((N, N, 3), 'f4'); mask = np.zeros((N, N, 4), 'f4'); nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1
    for i, n in enumerate(mn):
        m = mat == i
        if not (m & own0).any(): continue
        t = {**T['mats']['default'], **T['mats'].get(n, {})}; p = pos[m]
        if n == 'eye':
            E = T['eye']; c0 = np.array([np.median(pos[m & (pos[..., 0] * s > 0)], 0) for s in (-1, 1)]); r = np.linalg.norm((p - c0[(p[:, 0] > 0).astype(int)]) * [1, .3, 1.5], axis=1) / .012; k = ss(.55, 1.15, r)[:, None]; c = rgb(E['mid']) * (1 - k) + rgb(E['rim']) * k; c = c * (1 - E['lid'] * (1 - ao[m]))[:, None]; col[m] = c; emit[m] = c * E['emit']; orm[m] = [.6, .3, 0]; continue
        c = col[m]
        if n == 'skin':
            tl = np.char.startswith(fam[m].astype(str), 'Tail')      # the painted tail is plain: cloudy mottling and grain in space
            if tl.any(): c[tl] *= (1 + .08 * noise(p[tl], .018, 1) + .08 * noise(p[tl], .005, 2) + .07 * noise(p[tl], .0016, 3))[:, None]
            g, pa = zones(p, nor[m], pn[m]); tg = rgb(ZT['green']) * (1 - g - pa)[:, None] + rgb(ZT['grey']) * g[:, None] + rgb(ZT['pale']) * pa[:, None]; be = belly(p, nor[m], pn[m]); tg = tg + (rgb(ZT['belly']) - rgb(ZT['pale'])) * (pa * be)[:, None]; bel[m] = be; tone[m] = rgb(ZT['green']); qu = quiet(p, nor[m], pn[m]); Qt[m] = qu; w3 = np.empty_like(c); wt = np.empty_like(c); full = np.zeros(col.shape); full[m] = tg
            for f in np.unique(fam[m]): fm = m & (fam == f); kk = fm & own0; w3[(fam == f)[m]] = wide3(col, fm, kk, pos, .022); wt[(fam == f)[m]] = wide3(full, fm, kk, pos, .022)      # the painter's tone is brought to the target over 22 mm, the painter's own detail and zone borders stay
            med = np.median(w3, 0); wa, wb = (wide3(x, m, m & own0, pos, .035) for x in (col, full)); rest = np.clip((wa @ L) / np.maximum((wb @ L) * (np.median(wa @ L) / np.median(wb @ L)), .02), .6, 1.6) ** (1 - t['even']); c = c * np.clip(wt / np.maximum(w3, .03), .3, 3.) * rest[:, None]; lum = c @ L; base = wt @ L; c = c * (np.clip(base + t['contrast'] * (T['calm']['grain'] + (T['calm']['quiet'] - T['calm']['grain']) * qu) * (1 - T['belly_soft'] * be) * (.25 + .75 * ss(.004, .045, seam[m])) * (lum - base), .012, 1) / np.maximum(lum, 1e-4))[:, None]; kb, fo, fh = detail.folds_belly(p, be); kb = (kb * T['belly_new'])[:, None]; c = (c * (1 - kb) + wt * rest[:, None] * kb) * (1 + fo)[:, None]; bh[m] = fh
            _, i_, _, w_, _ = ST.near(p, .05); TI_[which] = (i_, w_); BR_[which] = (BL[sf[i_]] * w_).sum(1); f1, f2 = ((cvx[it][sf[i_]] * w_).sum(1) for it in (12, 90)); hd = ss(1.44, 1.50, p[:, 2]) if which == 'Head' else 0; K = {x: T['form'][x] + (T['form_head'][x] - T['form'][x]) * hd for x in ('fine', 'big')}; d = (K['fine'] * np.clip(f1 / .5, -1.6, 1.1) + K['big'] * np.clip(f2 / 3., -1.6, 1.2)) * (1 - (1 - T['form_pale']) * pa); d = d * (1 + T['calm']['form'] * qu * (1 - (p[:, 2] > 1.46))); d = np.clip((1 + d) / (1 + np.median(d)) - 1, -.5, .6) * (1 - kb[:, 0]); d[fam[m] == 'TailArrow'] = 0      # the arrow is no skin: more than 50 mm from the shaft the search above has no answer
            shade[m] = np.clip(-d / .3, 0, 1) * .6 + (1 - ao[m]) * .8; c = c * (1 + d)[:, None]; dk = np.clip(-d, 0, .6)[:, None]; c = c * (1 - dk * np.array([.35, 0, .15]) * (1 - pa)[:, None]); lt = np.clip(d, 0, .5)[:, None]; c = c * (1 + lt * np.array([.30, .0, .20]) * (1 - pa)[:, None])
            sd = groove(p, nor[m], pn[m]); sd = sd * (1 + .24 * pa * (1 - be) * (fam[m] == 'Torso')); er = (fam[m] == 'Head') & (np.abs(p[:, 0]) > .096); sd[er] = ear(p[er], nor[m][er])[1]; c = c * sd[:, None]
            if which == 'Body':      # the painted shadow between shoulder and breast and over the collarbone had a hard rim: led over into the wide tone
                rel = (c @ L) / np.maximum(wt @ L, .02); tmp = np.zeros(col.shape); tmp[m] = rel[:, None]; ax_ = np.abs(p[:, 0]); W_ = ss(.095, .125, ax_) * ss(.235, .205, ax_) * ss(1.20, 1.25, p[:, 2]) * ss(.1, -.1, nor[m][:, 1]); soft = .48 * wide3(tmp, m, m & own0, pos, .013)[:, 0] + .50; c = c * (1 + W_ * .85 * (soft / np.maximum(rel, .05) - 1))[:, None]
            mask[..., 0][m], mask[..., 1][m], mask[..., 2][m] = 1 - g - pa, g, pa
        else:
            if n == 'bone':      # as on the sprite: root olive brown, middle ivory, tip nearly white, greyer on the lower side
                ds = ST.near(p, .5)[0]; tt = np.zeros(len(p))
                for x in np.unique(pn[m]): k = pn[m] == x; tt[k] = np.clip(ds[k] / max(np.percentile(ds[k], 99), 1e-3), 0, 1)
                w3 = np.empty_like(c)
                for x in np.unique(pn[m]): fm = m & (pn == x); w3[(pn == x)[m]] = wide3(col, fm, fm & own0, pos, .012)
                B = [rgb(v) for v in T['bone_ramp']]; tg = B[0] + (B[1] - B[0]) * ss(0, .4, tt)[:, None]; tg = tg + (B[2] - tg) * ss(.45, 1, tt)[:, None]; und = ss(.1, .9, -nor[m][:, 2])[:, None]; tg = tg * (1 - und) + tg.mean(1, keepdims=True) * np.array([.86, .84, .90]) * und; c = c * np.clip(tg / np.maximum(w3, .03), .3, 3.)
            if 'target' in t: c = c * rgb(t['target']) / np.maximum(np.median(c, 0), .02)
            lum = c @ L; mid = np.median(lum); c = c * (np.clip(mid + t['contrast'] * (lum - mid), .01, 1) / np.maximum(lum, 1e-4))[:, None]
        lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); c = c if n == 'skin' else c * (1 - t['ao'] * (1 - ao[m]))[:, None]; col[m] = c; orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .30 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    nb[np.linalg.norm(nb, axis=2) < .5] = [0, 0, 1]; hh = G(h, .7); relief *= T['calm']['relief'] + (T['calm']['relief_quiet'] - T['calm']['relief']) * Qt; J_ = joints(); el = np.min([np.linalg.norm(pos - J_[f'B_{s}_Forearm'], axis=2) for s in 'LR'], 0); el = ss(.115, .065, el) * (fam == 'Arm'); nb[..., :2] *= (1 - T['calm']['elbow'] * el)[..., None]; ao = ao + (1 - ao) * T['calm']['elbow'] * el; nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    fl = (bel * T['belly_flat'])[..., None]; nb[..., :2] *= 1 - fl; g0, g1 = np.gradient(bh); nb[..., 0] -= g1 * px; nb[..., 1] += g0 * px; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[mat == mn.index('eye')] = [0, 0, 1]
    SAVE[which] = dict(q=q, part=part, own0=own0, pos=pos, fam=fam, mat=mat, mn=mn, col=col, nb=nb, orm=orm, mask=mask, emit=emit, ao=ao, pn=pn, nor=nor, px=px, dx=R['dx'][near].astype(float), dy=R['dy'][near].astype(float), shade=shade, belly=bel, tone=tone)
def cuts():
    """points every 0.4 mm along the edges where the uv is cut, both images"""
    E = {}
    for w in SAVE:
        q = SAVE[w]['q']; f = q['f']; uv = q['uv'].reshape(-1, 3, 2); _, wd = np.unique(np.round(q['v'] * 1e5).astype(int), axis=0, return_inverse=True); F_ = wd.ravel()[f]
        for t in range(len(f)):
            for a in range(3):
                b = (a + 1) % 3; i, j = (a, b) if F_[t, a] < F_[t, b] else (b, a); E.setdefault((F_[t, i], F_[t, j]), []).append((w, uv[t, i], uv[t, j], q['v'][f[t, i]], q['v'][f[t, j]]))
    o = []
    for v in E.values():
        if len(v) == 2 and (v[0][0] != v[1][0] or max(np.abs(v[0][1] - v[1][1]).max(), np.abs(v[0][2] - v[1][2]).max()) > 1e-6): a, b = v[0][3:]; o.append(a + (b - a) * np.linspace(0, 1, max(2, int(np.linalg.norm(b - a) / .0004)))[:, None])
    return np.concatenate(o)
# where two painted parts meet, both sides are led to their common mean colour, first over 25 mm, then over 9 mm; the head joins the neck the same way
sk = {w: (D['mat'] == D['mn'].index('skin')) & D['own0'] for w, D in SAVE.items()}; X = np.concatenate([D['pos'][sk[w]] for w, D in SAVE.items()]); F = np.concatenate([D['fam'][sk[w]] for w, D in SAVE.items()]); Cc = np.concatenate([D['col'][sk[w]] for w, D in SAVE.items()]); one = lambda C, x, y, k, sig: wide3(np.concatenate([C, C[:0]])[None], np.ones((1, len(C)), bool) & y[None], k[None], x[None], sig)
for sig in (.025, .009, .005):
    al = np.ones(len(X), bool); G2 = np.ones_like(Cc); joint = one(Cc, X, al, al, sig)
    for f in np.unique(F): k = F == f; G2[k] = joint[k] / np.maximum(one(Cc, X, k, k, sig), .01)
    Cc = Cc * np.clip(G2, .4, 2.5)
n0 = 0
for w, D in SAVE.items():      # the gain goes to the gutter texels too: they copy their nearest own texel
    n = sk[w].sum(); D['col'][sk[w]] = Cc[n0:n0 + n]; n0 += n; a_ = (D['mat'] == D['mn'].index('skin')); D['col'][a_] *= (1 - T['mats']['skin']['ao'] * (1 - D['ao'][a_]))[:, None]
detail.roots(SAVE, sk, ST, T['roots'], L)
ST_ = P / 'work/stage'; ST_.mkdir(exist_ok=True)
for w, D in SAVE.items(): D['nb'] /= np.maximum(np.linalg.norm(D['nb'], axis=2, keepdims=True), 1e-6); np.savez(ST_ / f'{w}.npz', ti=TI_[w][0], tw=TI_[w][1].astype('f4'), names=np.array(sets.NAMES), part=D['part'], **{k: (D[k].astype('f4') if D[k].dtype.kind == 'f' else D[k]) for k in ('own0', 'pos', 'nor', 'dx', 'dy', 'mat', 'col', 'nb', 'orm', 'mask', 'emit', 'ao', 'px', 'shade', 'belly', 'tone')}, mn=np.array(D['mn']), uv=D['q']['uv'])
np.save(ST_ / 'cuts.npy', cuts().astype('f4')); print('STAGE written')
