"""Paint, step 4: compose.py -> work/maps/ (natm_*.png body 2K, natm_head_*.png 1K, natm_gear_*.png 1K, ramps.json, ramps_gear.json). Settings in paint_tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result."""
import json, os, sys
from geo import *
from PIL import Image
from scipy import ndimage
import raster, sets
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; T = json.loads((P / 'scripts/paint_tune.json').read_text()); L = np.array([.2126, .7152, .0722]); N = 2048; G = ndimage.gaussian_filter; rgb = lambda k: np.array(k) / 255
def noise3(p, mm, seed):
    """smooth noise in space, cells of mm millimetres, about -1..1; mm may be three sizes"""
    r = G(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p / (np.asarray(mm, float) / 1000)).T % 64, order=1, mode='grid-wrap'), -1.2, 1.2)
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space and not in the picture: chart borders stay invisible"""
    lo = pos[m].min(0) - .03; h = .005; sh = np.ceil((pos[m].max(0) + .03 - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
S_ = Mesh.load(P / 'work/frozen/skin.npz').p['Skin']; sv, sf = S_[0], tri(S_[1]); e_ = edges(sf); vn_ = vnorm(sv, sf); cvx = {}
for it in (12, 90): cvx[it] = ((sv - smooth(sv, e_, it, .6)) * vn_).sum(1) * 1e3      # mm by which the skin stands out (+) or lies in a fold (-)
ST = Tree(sv, sf)
def eyes(col, pos, k, s):
    """round iris, dull white, soft dark ring, one small light; the look of the accepted eyes: half shaded by the lid"""
    E = T['eye']; c = np.array([.0302 * s, 0, E['z']]); X = pos[k] - c; r = np.hypot(X[:, 0], X[:, 2]); a = np.arctan2(X[:, 2], X[:, 0]); ri = E['iris_mm'] / 1000; rp = E['pupil_mm'] / 1000; fib = .88 + .08 * np.sin(a * 23 + 3 * np.sin(a * 5)) + .07 * np.sin(a * 41 + 1.3) + .20 * ss(rp, rp * 1.7, r) * (1 - ss(ri * .75, ri, r)); white, iris, ring = (rgb(E[x]) for x in ('white', 'iris', 'ring')); up = ss(-.0010, .0028, X[:, 2])
    q = iris[None] * fib[:, None] * (1 - .30 * up)[:, None]; t = (ss(.72 * ri, .95 * ri, r) * .85)[:, None]; q = q * (1 - t) + ring * t; side = ss(.0065, .0098, np.abs(X[:, 0])); w = white[None] * (1 - E['lid_shade'] * up - .32 * side)[:, None] * (1 - np.array([0, .22, .26]) * side[:, None]); t = ss(ri * .90, ri * 1.12, r)[:, None]; q = q * (1 - t) + w * t; t = (1 - ss(rp * .82, rp * 1.12, r))[:, None]; q = q * (1 - t) + np.array([.03, .025, .022]) * t
    h = np.exp(-((X[:, 0] + .32 * ri) ** 2 + (X[:, 2] - .10 * ri) ** 2) / (.15 * ri) ** 2)[:, None] * E['light']; col[k] = q * (1 - h) + np.array([.80, .80, .82]) * h
REG = {}; STAT = {}
SKP = []      # skin of all parts: place, colour, part; one tone across the borders of the painted sets
for w_ in ('Body', 'Head'):
    R_ = raster.load(w_, N); z_ = np.load(P / f'work/repaint/paint_{w_}.npz'); zm_ = np.load(P / f'work/{w_}_mat.npz'); k_ = np.isin(zm_['mat'], [[str(x) for x in zm_['names']].index('skin')]) & (R_['part'] >= 0); st = 5; pb = np.array([sets.NAMES[i].split('.')[0] for i in range(len(sets.NAMES))])[R_['part'][k_][::st]]; SKP.append((R_['pos'][k_][::st], z_['col'][k_][::st], pb))
SKP = [np.concatenate(x) for x in zip(*SKP)]; TONE = {n: np.median(SKP[1][SKP[2] == n], 0) for n in np.unique(SKP[2])}; print('skin medians', {n: (v * 255).round().astype(int).tolist() for n, v in TONE.items()}); MT = np.mean(list(TONE.values()), 0)
SKC = SKP[1] * np.stack([MT / TONE[n] for n in SKP[2]]); lo_ = SKP[0].min(0) - .05; h_ = .006; shp = np.ceil((SKP[0].max(0) + .05 - lo_) / h_).astype(int); ii = tuple(((SKP[0] - lo_) / h_).astype(int).T)
def field(k, sig): b = lambda w: G(np.bincount(np.ravel_multi_index(tuple(x[k] for x in ii), shp), w, minlength=shp.prod()).reshape(shp).astype('f4'), sig / h_); d = np.maximum(b(np.ones(k.sum())), 1e-5); return [b(SKC[k][:, j]) / d for j in range(3)]
FL = []; smp3 = lambda f, p: np.stack([ndimage.map_coordinates(x, ((p - lo_) / h_ - .5).T, order=1, mode='nearest') for x in f], -1)
for sig in (.030, .010):      # first the wide tone, then what is left at the borders
    A_ = field(np.ones(len(ii[0]), bool), sig); O_ = {n: field(SKP[2] == n, sig) for n in TONE}; FL.append((A_, O_))
    for n in TONE: k_ = SKP[2] == n; SKC[k_] = SKC[k_] * np.clip(smp3(A_, SKP[0][k_]) / np.maximum(smp3(O_[n], SKP[0][k_]), .02), .35, 2.8)
ALL = field(np.ones(len(ii[0]), bool), .030)
def allf(p): u = ((p - lo_) / h_ - .5).T; return np.stack([ndimage.map_coordinates(x, u, order=1, mode='nearest') for x in ALL], -1)
def level(c, p, n):
    c = c * (MT / TONE[n])
    for A_, O_ in FL: c = c * np.clip(smp3(A_, p) / np.maximum(smp3(O_[n], p), .02), .35, 2.8)
    return c
SEAM = {}; BORD = []
def borders():      # what is left as a step where two painted sets meet (neck, shoulder, hip): half of it to each side, running out over 5 cm
    from scipy.spatial import cKDTree
    X = {n: tuple(np.concatenate([a[j] for a in v]) for j in (0, 1)) for n, v in SEAM.items()}; Tn = {n: cKDTree(x[0]) for n, x in X.items()}; ks = sorted(X)
    for a in ks:
        for b in ks:
            if a >= b: continue
            d, _ = Tn[b].query(X[a][0], distance_upper_bound=.004); e = X[a][0][np.isfinite(d)]
            if len(e) < 20: continue
            e = e[np.unique((e / .003).round().astype(int), axis=0, return_index=True)[1]]; mean = lambda n: np.stack([X[n][1][i].mean(0) if len(i) else np.full(3, np.nan) for i in Tn[n].query_ball_point(e, .009)]); g = np.log(np.maximum(mean(b), .01) / np.maximum(mean(a), .01)); ok = np.isfinite(g).all(1); print('border', a, b, len(e), 'step before', np.abs(g[ok]).mean().round(3)); BORD.append((a, b, cKDTree(e[ok]), g[ok]))
def heal(c, p, n):
    for a, b, t_, g in BORD:
        if n not in (a, b): continue
        near_ = np.nonzero(np.isfinite(t_.query(p, distance_upper_bound=.05)[0]))[0]
        for q_ in np.array_split(near_, len(near_) // 150000 + 1):
            if not len(q_): continue
            d, i = t_.query(p[q_], k=min(24, t_.n), distance_upper_bound=.05); w = np.where(np.isfinite(d), 1 / (np.minimum(d, 1) + .002) ** 2, 0); G_ = (g[np.minimum(i, len(g) - 1)] * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-9)[:, None]; c[q_] = c[q_] * np.exp((.5 if n == a else -.5) * G_ * ss(.05, .0, d[:, 0])[:, None])
    return c
for which, stem, S in (('Body', '', 0), ('Head', '', 0), ('Body', 'natm', 2048), ('Head', 'natm_head', 1024), ('Gear', 'natm_gear', 1024)):
    if S and which == 'Body': borders()
    if os.environ.get('ONLY', which) != which: continue
    q = np.load(P / f'work/frozen/geo_{which}.npz'); R = raster.load(which, N); own0 = R['part'] >= 0; near = tuple(ndimage.distance_transform_edt(~own0, return_distances=False, return_indices=True)); part, pos, nor = R['part'][near], R['pos'][near].astype(float), R['nor'][near]; z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h = z['col'].astype(float).copy(), z['h'].copy(); zm = np.load(P / f'work/{which}_mat.npz'); mn = [str(x) for x in zm['names']]; mat = zm['mat'][near]
    ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; ao = ao[near]; pn = np.array(sets.NAMES)[part]; orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4'); nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; inn = q['inn'][R['face'][near]]
    cv = np.zeros((2, N, N)); sk = np.isin(mat, [mn.index(x) for x in ('skin', 'lip', 'brow')])
    if sk.any(): _, i_, _, w_, _ = ST.near(pos[sk], .05); [cv[k].__setitem__(sk, (cvx[it][sf[i_]] * w_).sum(1)) for k, it in enumerate((12, 90))]
    for i, n in enumerate(mn):
        m = mat == i
        if not (m & own0).any(): continue
        if n == 'eye': [eyes(col, pos, m & (np.sign(pos[..., 0]) == s), s) for s in (-1, 1)]; orm[m] = [.5, .26, 0]; continue
        t = {**T['mats']['default'], **T['mats'].get(n, {})}; p = pos[m]; tg = rgb(t['target']) if 'target' in t else None
        if t.get('own') or col[m & own0].max() < .02:      # no picture shows it: its own colour with a grain in space
            g = 1 + t.get('n1', .12) * noise3(p, t.get('mm1', 9), 3) + t.get('n2', .10) * noise3(p, t.get('mm2', 2.2), 5); c = tg[None] * g[:, None]
            if n == 'winding': c *= (1 + .30 * np.sin(p[:, 2] * 2 * math.pi / .0042 + np.arctan2(p[:, 1], p[:, 0])))[:, None]
            if n in ('tfeather', 'shaft'): c *= (1 + .16 * noise3(p, (3, 3, 60), 8))[:, None]
            h[m] = (g - 1) * .8
        else:
            c = col[m]
            if n == 'skin':
                pb = np.array([x.split('.')[0] for x in sets.NAMES])[part[m]]
                for b_ in np.unique(pb): j_ = pb == b_; c[j_] = level(c[j_], p[j_], b_)
                col[m] = c
            if n == 'skin': c = c * np.clip((MT / np.maximum(allf(p), .02)) ** t['even'], .6, 1.7)      # one field, one gain and one middle tone for head and body: no step at the neck
            elif t.get('even'): k = m & own0; b = wide3(col, m, k, pos, t.get('even_m', .03)); md = np.median(col[k], 0); c = c * np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7)
            ko = own0[m]; c = c * ((tg / (MT if n == 'skin' else np.maximum(np.median(c[ko], 0), .02))) if tg is not None else 1.); lum = c @ L; mid = tg @ L if n == 'skin' else np.median(lum[ko]); c = c * (np.clip(mid + t['contrast'] * (lum - mid), .02, 1) / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None])
        if sk.any() and n in ('skin', 'lip'):      # folds deep and red-brown, what stands out warmer and lighter, as the sprite draws them
            K = {x: T['skin_form'][x] + (T['skin_form_head'][x] - T['skin_form'][x]) * (ss(1.47, 1.53, p[:, 2]) if which == 'Head' else 0) for x in ('fine', 'big')}; f1, f2 = cv[0][m], cv[1][m]; d_ = K['fine'] * np.clip(f1 / .5, -1.5, 1) + K['big'] * np.clip(f2 / 2.5, -1.5, 1.2); c = c * (1 + d_)[:, None]; dk = np.clip(-d_, 0, .6)[:, None]; c = c * (1 - dk * np.array([0, .18, .30])); lt = np.clip(d_, 0, .5)[:, None]; c = c * (1 + lt * np.array([.12, .02, -.12]))
        if inn[m].any() and n in ('cape', 'collar', 'fur'): c = c * np.where(inn[m], T['inner'], 1.)[:, None]
        if n in ('cape', 'fur', 'collar'): c = c * (1 - T['root'].get(n, 0) * ss(.62, .25, ao[m]))[:, None]      # dark between the rows
        c = c * (1 - t['ao'] * (1 - ao[m]))[:, None]
        if n == 'skin': lum = np.maximum(c @ L, 1e-3); fl = .46 * (tg @ L); c = c * (np.where(lum < 2 * fl, fl + lum ** 2 / (4 * fl), lum) / lum)[:, None]      # no black slits in the folds of the belly
        if n == 'skin':
            for b_ in np.unique(pb):
                j_ = pb == b_
                if S: c[j_] = heal(c[j_], p[j_], b_)
                else: k_ = np.nonzero(j_ & own0[m])[0][::3]; SEAM.setdefault(b_, []).append((p[k_], c[k_]))
        col[m] = c; orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .30 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    if not S: continue
    if which == 'Head' and T['brow'] > 0:      # the accepted brows: thin, dark, following the bone
        x, y, zz = np.moveaxis(pos, -1, 0); ax = np.abs(x); bz = np.interp(ax, [.012, .020, .036, .044, .052], T['brow_z']); bw = np.interp(ax, [.012, .018, .036, .052], [.0034, .0042, .0036, .0016]); hair = .80 + .20 * np.sin(2600 * (zz - .5 * ax) + 900 * ax); w = np.where(y < -.05, ss(1.3, .25, np.abs(zz - bz) / bw) * ss(.0105, .0165, ax) * ss(.053, .044, ax) * hair * T['brow'], 0)[..., None]; col = col * (1 - w) + np.array([.085, .052, .040]) * w
    tier = np.isin(mat, [mn.index(x) for x in ('edge', 'band', 'winding', 'hide', 'rim')]); 
    for r, names_ in (('cloth', ('edge', 'band', 'winding', 'rim')), ('hide', ('hide',))):
        m = np.isin(mat, [mn.index(x) for x in names_])
        if (m & own0).any(): ch = 0 if r == 'cloth' else 1; mask[..., ch] = G(m.astype('f4'), .6); k = own0 & (mask[..., ch] > .9); c = np.clip(col[k], 0, 1); REG[stem, r] = (luminance(c), c)
    nb[np.linalg.norm(nb, axis=2) < .5] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[mat == mn.index('eye')] = [0, 0, 1]
    cov = coverage(q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', S if S == 1024 else T['normal_px']); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); which != 'Head' and save(mask, f'{stem}_region_mask.png', 1024 if S == 2048 else 512)
    for i, n in enumerate(mn):
        m = (mat == i) & own0
        if m.any(): c = np.clip(col[m], 0, 1); mx = c.max(1); print(f'{which} {n:8s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
TI = ('natm_a', 'natm_b', 'natm_c'); enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for stem, regs, base, prefix, f in (('natm', ('cloth',), 'Natm', 'Natm', 'ramps.json'), ('natm_gear', ('cloth', 'hide'), 'NatmGear', 'NatmGear', 'ramps_gear.json')):
    if (stem, regs[0]) not in REG: continue
    ramps = {v: [] for v in TI}
    for r in regs:
        lum, c = REG[stem, r]; lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum); x = np.linspace(lo, hi, 16)
        for v in TI: t = srgb_to_linear(rgb(T['regions'][r][v])); q3 = np.percentile(lum, [6, 50, 95]); o = np.stack([np.interp(x, np.r_[0, q3, 1], np.r_[t[0, j] * .35, t[:, j], min(1, t[2, j] * 1.35)]) for j in range(3)], -1); ramps[v].append(dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist()))
    for r in regs:
        med = np.median(REG[stem, r][0]); lum = REG[stem, r][0]; x = np.linspace(*np.percentile(lum, [.5, 99.5]), 16); i_ = regs.index(r)
        print(stem, r, 'median', round(float(med), 4), {v: (enc(np.array([np.interp(med, x, np.array(ramps[v][i_]['colors'])[:, j]) for j in range(3)])) * 255).round().tolist() for v in TI})
    json.dump(dict(variants=list(TI), materials=[dict(base=base, prefix=prefix, mask=f'{stem}_region_mask.png', ramps=ramps)]), open(OUT / f, 'w'))
