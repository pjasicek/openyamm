"""Paint, step 4: compose.py -> work/maps/ (m422_*.png body 2K, m422_head_*.png 1K, ramps.json). Settings in tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result.
Regions for the tiers: body R = coat, G = cape with collar and bands; head R = hair, brows and the hairs of the hairline."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; NM = np.array(names); base = np.array([n.split('.')[0] for n in names])
L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); N = 2048; G = ndimage.gaussian_filter; REG = {}; EZ = 1.540
GOLD = ('Belt', 'Buckle', 'Brooch', 'Clasps', 'Neck_rim', 'Collar_rim', 'Front', 'band')


def wide(a, m, s): return G(np.where(m, a, 0), s) / np.maximum(G(m.astype('f4'), s), 1e-3)


def noise(p, f, seed):
    """soft value noise in space, for wear that ignores the UV seams"""
    r = np.random.default_rng(seed); q = p * f; o = 0
    for k in range(3): d = r.normal(size=(3, 3)); o = o + np.sin(q @ d[0] * 2 ** k + 1.7 * np.sin(q @ d[1] * 2 ** k) + r.uniform(0, 6)) * np.cos(q @ d[2] * 2 ** k) / 2 ** k
    return o / 1.6


def skin_tone():                                           # the face's own middle tone: neck, ears and both hands are brought to it
    z = np.load(P / 'work/repaint/paint_Head.npz'); R = raster.load('Head', N); p = R['pos']; m = (R['part'] == names.index('Skin')) & (z['best'] > .5) & (p[..., 1] < -.10) & (p[..., 2] > EZ - .06) & (p[..., 2] < EZ + .05); c = z['col'][m]; return np.median(c[(c @ L) > np.percentile(c @ L, 35)], 0)


TONE = skin_tone(); print('skin tone', TONE.round(3))
for which, stem, S in (('Body', 'm422', 2048), ('Head', 'm422_head', 1024)):
    q = np.load(P / f'work/geo_{which}.npz'); R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); part, pos = part[tuple(near)], pos[tuple(near)]
    z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h, band = z['col'].copy(), z['h'], z['band']; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; pn = np.where(band > .5, 'band', base[part]); pn = np.where(np.isin(NM[part], ('Collar_rim', 'Neck_rim', 'Shirt_rim')), NM[part], pn)
    orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4')
    nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1
    # hollows and ridges of the baked relief, from the normals' own divergence: gold gets patina in the first and rubbed metal on the second
    cu = np.zeros((N, N), 'f4')
    for s_, w_ in ((1.2, .55), (3.0, .45)): nx, ny = G(nb[..., 0], s_), G(nb[..., 1], s_); cu += w_ * s_ * (ndimage.sobel(nx, 1) - ndimage.sobel(ny, 0)) / 8
    inner = ndimage.distance_transform_edt(own) > 3; cu *= inner; hollow, ridge = np.clip(-cu * 5, 0, 1), np.clip(cu * 5, 0, 1)
    for s in ('Skin',) if which == 'Head' else ('Hand.L', 'Hand.R'):       # broad patches of another tone are evened out; pores, creases, veins and the shade of the sockets stay
        m = own & (NM[part] == s); lum = col @ L; md = np.median(lum[m]); k = m & (lum > .62 * md)
        for c in range(3): b = wide(col[..., c], k, 42); f = (TONE[c] / np.maximum(b, .03)) ** T['skin']['even']; t = np.clip(G(k.astype('f4'), 42) * 3, 0, 1); f = 1 + (f - 1) * t; col[..., c][m] = (col[..., c] * f)[m]
        md = np.median(col[k], 0); g = np.clip(TONE / md, .7, 1.4) if s != 'Skin' else 1; col[m] = col[m] * g * np.array(T['skin']['gain']); print(s, 'median before', md.round(3), 'after', np.median(col[k], 0).round(3))
    for n in np.unique(pn):
        t = {**T['parts']['default'], **T['parts'].get(n, {})}; m = pn == n; c = col[m]; lum = c @ L; mid = np.median(lum); c = c * (np.clip(mid + t['contrast'] * (lum - mid), .004, 1) / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None])
        if 'mid' in t: want = np.array(t['mid']) / 255; c = c * (want / np.maximum(np.median(c, 0), .02)) ** t.get('pull', 1.)
        col[m] = c * (1 - t['ao'] * (1 - ao[m]))[:, None]; orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    if which == 'Body':
        g = np.isin(pn, GOLD); w = T['gold']; f = noise(pos, 38., 5) * .5 + .5; patina = np.array([.20, .125, .055]); a = np.clip(w['hollow'] * hollow * (.7 + .6 * f) + w['shade'] * (1 - ao), 0, .85) * g; col = col * (1 - a[..., None]) + patina * a[..., None] * .6; col *= (1 + w['ridge'] * ridge * g)[..., None]; orm[..., 0] *= 1 - .6 * a; orm[..., 1] = np.clip(orm[..., 1] + .25 * a, 0, 1)
        k = np.isin(pn, ('Top', 'Skirt', 'Cape', 'Band', 'Collar')); w = T['cloth']; f = noise(pos, 9., 11); col *= (1 + k * (w['ridge'] * ridge - w['hollow'] * hollow + w['wear'] * f))[..., None]      # folds: rubbed crests, deep valleys, slow uneven dye
    else:
        x, y, zz = pos[..., 0], pos[..., 1], pos[..., 2]; w = T['face']; m = pn == 'Skin'; ax = np.abs(x); lum = col @ L
        cheek = np.exp(-((ax - .054) / .013) ** 2 - ((zz - (EZ - .052)) / .017) ** 2) * (y < -.05); sock = np.exp(-((ax - .030) / .021) ** 2 - ((zz - (EZ - .010)) / .011) ** 2) * (y < -.09); temple = np.exp(-((ax - .068) / .010) ** 2 - ((zz - (EZ + .018)) / .020) ** 2) * (y < -.05); sh = np.clip(w['cheek'] * cheek + w['socket'] * sock + w['temple'] * temple, 0, .5) * m; col *= 1 - sh[..., None] * np.array([1.0, .96, .80])      # cool shade under cheekbones, round the eyes and at the temples
        col *= (1 - m * w['hollow'] * hollow)[..., None]
        teeth = pn == 'Teeth'; gum = np.where(teeth, np.where(zz > EZ - .0790, ss(EZ - .0702, EZ - .0692, zz), ss(EZ - .0842, EZ - .0852, zz)), 0); col = col * (1 - gum[..., None]) + np.array([.23, .085, .075]) * gum[..., None]
    if which == 'Head':
        hair = (pn == 'Hair').astype('f4'); m = own & (pn == 'Skin'); lum = col @ L; md = np.median(lum[m]); ax = np.abs(x); brow = m & (ax > .006) & (ax < .062) & (zz > EZ + .006) & (zz < EZ + .036) & (y < -.05); hp = pos[own & (hair > 0)][::5]; dd = np.full((N, N), 9., 'f4'); dd[m] = cKDTree(hp).query(pos[m], distance_upper_bound=.02, workers=6)[0]
        # roots: the hair's edge goes on as fine short hairs on the skin, longest at the nape, where the ends of the locks stand apart
        reach = np.where(y > -.005, w['roots_nape'], 1e-5); az = np.arctan2(x, -y); st = np.sin(az * 71 + 5 * np.sin(az * 23 + zz * 210) + 3 * np.sin(az * 57)) * .5 + .5; st2 = np.sin(az * 190 + 4 * np.sin(az * 41 + 1) + 2 * np.sin(zz * 300)) * .5 + .5; ear = m & (ax > .076) & (np.abs(zz - (EZ - .012)) < .040) & (np.abs(y + .035) < .034); roots = m * ~ear * (y > -.005) * np.clip(ss(1.0, .15, dd / np.maximum(reach * (.55 + .6 * st), 1e-4)) * (.55 + .45 * st2), 0, 1); hc = np.median(col[own & (hair > 0)], 0); col = col * (1 - .85 * roots[..., None]) + hc * .85 * roots[..., None]
        soft = m * ~ear * ss(.0042, .0, dd); col = col * (1 - .5 * soft[..., None]) + hc * .5 * soft[..., None]      # and a soft shade of roots along the whole hairline
        dark = ss(.74, .45, lum / md); mask[..., 0] = np.maximum(hair, np.maximum(G(np.where(brow, dark, 0), .8), np.maximum(.85 * roots, np.where(m & (dd < .009) & ~ear, dark, 0)))); print('brow weight', round(float(mask[..., 0][brow].mean()), 3), 'roots', round(float(roots[m].mean()), 4)); regions = ('hair',); keep = pn == 'Hair'
    else: mask[..., 0], mask[..., 1] = np.isin(pn, ('Top', 'Skirt', 'SkirtIn', 'SleeveIn')) * (1 - band), np.isin(pn, ('Cape', 'CapeIn', 'Collar', 'Band')) * (1 - band); regions = ('coat', 'cape')
    if which == 'Head': mask[..., 0] *= np.where(pn == 'Hair', 1, ss(.46, .30, col @ L))      # a texel that is half skin must not take the hair's light end
    for i, r in enumerate(regions): m = own & (mask[..., i] > .9); REG[r] = (luminance(np.clip(col[m], 0, 1)), np.clip(col[m], 0, 1), np.isin(pn[m], dict(hair=('Hair',), coat=('Top', 'Skirt'), cape=('Cape', 'Collar'))[r]))
    hh = G(h, .7)
    if which == 'Body': hh = hh + .35 * G(band, .8) - .30 * z['stitch']      # the braid is sewn on: a small step and a sunk seam
    nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6); nb[pn == 'Eye'] = [0, 0, 1]
    cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)

    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)      # per channel: Pillow would multiply a mask by its empty alpha
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', 1024); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); save(mask, f'{stem}_region_mask.png', 1024)
    for n in np.unique(pn[own]): m = (pn == n) & own; c = col[m]; mx = c.max(1); print(f'{which} {n:11s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} rgb {(np.median(c, 0) * 255).round().astype(int)}')
V = ('m422_a', 'm422_b', 'm422_c'); ramps = {v: {} for v in V}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for r, (lum, c, main) in REG.items():
    lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum[main]); x = np.linspace(lo, hi, 16); k = np.clip((lum - lo) / (hi - lo), 0, 1) * 15; bins = np.round(k).astype(int); own_ = np.stack([[np.median(srgb_to_linear(c[bins == b])[:, j]) if (bins == b).sum() > 40 else np.nan for j in range(3)] for b in range(16)]); [np.copyto(own_[:, j], np.interp(np.arange(16), np.flatnonzero(np.isfinite(own_[:, j])), own_[np.isfinite(own_[:, j]), j])) for j in range(3)]
    for v in ramps:
        t = T[r][v]; mid = srgb_to_linear(np.array(t['mid']) / 255.); rel = np.maximum(x / med, 1e-3) ** t['g']
        if v == 'm422_b' and r != 'hair': o = own_ * (mid / np.array([np.interp(med, x, own_[:, j]) for j in range(3)])) ** t.get('pull', 1.)      # tier B keeps the painted colours, moved to the native tone
        else: o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; o = np.where(o > .8, .8 + (o - .8) * .3, o)
        ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o + t.get('lift', 0.), 0, 1), 6).tolist())
    print(r, 'range', round(float(lo), 4), round(float(hi), 4), 'median', round(float(med), 4), {v: (enc(np.array([np.interp(med, x, np.array(ramps[v][r]['colors'])[:, j]) for j in range(3)])) * 255).round().tolist() for v in ramps})
json.dump(dict(variants=list(ramps), materials=[dict(base='M422', prefix='M422', mask='m422_region_mask.png', ramps={v: [ramps[v]['coat'], ramps[v]['cape']] for v in ramps}), dict(base='M422Head', prefix='M422Head', mask='m422_head_region_mask.png', ramps={v: [ramps[v]['hair']] for v in ramps})]), open(OUT / 'ramps.json', 'w'))
