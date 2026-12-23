"""Paint, step 4: compose.py -> work/maps/ (m428_*.png body 2K, m428_head_*.png 1K, ramps.json). Settings: tune.json "paint". Always starts from work/repaint/paint_<set>.npz, never from an
earlier result. Only the green wool is a tier region; linen, hair, skin, leather and brass (eyelets too) keep their own colours in every tier."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text())['paint']; names, base = raster.names(); L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); N = 2048; G = ndimage.gaussian_filter
WOOL = ('Bodice', 'Welt', 'Strap', 'Overskirt', 'Armband', 'Lining_Overskirt', 'Lining_Bodice')
def wide(a, m, s): return G(np.where(m, a, 0), s) / np.maximum(G(m.astype('f4'), s), 1e-3)
def skin_tone():                                           # the face's own middle tone: neck, ears and both hands are brought to it
    z = np.load(P / 'work/repaint/paint_Head.npz'); R = raster.load('Head', N); p = R['pos']; m = (R['part'] == names.index('Skin')) & (z['best'] > .5) & (p[..., 1] < -.09) & (p[..., 2] > 1.55) & (p[..., 2] < 1.66); c = z['col'][m]; return np.median(c[(c @ L) > np.percentile(c @ L, 30)], 0)
TONE = skin_tone(); print('skin tone', (TONE * 255).round())
HEAD = sys.argv[1:] == ['Head']      # only the head's maps, for a look
for which, stem, S in (('Body', 'm428', 2048), ('Head', 'm428_head', 1024))[HEAD:]:
    q = np.load(P / f'work/geo_{which}.npz'); R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos = part[near], pos[near]; z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h, brass = z['col'].copy(), z['h'], z['brass'][near]; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; pn = np.where(brass, 'Eyelet', base[part]); full = np.array(names)[part]
    nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; badn = own & ((np.linalg.norm(nb, axis=2) < .7) | (nb[..., 2] < .12)); badn = ndimage.binary_dilation(badn, iterations=2) & own; ix_ = ndimage.distance_transform_edt(badn | ~own, return_distances=False, return_indices=True); nb[badn] = nb[tuple(ix_)][badn] * .5 + np.array([0, 0, .5]); print(which, 'normals the bake missed, share', round(float(badn.sum() / own.sum()), 4)); near_bad = ndimage.binary_dilation(badn, iterations=4) & own; ix_ = ndimage.distance_transform_edt(near_bad | ~own, return_distances=False, return_indices=True); ao = np.where(near_bad, np.maximum(ao, ao[tuple(ix_)]), ao)      # the same rays also gave black occlusion
    orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4')
    for s in ('Skin',) if which == 'Head' else ('Hand.L', 'Hand.R'):       # broad patches of another tone are evened out; pores, creases, lips and blush stay
        m = own & (full == s); lum = col @ L; k = m & (lum > .55 * np.median(lum[m]))
        for c in range(3): b = wide(col[..., c], k, 60); f = (TONE[c] / np.maximum(b, .03)) ** T['skin']['even']; t = np.clip(G(k.astype('f4'), 60) * 3, 0, 1); f = 1 + (f - 1) * t; col[..., c][m] = (col[..., c] * f)[m]
        md = np.median(col[k], 0); g = np.clip(TONE / md, .7, 1.4) if s != 'Skin' else 1; col[m] = col[m] * g * np.array(T['skin']['gain']) * np.array(T['skin']['gain_head' if s == 'Skin' else 'gain_hand']); lum = col @ L; hp = lum - wide(lum, m, 2.5); col[m] = col[m] * np.clip(1 + T['skin']['fine'] * hp / np.maximum(lum, .05), .8, 1.25)[m][:, None]; print(s, 'median', (md * 255).round(), '->', (np.median(col[k], 0) * 255).round())
    for n in np.unique(pn):
        t = {**T['parts']['default'], **T['parts'].get(n, T['parts'].get('Lining', {}) if n.startswith('Lining') else {})}; m = pn == n; c = col[m]; lum = c @ L; mid = np.median(lum); c = c * (np.clip(mid + t['contrast'] * (lum - mid), 0, 1) / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None])
        if 'even' in t: f_ = np.zeros((N, N), 'f4'); f_[m] = c @ L; b_ = wide(f_, m, 40)[m]; c = c * ((np.median(b_) / np.maximum(b_, .02)) ** t['even'])[:, None]      # chalky patches of the painting
        if 'floor' in t: lum = c @ L; q_ = t['floor'] * mid; new = np.where(lum < q_, q_ - (q_ - lum) * .25, lum); c = np.where((lum < .5 * q_)[:, None], np.median(c, 0) / max(np.median(lum), .01), c / np.maximum(lum, 1e-4)[:, None]) * new[:, None]      # black holes between the locks, not strands
        if 'mid' in t: md = np.median(c[own[m]], 0); c = c * (np.array(t['mid']) / 255 / np.maximum(md, .01)) ** t.get('pull', 1.)
        sh = (1 - np.maximum(G(ao, t.get('aosoft', 0))[m] if t.get('aosoft') else ao[m], t.get('aomin', 0)))[:, None]; tint = np.array(t.get('shade', [1., 1., 1.])); col[m] = c * (1 - t['ao'] * sh * tint); orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    if which == 'Head':      # the last centimetres of the side locks came out near black (nothing of the paint reaches the tips)
        for n in ('Hair_lock',): m = pn == n; zz = pos[..., 2][m]; lo_ = pos[..., 2][m & own].min(); c = col[m]; lum = c @ L; md = np.median(c, 0); want = np.maximum(lum, .8 * (md @ L)); k = 1 - ss(lo_ + .05, lo_ + .09, zz); c2 = md / (md @ L) * want[:, None]; col[m] = c + (c2 - c) * k[:, None]
        m = own & np.char.startswith(full.astype(str), 'Hair'); lum = col @ L; md = np.median(lum[m]); up = 1 + T['hair_slits'] * (1 - ss(.55 * md, .85 * md, lum)); print('hair slits lighter, share', round(float((up[m] > 1.02).mean()), 3), 'darkest percent', (np.percentile(lum[m], [1, 5, 50]) * 255).round()); col = np.where(m[..., None], col * up[..., None], col)
    wool = np.isin(pn, WOOL)
    if which == 'Body': mask[..., 0] = wool
    hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6); nb[pn == 'Eye'] = [0, 0, 1]; cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', 1024); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512)
    if which == 'Body': save(mask, f'{stem}_region_mask.png', 1024); m = own & wool; wl = luminance(np.clip(col[m], 0, 1)); wc = np.clip(col[m], 0, 1); main = ~np.char.startswith(pn[m], 'Lining')
    for n in np.unique(pn[own]): k = (pn == n) & own; x = col[k]; mx = x.max(1); print(f'{which} {n:16s} {k.sum():7d} colour {(np.median(x, 0) * 255).round()} luma sd {(x @ L).std():.3f} sat {np.mean((mx - x.min(1)) / np.maximum(mx, .01)):.3f}')
if HEAD: sys.exit()
lo, hi = np.percentile(wl, [.5, 99.5]); med = np.median(wl[main]); x = np.linspace(lo, hi, 16); bins = np.round(np.clip((wl - lo) / (hi - lo), 0, 1) * 15).astype(int); own_ = np.stack([[np.median(srgb_to_linear(wc[bins == b])[:, j]) if (bins == b).sum() > 40 else np.nan for j in range(3)] for b in range(16)]); [np.copyto(own_[:, j], np.interp(np.arange(16), np.flatnonzero(np.isfinite(own_[:, j])), own_[np.isfinite(own_[:, j]), j])) for j in range(3)]; ramps = {}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for v, t in T['wool'].items():
    mid = srgb_to_linear(np.array(t['mid']) / 255.); rel = np.maximum(x / med, 1e-3) ** t['g']
    if v == 'm428_a': o = own_ * (mid / np.array([np.interp(med, x, own_[:, j]) for j in range(3)])) ** t.get('pull', .8)      # tier A keeps the painted colours, moved to the native tone
    else: o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; o = np.where(o > .8, .8 + (o - .8) * .3, o)
    ramps[v] = [dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())]; print(v, 'middle', (enc(np.array([np.interp(med, x, o[:, j]) for j in range(3)])) * 255).round())
json.dump(dict(variants=list(ramps), materials=[dict(base='M428', prefix='M428', mask='m428_region_mask.png', ramps=ramps)]), open(OUT / 'ramps.json', 'w'))
