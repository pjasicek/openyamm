"""Paint, step 4: compose.py -> work/maps/ (cyc_*, cyc_head_*, cyc_trim_*, cyc_rock_*.png, ramps.json). Settings in paint_tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result. ONLY=Rock: this set alone.
The detail comes from the pictures (every painted part divided by its own wide tone), the wide tone from the target colours, furrows from the form. Arms and hands are evened out fully: no light from above may stay in them, they are raised in the attack.
The tier colour exists in the Trim set only (region mask on discs, ropes and thin cords); skin has no mask at all."""
import json, os, sys
from geo import *
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster, sets, eyepaint
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/paint_tune.json').read_text()); L = np.array([.2126, .7152, .0722]); N = 2048; G = ndimage.gaussian_filter; rgb = lambda k: np.array(k) / 255; STEM = dict(Body='cyc', Head='cyc_head', Trim='cyc_trim', Rock='cyc_rock'); K_ = T['skin']
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space and not in the picture: chart borders stay invisible"""
    lo = pos[m].min(0) - .03; h = max(.005, sig / 6); sh = np.ceil((pos[m].max(0) + .03 - lo) / h).astype(int) + 1; i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
def noise(p, cell, seed):
    lo = p.min(0) - 3 * cell; sh = np.minimum(np.ceil((p.max(0) - lo) / cell).astype(int) + 4, 400); return ndimage.map_coordinates(G(np.random.default_rng(seed).normal(size=sh), .6) * 2.2, (((p - lo) / cell) % (sh - 1)).T, order=1)
z_ = np.load(P / 'work/frozen/high.npz'); sv, sf = z_['Skin|v'].astype(float), z_['Skin|f']; e_ = edges(sf); vn_ = vnorm(sv, sf); cvx = {it: ((sv - smooth(sv, e_, it, .6)) * vn_).sum(1) * 1e3 for it in (12, 90)}; ST = Tree(sv, sf)      # mm by which the skin stands out (+) or lies in a fold (-)
HEM = None
def pale(n, p, h, nr):
    """where hide and boots are worn pale: torn hem and tufts of the hide, rim of the cuff, patches of the shaft between the straps; streaky"""
    global HEM
    if HEM is None:
        r_ = np.load(P / 'work/before_panel/frozen/rig.npz'); pn_ = [str(x) for x in r_['parts']]; HEM = {}
        from limb import border
        for k in ('Hide', 'BootCuff'): f_ = r_['f'][r_['part'][r_['f'][:, 0]] == pn_.index(k)]; HEM[k] = np.vstack([r_['v'][b] for b in border(f_)]); a, b = HEM[k], np.roll(HEM[k], -1, 0); near_b = np.linalg.norm(a - b, axis=1) < .05; HEM[k] = np.vstack([a] + [a[near_b] * (1 - t) + b[near_b] * t for t in (.25, .5, .75)])
        HEM['Hide'] = HEM['Hide'][HEM['Hide'][:, 2] < .93]
    st = p * [1, 1, .28]; streak = noise(st, .0045, 31) * .7 + noise(st, .012, 32) * .5; blot = noise(p, .045, 33) * .8 + noise(p, .018, 34) * .5
    if n == 'hide': d = cKDTree(HEM['Hide']).query(p, workers=6)[0]; w = (1 - ss(.003, .034, d)) * .72 + ss(1.0, 1.9, blot) * .95
    elif n == 'cuff': d = cKDTree(HEM['BootCuff']).query(p, workers=6)[0]; w = (1 - ss(.002, .028, d)) * .75 + ss(.35, 1.2, blot) * .8
    else: w = ss(-.15, .6, blot) * .95 * ss(.10, .16, p[:, 2])
    return np.clip(w * np.clip(.62 + .42 * streak + .9 * h, 0, 1.15), 0, .85)
SAVE = {}
for which in sets.TEX:
    if os.environ.get('ONLY', which) != which: continue
    q = np.load(P / f'work/frozen/geo_{which}.npz'); R = raster.load(which, N); own0 = R['part'] >= 0; near = tuple(ndimage.distance_transform_edt(~own0, return_distances=False, return_indices=True)); part, pos, nor = R['part'][near], R['pos'][near].astype(float), R['nor'][near].astype(float); z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h = z['col'].astype(float).copy(), z['h'].copy(); zm = np.load(P / f'work/{which}_mat.npz'); mn = [str(x) for x in zm['names']]; mat = zm['mat'][near]
    # what lies on the skin (hair, hide, cords) moves, so its shadow (ao) gets no hard edge in the colour
    up = lambda f: np.asarray(Image.open(P / f'work/{which}_{f}.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 255; ao = up('ao')[..., 0][near].copy(); sk_ = (mat == mn.index('skin')) if 'skin' in mn else np.zeros_like(own0); lo_ = T['skin']['ao_floor']; ao[sk_] = np.maximum(wide3(np.repeat(ao[..., None], 3, 2), sk_, sk_ & own0, pos, T['skin']['ao_soft'])[:, 0] if sk_.any() else ao[sk_], lo_); fam = np.array([x.split('.')[0] for x in sets.NAMES])[part]; orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 3), 'f4'); nb = up('normal') * 2 - 1
    for i, n in enumerate(mn):
        m = mat == i
        if not (m & own0).any(): continue
        p = pos[m]
        if n == 'eye': col[m] = eyepaint.colour(p); orm[m] = [T['eye']['spec'], T['eye']['rough'], 0]; nb[m] = [0, 0, 1]; continue
        if n == 'skin':
            t = K_; tg = rgb(K_['target'])
            for f in np.unique(fam[m]):
                fm = m & (fam == f); kk = fm & own0; c = col[fm]; w = wide3(col, fm, kk, pos, K_['sig'][f]); med = np.median(col[kk], 0); wl = (w @ L)[:, None] / (med @ L); w = med * wl ** K_['even'][f]; c = c * np.clip(tg / np.maximum(w, .03), .3, 3.); base = tg @ L; lum = c @ L; c = c * (np.clip(base + K_['contrast'] * (lum - base), .012, 1) / np.maximum(lum, 1e-4))[:, None]; pf = pos[fm]; nz = noise(pf, .045, 1) * .6 + noise(pf, .014, 2) * .6; c = c * (1 + K_['mottle'] * nz)[:, None] * (1 + np.outer(.35 * K_['mottle'] * noise(pf, .06, 3), [.6, 0, -1.2]))
                _, i_, _, w_, _ = ST.near(pf, .05); away = ((vn_[sf[i_]] * w_[..., None]).sum(1) * nor[fm]).sum(1) < .15; f1, f2 = (np.where(away, 0, (cvx[it][sf[i_]] * w_).sum(1)) for it in (12, 90)); print(f, 'fold values dropped, nearest skin faces away:', int(away.sum()));      # the roof of a nostril is not the side of the nose
                s = '_head' if f == 'Head' else ''; d = K_['fine' + s] * np.clip(f1 / .5, -1.8, 1.0) + K_['big' + s] * np.clip(f2 / 3., -1.2, 1.0); d = d * K_['folds'].get(f, 1); d = np.clip((1 + d) / (1 + np.median(d)) - 1, -.55, .35); c = c * (1 + d)[:, None]; dk = np.clip(-d, 0, .6)[:, None]; c = c * (1 - dk * np.array([0, .16, .34]))      # the furrows go to a warm dark brown
                col[fm] = c
        else:
            t = {**T['mats']['default'], **T['mats'].get(n, {})}
            if n in ('sole', 'hidein', 'bootin'): col[m] = rgb(t['target']) * (1 + .10 * noise(p, .05, 5) + .10 * noise(p, .012, 6) + .08 * noise(p, .005, 7))[:, None]; h[m] = 0      # no picture shows these: plain leather
            c = col[m]
            if 'even' in t: w = wide3(col, m, m & own0, pos, .012); md_ = np.median(c, 0); c = c * (np.median(w @ L) / np.maximum(w @ L, .02))[:, None] ** t['even']; dk_ = (1 - ss(.35, .75, wide3(col, m, m & own0, pos, .004) @ L / (md_ @ L)))[:, None]; c = c * (1 - dk_) + md_ * .62 * (1 + .16 * noise(p, .004, 51) + .10 * noise(p, .012, 52))[:, None] * dk_      # inner sides no picture showed get a plain shaded rope tone; the ropes were moved after they were painted: their old shadows go
            if 'target' in t: c = c * rgb(t['target']) / np.maximum(np.median(col[m & own0], 0), .02)
            lum = c @ L; mid = np.median(lum); c = c * (np.clip(mid + t['contrast'] * (lum - mid), .01, 1) / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); col[m] = c * (1 - t['ao'] * (1 - np.maximum(ao[m], .45 if 'even' in t else 0)))[:, None]
        orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .25 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
        if n == 'skin': nb[m, :2] *= np.array([K_['flat'].get(f, 1) for f in fam[m]])[:, None]
        if n == 'boot': low = 1 - ss(.10, .19, p[:, 2]); col[m] = col[m] * (1 - .34 * low * (1 + .5 * np.clip(noise(p, .03, 41), -1, 1)))[:, None] * (1 - np.outer(low, [0, .05, .02])) * (1 - .35 * (1 - ss(.012, .05, p[:, 2])))[:, None]      # the foot of the boot: dark, used leather, not skin
        if 'pale' in t: q_p = pale(n, p, h[m], nor[m]); col[m] = col[m] * (1 - q_p[:, None]) + rgb(t['pale']) * (.62 + .5 * h[m] + .10 * noise(p, .006, 23))[:, None] * (1 - .5 * t['ao'] * (1 - ao[m]))[:, None] * q_p[:, None]; print(n, 'pale share', (q_p > .4).mean().round(3))
    mask[..., 0] = mat == mn.index('disc'); mask[..., 1] = np.isin(mat, (mn.index('rope'), mn.index('thin'))); nb[np.linalg.norm(nb, axis=2) < .5] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6); 
    if which == 'Head':      # the sprite has narrow brown lips: less red, and a dark line where they meet
        s_ = (mat == mn.index('skin')); p = pos[s_]; box = (abs(p[:, 0]) < .056) & (p[:, 1] < -.185) & (p[:, 2] > 1.518) & (p[:, 2] < 1.562); lp = lambda x, z: np.interp(abs(x), [0, .0252, .0465], z); up_, lo_ = lp(p[:, 0], [1.5445, 1.545, 1.543]), lp(p[:, 0], [1.5371, 1.5385, 1.5398]); dl = np.maximum(np.maximum(p[:, 2] - up_, lo_ - p[:, 2]), 0); in_ = box * (1 - ss(.008, .015, dl)) * (1 - ss(.043, .054, abs(p[:, 0]))); LIP = np.zeros(s_.shape); LIP[s_] = in_; LINE = np.zeros(s_.shape); LINE[s_] = box * (1 - ss(.0008, .0042, dl)) * (1 - ss(.044, .055, abs(p[:, 0])))
    SAVE[which] = dict(q=q, own0=own0, pos=pos, fam=fam, mat=mat, mn=mn, col=col, nb=nb, orm=orm, mask=mask, ao=ao)
# where two painted parts of the skin meet, both sides are led to their common mean colour, first over 25 mm, then over 9 mm; the head joins the neck the same way
SK = {w: D for w, D in SAVE.items() if w in ('Body', 'Head')}
if len(SK) == 2:
    sk = {w: (D['mat'] == D['mn'].index('skin')) & D['own0'] for w, D in SK.items()}; X = np.concatenate([D['pos'][sk[w]] for w, D in SK.items()]); F = np.concatenate([D['fam'][sk[w]] for w, D in SK.items()]); Cc = np.concatenate([D['col'][sk[w]] for w, D in SK.items()]); one = lambda C, x, y, k, sig: wide3(C[None], np.ones((1, len(C)), bool) & y[None], k[None], x[None], sig)
    for sig in (.025, .009):
        al = np.ones(len(X), bool); G2 = np.ones_like(Cc); joint = one(Cc, X, al, al, sig)
        for f in np.unique(F): k = F == f; G2[k] = joint[k] / np.maximum(one(Cc, X, k, k, sig), .01)
        Cc = Cc * np.clip(G2, .4, 2.5)
    # the painted pictures end in a rim line where a part was cut off: within 6 mm of another part the detail gives way to the common tone with some grain
    base_ = one(Cc, X, al, al, .006) * (1 + .07 * noise(X, .004, 11) + .06 * noise(X, .012, 12))[:, None]; near_ = np.full(len(X), .01)
    for f in np.unique(F): k = F == f; near_[k] = np.minimum(cKDTree(X[~k][::2]).query(X[k], distance_upper_bound=.008, workers=6)[0], .008)
    b_ = np.clip((near_ - .0008) / .0055, 0, 1)[:, None]; b_ = b_ * b_ * (3 - 2 * b_); Cc = base_ * (1 - b_) + Cc * b_
    n0 = 0
    for w, D in SK.items():
        n = sk[w].sum(); D['col'][sk[w]] = Cc[n0:n0 + n]; n0 += n; near = tuple(ndimage.distance_transform_edt(~D['own0'], return_distances=False, return_indices=True)); D['col'] = D['col'][near]; a_ = D['mat'] == D['mn'].index('skin'); x_ = D['col'][a_] * np.array([K_['gain'].get(f, 1) for f in sets.NAMES_BASE])[[sets.NAMES_BASE.index(x) for x in np.unique(D['fam'][a_])]][np.unique(D['fam'][a_], return_inverse=True)[1]][:, None]; W_ = np.zeros_like(D['col']); W_[a_] = x_; l_ = wide3(W_, a_, a_ & D['own0'], D['pos'], .0045) @ L; k_ = K_['knee']; q_ = x_ @ L / np.maximum(l_, 1e-3); fa_ = D['fam'][a_]; g_ = np.ones(len(x_)); lw = l_.copy()
        # calm planes: the wide tone of each part comes near its middle, and what is darker than its surroundings (folds) loses part of that dark
        for f in np.unique(fa_): t_ = fa_ == f; m_ = a_ & (D['fam'] == f); W1 = wide3(W_, m_, m_ & D['own0'], D['pos'], .035) @ L; e_ = np.clip((np.median(W1) / np.maximum(W1, .02)) ** K_['calm'].get(f, 0), .6, 1.8); r_ = lw[t_] / np.maximum(W1, .02); dk_ = np.where(r_ < 1, np.maximum(r_, .1) ** (K_['dark'].get(f, 1) - 1), 1); g_[t_] = e_ * np.minimum(dk_, 2.4)
        x_ = x_ * g_[:, None]; l_ = l_ * g_; W_[a_] = x_; D['col'][a_] = x_ * (np.where(l_ > k_, k_ + .14 * (1 - np.exp(-(l_ - k_) / .14)), l_) / np.maximum(l_, 1e-4) * np.clip(q_, .4, 1.8) ** np.where(D['fam'][a_] == 'Head', K_['crisp_head'], K_['crisp']))[:, None]; a_ = D['mat'] == D['mn'].index('skin'); D['col'][a_] *= (1 - np.array([K_['ao'].get(f, 0) for f in sets.NAMES_BASE])[[sets.NAMES_BASE.index(x) for x in np.unique(D['fam'][a_])]][np.unique(D['fam'][a_], return_inverse=True)[1]] * (1 - D['ao'][a_]))[:, None]
if 'Head' in SAVE: D = SAVE['Head']; c = D['col']; l_ = c @ L; k_ = np.array(rgb(K_['lip'])); c[:] = c * (1 - .7 * LIP[..., None]) + (k_ * (np.clip(l_ / (k_ @ L), .5, 1.25) ** .7)[..., None]) * .7 * LIP[..., None]; c *= (1 - .55 * LINE)[..., None]
REG = {}
for which, D in SAVE.items():
    q, own0, pos, fam, mat, mn, col, nb, orm, mask, ao = D.values(); S = sets.SIZE[which]; stem = STEM[which]; cov = coverage(q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(3)], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); Image.merge('RGB', [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS) for c in range(3)]).save(OUT / f)
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', T['normal_px'] if S == 2048 else S); save(orm, f'{stem}_orm.png', S // 2)
    if which == 'Trim':
        save(mask, f'{stem}_region_mask.png')
        for ch, r in enumerate(('disc', 'rope')): k = own0 & (mask[..., ch] > .5); REG[r] = np.clip(col[k], 0, 1)
    for i, n in enumerate(mn):
        m = (mat == i) & own0
        if m.any(): c = np.clip(col[m], 0, 1); mx = c.max(1); print(f'{which} {n:8s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
    if which in ('Body', 'Head'):
        for f in ('Head', 'Torso', 'Arm', 'Hand', 'Leg', 'Foot'):
            k = own0 & (fam == f)
            if k.any(): R_ = raster.load(which, N); nz_ = R_['nor'][k][:, 2]; lu = col[k] @ L; print(f'   skin {f:6s} median {(np.median(col[k], 0) * 255).round().astype(int).tolist()} luma upper side / lower side {np.median(lu[nz_ > .5]) / np.median(lu[nz_ < -.5]):.2f}')
if 'Trim' in SAVE:
    ramps = {v: [] for v in T['tiers']}
    for r in ('disc', 'rope'):
        lum = luminance(REG[r]); lo, hi = np.percentile(lum, [.3, 99.7]); x = np.linspace(lo, hi, 16); l0 = luminance(rgb(T['tiers']['m520_a'][r])[None])[0]
        for v, tt in T['tiers'].items(): t = srgb_to_linear(rgb(tt[r])); y = t[None] * (x / l0)[:, None]; w = np.clip((x / l0 - 1.6) / 4, 0, .35)[:, None]; y = y * (1 - w) + y.mean(1, keepdims=True) * w; ramps[v].append(dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(y, 0, 1), 6).tolist()))
        print(r, 'range', round(float(lo), 4), round(float(hi), 4))
    json.dump(dict(variants=list(T['tiers']), materials=[dict(base='CyclopsTrim', prefix='CyclopsTrim', mask='cyc_trim_region_mask.png', ramps=ramps)]), open(OUT / 'ramps.json', 'w'))
