"""Paint, step 7: compose.py [set ...] -> work/maps/: m398_* (body 2K), m398_head_* (1K), m398_sword_* (1K), m398_arrows_* (512), each basecolor, normal, orm (R specular, G roughness, B metal); region mask and ramps.json of the
breeches. Settings in tune.json; always starts from work/repaint/paint_<set>.npz. Every material keeps its own grade and roughness; rust, blood and dried flesh are told from it by their colour and get their own."""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
import raster, sets
from scipy.spatial import cKDTree
P, WD = sets.P, sets.WD; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; T = json.loads((P / 'scripts/tune.json').read_text()); DK = os.environ.get('DARK', T['holes']['use']); HO = T['holes'].get(DK); OUT = WD / (f'dark/maps_{DK}' if 'DARK' in os.environ else 'maps'); OUT.mkdir(exist_ok=True, parents=True); N = 2048; L = np.array([.2126, .7152, .0722]); G = ndimage.gaussian_filter
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); STEM = dict(Body='m398', Head='m398_head', Sword='m398_sword', Arrows='m398_arrows')
def red(c): return ss(.40, .60, (c[..., 0] - c[..., 1]) / np.maximum(c[..., 0], .03)) * ss(.06, .14, c[..., 0])      # blood and dried flesh
def brown(c): return ss(.20, .42, (c[..., 0] - c[..., 2]) / np.maximum(c[..., 0], .03))
def holes(which, q, names, R, near, pn, mat, lin, own, pos, ao, bright, col, orm, mask, noise):
    """user, 28 December: the inside of every hole is dark, not black: it runs from the rim (`near`) into the depth (`deep`) by the distance from the rim, in the hue of its material. Settings tune.json `holes`; sRGB of the brightest channel.
    The red channel of the ORM map is the strength of the highlights (openyamm_specular_mask), not occlusion: only the colour decides how dark a hole is."""
    hue = {k: np.array(v) for k, v in HO['hue'].items()}; pf = names[q['part'][q['f'][:, 0]]] if len(q['part']) == len(q['v']) else names[q['part']]; _, i_ = np.unique((q['v'] * 2e4).round().astype(int), axis=0, return_inverse=True); i_ = i_.ravel()
    for lab, (rims, reach, tone, *own_) in HO['lining'].items():
        for n in [x for x in np.unique(pn[lin & own]) if x.startswith(lab)]:
            k = lin & (pn == n); s = n[-2:] if n[-2:] in ('.L', '.R') else ''; fb = q['f'][pf == n]; e = np.concatenate([fb[:, [0, 1]], fb[:, [1, 2]], fb[:, [2, 0]]]); _, inv, cnt = np.unique(np.sort(i_[e], 1), axis=0, return_inverse=True, return_counts=True); e = q['v'][e[cnt[inv.ravel()] == 1]]
            rv = np.concatenate([q['v'][q['f'][np.char.startswith(pf, r + (s if r.startswith(('Rim.boot', 'Rim.cuff')) else ''))]].reshape(-1, 3) for r in rims]); e_ = e[cKDTree(rv).query(e.mean(1))[0] < .03]; e = e_ if len(e_) else e[e[..., 2].mean(1) > e[..., 2].max() - .05]      # the edges at a rim, not those deep inside
            d, _ = cKDTree((e[:, :1] + (e[:, 1:] - e[:, :1]) * np.linspace(0, 1, 12)[None, :, None]).reshape(-1, 3)).query(pos[k], workers=6); v0, v1 = (HO['skull_deep'], HO['skull_near']) if tone == 'bone' else (HO['deep'], HO['near']); v0, v1 = own_ or (v0, v1); w = np.exp(-(d / reach) ** 1.3); v = v0 + (v1 - v0) * w
            if lab == 'Lining.breeches': low = mask[k]; v = np.maximum(v * .85, HO['deep'])
            h_ = hue['steel'] * w[:, None] + hue['bone'] * (1 - w[:, None]) if lab == 'Lining.helm' else hue[tone]      # behind the jaw the helmet's lining is the back of the mouth
            c = h_ * (v * (1 + .09 * noise(55, 31)[k] + .05 * noise(210, 33)[k]) * (.86 + .14 * ao[k]))[:, None] / 255
            if lab == 'Lining.breeches': c = col[k] * low[:, None] + c * (1 - low[:, None])      # the cloth keeps its weave; only the part under the waist rim was black
            col[k] = c; orm[k] = [HO['spec'], .85, 0]; print(f'{which} {n}: rim to {d.max() * 1000:.0f} mm, brightest channel p5/50/95', np.percentile(c.max(1) * 255, [5, 50, 95]).round().astype(int).tolist())
    if which == 'Head':      # sockets, nose and mouth: warm brown, darkest in the depth
        k = (np.char.startswith(pn, 'Skull') | np.char.startswith(pn, 'Jaw')) & ~lin; a = ao[k]; a0, a1 = HO['skull']; w = 1 - ss(a0, a1, a); v = HO['skull_deep'] + (HO['skull_near'] - HO['skull_deep']) * ss(0, a1, a); l_ = bright[k] @ L; grain = np.clip(l_ / np.maximum(G(np.where(own, bright @ L, 0), 9)[k], .01), .6, 1.5)
        col[k] = bright[k] * (1 - w[:, None]) + hue['bone'] * (v * (.8 + .2 * grain))[:, None] / 255 * w[:, None]; orm[k, 0] *= 1 - .8 * w
    cage = np.any([np.char.startswith(pn, x) for x in ('Bone.ribs', 'Bone.breast', 'Bone.spine', 'Bone.blade', 'Bone.neck', 'Bone.collar')], 0)
    k = cage & ~lin & (col.max(2) < 1); out_ = np.char.startswith(pn, 'Bone.ribs') | np.char.startswith(pn, 'Bone.breast'); col[k & out_] *= HO['ribs']      # the ribs stand out against the lining behind the slit
    for i, n in enumerate(sets.MATS):      # creases: a soft floor, nothing changes above twice its height
        k = (mat == i) & ~lin
        if not (k & own).any(): continue
        fl = np.where(cage[k], HO['floor_cage'], HO['floor']) / 255; m = np.maximum(col[k].max(1), 0); col[k] = col[k] + ((m ** 4 + fl ** 4) ** .25 - m)[:, None] * hue[{'steel': 'steel', 'blade': 'steel', 'gold': 'gold', 'cloth': 'cloth'}.get(n, 'bone')]
for which in sys.argv[1:] or list(sets.SIZE):
    S, stem = sets.SIZE[which], STEM[which]; q = np.load(WD / f'frozen/geo_{which}.npz'); R = raster.load(which, N); own = R['part'] >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); z = np.load(WD / f'repaint/paint_{which}.npz')
    names = sets.source(which)['parts'].astype('U20'); pn = names[R['part'][near]]; mat = sets.mats(q, which)[R['face'][near]]; lin = q['lin'][R['face'][near]]; col = z['col'].astype('f8'); h = z['h']; size = lambda a, f: np.asarray(a.resize((N, N), Image.LANCZOS), 'f4') / f
    ao = size(Image.open(WD / f'{which}_ao.png').convert('L'), 255)
    if which == 'Head': bare = size(Image.open(WD / 'Head_ao_bare.png').convert('L'), 255); k = np.char.startswith(pn, 'Skull'); ao[k] = bare[k] * (.80 + .20 * ao[k])      # the helmet rolls off in Death: its shade stays a hint, the crown is bone
    nb = size(Image.open(WD / f'{which}_normal.png').convert('RGB'), 127.5) - 1; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    ds = lambda a, ax: ndimage.sobel(G(a, 1.2), ax) / 8; k = ds(nb[..., 0], 1) - ds(nb[..., 1], 0); k[~ndimage.binary_erosion(own, iterations=3)] = 0; cav, wear = ss(.008, .06, -k), ss(.008, .06, k)      # hollow and raised places of the detailed model
    orm = np.zeros((N, N, 3)); relief = np.zeros((N, N)); mask = np.zeros((N, N)); blood = np.zeros((N, N))
    pos, nor = R['pos'][near], R['nor'][near]; steel = (mat == sets.MATS.index('steel')) & ~lin; spot, core, glint = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
    if (steel & own).any():
        K = T['spots']; rg = np.random.default_rng(K['seed']); at = np.argwhere(steel & own); m2 = np.linalg.norm(np.cross(q['v'][q['f'][:, 1]] - q['v'][q['f'][:, 0]], q['v'][q['f'][:, 2]] - q['v'][q['f'][:, 0]]), axis=1)[(sets.mats(q, which) == sets.MATS.index('steel')) & ~q['lin']].sum() / 2
        pick = at[rg.choice(len(at), int(m2 * K['per_m2']), replace=False)]; c0 = pos[pick[:, 0], pick[:, 1]]; nm = pn[pick[:, 0], pick[:, 1]]; small = np.char.startswith(nm, 'Finger') | np.char.startswith(nm, 'Hand'); boot = np.char.startswith(nm, 'Boot')
        rad = np.exp(rg.uniform(np.log(K['mm'][0]), np.log(K['mm'][1]), len(c0))) / 1000 * np.where(small, .5, 1); keep = (~boot | (rg.random(len(c0)) < K['boots'])) & (~small | (rg.random(len(c0)) < .6)); c0, rad, force = c0[keep], rad[keep], rg.uniform(.55, 1, keep.sum())      # small rust spots, scattered in space, so that no seam cuts them
        X = pos[steel]; d, i_ = cKDTree(c0).query(X, k=6, workers=6); wob = sum(np.sin(X @ v_ + a_) / k_ for v_, a_, k_ in zip(rg.normal(size=(9, 3)) * np.array([260, 260, 260, 520, 520, 520, 1100, 1100, 1100])[:, None], rg.uniform(0, 6.3, 9), (1, 1, 1, 1.5, 1.5, 1.5, 2.5, 2.5, 2.5))) / 3; x = d / rad[i_] * (1 + .32 * wob[:, None])
        spot[steel] = ((1 - ss(.62, 1.02, x)) * force[i_]).max(1); core[steel] = (1 - ss(.15, .60, x)).max(1); print(which, 'rust spots', len(c0), 'cover', round(float((spot > .4)[steel & own].mean()), 3))
        for who, lobes in T['glint'].items():      # places rubbed bright: a round or long patch where the plate faces one of these ways (degrees round him from his front to his left, degrees up; width across and along)
            g = steel & np.char.startswith(pn, who)
            for az, el, wa, we in lobes: v = nor[g]; da = (np.degrees(np.arctan2(v[:, 0], -v[:, 1])) - az + 180) % 360 - 180; de = np.degrees(np.arcsin(np.clip(v[:, 2], -1, 1))) - el; glint[g] = np.maximum(glint[g], np.exp(-(da / wa) ** 2 - (de / we) ** 2))
    for i, n in enumerate(sets.MATS):
        m = (mat == i) & ~lin
        if not (m & own).any() or n == 'dark': continue
        t = T['mats'][n]; raw = col.copy(); r_ = red(raw);
        if n == 'blade': k = np.char.startswith(pn, 'Blade'); r_[k] = ss(.20, .42, (raw[k][:, 0] - raw[k][:, 1]) / np.maximum(raw[k][:, 0], .03))      # thin dry smears are blood too
        if n in ('teeth', 'bone', 'sinew'): k = m & ((raw[..., 2] > raw[..., 0] * .97) | (raw[..., 1] > raw[..., 0] * .985)); raw[k] = (raw[k] @ L)[:, None] * np.array([1.12, .98, .78]); col[k] = raw[k]      # the painting's blue ground between the teeth
        if n == 'sinew' and which == 'Head': r_ = ss(.30, .44, (raw[..., 0] - raw[..., 1]) / np.maximum(raw[..., 0], .03)) * .8      # the thin red strands between the brown ones
        if n == 'cloth': r_ = np.maximum(r_, ss(.30, .55, G(r_ * (own & m), 7) / np.maximum(G((own & m).astype('f8'), 7), .05)))      # the frayed threads of a soaked hem are soaked too, never cloth-coloured
        b_ = brown(raw) * (1 - r_)
        for fam in [None] + [f for f in list(T['families']) + list(T['family_gain']) if np.char.startswith(pn[m & own], f).any()]:
            fm = np.char.startswith(pn, fam) if fam else ~np.any([np.char.startswith(pn, f) for f in list(T['families']) + list(T['family_gain'])], 0); g = m & fm
            if not (g & own).any(): continue
            clean = g & own & (r_ < .3) & (ao > .6) & (z['best'] > .35) & ((b_ < .4) | (n not in ('steel', 'blade'))); clean = clean if clean.sum() > 300 else g & own & (ao > .3); c = raw[g]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); med = np.maximum(np.median(raw[clean], 0), .02); mm = med @ L; med = mm + t['sat'] * (med - mm)
            tg = np.array(T['families'].get(fam, t['target'])) / 255; tg = med * np.array(t['gain']) * T['family_gain'].get(fam, 1) if 'gain' in t else tg * T['family_gain'].get(fam, 1); c = c * (tg / med); lum = np.maximum(c @ L, 1e-4); mid = tg @ L; new = mid * (lum / mid) ** t['contrast']; new = np.where(new > .80, .80 + (new - .80) * .4, new); col[g] = c * (new / lum)[:, None]
        if n in ('teeth', 'bone', 'sinew'):      # bone, neck and cords never turn green or blue, and a cord keeps one tone along its length
            c = col[m]; l0 = c @ L; r1 = np.maximum(c[:, 0], (c[:, 1] + c[:, 2]) / 1.9); c = np.c_[r1, np.minimum(c[:, 1], r1 * .945), np.minimum(c[:, 2], r1 * .88)]; l1 = l0.copy()
            if n == 'sinew' and which == 'Body': md = np.median(l0[l0 > .05]); l1 = md * (np.maximum(l0, .02) / md) ** .55
            col[m] = c * (l1 / np.maximum(c @ L, 1e-4))[:, None]
        rough = np.full(m.sum(), t['rough']); spec = np.full(m.sum(), t['spec']); metal = np.full(m.sum(), t['metal']); w = r_[m]; c = col[m]
        if n in ('steel', 'gold', 'blade'): b = b_[m] if n != 'gold' else 0 * w; rough += (T['rust']['rough'] - rough) * b; spec += (T['rust']['spec'] - spec) * b; metal += (T['rust']['metal'] - metal) * b
        if n in ('steel', 'gold', 'blade', 'cloth', 'bone', 'teeth', 'sinew'):      # blood on metal and cloth, dried flesh on bone: one tone everywhere, the painting's light and dark kept
            K = T[t.get('stain', 'blood') if n in ('steel', 'gold', 'blade', 'cloth') else 'flesh']; s = w > .7
            if s.sum() > 200: med = np.median(raw[m][s], 0); d = raw[m] * (np.array(K['target']) / 255 / np.maximum(med, .02)); c = c * (1 - w[:, None]) + (d * (1 - K['keep']) + c * K['keep']) * w[:, None]
            rough += (K['rough'] - rough) * w; spec += (K['spec'] - spec) * w; metal *= 1 - w
        a = ao[m]; dirt = t['cav'] * cav[m]; c = c * ((1 - t['ao'] * (1 - a)) * (1 - .55 * dirt))[:, None]; c = c + t['wear'] * (wear[m] * (1 - w) * a)[:, None] * (np.minimum(c * 1.7, .82) - c); col[m] = c
        if n in ('steel', 'gold', 'blade'): metal *= 1 - .6 * dirt; rough += .25 * dirt - .08 * wear[m] * t['wear']
        orm[m] = np.c_[spec * (.35 + .65 * a), np.clip(rough - .30 * h[m], .22, 1), np.clip(metal, 0, 1)]; relief[m] = t['relief']
        if n == 'steel':
            c = col[m]; g_ = glint[m] * (1 - w) * (1 - spot[m]) * (.35 + .65 * a) * ss(-.35, .25, h[m] + .10); lift = T['steel_glint']; c = c * (1 + lift['gain'] * g_)[:, None]; l_ = c @ L; c = c * (np.where(l_ > .72, .72 + (l_ - .72) * .4, l_) / np.maximum(l_, 1e-4))[:, None]; l_ = (c @ L)[:, None]; c = l_ + (c - l_) * (1 - .35 * ss(.32, .68, l_) * (1 - w[:, None]))      # bare bright metal is grey, only the tarnish is brown
            s_ = (spot[m] * (1 - w))[:, None]
            tone = np.array(T['spots']['edge']) / 255 * (1 - core[m][:, None]) + np.array(T['spots']['core']) / 255 * core[m][:, None]; col[m] = c * (1 - s_) + tone * (.75 + .25 * a[:, None]) * (1 + .6 * h[m][:, None]) * s_; o_ = orm[m]; s_ = s_[:, 0]
            orm[m] = np.c_[o_[:, 0] * (1 + .5 * g_) * (1 - .75 * s_), np.clip(o_[:, 1] - lift['rough'] * g_, .24, 1) * (1 - s_) + .88 * s_, o_[:, 2] * (1 - .8 * s_)]
        if n == 'cloth': mask[m] = 1 - w
        cl = own & m; q_ = col[cl]; l_ = q_ @ L; print(f"{which} {n:8s} luma {l_.mean():.3f} sd {l_.std():.3f} p5 {np.percentile(l_, 5):.2f} p95 {np.percentile(l_, 95):.2f} median {(np.median(q_, 0) * 255).round().astype(int).tolist()} red {w[own[m]].mean():.2f} rust {b_[m][own[m]].mean():.2f} metal {metal.mean():.2f} rough {rough.mean():.2f}")
    bright = col.copy()
    if which == 'Head' and not HO: sk = np.char.startswith(pn, 'Skull') | np.char.startswith(pn, 'Jaw'); a0, a1, lo = T['skull_dark']; col[sk] *= (lo + (1 - lo) * ss(a0, a1, ao[sk]))[:, None]; orm[sk, 0] *= ss(a0, a1, ao[sk])      # sockets, nose and mouth nearly black
    noise = lambda f, seed: sum(np.sin(pos @ v_ + a_) for v_, a_ in zip(np.random.default_rng(seed).normal(size=(6, 3)) * f, np.random.default_rng(seed + 1).uniform(0, 6.3, 6))) / 2.4
    if which == 'Head':      # panel 1, point 11: dried blood between the brows and along them, a bright closed row of upper teeth
        F_ = T['face']; x_, z_ = np.abs(pos[..., 0]), pos[..., 2]; k = np.char.startswith(pn, 'Skull') & (pos[..., 1] < -.075) & ~lin; nose = np.exp(-(x_ / .017) ** 2 - ((z_ - F_['z']) / .012) ** 2); ridge = np.exp(-((x_ - .030) / .022) ** 2 - ((z_ - F_['z'] - .002 - .22 * (x_ - .030)) / .0065) ** 2) * .50; cheek = np.exp(-((x_ - .050) / .012) ** 2 - ((z_ - F_['z'] + .038) / .012) ** 2) * .30
        w = (np.clip(np.maximum.reduce([nose, ridge, cheek]) * (1.15 + .35 * noise(420, 5)), 0, 1) * F_['stain'] * k)[..., None]; l_ = (col @ L)[..., None]; col = col * (1 - w) + np.array(F_['tone']) / 255 * (.35 + l_ / max(np.median(l_[k]), .05) * .65) * w
        k = np.char.startswith(pn, 'Teeth.up') & ~lin; l_ = (col[k] @ L)[:, None]; mid = np.median(l_); col[k] = col[k] * (F_['teeth'] * (np.maximum(l_, 1e-3) / mid) ** -F_['even']); orm[k, 1] *= .85
    if which == 'Sword':      # point 14: the light on the bevel, a narrow line inside both edges
        F_ = T['bevel']; hw = np.interp(pos[..., 2], [.07, .216, .376, .5286, .6026, .6386], [.0275, .0262, .0228, .0186, .0112, .0]); u_ = np.abs(pos[..., 0]) / np.maximum(hw, 1e-4); k = np.char.startswith(pn, 'Blade'); d_ = (np.abs(u_ - F_['at']) * hw); w = ((1 - ss(F_['mm'] * .0004, F_['mm'] * .0008, d_)) * k * ss(.075, .10, pos[..., 2]) * (1 - ss(.58, .61, pos[..., 2])))[..., None]; w = w * F_['much'] * (.85 + .15 * noise(120, 9))[..., None] * (1 - .55 * red(col))[..., None]; col = col * (1 - w) + np.array(F_['tone']) / 255 * w; orm[..., 1] -= .12 * w[..., 0]
    if which == 'Body':      # point 13: a dark seam round the sole and two at the ankle
        U_ = .00955; k = np.char.startswith(pn, 'Boot') & ~lin; x_ = pos / U_; F_ = T['seam']; w = np.zeros((N, N)); fl = x_[..., 2]
        for at, sl, wd, much in F_['lines']: w = np.maximum(w, np.exp(-((fl - at - sl * (x_[..., 1] + 2) + .10 * noise(200, 11)) / wd) ** 2) * much * (1 if at < 3 else ss(-9, -5, x_[..., 1])))
        w = np.maximum(w, (1 - ss(F_['sole'] - .35, F_['sole'], fl)) * .62); w = (w * k)[..., None]; col = col * (1 - w) + np.array(F_['tone']) / 255 * w; orm[..., 0] *= 1 - .6 * w[..., 0]; orm[..., 2] *= 1 - .7 * w[..., 0]
    g3 = G(np.random.default_rng(3).normal(size=(N, N)), 1.2); col[lin] = np.array(T['lining']) * (1 + .5 * g3[lin])[:, None] * (.45 + .55 * ao[lin])[:, None]; orm[lin] = [.02, .95, 0]; nb[lin] = [0, 0, 1]
    if which == 'Body': k = lin & np.char.startswith(pn, 'Lining.breeches'); col[k] = np.array(T['mats']['cloth']['target']) / 255 * T['cloth_inside'] * (1 + .35 * g3[k])[:, None] * (.6 + .4 * ao[k])[:, None]; mask[k] = 1; hi = (k * ss(*T['waist_dark'], R['pos'][near][..., 2]))[k]; col[k] = col[k] * (1 - hi[:, None]) + np.array([.070, .058, .054]) * (.45 + .55 * ao[k])[:, None] * hi[:, None]; mask[k] = 1 - hi      # the inside of the breeches is dark cloth in the tier's colour, not black
    if which == 'Body':      # panel 2, 6: the reverse of the torn breeches: a dim weave, and along the open edges a worn, uneven, paler border, soaked where the hem is
        F_ = T['slit']; pf = names[q['part'][q['f'][:, 0]]] if len(q['part']) == len(q['v']) else names[q['part']]; fb = q['f'][np.char.startswith(pf, 'Lining.breeches')]; u_, i_ = np.unique((q['v'] * 2e4).round().astype(int), axis=0, return_inverse=True); i_ = i_.ravel(); e = np.sort(np.concatenate([i_[fb[:, [0, 1]]], i_[fb[:, [1, 2]]], i_[fb[:, [2, 0]]]]), 1); e, m_ = np.unique(e, axis=0, return_counts=True); e = u_[e[m_ == 1]] / 2e4
        e = e[e[..., 2].mean(1) < .80]; tr = cKDTree((e[:, :1] + (e[:, 1:] - e[:, :1]) * np.linspace(0, 1, 16)[None, :, None]).reshape(-1, 3)); k = lin & np.char.startswith(pn, 'Lining.breeches'); X = pos[k]; d, _ = tr.query(X, workers=6); low = 1 - ss(*T['waist_dark'], X[:, 2]); rg = np.random.default_rng(21); th = lambda t, w: (lambda a, n: a[n % 4096] * (1 - t / w % 1) + a[(n + 1) % 4096] * (t / w % 1))(rg.normal(size=4096), np.floor(t / w).astype(int))
        wob = lambda f_, sd: noise(f_, sd)[k]; weave = th(X[:, 2] + 9 + .004 * wob(45, 41), F_['thread']) * (.5 + .5 * wob(170, 43)) + th(X[:, 1] + .6 * X[:, 0] + 9 + .004 * wob(45, 45), F_['thread']) * (.5 + .5 * wob(170, 47)); fold = noise(38, 23)[k]; edge = 1 - ss(.35, 1.0, d / (F_['mm'] / 1000 * np.clip(1 + .55 * noise(150, 25)[k] + .5 * noise(480, 27)[k], .15, 2.4))); c = col[k] * (1 + low * (F_['weave'] * weave + F_['fold'] * fold))[:, None]
        w = (edge * low * (.75 + .25 * np.tanh(weave)))[:, None]; pale = np.array(T['mats']['cloth']['target']) / 255 * F_['pale'] * (.8 + .2 * fold)[:, None]; c = c * (1 - w) + pale * w; wet = np.clip((1 - ss(.44, .53, X[:, 2] + .02 * noise(90, 29)[k])) * (1 - ss(6, 30, d * 1000)), 0, 1) * F_['wet']; col[k] = np.clip(c * (1 - wet[:, None]) + np.array(T['blood']['target']) / 255 * .75 * (1 + .25 * weave[:, None]) * wet[:, None], .01, 1); mask[k] *= 1 - wet
    if which == 'Body':      # what one sees of the cage through an arm hole is black: every rib, vertebra and blade is dark where it looks inwards or stands deep in the shell
        k = np.any([np.char.startswith(pn, x) for x in ('Bone.ribs', 'Bone.breast', 'Bone.spine', 'Bone.blade')], 0) & ~lin; ax = np.median(pos[own & k], 0); r_ = pos[k] - ax; r_[:, 2] = 0; r_ /= np.maximum(np.linalg.norm(r_, axis=1, keepdims=True), 1e-6); out_ = (nor[k] * r_).sum(1); D_ = T['cage']; in_ = HO['cage_in'] if HO else D_['in']; f_ = in_ + (1 - in_) * ss(D_['from'], D_['to'], out_); col[k] *= f_[:, None]; orm[k, 0] *= f_
    before = col.copy()
    if HO: holes(which, q, names, R, near, pn, mat, lin, own, pos, ao, bright, col, orm, mask, noise)
    hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    half = 1024 if which == 'Body' else S; save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', half); save(orm, f'{stem}_orm.png', half // (1 if which == 'Body' else 2))
    if which != 'Body': continue
    save(np.stack([G(mask, .6), 0 * mask, 0 * mask, 0 * mask], -1), f'{stem}_region_mask.png', 1024); k_ = own & (mask > .9); lum = luminance(np.clip(col[k_], 0, 1)); med0 = np.median(luminance(np.clip(before[k_], 0, 1))); lo, hi = np.percentile(lum, [.5, 99.5]); x = np.linspace(lo, hi, 16)
    A = {p: np.frombuffer((P.parents[2] / f'assets_dev/worlds/mm7/textures/pal{p:03d}.act').read_bytes()[:768], 'u1').reshape(256, 3) / 255. for p in (399, 63, 64)}; ids = np.arange(174, 248); b = A[63] * 255; ids = ids[(b[ids, 2] > b[ids, 0] * 1.12) & (b[ids, 2] > b[ids, 1] * 1.15)]; base = luminance(A[63][ids]); C = T['cloth_tiers']; ramps = {}
    med, nat = med0, np.median(base) * C['gain']; f_ = med / nat      # painted middle = the palette's middle times gain; the palettes' own colour at every brightness
    for v, p in (('m398_a', 399), ('m398_b', 63), ('m398_c', 64)):
        lt = srgb_to_linear(A[p][ids]); xs = np.log(np.maximum(x / med, 1e-3) * np.median(base) * C.get('look', 1)); w = np.exp(-((np.log(np.maximum(base, 1e-4))[None] - xs[:, None]) / .35) ** 2) + 1e-6; mean = (w @ lt) / w.sum(1)[:, None]; ratio = (w @ (lt @ L)) / (w @ base); tone = mean / np.maximum(mean @ L, 1e-6)[:, None]; tone = 1 + (tone - 1) * C['chroma']; y = x / med * nat * ratio; ramps[v] = [dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(tone * y[:, None], 0, 1), 6).tolist())]
        o = np.array([np.interp(med, x, np.array(ramps[v][0]['colors'])[:, j]) for j in range(3)]); print(v, 'cloth middle', (np.where(o <= .0031308, o * 12.92, 1.055 * o ** (1 / 2.4) - .055) * 255).round().tolist())
    json.dump(dict(variants=list(ramps), materials=[dict(base='M398', prefix='M398', mask='m398_region_mask.png', ramps=ramps)]), open(OUT / 'ramps.json', 'w'))
