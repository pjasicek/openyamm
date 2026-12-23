"""Paint, step 4: compose.py -> work/maps/ (m312_*.png body 2K, m312_head_*.png 1K, ramps.json). Settings in tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); names = [str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]; base = np.array([n.split('.')[0] for n in names]); L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); N = 2048; G = ndimage.gaussian_filter; REG = {}
MATS = ['', 'Skin', 'Hand', 'Eyes', 'Mouth', 'Hair', 'Bun', 'Ringlets', 'Pearls', 'Gold', 'Dress', 'DressIn', 'Stripe', 'Linen', 'LinenIn', 'Sleeve', 'Cuff', 'Frill', 'Lace', 'LaceB', 'Eyelets', 'Scissors', 'Shoe', 'Leg']; ALIAS = dict(DressIn='Dress', Stripe='Dress', LinenIn='Linen', Sleeve='Linen', Cuff='Linen', Frill='Linen', Leg='Linen', LaceB='Lace'); LINEN = ('Linen', 'LinenIn', 'Sleeve', 'Cuff', 'Frill', 'Leg'); DRESS = ('Dress', 'DressIn', 'Stripe')
def wide(a, m, s): return G(np.where(m, a, 0), s) / np.maximum(G(m.astype('f4'), s), 1e-3)
def skin_tone():                                           # the neck's and jaw's own tone: chest, ears and both hands are brought to it
    z = np.load(P / 'work/repaint/paint_Head.npz'); R = raster.load('Head', N); p = R['pos']; m = (z['grp'] == 1) & (R['part'] >= 0) & (z['best'] > .5) & (p[..., 1] < -.08) & (p[..., 2] > 1.27) & (p[..., 2] < 1.50); c = z['col'][m]; return np.median(c[(c @ L) > np.percentile(c @ L, 30)], 0)
TONE = skin_tone(); print('skin tone', TONE.round(3))
for which, stem, S in (('Body', 'm312', 2048), ('Head', 'm312_head', 1024)):
    q = np.load(P / f'work/geo_{which}.npz'); R = raster.load(which, N); own = R['part'] >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); pos, nor = R['pos'][near], R['nor'][near]; z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h = z['col'].copy(), z['h']; pn = np.array(MATS)[z['grp']][near]; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255
    orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4'); flower = np.zeros((N, N), 'f4')
    if which == 'Body':                                    # linen of every part to one tone and brightness (the picture model drifts), embroidery taken out first
        vio = (col[..., 2] - col[..., 1]) / np.maximum(col.max(2), .05); flower = ss(.045, .11, G(vio, 1.0)) * np.isin(pn, ('Linen',)) * (np.isin(R['part'][near], [names.index('Apron'), names.index('Pocket')])); print('embroidery, share of the apron', round(float(flower[pn == 'Linen'].mean()), 3)); tone = np.array(T['linen']['tone'])
        for i, nm in enumerate(names):
            m = np.isin(pn, LINEN) & (R['part'][near] == i) & (flower < .1)
            if m.sum() < 500: continue
            md = np.median(col[m & own], 0); g = T['linen']['luma'] * tone / (tone @ L) / np.maximum(md, .05); g = np.clip(g, .6, 1.6); k = np.isin(pn, LINEN) & (R['part'][near] == i); col[k] = col[k] * (1 + (g - 1) * (1 - flower[k])[:, None]); print('  linen', nm, md.round(2), '->', np.median(col[m & own], 0).round(2))
    for s in ('Skin',) if which == 'Head' else ('Hand.L', 'Hand.R'):       # hands to the neck's tone; broad blotches are evened a little, pores, creases, blush and spots stay
        m = own & (np.array(names)[np.maximum(R['part'], 0)] == s); lum = col @ L; k = m & (lum > .5 * np.median(lum[m]))
        if s != 'Skin':
            for c in range(3): b = wide(col[..., c], k, 60); f = (TONE[c] / np.maximum(b, .03)) ** T['skin']['even']; t = np.clip(G(k.astype('f4'), 60) * 3, 0, 1); col[..., c][m] = (col[..., c] * (1 + (f - 1) * t))[m]
            md = np.median(col[k], 0); col[m] *= np.clip(TONE / md, .7, 1.4); print(s, 'before', md.round(3), 'after', np.median(col[k], 0).round(3))
    for n in np.unique(pn):
        t = {**T['parts']['default'], **T['parts'].get(ALIAS.get(n, n), {}), **T['parts'].get(n, {})}; m = pn == n; c = col[m] * np.array(t['gain']); lum = c @ L; mid = np.median(lum); c = c * (np.clip(mid + t['contrast'] * (lum - mid), 0, 1) / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); col[m] = c * (1 - t['ao'] * (1 - ao[m]))[:, None]; orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .3 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    if which == 'Head':
        hair = np.isin(pn, ('Hair', 'Bun', 'Ringlets')).astype('f4'); m = own & (pn == 'Skin'); d = (col[..., 0] - col[..., 2]) / np.maximum(col @ L, .05); yel = (col[..., 1] - col[..., 2]) / np.maximum(col[..., 0] - col[..., 2], .03); x, y, zz = np.abs(pos[..., 0]), pos[..., 1], pos[..., 2]
        B = T.get('brow', dict(x=[.012, .030, .050, .072, .090], z=[1.512, 1.522, 1.527, 1.522, 1.508], half=.013)); line = np.interp(x, B['x'], B['z']); brow = m & (x > B['x'][0] - .004) & (x < B['x'][-1] + .006) & (np.abs(zz - line) < B['half']) & (y < -.05); med = np.median(yel[m]); around = m & (y < -.05) & (x > B['x'][0]) & (x < B['x'][-1]) & (np.abs(zz - line) > B['half'] * 1.1) & (np.abs(zz - line) < B['half'] * 1.8); med_b = np.median(yel[around]); w = ss(med_b + .03, med_b + .10, G(yel, 1.2)) * brow * ss(B['half'], B['half'] * .7, np.abs(zz - line)) * T['brow'].get('dye', 1) * ss(B['x'][0] - .004, B['x'][0] + .010, x) * ss(B['x'][-1] + .006, B['x'][-1] - .016, x)
        hr = G(w, 1.2) / max(T['brow'].get('dye', 1), 1e-3); k_ = T['brow'].get('skin', 0) * hr; sk_ = np.median(col[around], 0); col = col * (1 - k_[..., None]) + (sk_ * np.clip((col @ L) / max(float(np.median((col @ L)[around])), .05), .55, 1.05)[..., None]) * k_[..., None]; col *= (1 - T['brow'].get('dark', 0) * hr)[..., None]      # the painted hairs go to the skin's hue, a little darker; about half of the tier's hair colour comes on top
        dd = cKDTree(pos[own & (hair > 0)][::7]).query(pos[m], distance_upper_bound=.010)[0]; near_h = np.zeros((N, N), bool); near_h[m] = np.isfinite(dd); w = np.maximum(w, ss(med + .08, med + .20, G(yel, .8)) * near_h); mask[..., 0] = np.maximum(hair, G(w, .7)); print('brow weight', round(float(w[brow].mean()), 3), 'hairline', round(float(w[near_h].mean()), 3)); regions = ('hair',)
    else: mask[..., 0] = np.maximum(np.isin(pn, DRESS), flower); regions = ('dress',)
    for i, r in enumerate(regions): m = own & (mask[..., i] > .9); REG[r] = (luminance(np.clip(col[m], 0, 1)), np.clip(col[m], 0, 1), np.isin(pn[m], ('Hair', 'Bun') if r == 'hair' else ('Dress',)))
    if which == 'Body':                                    # the embroidery threads take the dress's middle brightness, so that every palette dyes them like its dress
        med = np.median((col @ L)[own & (pn == 'Dress')]); f = flower > .5; lm = np.median((col @ L)[f]) if f.any() else med; g = 1 + (np.clip(1.25 * med / max(lm, .02), .5, 2) - 1) * flower; col *= g[..., None]; print('threads', round(float(lm), 3), 'dress', round(float(med), 3))
    nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; hh = G(h, .7) + .5 * G(flower, .8); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6); nb[np.isin(pn, ('Eyes', 'Mouth'))] = [0, 0, 1]
    cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)      # per channel: Pillow would multiply a mask by its empty alpha
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', 1024); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); save(mask, f'{stem}_region_mask.png', 1024); print('mask', which, [round(float((np.asarray(c) > 127).mean()), 3) for c in Image.open(OUT / f'{stem}_region_mask.png').split()])
    for n in np.unique(pn[own]): m = (pn == n) & own; c = col[m]; mx = c.max(1); print(f'{which} {n:9s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f}')
V = [f'm312_{a}{b}' for a in 'abc' for b in '123']; ramps = {v: {} for v in V}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for r, (lum, c, main) in REG.items():
    lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum[main]); x = np.linspace(lo, hi, 16); k = np.clip((lum - lo) / (hi - lo), 0, 1) * 15; bins = np.round(k).astype(int); own_ = np.stack([[np.median(srgb_to_linear(c[bins == b])[:, j]) if (bins == b).sum() > 40 else np.nan for j in range(3)] for b in range(16)]); [np.copyto(own_[:, j], np.interp(np.arange(16), np.flatnonzero(np.isfinite(own_[:, j])), own_[np.isfinite(own_[:, j]), j])) for j in range(3)]
    for v in V:
        t = T[r][v]; mid = srgb_to_linear(np.array(t['mid']) / 255.); rel = np.maximum(x / med, 1e-3) ** t['g']
        if 'pull' in t: o = own_ * (mid / np.array([np.interp(med, x, own_[:, j]) for j in range(3)])) ** t['pull']      # the first look keeps the painted colours, moved to its tone
        else: o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; top = o.max(1, keepdims=True); o = o * np.where(top > .62, .62 + .22 * (1 - np.exp(-(top - .62) / .22)), top) / np.maximum(top, 1e-6)      # highlights are held back as a whole colour, never per channel (that turned gold green)
        ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())
    print(r, 'range', round(float(lo), 4), round(float(hi), 4), 'median', round(float(med), 4), {v: (enc(np.array([np.interp(med, x, np.array(ramps[v][r]['colors'])[:, j]) for j in range(3)])) * 255).round().astype(int).tolist() for v in V})
json.dump(dict(variants=V, materials=[dict(base='M312', prefix='M312', mask='m312_region_mask.png', ramps={v: [ramps[v]['dress']] for v in V}), dict(base='M312Head', prefix='M312Head', mask='m312_head_region_mask.png', ramps={v: [ramps[v]['hair']] for v in V})]), open(OUT / 'ramps.json', 'w'))
