"""Paint, step 7: compose.py [set ...] -> work/maps/: m628_* (body 2K), m628_head_* (1K), m628_bow_* (1K), each basecolor, normal, orm (R specular, G roughness, B metal); region mask and ramps.json of the
breeches. Settings in tune.json; always starts from work/repaint/paint_<set>.npz. Every material keeps its own grade and roughness; rust on the mail and blood on the coat are told from it by their colour and get their own."""
import json, sys
import numpy as np
from PIL import Image
from scipy import ndimage
import raster, sets, last, tongue, holes
P, WD = sets.P, sets.WD; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = WD / 'maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); HO = T['holes']; N = 2048; L = np.array([.2126, .7152, .0722]); G = ndimage.gaussian_filter
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); STEM = dict(Body='m628', Head='m628_head', Bow='m628_bow')
def red(c): return ss(.40, .60, (c[..., 0] - c[..., 1]) / np.maximum(c[..., 0], .03)) * ss(.06, .14, c[..., 0])      # blood and dried flesh
def brown(c): return ss(.20, .42, (c[..., 0] - c[..., 2]) / np.maximum(c[..., 0], .03))
for which in sys.argv[1:] or list(sets.SIZE):
    S, stem = sets.SIZE[which], STEM[which]; q = np.load(WD / f'frozen/geo_{which}.npz'); R = raster.load(which, N); own = R['part'] >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); z = np.load(WD / f'repaint/paint_{which}.npz')
    names = np.array(sets.names()).astype('U24'); pn = names[R['part'][near]]; mat = sets.mats(q)[R['face'][near]]; lin = q['lin'][R['face'][near]]; col = z['col'].astype('f8'); h = z['h'].copy(); which == 'Body' and tongue.fix(col, h, R['pos'], pn == 'Breeches.L', own); size = lambda a, f: np.asarray(a.resize((N, N), Image.LANCZOS), 'f4') / f
    ao = size(Image.open(WD / f'{which}_ao.png').convert('L'), 255); nb = size(Image.open(WD / f'{which}_normal.png').convert('RGB'), 127.5) - 1; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Body': r_0 = np.load(WD / 'frozen_before_panel/rig.npz', allow_pickle=True); ao = ao.copy(); tongue.shade(ao, R['pos'], pn, own, r_0['v'], r_0['f'], np.array([str(x) for x in r_0['parts']])[r_0['part']]); tongue.band_shadow(ao, R['pos'], pn, own); ao = np.where(own, ao, ao[near])
    ds = lambda a, ax: ndimage.sobel(G(a, 1.2), ax) / 8; k = ds(nb[..., 0], 1) - ds(nb[..., 1], 0); k[~ndimage.binary_erosion(own, iterations=3)] = 0; cav, wear = ss(.008, .06, -k), ss(.008, .06, k)      # hollow and raised places of the detailed model
    if which == 'Bow': thin = np.char.startswith(pn, 'Bow.Arrow') | np.char.startswith(pn, 'Bow.Spare'); ao = np.where(thin, .80 + .20 * ao, ao)      # one finger thick and moving: no baked shade
    orm = np.zeros((N, N, 3)); relief = np.zeros((N, N)); mask = np.zeros((N, N)); blood = np.zeros((N, N))
    for i, n in enumerate(sets.MATS):
        m = (mat == i) & ~lin
        if not (m & own).any() or n in ('dark', 'lining', 'string'): continue
        t = T['mats'][n]; raw = col.copy(); r_ = red(raw) * (n == 'coat')
        b_ = brown(raw) * (1 - r_) * (n == 'mail')
        for fam in [None] + [f for f in list(T['families']) + list(T['family_gain']) if np.char.startswith(pn[m & own], f).any()]:
            fm = np.char.startswith(pn, fam) if fam else ~np.any([np.char.startswith(pn, f) for f in list(T['families']) + list(T['family_gain'])], 0); g = m & fm
            if not (g & own).any(): continue
            clean = g & own & (r_ < .3) & (ao > .6) & (z['best'] > .35) & (b_ < .4); clean = clean if clean.sum() > 300 else g & own & (ao > .3); c = raw[g]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); med = np.maximum(np.median(raw[clean], 0), .02); mm = med @ L; med = mm + t['sat'] * (med - mm)
            tg = np.array(T['families'].get(fam, t['target'])) / 255; tg = med * np.array(t['gain']) * T['family_gain'].get(fam, 1) if 'gain' in t else tg * T['family_gain'].get(fam, 1); c = c * (tg / med); lum = np.maximum(c @ L, 1e-4); mid = tg @ L; new = mid * (lum / mid) ** t['contrast']; new = np.where(new > .80, .80 + (new - .80) * .4, new); col[g] = c * (new / lum)[:, None]
        rough = np.full(m.sum(), t['rough']); spec = np.full(m.sum(), t['spec']); metal = np.full(m.sum(), t['metal']); w = r_[m]; c = col[m]
        if n == 'mail': b = b_[m]; rough += (T['rust']['rough'] - rough) * b; spec += (T['rust']['spec'] - spec) * b; metal += (T['rust']['metal'] - metal) * b; c = c * (1 + (np.array(T['rust']['tone']) - 1) * b[:, None]); u_ = 1 - ss(.02, .30, z['best'][m]); c = c * (1 - .55 * u_)[:, None]      # edges no picture saw are the thin rims: never brighter than the rings
        if n == 'coat':                                      # blood: one tone everywhere, the painting's light and dark kept
            K = T['blood']; s = w > .7
            if s.sum() > 200: med = np.median(raw[m][s], 0); d = raw[m] * (np.array(K['target']) / 255 / np.maximum(med, .02)); c = c * (1 - w[:, None]) + (d * (1 - K['keep']) + c * K['keep']) * w[:, None]
            rough += (K['rough'] - rough) * w; spec += (K['spec'] - spec) * w; metal *= 1 - w
        a = ao[m]; dirt = t['cav'] * cav[m]; c = c * ((1 - t['ao'] * (1 - a)) * (1 - .55 * dirt))[:, None]; c = c + t['wear'] * (wear[m] * (1 - w) * a)[:, None] * (np.minimum(c * 1.7, .82) - c); col[m] = c
        if n in ('steel', 'steeldark', 'plate', 'point', 'brass', 'mail'): metal *= 1 - .6 * dirt; rough += .25 * dirt - .08 * wear[m] * t['wear']
        orm[m] = np.c_[spec * (.35 + .65 * a), np.clip(rough - .30 * h[m], .22, 1), np.clip(metal, 0, 1)]; relief[m] = t['relief']
        if n == 'cloth': mask[m] = 1 - w
        cl = own & m; q_ = col[cl]; l_ = q_ @ L; print(f"{which} {n:8s} luma {l_.mean():.3f} sd {l_.std():.3f} p5 {np.percentile(l_, 5):.2f} p95 {np.percentile(l_, 95):.2f} median {(np.median(q_, 0) * 255).round().astype(int).tolist()} red {w[own[m]].mean():.2f} rust {b_[m][own[m]].mean():.2f} metal {metal.mean():.2f} rough {rough.mean():.2f}")
    st_ = (mat == sets.MATS.index('string')) & ~lin
    if st_.any():                                          # the bow strings: twisted cord, two strands, in the string's own length
        X = R['pos'][near][st_]; c0 = np.stack([np.interp(X[:, 2], *zip(*[(z_, X[np.abs(X[:, 2] - z_) < .03, k_].mean()) for z_ in np.linspace(X[:, 2].min() + .02, X[:, 2].max() - .02, 40)])) for k_ in (0, 1)], 1); an = np.arctan2(X[:, 0] - c0[:, 0], X[:, 1] - c0[:, 1]); tw_ = .5 + .5 * np.sin(2 * an + X[:, 2] * 2 * np.pi / .008); col[st_] = np.array(T['string']) / 255 * (.80 + .30 * tw_)[:, None]; orm[st_] = np.c_[.10 + 0 * tw_, .85 + 0 * tw_, 0 * tw_]; h[st_] = (tw_ - .5) * .5; relief[st_] = 1.5
    if which == 'Head': sk = np.char.startswith(pn, 'Skull') | np.char.startswith(pn, 'Jaw'); a0, a1, lo = T['skull_dark']; col[sk] = holes.skull(HO, col, ao, sk, R['nor'][near]); orm[sk, 0] *= ss(a0, a1, ao[sk])      # sockets, nose and mouth: dark brown in the depth
    X_ = R['pos'][near]
    if which == 'Body':                                   # panel 3: 16 the shoe under the old strap carried that strap's shade and relief; 14 the inner sides of the forearm bones a little darker near the wrist, the outer edges lighter
        m = (pn == 'Shoe.R') * ss(.078, .092, X_[..., 2]); nb = nb * (1 - m[..., None]) + np.array([0, 0, 1.]) * m[..., None]; orm[..., 1] += (np.maximum(orm[..., 1], .62) - orm[..., 1]) * m
        g_ = np.load(WD / 'frozen/rig.npz', allow_pickle=True); jn = [str(x) for x in g_['names']]; a_, b_ = g_['pos'][jn.index('B_L_Forearm')], g_['pos'][jn.index('B_L_Hand')]; ax = (b_ - a_) / np.linalg.norm(b_ - a_); part_ = np.array([str(x) for x in g_['parts']])[g_['part']]; cen = {n_: g_['v'][np.unique(g_['f'][part_ == n_])] for n_ in ('Bone.radius.L', 'Bone.ulna.L')}; d_ = cen['Bone.radius.L'].mean(0) - cen['Bone.ulna.L'].mean(0); d_ -= ax * (d_ @ ax); d_ /= np.linalg.norm(d_)
        for n_, k_ in (('Bone.radius.L', 1), ('Bone.ulna.L', -1)):
            q_ = cen[n_]; s0, h0 = (q_ - a_) @ ax / np.linalg.norm(b_ - a_), q_ @ d_ * k_; m = pn == n_; s1, h1 = (X_[m] - a_) @ ax / np.linalg.norm(b_ - a_), X_[m] @ d_ * k_; gs = np.array([x for x in np.linspace(0, 1, 15) if (np.abs(s0 - x) < .09).sum() > 3]); lo_, hi_ = (np.array([f_(h0[np.abs(s0 - x) < .09]) for x in gs]) for f_ in (np.min, np.max)); t_ = np.clip((h1 - np.interp(s1, gs, lo_)) / np.maximum(np.interp(s1, gs, hi_) - np.interp(s1, gs, lo_), .004), 0, 1); col[m] *= (1 + (np.interp(t_, [0, .45, 1], [.70, .97, 1.12]) - 1) * ss(.35, .65, s1))[:, None]
    if which == 'Head': nb[np.char.startswith(pn, 'Teeth')] = [0, 0, 1]; last.head(T['last'], col, orm, h, X_, pn, mat, own, ao, sets.MATS, R['nor'][near], relief, T['mats']['bone']['relief'])
    if which == 'Body': last.skirt(T['last_body'], col, orm, mask, h, X_, pn, own, T['last_body']['cloth'])
    g3 = G(np.random.default_rng(3).normal(size=(N, N)), 1.2); col[lin] = np.array([.070, .058, .054]) * (1 + .5 * g3[lin])[:, None] * (.45 + .55 * ao[lin])[:, None]; orm[lin] = [.02, .95, 0]; nb[lin] = [0, 0, 1]; before = col.copy()
    holes.holes(HO, which, sets.rig(), col, mask, X_, pn, mat, lin, own, ao, R['nor'][near], sets.MATS)
    hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    half = 1024 if which == 'Body' else S; save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', half); save(orm, f'{stem}_orm.png', half // (1 if which == 'Body' else 2))
    if which != 'Body': continue
    save(np.stack([G(mask, .6), 0 * mask, 0 * mask, 0 * mask], -1), f'{stem}_region_mask.png', 1024); k_ = own & (mask > .9) & ~lin; lum = luminance(np.clip(before[k_], 0, 1)); lo, hi = np.percentile(lum, [.5, 99.5]); x = np.linspace(lo, hi, 16)
    A = {p: np.frombuffer((P.parents[2] / f'assets_dev/worlds/mm8/textures/Pal{p:03d}.act').read_bytes()[:768], 'u1').reshape(256, 3) / 255. for p in (629, 630, 631)}; ids = np.arange(201, 237); base = luminance(A[629][ids]); C = T['cloth_tiers']; ramps = {}
    med, nat = np.median(lum), np.median(base) * C['gain']; f_ = med / nat      # painted middle = the palette's middle times gain; the palettes' own colour at every brightness
    for v, p in (('m628_a', 629), ('m628_b', 630), ('m628_c', 631)):
        lt = srgb_to_linear(A[p][ids]); xs = np.log(np.maximum(x / med, 1e-3) * np.median(base)); w = np.exp(-((np.log(np.maximum(base, 1e-4))[None] - xs[:, None]) / .35) ** 2) + 1e-6; mean = (w @ lt) / w.sum(1)[:, None]; ratio = (w @ (lt @ L)) / (w @ base); tone = mean / np.maximum(mean @ L, 1e-6)[:, None]; tone = 1 + (tone - 1) * C['chroma']; y = x / med * nat * ratio; ramps[v] = [dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(tone * y[:, None], 0, 1), 6).tolist())]
        o = np.array([np.interp(med, x, np.array(ramps[v][0]['colors'])[:, j]) for j in range(3)]); print(v, 'cloth middle', (np.where(o <= .0031308, o * 12.92, 1.055 * o ** (1 / 2.4) - .055) * 255).round().tolist())
    json.dump(dict(variants=list(ramps), materials=[dict(base='M628', prefix='M628', mask='m628_region_mask.png', ramps=ramps)]), open(OUT / 'ramps.json', 'w'))
