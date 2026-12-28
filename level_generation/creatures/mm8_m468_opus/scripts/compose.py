"""Paint, step 4: compose.py -> work/maps/ (m468_*.png body 2K, m468_head_*.png 1K, ramps.json). Settings in paint_tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result."""
import json, os, sys
from geo import *
from PIL import Image
from scipy import ndimage
from pathlib import Path
import raster, sets, face, folds
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = Path(os.environ.get('OUT', P / 'work/maps')); OUT.mkdir(parents=True, exist_ok=True); T = json.loads((P / 'scripts/paint_tune.json').read_text()); L = np.array([.2126, .7152, .0722]); N = 2048; G = ndimage.gaussian_filter; rgb = lambda k: np.array(k) / 255
def noise3(p, mm, seed):
    """smooth noise in space, cells of mm millimetres, about -1..1; mm may be three sizes"""
    r = G(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p / (np.asarray(mm, float) / 1000)).T % 64, order=1, mode='grid-wrap'), -1.2, 1.2)
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space and not in the picture: chart borders stay invisible"""
    lo = pos[m].min(0) - .03; h = .005; sh = np.ceil((pos[m].max(0) + .03 - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
S_ = np.load(P / 'work/frozen/skinlid.npz'); sv, sf = S_['Skin|v'].astype(float), tri(S_['Skin|f']); e_ = edges(sf); vn_ = vnorm(sv, sf); cvx = {}
for it in (12, 90): cvx[it] = ((sv - smooth(sv, e_, it, .6)) * vn_).sum(1) * 1e3      # mm by which the skin stands out (+) or lies in a fold (-)
ST = Tree(sv, sf); LINES = folds.polylines(ST)
# the ears (ear.py) have their own detailed skin: how far it stands out (+) or lies in a hollow (-), over 1.5 and over 5 mm
_z = np.load(P / 'work/tmp/r4/skin_ear.npz'); _f = _z['Skin|f'][(np.abs(_z['Skin|v'][_z['Skin|f']].mean(1)) > [.055, 0, 1.70]).all(1) & (np.abs(_z['Skin|v'][_z['Skin|f']].mean(1) - [0, -.1, 1.785]) < [1, .045, .08]).all(1)]; _u, _i = np.unique(_f, return_inverse=True); EV, EF = _z['Skin|v'][_u].astype(float), _i.reshape(-1, 3); ET = Tree(EV, EF); _e = edges(EF); _n = vnorm(EV, EF); ECV = [((EV - smooth(EV, _e, it, .6)) * _n).sum(1) * 1e3 for it in (40, 420)]; EAR, INNER = (np.load(P / 'work/tmp/r4/newfaces.npz')[x] for x in ('ear', 'inner'))
from scipy.spatial import cKDTree as _K; import ear as _ear; EDGE = _K(spline(np.vstack([_ear.OUT, _ear.OUT[:1]]), 900))
def ears(c, cf, cb, ao, p, inner):
    """hollow and folds go into a dark flesh red, the rim stays skin and a little paler"""
    F = T['ear']; d = np.clip(np.maximum(-cb / F['deep_mm'], 1.0 * (1 - ao) - .15) * inner * ss(-.1165, -.1115, p[:, 1]) * ss(.0012, .0034, EDGE.query(p[:, 1:])[0]) + .25 * np.clip(-cf / .5, 0, 1) * inner, 0, 1); d = d * d * (3 - 2 * d); l = (c @ L)[:, None]; red = np.array(F['red']) / 255 * (.55 + .9 * np.clip(l / .45, .3, 1.5)); c = c * (1 - F['depth'] * d[:, None]) + red * F['depth'] * d[:, None]; up = np.clip(cf / .35, 0, 1)[:, None] * F['rim']; return c * (1 + up * np.array([1.05, .95, .95]))
def creases(c, p, n):
    """expression: the lines of folds.py dark and blue-grey, the skin beside them a little lighter, dark nostrils"""
    F = T['folds']; k = (p[:, 1] < -.125) & (p[:, 2] > 1.61) & (np.abs(p[:, 0]) < .09); q = p[k]; _, _, x, _, m = ST.near(q); _, dk, lt = folds.field(np.asarray(x, float), LINES); g = (1 - F['dark'] * dk[:, None] * np.array([1.06, 1., .90])) * (1 + F['light'] * lt[:, None]); y = c[k] * g; w = folds.pits(np.asarray(x, float), m)[:, None] * F['nostril']; c = c.copy(); c[k] = y * (1 - w) + np.array([.055, .030, .034]) * w; return c
def eyes(col, pos, k, s):
    """blood-red iris that fades into a dark ring, small black pupil, red-veined grey white, shaded by the upper lid, one small light"""
    E = T['eye']; c = np.array([.0425 * s, 0, E['z']]); X = pos[k] - c; r = np.hypot(X[:, 0], X[:, 2]); a = np.arctan2(X[:, 2], X[:, 0]); ri = E['iris_mm'] / 1000; rp = E['pupil_mm'] / 1000; fib = .84 + .12 * np.sin(a * 19 + 3 * np.sin(a * 5)) + .10 * np.sin(a * 37 + 1.3) + .12 * ss(rp, rp * 1.6, r) * (1 - ss(ri * .70, ri, r)); white, iris, ring = (rgb(E[x]) for x in ('white', 'iris', 'ring')); up = ss(-.0010, .0050, X[:, 2])
    q = iris[None] * fib[:, None] * (1 - E['lid_iris'] * up)[:, None]; t = (ss(.74 * ri, .97 * ri, r) * .88)[:, None]; q = q * (1 - t) + ring * t; side = ss(.0090, .0155, np.abs(X[:, 0])); vein = np.clip(np.sin(a * 13 + r * 900) * np.sin(a * 7 - r * 500 + 2), 0, 1) ** 3 * ss(ri, ri * 1.6, r); w = white[None] * (1 - E['lid_shade'] * up - .30 * side)[:, None] * (1 - np.array([0, .30, .30]) * side[:, None]) * (1 - np.array([.05, .45, .45]) * vein[:, None]); t = ss(ri * .92, ri * 1.10, r)[:, None]; q = q * (1 - t) + w * t; t = (1 - ss(rp * .80, rp * 1.12, r))[:, None]; q = q * (1 - t) + np.array([.02, .008, .008]) * t
    h = np.exp(-((X[:, 0] + .34 * ri) ** 2 + (X[:, 2] - .30 * ri) ** 2) / (.15 * ri) ** 2)[:, None] * E['light']; col[k] = q * (1 - h) + np.array([.90, .80, .78]) * h
def glow(pos, k, s):
    """what the iris gives off by itself, so that he keeps two red points in a tomb: iris only, shaded by the lid like the paint, nothing on the lids"""
    E = T['eye']; X = pos[k] - np.array([.0425 * s, 0, E['z']]); r = np.hypot(X[:, 0], X[:, 2]); ri, rp = E['iris_mm'] / 1000, E['pupil_mm'] / 1000; return ((1 - ss(.72 * ri, .98 * ri, r)) * ss(rp * .8, rp * 1.2, r) * (1 - E['lid_iris'] * ss(-.0010, .0050, X[:, 2])))[:, None] * np.array([1., .34, .16])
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
RIM = [('Arm', 'Hand'), ('Foot', 'Leg')]
def rim_w(p, n):
    """1 at a wrist or ankle border, 0 from 7 mm on: there the painter saw a cut edge and gave it a light rim"""
    w = np.zeros(len(p))
    for a, b, t_, g in BORD:
        if (a, b) in RIM and n in (a, b): w = np.maximum(w, ss(.007, .0025, np.minimum(t_.query(p, distance_upper_bound=.009)[0], 1)))
    return w
RIMT = {}
def rim(c, p, n, w):
    """the rim takes the mean colour of both sides from beyond it"""
    from scipy.spatial import cKDTree
    k = np.nonzero(w > 0)[0]
    for a, b, t_, g in BORD:
        if (a, b) not in RIM or n not in (a, b) or not len(k): continue
        if (a, b) not in RIMT:
            q_ = []
            for x_, sg in ((a, .5), (b, -.5)):
                X, C_ = (np.concatenate([v[j] for v in SEAM[x_]]) for j in (0, 1)); d, i = t_.query(X, distance_upper_bound=.022); o = np.isfinite(d) & (d > .006); q_.append((X[o], C_[o] * np.exp(sg * g[i[o]])))
            RIMT[a, b] = (cKDTree(np.concatenate([x[0] for x in q_])), np.concatenate([x[1] for x in q_]))
        T_, C_ = RIMT[a, b]; d, i = T_.query(p[k], k=160, distance_upper_bound=.03); u = np.where(np.isfinite(d), 1 / (np.minimum(d, 1) + .002) ** 2, 0); m_ = (C_[np.minimum(i, len(C_) - 1)] * u[..., None]).sum(1) / np.maximum(u.sum(1), 1e-9)[:, None]; g_ = 1 + .05 * noise3(p[k], 1.5, 31) + .05 * noise3(p[k], 6, 32); c[k] = c[k] * (1 - w[k, None]) + m_ * g_[:, None] * w[k, None]
    return c
def undot(col, pos, k):
    """round brown specks of the painter on the arms (long scratches stay): filled with the skin round them"""
    rb = np.where(k, np.log(np.maximum(col[..., 0], .01) / np.maximum(col[..., 2], .01)), 0); w = np.maximum(G(k.astype('f4'), 40), 1e-3); hot = k & (rb - G(rb, 40) / w > .22); la, nl = ndimage.label(ndimage.binary_dilation(hot, iterations=1) & k); fill = np.zeros_like(k); cnt = 0
    for i, sl in enumerate(ndimage.find_objects(la), 1):
        o = la[sl] == i
        if o.sum() < 12: continue
        x = pos[sl][o]; s_ = np.sqrt(np.maximum(np.linalg.eigvalsh(np.cov(x.T)), 0))[::-1]
        if s_[0] / max(s_[1], 1e-6) < 3.2 and s_[0] < .004: fill[sl] |= o; cnt += 1
    f = ndimage.binary_dilation(fill, iterations=3) & k; s = k & ~ndimage.binary_dilation(f | hot, iterations=2); d = np.maximum(G(s.astype('f4'), 7), 1e-4); a = np.clip(G(f.astype('f4'), 1.2) * 1.4, 0, 1)[..., None]; b = np.stack([G(np.where(s, col[..., j], 0), 7) / d for j in range(3)], -1); ok = (d > .002)[..., None]; print('specks filled', cnt, 'texels', int(f.sum())); return np.where(k[..., None] & ok, col * (1 - a) + b * a, col), a[..., 0]
for which, stem, S in (('Body', '', 0), ('Head', '', 0), ('Body', 'm468', 2048), ('Head', 'm468_head', 1024)):
    if S and which == 'Body': borders()
    if os.environ.get('ONLY', which) != which: continue
    q = np.load(P / f'work/frozen/geo_{which}.npz'); R = raster.load(which, N); own0 = R['part'] >= 0; near = tuple(ndimage.distance_transform_edt(~own0, return_distances=False, return_indices=True)); part, pos, nor = R['part'][near], R['pos'][near].astype(float), R['nor'][near]; z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h = z['col'].astype(float).copy(), z['h'].copy(); zm = np.load(P / f'work/{which}_mat.npz'); mn = [str(x) for x in zm['names']]; mat = zm['mat'][near]
    ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; ao = ao[near]; pn = np.array(sets.NAMES)[part]; orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4'); nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; inn = q['inn'][R['face'][near]]
    cv = np.zeros((2, N, N)); sk = np.isin(mat, [mn.index(x) for x in ('skin', 'lip', 'brow')])
    if sk.any(): _, i_, _, w_, _ = ST.near(pos[sk], .05); [cv[k].__setitem__(sk, (cvx[it][sf[i_]] * w_).sum(1)) for k, it in enumerate((12, 90))]
    if which == 'Head': ERM = EAR[R['face'][near]] & sk; _, i_, _, w_, _ = ET.near(pos[ERM], .05); [cv[k].__setitem__(ERM, (ECV[k][EF[i_]] * w_).sum(1)) for k in (0, 1)]
    if which == 'Head':      # hair brows and purple lips go back to the skin
        si = mn.index('skin'); LIP = mat == mn.index('lip'); BR = mat == mn.index('brow'); FACE = face.Face(pos[BR & own0], T['face']); k_ = (mat == si) | LIP | BR
        for at_, g_, kp in ((BR, .0060, 0.), (LIP, .0045, .5)): face.bare(col, h, pos, (mat == si), own0, at_, g_, wide3, kp)
        mat = np.where(LIP | BR, si, mat); face.clean(col, h, pos, k_, own0, T['clean'], wide3)
    if which == 'Body':
        face.clean(col, h, pos, sk & ~np.isin(pn, [x for x in sets.NAMES if x.split('.')[0] == 'Foot']), own0, T['clean'], wide3)
        if S:
            RW = np.zeros((N, N), 'f4')
            for b_ in ('Arm', 'Hand', 'Leg', 'Foot'): k_ = sk & np.isin(pn, [x for x in sets.NAMES if x.split('.')[0] == b_]); RW[k_] = rim_w(pos[k_], b_)
            h = h * (1 - RW); print('rim texels', int((RW > 0).sum()))
    for i, n in enumerate(mn):
        m = mat == i
        if not (m & own0).any(): continue
        if n == 'eye': [eyes(col, pos, m & (np.sign(pos[..., 0]) == s), s) for s in (-1, 1)]; orm[m] = [.5, .28, 0]; continue
        t = {**T['mats']['default'], **T['mats'].get(n, {})}; p = pos[m]; tg = rgb(t['target']) if 'target' in t else None
        if t.get('own') or col[m & own0].max() < .02:      # no picture shows it: its own colour with a grain in space
            g = 1 + t.get('n1', .12) * noise3(p, t.get('mm1', 9), 3) + t.get('n2', .10) * noise3(p, t.get('mm2', 2.2), 5); c = tg[None] * g[:, None]
            if n == 'tooth': up_ = p[:, 2] > 1.690; rt_ = np.where(up_, ss(1.690, 1.712, p[:, 2]), ss(1.662, 1.640, p[:, 2])); c = c * (1 - rt_[:, None] * np.array([.22, .36, .58])) * (1 + .07 * np.sin(p[:, 0] * 5200 + 3 * noise3(p, (3, 3, 30), 7)))[:, None]      # yellow-brown at the gum, fine lengthwise cracks
            if n == 'mouth': c = c * (.45 + .9 * ss(-.150, -.205, p[:, 1]))[:, None]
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
        if sk.any() and n in ('skin', 'lip'):      # folds deep and blue, what stands out paler, as the sprite draws them
            K = {x: T['skin_form'][x] + (T['skin_form_head'][x] - T['skin_form'][x]) * (ss(1.56, 1.62, p[:, 2]) if which == 'Head' else 0) for x in ('fine', 'big')}; f1, f2 = cv[0][m], cv[1][m]; lg_ = 1 - .75 * ss(.75, .55, p[:, 2]); d_ = lg_ * (K['fine'] * np.clip(f1 / .5, -1.5, 1) + K['big'] * np.clip(f2 / 2.5, -1.5, 1.2)); c = c * (1 + d_)[:, None]; dk = np.clip(-d_, 0, .6)[:, None]; c = c * (1 - dk * np.array([.34, .16, 0.])); lt = np.clip(d_, 0, .5)[:, None]; c = c * (1 + lt * np.array([.04, .02, -.03]))
        if n == 'skin':      # what makes it skin and not wax: the painter's fine strokes stronger, pores and creases of 1 to 3 mm, blue-violet to grey-yellow mottling of 1 to 3 cm
            Q = {**T['skin_life'], **T['skin_life'].get(which, {})}; g = 1 + Q['strokes'] * h[m] + Q['grain'] * (.95 * noise3(p, 1.2, 21) + .18 * noise3(p, 2.6, 24)) + Q['creases'] * -np.exp(-(noise3(p, (5, 5, 3.4), 22) / .10) ** 2) + Q['blotch'] * noise3(p, 13, 23); c = c * np.clip(g, .5, 1.6)[:, None]; mo = noise3(p, 24, 24)[:, None] * Q['livor']; c = c * (1 + mo * np.array([.5, .9, .1]))
        if n in ('hidein', 'clothin'): c = c * T['inner']
        k_ao = np.array([1.15, 1.0, .80]) if n in ('skin', 'lip', 'claw') else np.array([.92, 1., 1.05]); c = c * np.clip(1 - t['ao'] * (1 - ao[m])[:, None] * k_ao, .05, 1)
        if n == 'skin': lum = np.maximum(c @ L, 1e-3); fl = .46 * (tg @ L); c = c * (np.where(lum < 2 * fl, fl + lum ** 2 / (4 * fl), lum) / lum)[:, None]      # no black slits in the folds of the belly
        if n == 'skin': lum = np.maximum(c @ L, 1e-3); h0, w0 = T['skin_top']; q_ = np.where(lum > h0, h0 + w0 * (1 - np.exp(-(lum - h0) / w0)), lum); c = c * (q_ / lum)[:, None]      # highlights bend, they never burn out
        if n == 'skin':
            for b_ in np.unique(pb):
                j_ = pb == b_
                if S: c[j_] = heal(c[j_], p[j_], b_); c[j_] = rim(c[j_], p[j_], b_, rim_w(p[j_], b_)) if b_ in ('Arm', 'Hand', 'Leg', 'Foot') else c[j_]
                else: k_ = np.nonzero(j_ & own0[m])[0][::3]; SEAM.setdefault(b_, []).append((p[k_], c[k_]))
        if n == 'skin' and which == 'Head': c = FACE(c, p); c = creases(c, p, nor[m]); j_ = ERM[m]; c[j_] = ears(c[j_], cv[0][m][j_], cv[1][m][j_], ao[m][j_], p[j_], INNER[R['face'][near]][m][j_]); c = c * (1 - T['face']['lip'] * LIP[m])[:, None]
        col[m] = c; orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .30 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    if which == 'Head':      # skin faces that look into the mouth behind lip and teeth (work/mouth_faces.json: hardly any way out to the open air) are inside of the mouth: dark, with a soft edge of 3 mm at the lip (panel rounds 1 and 2, point 9)
        F_ = R['face'][near]; IN = np.array(json.load(open(P / 'work/mouth_faces.json'))); PAL = np.isin(F_, IN); mc = np.median(col[(mat == mn.index('mouth')) & own0 & (pos[..., 1] > -.140)], 0)
        f3 = q['f'].reshape(-1, 3); vk = np.unique(np.round(q['v'][f3.ravel()] * 1e5).astype(int), axis=0, return_inverse=True)[1].reshape(-1, 3); ed = lambda f: {tuple(sorted((int(x[i]), int(x[(i + 1) % 3])))): (int(k), i) for k in f for x in [vk[k]] for i in range(3)}; out = np.setdiff1d(np.nonzero(q['lab'].astype(str) == 'Head')[0], IN); e1, e2 = ed(IN), ed(out); sh = [e1[k] for k in e1 if k in e2]; A_ = np.array([q['v'][f3[k][i]] for k, i in sh]); B_ = np.array([q['v'][f3[k][(i + 1) % 3]] for k, i in sh]); x_ = pos[PAL]; dd = np.full(len(x_), 9.)
        for a_, b_ in zip(A_, B_): t_ = np.clip((x_ - a_) @ (b_ - a_) / max((b_ - a_) @ (b_ - a_), 1e-12), 0, 1); dd = np.minimum(dd, np.linalg.norm(x_ - a_ - t_[:, None] * (b_ - a_), axis=1))
        w_ = ss(0, .003, dd); col[PAL] += (mc - col[PAL]) * w_[:, None]; print('inside of the mouth', len(IN), 'faces', PAL.sum(), 'texels, edges to the lip', len(sh), 'mouth colour', (mc * 255).round().tolist())
    if not S: continue
    for r, names_ in (('cloth', ('cloth', 'clothin')),):
        m = np.isin(mat, [mn.index(x) for x in names_])
        if (m & own0).any(): ch = 0; mask[..., ch] = G(m.astype('f4'), .6); k = own0 & (mat == mn.index('cloth')); c = np.clip(col[k], 0, 1); REG[stem, r] = (luminance(c), c)
    nb[np.linalg.norm(nb, axis=2) < .5] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[mat == mn.index('eye')] = [0, 0, 1]
    if which == 'Head':
        em = np.zeros((N, N, 3)); [em.__setitem__(k_, glow(pos, k_, s)) for s in (-1, 1) for k_ in [(mat == mn.index('eye')) & (np.sign(pos[..., 0]) == s)]]
    cov = coverage(q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', S if S == 1024 else T['normal_px']); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); which != 'Head' and save(mask, f'{stem}_region_mask.png', 1024 if S == 2048 else 512)
    if which == 'Head': save(em, f'{stem}_emissive.png', 512)
    for i, n in enumerate(mn):
        m = (mat == i) & own0
        if m.any(): c = np.clip(col[m], 0, 1); mx = c.max(1); print(f'{which} {n:8s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
TI = ('m468_a', 'm468_b', 'm468_c'); enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for stem, regs, base, prefix, f in (('m468', ('cloth',), 'M468', 'M468', 'ramps.json'),):
    if (stem, regs[0]) not in REG: continue
    ramps = {v: [] for v in TI}
    for r in regs:
        lum, c = REG[stem, r]; lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum); x = np.linspace(lo, hi, 16)
        for v in TI: t = srgb_to_linear(rgb(T['regions'][r][v])); q3 = np.percentile(lum, [6, 50, 95]); o = np.stack([np.interp(x, np.r_[0, q3, 1], np.r_[t[0, j] * .35, t[:, j], min(1, t[2, j] * 1.35)]) for j in range(3)], -1); ramps[v].append(dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist()))
    for r in regs:
        med = np.median(REG[stem, r][0]); lum = REG[stem, r][0]; x = np.linspace(*np.percentile(lum, [.5, 99.5]), 16); i_ = regs.index(r)
        print(stem, r, 'median', round(float(med), 4), {v: (enc(np.array([np.interp(med, x, np.array(ramps[v][i_]['colors'])[:, j]) for j in range(3)])) * 255).round().tolist() for v in TI})
    json.dump(dict(variants=list(TI), materials=[dict(base=base, prefix=prefix, mask=f'{stem}_region_mask.png', ramps=ramps)]), open(OUT / f, 'w'))
