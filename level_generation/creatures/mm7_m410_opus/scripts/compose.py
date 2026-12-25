"""Paint, step 4: compose.py -> work/maps/ (m410_*.png body 2K, m410_head_*.png 1K, ramps.json); the dagger's maps: dagger_paint.py. Settings in tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result."""
import json, os, re, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster, sets
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); rig = np.load(P / 'work/frozen/rig.npz'); names = sets.NAMES; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); N = 2048; G = ndimage.gaussian_filter
def noise3(p, mm, seed):
    """smooth noise in space, cells of mm millimetres, about -1..1"""
    r = G(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p / (mm / 1000)).T % 64, order=1, mode='grid-wrap'), -1.2, 1.2)
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space and not in the picture: chart borders stay invisible"""
    lo = pos[m].min(0) - .03; h = .005; sh = np.ceil((pos[m].max(0) + .03 - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
def eyes(col, pos, part):
    """round iris whatever the mesh's rim does: dull white, fibres, dark limbal ring, pupil, one small light"""
    E = T['eye']; V, F, fm = rig['v'], rig['f'], np.array([str(x) for x in rig['mats']])[rig['mat']]
    for s in 'LR':
        i = names.index('Eye.' + s); k = rig['part'][F[:, 0]] == i; ir = V[np.unique(F[k & (fm == 'iris')])]; c = (ir.min(0) + ir.max(0)) / 2; m = part == i; X = pos[m] - c; r = np.hypot(X[:, 0], X[:, 2]); a = np.arctan2(X[:, 2], X[:, 0]); ri = np.ptp(ir[:, 0]) / 2; rp = .42 * ri
        fib = .86 + .10 * np.sin(a * 23 + 3 * np.sin(a * 5)) + .09 * np.sin(a * 41 + 1.3) + .22 * ss(rp, rp * 1.7, r) * (1 - ss(ri * .75, ri, r)); white, iris, ring = (np.array(E[x]) / 255 for x in ('white', 'iris', 'ring')); up = ss(-.0005, .0032, X[:, 2])
        q = iris[None] * fib[:, None] * (1 - .30 * up)[:, None]; t = (ss(.70 * ri, .95 * ri, r) * .9)[:, None]; q = q * (1 - t) + ring * t; w = white[None] * (1 - E['lid_shade'] * up - .25 * ss(.0085, .0125, np.abs(X[:, 0])))[:, None]; t = ss(ri * .90, ri * 1.12, r)[:, None]; q = q * (1 - t) + w * t; t = (1 - ss(rp * .82, rp * 1.12, r))[:, None]; q = q * (1 - t) + np.array([.025, .022, .022]) * t
        h = np.exp(-((X[:, 0] + .36 * ri) ** 2 + (X[:, 2] - .30 * ri) ** 2) / (.17 * ri) ** 2)[:, None] * E['light']; col[m] = q * (1 - h) + np.array([.90, .90, .92]) * h; print('eye', s, 'iris mm', round(ri * 1000, 2), 'centre', c.round(4))
def round_things(rx):
    """middle and radius of every small round part whose name matches (rest pose)"""
    o = []; fp = rig['part'][rig['f'][:, 0]]
    for i, n in enumerate(names):
        if re.match(rx, n): x = rig['v'][np.unique(rig['f'][fp == i])]; c = (x.min(0) + x.max(0)) / 2; o.append(np.r_[c, np.linalg.norm(x - c, axis=1).max()])
    return np.array(o)
REG = {}; TONE = np.array(T['skin']['target']) / 255
for which, stem, S in (('Body', 'm410', 2048), ('Head', 'm410_head', 1024)):
    if os.environ.get('ONLY', which) != which: continue
    q = np.load(P / f'work/frozen/geo_{which}.npz'); R = raster.load(which, N); part, pos, nor = R['part'], R['pos'], R['nor']; own = part >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, nor = part[near], pos[near], nor[near]; z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h, mat, lin = z['col'].copy(), z['h'].copy(), z['mat'][near], z['lin'][near]; mn = [str(x) for x in np.load(P / f'work/{which}_mat.npz')['names']]; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; pn = np.array(names)[part]; fam = np.array(sets.FAM)[part]; is_ = lambda *n: np.isin(mat, [mn.index(x) for x in n])
    orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4')
    for f in ('Skin', 'Arm'):                              # broad patches of another tone are evened out (pores, veins and stubble stay), then the middle tone goes to the one skin colour
        m = own & is_('skin') & (fam == f) & ~lin
        if not m.any(): continue
        lum = col @ L; k = m & (lum > .6 * np.median(lum[m])); b = wide3(col, m, k, pos, .022); md = np.median(col[k], 0); lm = (md / np.maximum(b, .05)) ** T['skin']['even']
        if f == 'Skin': lm = 1 + (lm - 1) * ss(.30, .55, lum[m] / np.median(lum[k]))[:, None]      # stubble hair stays dark
        col[m] *= np.clip(lm, .7, 1.5); k = m & (lum > .75 * np.median(lum[m])) & ((pos[..., 1] < -.05) | (f != 'Skin')); md = np.median(col[k], 0); col[(fam == f) & is_('skin')] *= TONE / md; print(f, 'median before', (md * 255).round())
    for i, n in enumerate(mn):
        m = (mat == i) & ~lin
        if not (m & own).any() or n in ('iris', 'eye'): continue
        groups = [(m, n)] if n != 'gold' else [(m & np.isin(fam, ['Bangle', 'Ring']), 'gold'), (m & ~np.isin(fam, ['Bangle', 'Ring']), 'pipe')]      # bright rings, dull piping
        for g, key in groups:
            if not (g & own).any(): continue
            t = {**T['mats']['default'], **T['mats'].get(key, {})}; target = t.get('target')
            if t.get('even'): k = g & own; b = wide3(col, g, k, pos, .03); md = np.median(col[k], 0); col[g] *= np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7)      # sheen painted into every view is evened out in space
            c = col[g]; c = c * ((np.array(target) / 255 / np.maximum(np.median(col[g & own], 0), .02)) if target else 1.); lum = c @ L; mid = np.median(lum); c = c * (np.clip(mid + t['contrast'] * (lum - mid), .004, 1) / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None])
            if t.get('mottle'): am, sc = t['mottle']; c = c * (1 + am * .6 * noise3(pos[g], sc, 11) + am * .6 * noise3(pos[g], sc * .4, 12))[:, None]
            if t.get('band'):      # the sprite's soft light band down the middle of the leg, front and (weaker) back, dark to the sides: a tone, no shine
                nn, s_ = nor[g], np.sign(pos[g][:, 0]); f_ = np.clip(-nn[:, 1] * .95 + nn[:, 0] * s_ * .30, 0, 1); b_ = np.clip(nn[:, 1], 0, 1); c = c * (1 + t['band'] * (np.maximum(ss(.35, 1, f_), .7 * ss(.4, 1, b_)) - .38))[:, None]
            col[g] = c * (1 - t['ao'] * (1 - ao[g]))[:, None]; orm[g] = np.c_[np.full(g.sum(), t['spec']), np.clip(t['rough'] - .35 * h[g], .15, 1), np.zeros(g.sum())]; relief[g] = t['relief']
    g3 = G(np.random.default_rng(3).normal(size=(N, N)), 1.2).astype('f4'); lc = np.where(((fam == 'Cap') | (fam == 'Collar'))[..., None], [.125, .098, .165], [.105, .085, .062]); col[lin] = (lc[lin] * (1 + .5 * g3[lin])[:, None]) * (.5 + .5 * ao[lin])[:, None]; orm[lin] = [0, 1, 0]; relief[lin] = 0
    if which == 'Head': e = fam == 'Eye'; eyes(col, pos, part); orm[e] = [T['mats']['eye']['spec'], T['mats']['eye']['rough'], 0]; relief[e] = 0
    far = None
    if which == 'Body':
        B = round_things(r'Stud\d'); m = own & is_('vest') & ~lin; d, i = cKDTree(B[:, :3]).query(pos[m]); rr = B[i, 3]; w = 1 - ss(rr, rr + T['ring']['width'], d); col[m] *= (1 - (1 - T['ring']['dark']) * w)[:, None]; print('studs', len(B), 'radius mm', (np.median(B[:, 3]) * 1000).round(1), 'ringed', round(float((w > .3).mean()), 3))
        far = [np.zeros((N, N), bool), col.copy()]; far[0][m] = d < rr * 1.05; far.append(np.zeros((N, N), bool)); far[2][m] = d < rr * .78; B2 = round_things(r'Boot\.._button'); m = own & is_('boot') & ~lin; d, i = cKDTree(B2[:, :3]).query(pos[m]); far[0][m] |= d < B2[i, 3] * 1.05      # LOD2 and LOD3 drop the domes and show these spots
    for n, ms, w_ in (('hat', 'cap', 'Head'), ('vest', 'vest', 'Body'), ('trousers', 'green', 'Body')):
        if w_ != which: continue
        c_ = 1 if n == 'trousers' else 0; soft = (is_(ms) & ~lin).astype('f4'); mask[..., c_] = G(soft, .6); mask[..., c_][lin & (np.isin(fam, ['Cap', 'Collar'])) & (n == 'vest')] = 1; k = own & (soft > .9); c = np.clip(col[k], 0, 1); REG[n] = (luminance(c), c)
    if which != 'Dagger': mask = mask[tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True))]
    nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; nb[lin] = [0, 0, 1]; bad = np.linalg.norm(nb, axis=2) < .5; nb[bad] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[fam == 'Eye'] = [0, 0, 1]
    print(which, 'empty normals', int((bad & own).sum())); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    spot = np.array([152, 150, 152], 'f4') / 255
    if far: u_ = far[2]; col[u_] = spot; mask[u_] = 0;      # under the studs, unseen in LOD0: LOD1 drops the domes and shows them
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', 1024 if S > 512 else 512); save(orm, f'{stem}_orm.png', max(S // 2, 512 if S > 512 else 256)); which != 'Dagger' and save(mask, f'{stem}_region_mask.png', 1024 if S > 1024 else 512)
    if far: fc, fm = far[1], mask.copy(); fc[far[0]] = spot; fm[far[0]] = 0; save(fc, 'm410_far_basecolor.png'); save(fm, 'm410_far_region_mask.png', 1024)
    for i, n in enumerate(mn):
        m = (mat == i) & own & ~lin
        if m.any(): c = col[m]; mx = c.max(1); print(f'{which} {n:7s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
TI = ('m410_a', 'm410_b', 'm410_c'); ramps = {v: {} for v in TI}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for r, (lum, c) in REG.items():
    lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum); x = np.linspace(lo, hi, 16); bins = np.round(np.clip((lum - lo) / (hi - lo), 0, 1) * 15).astype(int); own_ = np.stack([[np.median(srgb_to_linear(c[bins == b])[:, j]) if (bins == b).sum() > 40 else np.nan for j in range(3)] for b in range(16)]); [np.copyto(own_[:, j], np.interp(np.arange(16), np.flatnonzero(np.isfinite(own_[:, j])), own_[np.isfinite(own_[:, j]), j])) for j in range(3)]
    for v in TI:
        t = T['regions'][r]; mid = srgb_to_linear(np.array(t[v]) / 255.); rel = np.maximum(x / med, 1e-3) ** t['g']
        if v == TI[0]: o = own_ * (mid / np.array([np.interp(med, x, own_[:, j]) for j in range(3)])) ** t.get('pull', 1.)      # tier A keeps the painted colours, moved to the native tone
        else: o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; o = np.where(o > .8, .8 + (o - .8) * .3, o)
        ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())
    print(r, 'range', round(float(lo), 4), round(float(hi), 4), 'median', round(float(med), 4), {v: (enc(np.array([np.interp(med, x, np.array(ramps[v][r]['colors'])[:, j]) for j in range(3)])) * 255).round().tolist() for v in TI})
if len(REG) == 3: json.dump(dict(variants=list(TI), materials=[dict(base='M410', prefix='M410', mask='m410_region_mask.png', ramps={v: [ramps[v]['vest'], ramps[v]['trousers']] for v in TI}), dict(base='M410Head', prefix='M410Head', mask='m410_head_region_mask.png', ramps={v: [ramps[v]['hat']] for v in TI})]), open(OUT / 'ramps.json', 'w'))
