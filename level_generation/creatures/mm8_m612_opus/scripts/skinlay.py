"""Paint, step 4b: skinlay.py [out dir, default work/maps] [settings.json laid over scales.json]: reads work/stage/ (compose.py) and lays the scaled skin on it: scales.py for the plates, deep grooves between the muscles, light only on the crowns, colours from the ramps in scales.json. Writes the maps and ramps.json."""
import colorsys, json, os, sys
from geo import *
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import broad, detail, muscles, scales
from zones import noise, ss, belly, ear
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/maps'; OUT.mkdir(exist_ok=True, parents=True); T = json.loads((P / 'scripts/paint_tune.json').read_text()); K = json.loads((P / 'scripts/scales.json').read_text())
for x in sys.argv[2:]: u = json.loads(Path(x).read_text()); [K[k].update(v) if isinstance(v, dict) else K.__setitem__(k, v) for k, v in u.items()]
L = np.array([.2126, .7152, .0722]); N = 2048; SAVE = {}
for w in ('Body', 'Head'): D = dict(np.load(P / f'work/stage/{w}.npz')); D['mn'] = [str(x) for x in D['mn']]; D['pn'] = np.array([str(x) for x in D['names']])[D['part']]; D['fam'] = np.array([str(x).split('.')[0] for x in D['names']])[D['part']]; SAVE[w] = D
d_ = np.load(P / 'work/frozen/skin.npz'); sv, sf = d_['v'], d_['f']; cv = np.load(P / 'work/curv.npz') if (P / 'work/curv.npz').exists() else None
if cv is None:      # how far the skin stands out over itself smoothed by so many rounds, in mm: below 0 = groove
    e, n, s, last, cv = edges(sf), vnorm(sv, sf), sv, 0, {}
    for it in (10, 40, 120): s = smooth(s, e, it - last, .6); last = it; cv[str(it)] = (((sv - s) * n).sum(1) * 1e3).astype('f4')
    cv['light'] = broad.light(sv, sf).astype('f4'); np.savez(P / 'work/curv.npz', **cv)
def face_paint(p, n, fa):
    """the wicked face, in the coordinates of the old face: black sockets, frown, folds from the nose to the mouth, hollow cheeks, dark lips, dark ear rims"""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; fr = (fa == 'Head') * ss(-.075, -.105, y); g = lambda d, w: np.exp(-(d / w) ** 2); wv = .0014 * noise(p, 9); F = K['face_paint']; o = np.ones(len(p))
    e = np.hypot((x - .0375) / .0245, (z - (1.5655 + .20 * (x - .0375))) / .0125); o *= 1 - F['socket'] * ss(1.95, .95, e + 60 * wv) * fr
    o *= 1 - F['frown'] * fr * np.maximum(g(x - .0002 - wv, .0022) * ss(1.606, 1.598, z) * ss(1.572, 1.580, z), .8 * g(x - .0125 + (z - 1.592) * .35 - wv, .0022) * ss(1.612, 1.603, z) * ss(1.576, 1.584, z))
    for z0, a in ((1.5665, .6), (1.5595, .5)): o *= 1 - .45 * a * fr * g(z - z0 - .5 * np.maximum(x, .002) + wv, .0013) * ss(.017, .011, x)      # wrinkles over the bridge of the nose
    t = np.clip((1.498 - z) / .040, 0, 1); xl = .0175 + .0395 * t ** .85; o *= 1 - F['fold'] * fr * g(x - xl + wv, .0030 + .0015 * t) * ss(1.503, 1.495, z) * ss(1.446, 1.456, z); o *= 1 + .22 * fr * g(x - xl + .0085, .0045) * ss(1.500, 1.490, z) * ss(1.455, 1.465, z)
    # hollow of the cheek: from under the cheekbone to the corner of the mouth, hard and lit above, running out below
    a_, b_ = np.array([.082, 1.527]), np.array([.054, 1.476]); q = np.c_[x, z] - a_; l_ = np.linalg.norm(b_ - a_); d_1 = (b_ - a_) / l_; u_ = q @ d_1 / l_; v_ = q @ np.array([d_1[1], -d_1[0]]) + .006 * np.sin(np.clip(u_, 0, 1) * np.pi); v_ = np.where(d_1[0] < 0, v_, -v_); en = ss(-.05, .25, u_) * ss(1.05, .75, u_) * (fa == 'Head') * ss(-.05, -.08, y)
    o *= 1 - F['cheek'] * en * ss(-.0015, .0015, v_ + wv) * ss(.017, .002, v_); o *= 1 + .30 * en * g(v_ + .0045, .0035); o *= 1 + .55 * fr * g(np.hypot((x - .058) / .014, (z - 1.543) / .007), 1.)
    o *= 1 + .45 * fr * g(z - (1.590 + .24 * np.clip(x - .012, 0, .05)), .0045) * ss(.006, .014, x) * ss(.070, .058, x) + .40 * fr * g(x, .0045) * ss(1.500, 1.508, z) * ss(1.562, 1.550, z)      # light on the brow edge and the nose
    m = np.abs(z - 1.4635) - .0085 * np.sqrt(np.clip(1 - (x / .056) ** 2, 0, 1)); o *= 1 - F['lip'] * fr * ss(.0060, .0005, m + wv) * ss(.066, .058, x)
    er = x > .096
    if er.any(): import zones; d = zones._rim(p[er]); o[er] *= 1 - F['ear'] * ss(.013, .001, d + .003 * noise(p[er], 9))
    return o
# one soft field of the valleys: thin lines by the narrow width, long hollows by the wide ones, never more than a shade over a broad hollow
_x_ = lambda c, a, b: np.clip((-c - a) / (b - a), 0, 1); _x = lambda k, a, b: np.clip((-cv[k] - a) / (b - a), 0, 1); _e = edges(sf); _hd = (sv[:, 2] > 1.44) & (np.abs(sv[:, 0]) < .10); soft = .42 * _x('40', .1, 3.6) ** .8 + .42 * _x('120', .2, 8.); soft = smooth(np.where(_hd, 1.25 * soft, soft)[:, None], _e, 24, .6)[:, 0]
line = np.maximum(_x('10', .10, .85), .95 * _x('40', .5, 2.6)); line = smooth(line[:, None], _e, 4, .6)[:, 0] * (1 - .45 * np.clip(_x('120', 5., 14.), 0, 1)); GV = 1 - np.exp(-1.25 * soft); GV = GV + (1 - GV) * K['line'] * line
# the back of the lips and the cheeks from inside: they were hidden behind closed lips and had been painted as skin
D = SAVE['Head']; q_ = np.array([0, -.100, 1.465]) - D['pos']; q_ /= np.linalg.norm(q_, axis=-1, keepdims=True) + 1e-9; mo = D['mn'].index('mouth'); li_ = (D['mat'] == D['mn'].index('skin')) & ((D['nor'] * q_).sum(-1) > .12) & (np.abs(D['pos'][..., 0]) < .054) & (D['pos'][..., 1] > -.137) & (D['pos'][..., 1] < -.03) & (np.abs(D['pos'][..., 2] - 1.468) < .042); old_ = li_[D['mat'] == D['mn'].index('skin')]; D['ti'], D['tw'] = D['ti'][~old_], D['tw'][~old_]; D['col'][li_] = np.median(D['col'][(D['mat'] == mo) & (D['fam'] == 'Head')], 0) * 1.3; D['mask'][li_] = 0; D['nb'][li_] = [0, 0, 1]; D['orm'][li_] = np.median(D['orm'][(D['mat'] == mo) & (D['fam'] == 'Head')], 0); D['mat'][li_] = mo; print('lining turned from skin to mouth', int((li_ & D['own0']).sum()))
sk = {w: D['mat'] == D['mn'].index('skin') for w, D in SAVE.items()}; own = {w: sk[w] & D['own0'] for w, D in SAVE.items()}; X = np.concatenate([D['pos'][own[w]][::9] for w, D in SAVE.items()]); FA = np.concatenate([D['fam'][own[w]][::9] for w, D in SAVE.items()]); fv = FA[cKDTree(X).query(sv, workers=8)[1]]
import hashlib, pickle; HS = hashlib.md5(json.dumps([K[k] for k in ('size', 'stretch', 'belly_stretch', 'vary', 'lone', 'lone_size', 'pack', 'even', 'taper', 'round', 'over')]).encode() + b'lining1' + (P / 'scripts/scales.py').read_bytes()).hexdigest()[:10]; CF = P / f'work/stage/look_{HS}.pkl'; VAL = {}; ALL = pickle.load(open(CF, 'rb')) if CF.exists() else {}
if ALL: Q = ALL['Q']
else: F = scales.field(sv, sf, fv, K); Q = scales.plates(F, K); ALL['Q'] = Q
def form(w, p, n, fa):
    tb, rg = K.get('strokes', 'full'), K.get('stroke_noise', 1.); f = P / f"work/stage/form_{w}_{hashlib.md5((P / 'scripts/muscles.py').read_bytes()).hexdigest()[:8]}_{tb}{rg:g}_{len(p)}.npy"
    if not f.exists(): np.save(f, np.stack([np.concatenate(x) for x in zip(*(muscles.forms(p[j:j + 400000], n[j:j + 400000], fa[j:j + 400000], tb, rg) for j in range(0, len(p), 400000)))]).astype('f4'))
    return np.load(f)
for w, D in SAVE.items():
    a, o = sk[w], own[w]; p, n, fa = D['pos'][o].astype(float), D['nor'][o].astype(float), D['fam'][o]; ti, tw = D['ti'][D['own0'][a]], D['tw'][D['own0'][a]]; at = lambda x: (x[sf[ti]] * tw).sum(1); c10, c40, c120, li = (at(cv[k]) for k in ('10', '40', '120', 'light')); far = (np.abs(p[:, 0]) > .096) & (fa == 'Head'); arrow = fa == 'TailArrow'
    li = np.where(arrow, 0, li)
    ALL.setdefault(w, None); ALL[w] = ALL[w] or scales.look(p, n, Q); E_, U, A, W, I, Cs, V = ALL[w]; MD, MM, MS, ML = form(w, p, n, fa); TN = Q['tone'] if not K.get('tone_even') else (Q['tone'] - Q['tone'][cKDTree(Q['p']).query(Q['p'], k=9, workers=8)[1]].mean(1)) * 1.05; by = lambda x: (np.bincount(I, x, len(Q['r'])) / np.maximum(np.bincount(I, minlength=len(Q['r'])), 1))[I]; MD, ML = ((1 - K.get('by_scale', .58)) * x + K.get('by_scale', .58) * by(x) for x in (MD, ML));      # a scale takes the shade as a whole: the lines run across the scales
    cal = muscles.calm(p); r = Q['r'][I]; k = Q['k'][I] * np.where(arrow, 0, 1)
    bone = D['pos'][(D['mat'] == D['mn'].index('bone')) & D['own0']][::5]; k = k * (.25 + .75 * ss(.003, .010, cKDTree(bone).query(p, distance_upper_bound=.012, workers=8)[0].clip(0, .012)))      # the gathered folds round horns and claws stay bare
    # muscle: dark in the valleys, by three widths; light on the crowns
    hd = np.where(fa == 'Head', ss(1.455, 1.485, p[:, 2]), 0); bd = np.isin(fa, ('Torso', 'Arm', 'Leg', 'Head')) * (1 - hd); G = at(GV); fine = (fa == 'Hand') | (fa == 'Foot') | (fa == 'TailA') | (fa == 'TailB')
    # only lines and edges: on the body the drawn grooves and the finest folds of the sculpt; no wide hollows (they were the dark splotches)
    thin = np.clip(_x_(c10, .12, .9), 0, 1) * (1 - cal); G = np.where(fine, .75 * np.maximum(G * .5, thin), G * hd * K['face_hollow'] + bd * np.maximum(MD, K.get('thin', .35) * thin))
    ao = np.clip(D['ao'][o], 0, 1); ao = ao + (1 - ao) * .85 * cal; dk = 1 - (1 - (K['valley'] + (K['groove_dark'] - K['valley']) * bd) * G) * (1 - .45 * K['ao'] * (1 - .6 * bd) * (1 - ao)); dk = np.minimum(dk, .86 + .14 * hd); crown = np.clip(li, 0, 1) * (1 - G); bl = belly(p, n, D['pn'][o]); sh = (1 - dk) * (1 + K['ridge'] * (1 - .5 * bd) * crown - K.get('hollow', .16) * np.clip(-li, 0, 1)); sh = sh * (1 - bd + bd * (K['form'][0] + (K['form'][1] - K['form'][0]) * MM + K['lit'] * ML) * (1 + .10 * n[:, 2]))
    if w == 'Head': sh = sh * face_paint(p, n, fa)
    if K.get('bulge'): bu = muscles.bulge(p, fa); sh = sh * (1 + np.where(bu > 0, K['bulge'][0], K['bulge'][1]) * bu)
    sh = sh * (1 + K.get('low_light', 0) * np.isin(fa, ('Head', 'Torso')) * ss(1.525, 1.500, p[:, 2]) * ss(1.385, 1.415, p[:, 2]) * ss(.11, .09, np.abs(p[:, 0])) * (1 - far))      # lower face and neck a step lighter
    if far.any(): sh[far] *= ear(p[far], n[far])[1] ** 1.3
    # plate: dark gap, lit crown and free end, root in the shade of the plate before it, own tone, clouds of darker and lighter plates
    gap = K['gap'] * r * (1 + .5 * G); e = E_ + r * .04 * noise(p, 2.0); g = 1 - ss(-.25, 1., e / np.maximum(gap * 2, .0004)); cs = Cs + r * .04 * noise(p, 2.0); gb = np.exp(-np.maximum(cs, 0) / (K['shade'] * np.minimum(r, K.get('shade_cap', 1.)))); g = np.where(V > .5, .9 * gb, g); da = K['dark'] + (K['head_dark'] - K['dark']) * hd; face = ss(0, 1, 1 - U); f = 1 + K['crown'] * (face - .45) * 1.6 + K['tone'] * TN[I] + K['patch'] * noise(Q['p'], 46)[I] - K['root'] * ss(-.1, -1., A) * (1 - face) + .5 * K['root'] * ss(.15, .8, A) * ss(.0, .5, e / r); f = np.where(V > .5, 1 + K['tone'] * TN[I] + K['patch'] * noise(Q['p'], 46)[I] + K['slope'] * np.clip(A, -.6, 1) + K['lip'] * np.exp(-np.maximum(e, 0) / (.16 * r)) * ss(-.1, .6, A), f); pl = (1 + k * (f - 1)) * (1 - da * k * g); pl = pl * (1 + .035 * noise(p, 1.3))
    old = D['col'][o] @ L; rel = np.where(arrow, .62 * (old / np.maximum(np.median(old[arrow]) if arrow.any() else 1, .02)).clip(.7, 1.3), np.clip(old / np.maximum(np.median(old), .02), .3, 2.) ** (K['old'] + (K.get('old_head', K['old']) - K['old']) * hd * (1 - (1 - K.get('old_low', 1.)) * ss(1.535, 1.515, p[:, 2])) + (K.get('old_fine', K['old']) - K['old']) * fine)); val = K['mid'] * rel * sh * pl; VAL[w] = (o, val, g, k, G)
    D['mask'][..., 2][o] *= np.where((fa == 'Torso') & (n[:, 1] > -.05), 0, np.where(np.isin(fa, ('Arm', 'Leg', 'TailA', 'TailB')), .1, np.where((fa == 'Head') & ~far, .3, 1)))
    be = (fa == 'Torso') & (p[:, 2] < 1.195) & (n[:, 1] < 0); be = np.where(be, ss(.092, .030, np.abs(Q['p'][I][:, 0]) + .020 * noise(Q['p'], 30)[I] + .008 * Q['tone'][I]), 1); D['mask'][..., 2][o] *= be      # the pale of the belly runs out scale by scale
    pa = D['mask'][..., 2][o] * (1 - .45 * g * k * (1 - .4 * bl)); gy = D['mask'][..., 1][o] * be; gy = gy * np.where(((fa == 'Torso') & (n[:, 1] > -.1)) | ((fa == 'Head') & ~far), .15, np.where(np.isin(fa, ('Hand', 'Foot')), K['hand_grey'], np.where(np.isin(fa, ('TailA', 'TailB')), .15, 1))); gy = np.where(arrow | (fa == 'TailB'), gy, ss(.45, 1., gy) if True else gy) * (1 - pa); D['mask'][o] = np.c_[1 - pa - gy, gy, pa, 0 * pa]
    md_ = np.median(old); oldp = md_ + (old - md_) * K.get('old_pale', 1.); ramp = lambda v, c: (lambda c, x: np.stack([np.interp(v, x, c[:, j]) for j in range(3)], -1))(np.array(c) / 255, (np.array(c) / 255) @ L); val = val * (1 - K['hand_dark'] * gy); C = [ramp(val, K['ramps'][q]) for q in ('green', 'grey')]; pv = np.clip(oldp * .5 + K['pale'][0] + (K['pale'][1] - K['pale'][0]) * bl, 0, 1) * np.clip(sh, 0, 1.15) * (1 + (pl - 1) * (.75 + .2 * bl)); pale = pv[:, None] * np.array([1.0, .985, .95]) * np.array([.97, .98, 1.02]) ** bl[:, None]; D['col'][o] = C[0] * (1 - pa - gy)[:, None] + C[1] * gy[:, None] + pale * pa[:, None]
    # relief: domed plates that rise to their free end, a step down into the gap; the muscles of the bake a little stronger
    D['nb'][..., :2][o] *= (np.where(far, 1, K['muscle']) * (1 - .75 * cal))[:, None]; bv = ss(0, 1, e / (K['bevel'] * r)); h = r * k * (K['bevel'] * .55 * bv + K['dome'] * .5 * (1 - U ** 2) * bv + K['tilt'] * A * bv + .05 * (Q['tilt'][I, 0] * A + Q['tilt'][I, 1] * W) * bv); h = np.where(V > .5, r * k * (K['step'] * .5 * (np.clip(A, -1, 1) + 1) * ss(-.02, .10, e / r) + .04 * (Q['tilt'][I, 0] * A + Q['tilt'][I, 1] * W)), h) - K['groove'] / 1000 * bd * MS; H = np.zeros((N, N), 'f4'); H[o] = h; near = tuple(ndimage.distance_transform_edt(~o, return_distances=False, return_indices=True)); H = H[near]; detail.bump(D, H, K['relief']); D['nb'][~o & a] = D['nb'][near][~o & a]
    rr = K['rough'][0] + (K['rough'][1] - K['rough'][0]) * np.maximum(g * k, .6 * G) + .04 * Q['tone'][I] * k + .03 * noise(p, 6); D['orm'][o] = np.c_[K['spec'] * (1 - .7 * g * k) * (1 - .9 * np.clip(1.3 * G, 0, 1)) * np.clip(.25 + 1.5 * sh, .15, 1), np.clip(rr, .2, 1), 0 * rr]
    for x in ('col', 'orm', 'mask'): D[x][~o & a] = D[x][near][~o & a]
    D['nb'] /= np.maximum(np.linalg.norm(D['nb'], axis=2, keepdims=True), 1e-6); print(w, 'value p5 25 50 75 95', np.percentile(val, [5, 25, 50, 75, 95]).round(3), 'groove share', round(float((G > .5).mean()), 3))
CF.exists() or pickle.dump(ALL, open(CF, 'wb'))
detail.level_cuts(SAVE, np.load(P / 'work/stage/cuts.npy'), {'reach': K.get('cut_reach', .0018), 'mean': .0009}); detail.eyes(SAVE['Head'], T, L)
for which, stem, S in (('Body', 'gog', 2048), ('Head', 'gog_head', K.get('head_px', 1024))):
    D = SAVE[which]; own0, mat, mn, col, nb, orm, mask, emit = [D[k] for k in ('own0', 'mat', 'mn', 'col', 'nb', 'orm', 'mask', 'emit')]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6); cov = coverage(D['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    sk_ = mask[..., :3].sum(2) > .5; pa_ = mask[..., 2].copy(); mask[..., 1] = np.where(sk_, mask[..., 1] / np.maximum(1 - pa_, 1e-3), 0); mask[..., 0] = sk_      # the shader lays the regions over one another in the order R, G, B
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png'); save(orm, f'{stem}_orm.png', S // 2); save(mask, f'{stem}_region_mask.png', S // 2); which == 'Head' and save(emit, f'{stem}_emissive.png', 512)
# tiers: palettes b and c are palette a turned on the colour wheel by one angle each (palfit.py)
TI = ('gog_a', 'gog_b', 'gog_c'); TURN = {k: x / 360 for k, x in K['turn'].items()}; ramps = {v: [] for v in TI}
def turned(c, a): return np.array([colorsys.hsv_to_rgb((h + a) % 1, s_, v_) for h, s_, v_ in (colorsys.rgb_to_hsv(*x) for x in c)])
B = np.array([[14, 13, 17], [48, 44, 54], [100, 98, 109], [150, 149, 156], [210, 209, 201], [246, 246, 240]]) / 255
for r, c in (('green', np.array(K['ramps']['green']) / 255), ('grey', np.array(K['ramps']['grey']) / 255), ('pale', B)):
    l = luminance(c); x = np.linspace(l[0], l[-1], 16); m = np.stack([np.interp(x, l, c[:, j]) for j in range(3)], -1); ll = luminance(m)
    for v in TI: t = m if r == 'pale' else turned(m, TURN[v]); t = np.array(t) ** 1.; q = srgb_to_linear(np.clip(t, 0, 1)); q = q * (K.get('tier', {}).get(v, 1.)); ramps[v].append(dict(range=[round(float(x[0]), 6), round(float(x[-1]), 6)], colors=np.round(np.clip(q, 0, 1), 6).tolist()))
json.dump(dict(variants=list(TI), materials=[dict(base='Gog', prefix='Gog', mask='gog_region_mask.png', ramps=ramps), dict(base='GogHead', prefix='GogHead', mask='gog_head_region_mask.png', ramps=ramps)]), open(OUT / 'ramps.json', 'w')); print('SKIN LAID', OUT)
