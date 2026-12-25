"""Paint, step 4: compose.py -> work/maps/ (m456_*.png body 2K, m456_head_*.png 1K, ramps.json). Settings in tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result.
Regions for the tiers: crest, belly scales, and the coloured sheen that the sprite's steel and mail show in their shadows (green, blue, crimson); its mask is soft and its ramp is the steel's own brightness in the tier's tone."""
import json, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster, sets, silver
P = Path(__file__).resolve().parents[1]; WD = P / os.environ.get('WORKDIR', 'work'); sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = P / os.environ['MAPS'] if os.environ.get('MAPS') else WD / 'maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); rig = np.load(WD / 'frozen/rig.npz'); names = sets.NAMES; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); N = 2048; G = ndimage.gaussian_filter
def noise3(p, mm, seed):
    """smooth noise in space, cells of mm millimetres, about -1..1"""
    r = G(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p / (mm / 1000)).T % 64, order=1, mode='grid-wrap'), -1.2, 1.2)
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space and not in the picture: chart borders stay invisible"""
    lo = pos[m].min(0) - .03; h = .005; sh = np.ceil((pos[m].max(0) + .03 - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
TONE = np.array(T['skin']['target']) / 255
def eyes(col, pos, part, orm):
    """round iris whatever the mesh's rim does: dull white, fibres, soft dark limbal ring, pupil, one small light"""
    E = T['eye']; V, F, fm = rig['v'], rig['f'], np.array([str(x) for x in rig['mat']])
    for s in 'LR':
        i = names.index('Eye.' + s); k = rig['part'][F[:, 0]] == i; pu, ir = (V[np.unique(F[k & (fm == m)])] for m in ('pupil', 'iris')); c = (pu.min(0) + pu.max(0)) / 2; m = part == i; X = pos[m] - c; r = np.hypot(X[:, 0], X[:, 2]); a = np.arctan2(X[:, 2], X[:, 0]); ri = np.percentile(np.hypot(*(ir - c)[:, [0, 2]].T), 97); rp = np.percentile(np.hypot(*(pu - c)[:, [0, 2]].T), 90)
        fib = .86 + .10 * np.sin(a * 23 + 3 * np.sin(a * 5)) + .09 * np.sin(a * 41 + 1.3) + .22 * ss(rp * 1.0, rp * 1.7, r) * (1 - ss(ri * .75, ri, r)); white, iris, ring = (np.array(E[x]) / 255 for x in ('white', 'iris', 'ring')); up = ss(-.0005, .0032, X[:, 2])
        q = iris[None] * fib[:, None] * (1 - .30 * up)[:, None]; t = (ss(.72 * ri, .95 * ri, r) * .85)[:, None]; q = q * (1 - t) + ring * t; w = white[None] * (1 - E['lid_shade'] * up - .25 * ss(.0085, .0125, np.abs(X[:, 0])))[:, None]; t = ss(ri * .90, ri * 1.12, r)[:, None]; q = q * (1 - t) + w * t; t = (1 - ss(rp * .82, rp * 1.12, r))[:, None]; q = q * (1 - t) + np.array([.035, .028, .025]) * t
        h = np.exp(-((X[:, 0] + .36 * ri) ** 2 + (X[:, 2] - .38 * ri) ** 2) / (.17 * ri) ** 2)[:, None] * E['light']; col[m] = q * (1 - h) + np.array([.86, .86, .88]) * h; print('eye', s, 'iris mm', round(ri * 1000, 2), 'pupil', round(rp * 1000, 2))
SHEEN = ('plate1', 'legsteel', 'mail'); REG = {}
def sides(X, Nn, cuirass):
    """what the sprite's light does to the steel: (how far a texel is turned to the light, how far to the coloured side). Seen from the front the light comes from the left and above, the tier's colour lies on the right; from behind the same."""
    y = -Nn[:, 1] / np.maximum(np.hypot(Nn[:, 0], Nn[:, 1]), .15); fr = np.tanh(2.2 * y); lit = -.55 * Nn[:, 0] * fr + .62 * np.abs(Nn[:, 1]) + .40 * Nn[:, 2]; tone = .75 * Nn[:, 0] * fr - .15 * Nn[:, 2]; return lit, tone + np.where(cuirass, .55 * np.tanh((X[:, 0] - .010) / .045) * fr, 0)
def steel(col, pos, nor, own, fam, ao, m):
    """polished silver (silver.py): light and sheen laid out in space, the painting's fine marks on top, the sprite's slightly warm grey (measured on its three palettes)"""
    K = T['silver']; X, Nn, o = pos[m], nor[m], own[m]; l = col[m] @ L; b = np.maximum(wide3(col, m, m & own, pos, .010) @ L, .03); t, w, line, M, hol = silver.silver(X, Nn, fam[m], o, ao[m], noise3, K); new = silver.painted(t, line, ao[m], np.clip(l / b, .6, 1.5), hol, K); w = w * (.15 + .85 * silver.ss(*(v / 255 for v in K['tint_from']), silver.soft(X, new[:, None], o, .008)[:, 0]))      # no tint on dark steel
    return grey(new) * new[:, None], w, line, hol
def grey(t): return np.stack([np.interp(np.interp(t, [0, .18, .31, .63, 1], range(5)), range(5), [h_[c] for h_ in T['silver']['hue']]) for c in range(3)], -1)
for which, stem, S in (('Body', 'm456', 2048), ('Head', 'm456_head', 1024)):
    if os.environ.get('ONLY', which) != which: continue
    q = np.load(WD / f'frozen/geo_{which}.npz'); R = raster.load(which, N); part, pos, nor = R['part'], R['pos'], R['nor']; own = part >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, nor = part[near], pos[near], nor[near]; z = np.load(WD / f'repaint/paint_{which}.npz'); col, h, mat, lin = z['col'].copy(), z['h'].copy(), z['mat'][near], z['lin'][near]; mn = [str(x) for x in np.load(WD / f'{which}_mat.npz')['names']]
    ao = np.asarray(Image.open(WD / f'{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; pn = np.array(names)[part]; fam = np.array([n.split('.')[0] for n in names])[part]; is_ = lambda *n: np.isin(mat, [mn.index(x) for x in n if x in mn]); web = (q['mat'].astype(str) == 'web')[R['face'][near]]; lin = lin | web
    orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4')
    if which == 'Head':                                    # broad patches of another tone are evened out; pores, veins stay; then the middle tone goes to the target
        m = own & (pn == 'Skin') & is_('skin') & ~lin; lum = col @ L; k = m & (lum > .6 * np.median(lum[m])) & (pos[..., 2] > 1.47) & (nor[..., 1] < .2); b = wide3(col, m, k, pos, .018); md = np.median(col[k], 0); f = (md / np.maximum(b, .05)) ** T['skin']['even']; col[m] *= np.clip(f, .7, 1.5); col[own & (pn == 'Skin')] *= TONE / np.median(col[k], 0); print('Skin median before', (md * 255).round())
    for i, n in enumerate(mn):
        m = (mat == i) & ~lin
        if not (m & own).any() or n in ('pupil', 'iris', 'eye'): continue
        t = {**T['mats']['default'], **T['mats'].get(n, {})}; grp = [(m, t.get('target'))]
        if n in T['families']: grp = [(m & (fam == f), T['families'][n].get(f, t.get('target'))) for f in np.unique(fam[m & own])]
        for g, target in grp:
            if not (g & own).any(): continue
            if t.get('even'):                              # one tone over the views, evened out in space
                k = g & own; b = wide3(col, g, k, pos, .03); md = np.median(col[k], 0); col[g] *= np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7)
            c = col[g]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); c = c * ((np.array(target) / 255 / np.maximum(np.median(c[own[g]], 0), .02)) if target else 1.); lum = c @ L; mid = np.median(lum)
            up = lum > mid; new = np.where(up, mid + (lum - mid) * t.get('high', t['contrast']), mid * (np.maximum(lum, 1e-4) / mid) ** t['contrast']); new = np.where(new > .84, .84 + (new - .84) * .35, new); c = c * (new / np.maximum(lum, 1e-4))[:, None]
            if n in ('plate1', 'legsteel'): w_ = ss(.55, .85, new)[:, None]; c = c * (1 - w_) + new[:, None] * np.array([1., 1.005, 1.02]) * w_      # the sheen is white, whatever the painting did
            if t.get('hue'):                                   # colour picked up from a neighbour of another material: back to the metal's own hue
                tint = np.array(target) / (np.array(target) @ L); l_ = c @ L; w_ = np.clip(t['hue'] + ss(.12, .35, np.abs(c / np.maximum(l_, .02)[:, None] - tint).max(1)), 0, 1)[:, None]; c = c * (1 - w_) + l_[:, None] * tint * w_
            if t.get('mottle'): am, sc = t['mottle']; c = c * (1 + am * .6 * noise3(pos[g], sc, 11) + am * .6 * noise3(pos[g], sc * .4, 12))[:, None]
            col[g] = c * (1 - t['ao'] * (1 - ao[g]))[:, None]
        orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m], .12, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    if which == 'Body':                                    # the dome behind the prongs: no view sees it whole, the pieces have another sheen: one soft steel there
        d_ = pn == 'Dome'; pr = pos[own & (pn == 'Prongs')]; b = wide3(col, d_, d_ & own, pos, .013); X = pos[d_]; w_ = (ss(pr[:, 2].max() + .022, pr[:, 2].max() + .004, X[:, 2]) * ss(.130, .085, X[:, 1] - pr[:, 1].min()))[:, None]; col[d_] = col[d_] * (1 - w_) + b * (1 + .10 * noise3(X, 5, 21)[:, None]) * w_; h[d_] *= 1 - w_[:, 0]; print('dome behind the prongs', round(float((w_ > .5).mean()), 2))
    g3 = G(np.random.default_rng(3).normal(size=(N, N)), 1.2).astype('f4'); col[lin] = (np.array([.105, .100, .100]) * (1 + .5 * g3[lin])[:, None]) * (.45 + .55 * ao[lin])[:, None]; orm[lin] = [.03, .95, 0]; relief[lin] = 0
    if which == 'Body':                                    # knee guards: a dark field inside the gold rim, a light edge on the step, the middle lighter
        Kn = T['knee']
        for s in 'LR':
            i = names.index('Knee.' + s); vv = rig['v'][rig['part'] == i]; lp = vv[[0, 1, 2, 3, 4, 9, 14, 19, 24, 25, 20, 15, 10, 5, 0]]; e_ = np.concatenate([lp[a_] + (lp[a_ + 1] - lp[a_]) * np.linspace(0, 1, 40)[:, None] for a_ in range(14)]); m = (part == i) & is_('bronze') & ~lin
            from scipy.spatial import cKDTree; d = cKDTree(e_).query(pos[m])[0]; e0, e1 = Kn['edge']; k_ = Kn['field'] + (Kn['mid'] - Kn['field']) * ss(e0, e1 + .002, d); k_ *= 1 - Kn['fall'] * ss(-.35, .9, (vv[:, 2].mean() - pos[m][:, 2]) / .09); ed = ss(e0 - .0008, e0 + .0004, d) * ss(e1 + .0010, e1 - .0004, d); c = col[m] * k_[:, None]; col[m] = c * (1 - ed[:, None]) + np.array(Kn['light']) / 255 * ed[:, None]; print('knee guard', s, 'reaches', round(float(d.max()) * 1000), 'mm from the rim')
    if web.any():                                          # the fill of the closed fist: a piece of the back of the hand's own mail, rings and all, in shade
        from scipy.spatial import cKDTree; k = own & (fam == 'Hand') & is_('mail') & ~lin; good = ndimage.binary_erosion(k, iterations=1)
        lab_, nl = ndimage.label(web)
        for a_ in range(1, nl + 1):
            yy, xx = np.where(lab_ == a_); hh_, ww_ = yy.max() - yy.min() + 1, xx.max() - xx.min() + 1; free = ndimage.minimum_filter(good, size=(hh_ | 1, ww_ | 1)); assert free.any(), 'no piece of mail as large as the fill'; yc, xc = np.argwhere(free)[len(np.argwhere(free)) // 2]; ys_, xs_ = yy - yy.min() + yc - hh_ // 2, xx - xx.min() + xc - ww_ // 2; col[yy, xx] = col[ys_, xs_] * T['web']; h[yy, xx] = h[ys_, xs_]; orm[yy, xx] = orm[ys_, xs_]; relief[yy, xx] = 2.4
        print('fist fill, texels', int(web.sum()), 'pieces', nl)
    if which == 'Head':
        e = np.char.startswith(pn, 'Eye'); eyes(col, pos, part, orm); orm[e] = [T['mats']['eye']['spec'], T['mats']['eye']['rough'], 0]; relief[e] = 0; no = (pn == 'Skin') & is_('pupil'); col[no] = np.array([.085, .040, .032]); orm[no] = [.02, .95, 0]
    else:
        st, ml_ = is_(*SHEEN) & ~lin, is_('mail') & ~lin; H = T['sheen']; w = np.zeros((N, N), 'f4'); X, Nn = pos[st], nor[st]; f_ = sides(X, Nn, fam[st] == 'Cuirass')[1] + H['noise'] * noise3(X, H['cell'], 31); fo = own[st]; ff_ = fam[st]
        for n in np.unique(ff_): kk = ff_ == n; hi = np.percentile(f_[kk & fo], 100 * (1 - H['share'].get(n, H['share']['default']))); q_ = np.zeros(len(f_)); q_[kk] = ss(hi - H['soft'] / 2, hi + H['soft'] / 2, f_[kk]) * H['max']; w[st] += q_      # large patches on the side away from the light, a fixed share of every piece
        pl = is_('plate1', 'legsteel') & ~lin; col[pl], ws, line, hol = steel(col, pos, nor, own, fam, ao, pl); w[pl] = 0; wp = np.zeros((N, N), 'f4'); wp[pl] = ws; only = lambda v, k: G(v * k, 1.5) / np.maximum(G(k.astype('f4'), 1.5), 1e-3) * k      # each metal blurs only with itself
        orm[pl, 1] = np.clip(orm[pl, 1] + .25 * line, 0, 1); lum = col @ L
        for r, (n, wt) in enumerate((('crest', is_('crest') & ~lin), ('scale', is_('scale') & ~lin), ('sheen', only(w, ml_)), ('steel', only(wp, pl)))):
            mask[..., r] = wt if n in ('sheen', 'steel') else G(wt.astype('f4'), .6); k = own & (mask[..., r] > (.3 if n in ('sheen', 'steel') else .9)); c = np.clip(col[k], 0, 1); REG[n] = (luminance(c), c)
        print('sheen covers', round(float((mask[..., 2][own & st] > .3).mean()), 2)); near2 = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); mask = mask[near2]
    nb = np.asarray(Image.open(WD / f'{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; nb[lin] = [0, 0, 1]; ml = is_('mail') & ~lin; nb[ml, :2] *= T['mail_bake']; bad = np.linalg.norm(nb, axis=2) < .5; nb[bad] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Body':                                    # seams are cut in; the baked folds in the hollow of the knee go, they showed as ripples
        nb[pl, :2] *= (1 - np.clip(1.15 * hol, 0, 1))[:, None]; e_ = np.zeros((N, N), 'f4'); e_[pl] = -line; g_ = np.stack([-ndimage.sobel(e_, 1), ndimage.sobel(e_, 0)], -1) / 8; nb[pl, :2] += T['silver']['cut'] * g_[pl]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[np.char.startswith(pn, 'Eye')] = [0, 0, 1]
    print(which, 'empty normals', int((bad & own).sum())); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', 1024); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512)
    if which == 'Body': save(mask, f'{stem}_region_mask.png', 1024); save(col, 'm456_far_basecolor.png'); save(mask, 'm456_far_region_mask.png', 1024)
    for i, n in enumerate(mn):
        m = (mat == i) & own & ~lin
        if m.any(): c = col[m]; mx = c.max(1); l_ = c @ L; print(f'{which} {n:8s} luma {l_.mean():.3f} sd {l_.std():.3f} p5 {np.percentile(l_, 5):.2f} p95 {np.percentile(l_, 95):.2f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
TI = ('dragon_hunter_a', 'dragon_hunter_b', 'dragon_hunter_c'); ramps = {v: {} for v in TI}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for r, (lum, c) in REG.items():
    lo, hi, med = T['regions'][r]['fixed'] if 'fixed' in T['regions'].get(r, {}) else (*np.percentile(lum, [.5, 99.5]), np.median(lum)); x = np.linspace(lo, hi, 16)
    for v in TI:
        if r == 'steel':                                   # the paint's own brightness, its colour that of the sprite's sheen at that brightness
            tt = np.linspace(.02, 1, 400); g_ = grey(tt); base, tint = (srgb_to_linear(np.clip(q * tt[:, None], 0, 1)) for q in (g_, silver.sheen(tt, v[-1], T['silver'], g_))); o = np.stack([np.interp(x, base @ L, tint[:, c]) for c in range(3)], 1); ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist()); continue
        t = T['regions'][r]; mid = srgb_to_linear(np.array(t[v]) / 255.)
        if r == 'sheen': tone = mid / (mid @ L); f = (1 - np.clip((x / med - t['white'][0]) / t['white'][1], 0, t['white'][2]))[:, None]; o = x[:, None] * (1 + (tone - 1) * f) * t['gain']      # the steel's own brightness in the tier's tone, white again at the top
        else: rel = np.maximum(x / med, 1e-3) ** t['g']; o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; o = np.where(o > .8, .8 + (o - .8) * .3, o)
        ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())
    print(r, 'range', round(float(lo), 4), round(float(hi), 4), 'median', round(float(med), 4), {v: (enc(np.array([np.interp(med, x, np.array(ramps[v][r]['colors'])[:, j]) for j in range(3)])) * 255).round().tolist() for v in TI})
if REG: json.dump(dict(variants=list(TI), materials=[dict(base='M456', prefix='M456', mask='m456_region_mask.png', ramps={v: [ramps[v][r] for r in REG] for v in TI})]), open(OUT / 'ramps.json', 'w'))
