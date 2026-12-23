"""Paint, step 4: maps.py -> work/maps/ (m170_*.png body 2K, m170_head_*.png 1K, ramps.json). Settings in tune.json (luma = median brightness of a part, measured against the native sprite and in the game). Always starts from work/repaint/paint_<set>.npz, never from an earlier result."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; base = np.array([n.split('.')[0].rstrip('0123456789') for n in names]); L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); N = 2048; G = ndimage.gaussian_filter; REG = {}
def wide(a, m, s): return G(np.where(m, a, 0), s) / np.maximum(G(m.astype('f4'), s), 1e-3)
def skin_tone():                                           # the face's own middle tone: neck, ears and both hands are brought to it
    z = np.load(P / 'work/repaint/paint_Head.npz'); R = raster.load('Head', N); p = R['pos']; m = (R['part'] == names.index('Skin')) & (z['best'] > .5) & (p[..., 1] < -.09) & (p[..., 2] > 1.655) & (p[..., 2] < 1.785); c = z['col'][m]; return np.median(c[(c @ L) > np.percentile(c @ L, 30)], 0)
TONE = skin_tone(); print('skin tone', TONE.round(3))
def eyes(col, part, pos):                                   # one clear gaze, after the painted face: pale grey-green iris with a dark rim under the upper lid, black pupil, greyish whites, dark and red in the corners
    g = np.load(P / 'work/rig.npz'); fp = g['part'][g['f'][:, 0]]; t = T['eye']
    for e, side in (('Eye.R', -1), ('Eye.L', 1)):
        v = g['v'][np.unique(g['f'][fp == names.index(e)])]; x = np.linalg.lstsq(np.c_[2 * v, np.ones(len(v))], (v ** 2).sum(1), rcond=None)[0]; c, r = x[:3], np.sqrt(x[3] + x[:3] @ x[:3]); m = part == names.index(e); d = pos[m] - c; d /= np.linalg.norm(d, axis=1)[:, None]; o = np.array([side * t['out'], 0, t['up']]) / r; o[1] = -np.sqrt(1 - o @ o); s = np.arccos(np.clip(d @ o, -1, 1)) * r * 1000; an = np.arctan2(d[:, 2] - o[2], d[:, 0] - o[0]); ln = lambda q: np.array(q)[None]
        w = ln(t['white']) * (1 - .45 * ss(.45, .95, np.abs(d[:, 0]) * r / .0142))[:, None]; w = w * (1 - ln([.0, .35, .35]) * ss(.6, .98, np.abs(d[:, 0]))[:, None]); ray = .88 + .12 * np.sin(an * 23 + 2 * np.sin(an * 7)); i = ln(t['iris']) * (ray * (1.12 - .25 * ss(2.2, 5.2, s)))[:, None]; i = i * (1 - .72 * ss(4.6, 5.7, s))[:, None]; q = i * (1 - ss(5.6, 6.2, s))[:, None] + w * ss(5.6, 6.2, s)[:, None]; k = ss(1.9, 2.5, s)[:, None]; q = q * k + .012 * (1 - k); q = q * (1 - .55 * ss(.12, .42, d[:, 2]))[:, None]; col[m] = q
for which, stem, S in (('Body', 'm170', 2048), ('Head', 'm170_head', 1024)):
    q = np.load(P / f'work/geo_{which}.npz'); R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); part, pos = part[tuple(near)], pos[tuple(near)]; z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h, band = z['col'].copy(), z['h'], z['band']; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; pn = np.where(band > .5, 'band', base[part]); 
    if which == 'Head': eyes(col, part, pos)
    orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4')
    for s in ('Skin',) if which == 'Head' else ('Hand.L', 'Hand.R'):       # broad patches of another tone are evened out, pores, creases, blush and spots stay
        m = own & (np.array(names)[part] == s); lum = col @ L; k = m & (lum > .55 * np.median(lum[m]))
        for c in range(3): b = wide(col[..., c], k, 42); f = (TONE[c] / np.maximum(b, .03)) ** T['skin']['even']; t = np.clip(G(k.astype('f4'), 42) * 3, 0, 1); f = 1 + (f - 1) * t; col[..., c][m] = (col[..., c] * f)[m]
        md = np.median(col[k], 0); g = np.clip(TONE / md, .7, 1.4) if s != 'Skin' else 1; col[m] = col[m] * g * np.array(T['skin']['gain']); print(s, 'median before', md.round(3), 'after', np.median(col[k], 0).round(3))
        lum = col @ L; b = wide(lum, m, 46); f = np.maximum(G(np.where(m, lum, b), 3) / np.maximum(b, .03), 1e-3); f = np.where(f > 1.07, (1.07 + (f - 1.07) * .25) / f, 1); col[m] = (col * f[..., None])[m]      # painted highlights (chin, forehead) are toned down: the game lights the face itself
    for n in np.unique(pn):
        t = {**T['parts']['default'], **T['parts'].get(n, {})}; m = pn == n; c = col[m]; lum = c @ L; mid = np.median(lum); c = c * (np.clip(mid + t['contrast'] * (lum - mid), 0, 1) / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); c = c * np.array(t['gain']); c = c * (t['luma'] / max(np.median(c @ L), .01)) if 'luma' in t else c; col[m] = c * (1 - t['ao'] * (1 - ao[m]))[:, None]; orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    if which == 'Head': regions = ()
    else: mask[..., 0], mask[..., 1] = np.isin(pn, ('Tunic', 'Skirt', 'ZHem', 'ZSleeve')) * (1 - band), np.isin(pn, ('Banner', 'ZBanner')) * 1.; regions = ('robe', 'banner')
    for i, r in enumerate(regions): m = own & (mask[..., i] > .9); REG[r] = (luminance(np.clip(col[m], 0, 1)), which, np.clip(col[m], 0, 1), np.isin(pn[m], ('Tunic', 'Skirt') if r == 'robe' else ('Banner', 'ZBanner')))
    nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; 
    if which == 'Head':                                    # the pleats of the collar fade out before their ragged end near the neck ring
        row = np.load(P / 'work/Head_zone.npz')['row']; k = (row >= 0).astype('f4'); fl = np.stack([G(nb[..., c] * k, 22) for c in range(3)], -1) / np.maximum(G(k, 22), .02)[..., None]; f = ((1 - ss(.36, .50, row)) * k)[..., None]; nb = nb * (1 - f) + fl * f
    else:                                                  # banners: steps in the folds are softened (they drew hard black slits)
        k = np.isin(pn, ('Banner', 'ZBanner')); st = G((k & (nb[..., 2] < .62)).astype('f4'), 1.5); f = np.clip(st * 2.2, 0, 1)[..., None] * k[..., None]; kk = k.astype('f4'); fl = np.stack([G(nb[..., c] * kk, 6) for c in range(3)], -1) / np.maximum(G(kk, 6), .02)[..., None]; nb = nb * (1 - f) + fl * f
    hh = G(h, .7)
    hh = hh + .30 * G(band, .8) - .25 * z['stitch']      # the border is sewn on: a small step and a sunk seam
    nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6); nb[pn == 'Eye'] = [0, 0, 1]
    cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)      # per channel: Pillow would multiply a mask by its empty alpha
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', 1024); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); save(mask, f'{stem}_region_mask.png', 1024)
    for n in np.unique(pn[own]): m = (pn == n) & own; c = col[m]; mx = c.max(1); print(f'{which} {n:11s} luma {(c @ L).mean():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f}')
ramps = {v: {} for v in ('m170_a', 'm170_b', 'm170_c')}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for r, (lum, which, c, main) in REG.items():
    lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum[main]); x = np.linspace(lo, hi, 16); k = np.clip((lum - lo) / (hi - lo), 0, 1) * 15; bins = np.round(k).astype(int); own_ = np.stack([[np.median(srgb_to_linear(c[bins == b])[:, j]) if (bins == b).sum() > 40 else np.nan for j in range(3)] for b in range(16)]); [np.copyto(own_[:, j], np.interp(np.arange(16), np.flatnonzero(np.isfinite(own_[:, j])), own_[np.isfinite(own_[:, j]), j])) for j in range(3)]
    for v in ramps:
        t = T[r][v]; mid = srgb_to_linear(np.array(t['mid']) / 255.); rel = np.maximum(x / med, 1e-3) ** t['g']
        if v == 'm170_a': o = own_ * (mid / np.array([np.interp(med, x, own_[:, j]) for j in range(3)])) ** T[r][v].get('pull', .8)      # tier A keeps the painted colours, moved to the native tone
        else: o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; o = np.where(o > .8, .8 + (o - .8) * .3, o)
        o = o * (1 + T[r][v].get('lift', 0) * (1 - np.clip((np.arange(16) - 7) / 8, 0, 1)))[:, None]      # lighter dark and middle steps, same saturation
        ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())
    print(r, 'range', round(float(lo), 4), round(float(hi), 4), 'median', round(float(med), 4), {v: (enc(np.array([np.interp(med, x, np.array(ramps[v][r]['colors'])[:, j]) for j in range(3)])) * 255).round().tolist() for v in ramps})
json.dump(dict(variants=list(ramps), materials=[dict(base='M170', prefix='M170', mask='m170_region_mask.png', ramps={v: [ramps[v]['robe'], ramps[v]['banner']] for v in ramps})]), open(OUT / 'ramps.json', 'w'))
