"""Paint, step 4: compose.py -> work/maps/ (m226_*.png body 2K, m226_head_*.png 1K, m226_sword_*.png 1K, ramps.json). Settings in tune.json. Always starts from work/repaint/paint_<set>.npz,
never from an earlier result."""
import json, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); rig = np.load(P / 'work/frozen/rig.npz'); names = [str(x) for x in rig['parts']]; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); N = 2048; G = ndimage.gaussian_filter
TIERS = ('m226_a', 'm226_b', 'm226_c'); TONE = np.array(T['skin']['target']) / 255; EYE = np.load(P / 'work/skin_cage.npz')['iris']
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space and not in the picture: chart borders stay invisible"""
    lo = pos[m].min(0) - .03; h = .005; sh = np.ceil((pos[m].max(0) + .03 - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
def eyes(col, pos, part):
    """round iris whatever the mesh's rim does: dull white, fibres, soft dark limbal ring, pupil, one small light"""
    E = T['eye']; V, F, fm = rig['v'], rig['f'], rig['mat']; mats = [str(x) for x in rig['mats']]
    for s in 'LR':
        i = names.index('Eye.' + s); k = rig['part'][F[:, 0]] == i; pu, ir = (V[np.unique(F[k & (fm == mats.index(m))])] for m in ('sole', 'iris')); c = (pu.min(0) + pu.max(0)) / 2; m = part == i; X = pos[m] - c; r = np.hypot(X[:, 0], X[:, 2]); a = np.arctan2(X[:, 2], X[:, 0]); ri = np.percentile(np.hypot(*(ir - c)[:, [0, 2]].T), 97); rp = np.percentile(np.hypot(*(pu - c)[:, [0, 2]].T), 90)
        fib = .86 + .10 * np.sin(a * 23 + 3 * np.sin(a * 5)) + .09 * np.sin(a * 41 + 1.3) + .22 * ss(rp * 1.0, rp * 1.7, r) * (1 - ss(ri * .75, ri, r)); white, iris, ring = (np.array(E[x]) / 255 for x in ('white', 'iris', 'ring')); up = ss(-.0005, .0032, X[:, 2])
        q = iris[None] * fib[:, None] * (1 - .30 * up)[:, None]; t = (ss(.72 * ri, .95 * ri, r) * .85)[:, None]; q = q * (1 - t) + ring * t; w = white[None] * (1 - E['lid_shade'] * up - .25 * ss(.0085, .0125, np.abs(X[:, 0])))[:, None]; t = ss(ri * .90, ri * 1.12, r)[:, None]; q = q * (1 - t) + w * t; t = (1 - ss(rp * .82, rp * 1.12, r))[:, None]; q = q * (1 - t) + np.array([.030, .028, .028]) * t
        h = np.exp(-((X[:, 0] + .36 * ri) ** 2 + (X[:, 2] - .38 * ri) ** 2) / (.17 * ri) ** 2)[:, None] * E['light']; col[m] = q * (1 - h) + np.array([.86, .86, .88]) * h; print('eye', s, 'iris mm', round(ri * 1000, 2), 'pupil', round(rp * 1000, 2))
REG = {}
for which, stem, S in (('Body', 'm226', 2048), ('Head', 'm226_head', 1024), ('Sword', 'm226_sword', 1024)):
    if os.environ.get('ONLY', which) != which: continue
    q = np.load(P / f'work/geo_{which}.npz'); R = raster.load(which, N); part, pos, nor = R['part'], R['pos'], R['nor']; own = part >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, nor = part[near], pos[near], nor[near]; z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h, mat, lin = z['col'].copy(), z['h'], z['mat'][near], z['lin'][near]
    mn = [str(x) for x in np.load(P / f'work/{which}_mat.npz')['names']]; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; pn = np.array(names)[part]; fam = np.array([n.split('.')[0].split('_')[0].rstrip('0123456789') for n in names])[part]; orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); skin = mat == mn.index('skin')
    for s in dict(Head=('Skin',), Body=('Hand.L', 'Hand.R'), Sword=())[which]:       # broad patches of another tone are evened out, pores, creases and blush stay; then the middle tone goes to the target
        m = own & (pn == s) & skin; lum = col @ L; md0 = np.median(lum[m]); hairy = m & (lum < .5 * md0); k = m & (lum > .6 * md0)
        b = wide3(col, m, k, pos, .016 if s == 'Skin' else .010); md = np.median(col[k], 0); f = (md / np.maximum(b, .03)) ** T['skin']['even']; keep = 1 - G(hairy.astype('f4'), 1.2)[m][:, None]; col[m] *= 1 + (np.clip(f, .6, 1.7) - 1) * keep
        ref = k if s != 'Skin' else k & (pos[..., 1] < -.09) & (pos[..., 2] > 1.52); md = np.median(col[ref], 0); g = TONE / md; w = 1 - G(hairy.astype('f4'), .8)[..., None] * .9; col[m] = (col * (1 + (g - 1) * w))[m]; print(s, 'median before', (md * 255).round(), 'after', (np.median(col[ref], 0) * 255).round())
    for i, n in enumerate(mn):
        if n in ('eye', 'iris'): continue
        for pt in [None] + [x.split('@')[1] for x in T['mats'] if x.startswith(n + '@')]:
            m = (mat == i) & ((fam == pt) if pt else ~np.isin(fam, [x.split('@')[1] for x in T['mats'] if x.startswith(n + '@')]))
            if not (m & own).any(): continue
            t = {**T['mats']['default'], **T['mats'].get(n, {}), **T['mats'].get(f'{n}@{pt}', {})}; k = m & own & ~lin
            if t.get('even') and k.any(): b = wide3(col, m, k, pos, .025); md = np.median(col[k], 0); col[m] *= np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7)      # sheen painted into every view is evened out in space
            c = col[m]; g_ = (np.array(t['target']) / 255 / np.maximum(np.median(col[k if k.any() else m], 0), .02)) if 'target' in t else 1.; c = c * g_; lum = c @ L; mid = np.median(lum); c = c * (np.clip(mid + t['contrast'] * (lum - mid), 0, 1) * t['gain'] / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); col[m] = c * ((1 - t['ao'] * (1 - ao[m]))[:, None] ** (np.array([.7, 1.05, 1.15]) if n == 'skin' else 1.))      # shade on skin stays warm
            orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    if which == 'Body':                                    # the inner side of the shoulder flaps is dark
        s_ = np.sign(pos[..., 0]); out = pos - np.stack([s_ * .165, np.full_like(s_, -.015), np.full_like(s_, 1.335)], -1); inn = (fam == 'Flap') & ((nor * out).sum(-1) < 0); col *= (1 - (1 - T['flap_inside']) * G(inn.astype('f4'), 1.5))[..., None]; print('flap inside texels', int((inn & own).sum()), 'outside', int(((fam == 'Flap') & ~inn & own).sum())); orm[..., 0] *= 1 - .8 * inn
        mask = np.zeros((N, N, 4), 'f4'); mask[..., 0] = G((mat == mn.index('green')).astype('f4'), .6); m = own & (mask[..., 0] > .9); REG['green'] = (luminance(np.clip(col[m], 0, 1)), np.clip(col[m], 0, 1), ~(lin | inn)[m])
    if which == 'Head':
        eyes(col, pos, part); e = np.char.startswith(pn, 'Eye'); orm[e] = [T['mats']['eye']['spec'], T['mats']['eye']['rough'], 0]; relief[e] = 0; no = (pn == 'Skin') & (mat == mn.index('sole')); col[no] = np.minimum(col[no], np.array([.11, .055, .045])); d = ndimage.distance_transform_edt(~(no & own)); r = ss(7, 1, d) * (pn == 'Skin'); orm[..., 0] *= 1 - .85 * r; orm[..., 1] = orm[..., 1] * (1 - r) + .95 * r
        print('dark skin texels (lips line, nostrils)', int((no & own).sum()))
    nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; nb[lin] = [0, 0, 1]; bad = np.linalg.norm(nb, axis=2) < .5; nb[bad] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[np.char.startswith(pn, 'Eye')] = [0, 0, 1]
    print(which, 'empty normals', int((bad & own).sum())); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)      # per channel: Pillow would multiply a mask by its empty alpha
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', 512 if which == 'Sword' else 1024); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); which == 'Body' and save(mask, f'{stem}_region_mask.png', 1024); np.savez(P / f'work/repaint/graded_{which}.npz', col=(np.clip(col, 0, 1) * 255).astype('u1'))
    for i, n in enumerate(mn):
        m = (mat == i) & own & ~lin
        if m.any(): c = col[m]; mx = c.max(1); print(f'{which} {n:9s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
ramps = {v: {} for v in TIERS}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for r, (lum, c, main) in REG.items():
    lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum[main]); x = np.linspace(lo, hi, 16); bins = np.round(np.clip((lum - lo) / (hi - lo), 0, 1) * 15).astype(int); own_ = np.stack([[np.median(srgb_to_linear(c[bins == b])[:, j]) if (bins == b).sum() > 40 else np.nan for j in range(3)] for b in range(16)]); [np.copyto(own_[:, j], np.interp(np.arange(16), np.flatnonzero(np.isfinite(own_[:, j])), own_[np.isfinite(own_[:, j]), j])) for j in range(3)]
    for v in ramps:
        t = T[r][v]; mid = srgb_to_linear(np.array(t['mid']) / 255.); rel = np.maximum(x / med, 1e-3) ** t['g']
        if v == 'm226_a': o = own_ * (mid / np.array([np.interp(med, x, own_[:, j]) for j in range(3)])) ** t.get('pull', .8)      # tier A keeps the painted colours, moved to the native tone
        else: o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; o = np.where(o > .8, .8 + (o - .8) * .3, o)
        ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())
    print(r, 'range', round(float(lo), 4), round(float(hi), 4), 'median', round(float(med), 4), {v: (enc(np.array([np.interp(med, x, np.array(ramps[v][r]['colors'])[:, j]) for j in range(3)])) * 255).round().tolist() for v in ramps})
if REG: json.dump(dict(variants=list(ramps), materials=[dict(base='M226', prefix='M226', mask='m226_region_mask.png', ramps={v: [ramps[v]['green']] for v in ramps})]), open(OUT / 'ramps.json', 'w'))
