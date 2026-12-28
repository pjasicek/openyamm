"""Paint, step 4: compose.py [set ...] -> work/maps/ (body 2048, head 1024, crossbow 1024, region mask, ramps.json), settings in tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result.
Per material: middle colour, contrast and saturation as measured on the native sprite, hollows and occlusion from the bakes, gloss and metal from the paint's own brightness."""
import json, sys
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import geo, addpaint
P = geo.P; sys.path[:0] = [str(P.parent / 'claude_shared'), str(P / 'scripts')]; from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/paint/tune.json').read_text()); L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); N = 2048; G = ndimage.gaussian_filter
rgb = lambda k: np.array(k if not isinstance(k, str) else list(bytes.fromhex(k.lstrip('#')))) / 255; REG = {}; TI = ('m632_a', 'm632_b', 'm632_c'); STEM = dict(Body='mm8_m632', Head='mm8_m632_head', Bow='mm8_m632_crossbow_astra')
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space and not in the picture: chart borders stay invisible"""
    lo = pos[m].min(0) - .03; h = .005; sh = np.ceil((pos[m].max(0) + .03 - lo) / h).astype(int); k = k & (pos >= lo).all(-1) & (pos < lo + h * sh).all(-1); i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
def noise(x, size, seed):
    """smooth noise 0..1 in space (size in metres), the same on both sides of every chart border"""
    p = x / size + seed * 7.13; i = np.floor(p).astype('i8'); f = p - i; f = f * f * (3 - 2 * f); o = np.zeros(len(x))
    for a in range(8): b = np.array([a & 1, a >> 1 & 1, a >> 2]); k = i + b; h = (k[:, 0] * 73856093 ^ k[:, 1] * 19349663 ^ k[:, 2] * 83492791 ^ seed * 2654435761) & 0xffffffff; h = (h ^ h >> 15) * 2246822519 & 0xffffffff; h = (h ^ h >> 13) * 3266489917 & 0xffffffff; o += ((h ^ h >> 16) & 0xffffff) / 0xffffff * np.prod(np.where(b, f, 1 - f), 1)
    return o
for which in sys.argv[1:] or geo.SETS:
    S = geo.SIZE[which]; stem = STEM[which]; q = geo.load(which); R = geo.raster(which, N); own = R['face'] >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); face, pos = R['face'][near], R['pos'][near]; mat, part = q['mat'][face], q['part'][face]; new = np.isin(part, addpaint.NEW); mat = np.where(new, 'new', mat); z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h = z['col'].astype('f4').copy(), z['h']
    im = lambda f, m='L': np.asarray(Image.open(geo.U / f'{which}_{f}.png').convert(m).resize((N, N), Image.BOX), 'f4') / 255; ao, cav = im('ao'), im('cav'); nb = im('normal', 'RGB') * 2 - 1; orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 3), 'f4')
    w = np.clip(3 * G((np.isin(mat, ('linen', 'violet')) & (cav < .2)).astype('f4'), 4), 0, 1) * np.isin(mat, ('linen', 'violet')); cav = cav * (1 - w) + .85 * w; ao = ao * (1 - w) + np.maximum(ao, .7) * w; nb = nb * (1 - w[..., None]) + np.array([0, 0, 1.]) * w[..., None]      # pits of the bake where cloth layers touch: they read as black slits
    for n in np.unique(q['mat']):
        m = mat == n; t = {**T['default'], **T.get(str(n), {}), **T.get(f'{which}:{n}', {})}; k = m & own & (z['best'] > .3)
        if k.sum() < 100: k = m & own
        if t['even']: b = wide3(col, m, k, pos, .03); md = np.median(col[k], 0); col[m] *= np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7)
        c = col[m]
        if 'target' in t: c = c * (rgb(t['target']) / np.maximum(np.median(col[k], 0), .02)) ** t['pull']
        md = np.median(col[k] @ L) if 'target' not in t else rgb(t['target']) @ L; lum = c @ L; c = c * (np.clip(md + t['contrast'] * (lum - md), .006, 1) / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = np.clip(lum[:, None] + t['sat'] * (c - lum[:, None]), .003, .97)
        if n in ('linen', 'violet'): lum = c @ L; md = np.median(lum); c = c * np.where(lum < .75 * md, (.75 * md - .3 * (.75 * md - lum)) / np.maximum(lum, 1e-4), 1)[:, None]      # a painted shadow gap or hole in plain cloth reads as a slit
        if n == 'skin' and which == 'Head': x = pos[m]; c = c * (1 - .28 * ss(1.05, 1.02, x[:, 2]) * ss(-.10, -.06, x[:, 1]))[:, None]      # neck, always in the shade of helmet, hair and plates
        c = c * ((1 - t['cav'] * (1 - np.clip(cav[m] / .85, 0, 1))) * (1 - t['ao'] * (1 - ao[m])))[:, None]
        if n in ('linen', 'violet'): lum = c @ L; md = np.median(lum); c = c * np.where(lum < .6 * md, (.6 * md - .2 * (.6 * md - lum)) / np.maximum(lum, 1e-4), 1)[:, None]      # the same for pits of the bake
        col[m] = c; g = ss(.6 * md, 1.7 * md, c @ L); orm[m] = np.c_[t['spec'] * (.55 + .45 * g) * (.35 + .65 * np.clip(cav[m], 0, 1)), np.clip(t['rough'] + t['wear'] * (.5 - g), .2, 1), t['metal'] * (.75 + .25 * g)]; relief[m] = t['relief']
    if which == 'Body':
        # bronze rings mixed into the iron ring by ring, as on the sprite: dense on belly, lower skirt and boot tops, thin on breast and back
        m = mat == 'mail'; t = T['bronze']; x = pos[m]; pt = part[m].astype(str); c = col[m]; l = c @ L; mid_ = ss(.24, .05, np.abs(x[:, 0])); belly = ss(.92, .74, x[:, 2]) * np.where(x[:, 1] < 0, 1, .55 * mid_ + .25); belly = np.where(np.char.startswith(pt, 'MailCuff'), 1.15, belly)
        row = x * [1, 1, 2.6]; w = ss(.62, .36, noise(row, .075, 1) * .65 + noise(row, .032, 2) * .35 - .17 * belly + .05) * ss(.30, .62, noise(row, .014, 3)) * t['share']; gold = rgb(t['colour']); lg = gold @ L; b = gold * (l / lg * t['gain'])[:, None]; col[m] = c * (1 - w[:, None]) + b * w[:, None]; orm[m, 2] *= 1 - .6 * w; print('bronze share of the mail', (w > .5).mean().round(3), 'cuffs', (w[np.char.startswith(pt, 'MailCuff')] > .5).mean().round(3))
        N_ = json.loads((geo.U / 'nails.json').read_text()); k = np.isin(part, ('Belt',)); dn, _ = cKDTree(np.array(N_['at'])).query(pos[k]); w = ss(1.05, .85, dn / N_['r'])[:, None]; g = T['gold']; orm[k] = orm[k] * (1 - w) + w * np.array([g['spec'], g['rough'] + .1, .5])      # the nail heads are metal
        hand, arm = (np.char.startswith(part.astype(str), x) & own for x in ('Palm', 'Arm')); col[np.char.startswith(part.astype(str), 'Palm')] *= T['hand'] * np.median(col[arm], 0) / np.median(col[hand], 0)      # hands in the tone of the arms, a little darker
        m = mat == 'bracer'; t = T['bracer']; md = rgb(t['target']) @ L; lum = col[m] @ L; worn = np.zeros((N, N), 'f4'); worn[m] = t['worn'] * ss(1.25, 2.1, lum / md); w = worn[m][:, None]; tan = rgb(t['tan']); col[m] = col[m] * (1 - w) + w * tan * (np.clip(lum / md / 1.7, .6, 1.25)[:, None])      # the dye is worn off down to the leather; there the look does not change the colour
        # the metal rims of the bracers wear the lining's colour on the sprite: white, orange, yellow
        for j, (r, nm) in enumerate((('bracer', 'bracer'), ('linen', 'linen'), ('violet', 'violet'))): mask[..., j] = G(np.isin(mat, (nm, 'silver') if nm == 'linen' else (nm,)).astype('f4'), .6) * (1 - worn); k = own & (mask[..., j] > .9); c = np.clip(col[k], 0, 1); REG[r] = (luminance(c), c)
    addpaint.lay(which, q, face, own, col, orm, nb, relief, mask)
    bad = np.linalg.norm(nb, axis=2) < .5; nb[bad] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': e = np.isin(part, ('Eye', 'Iris', 'Pupil')); nb[e] = [0, 0, 1]; orm[e] = [.55, .25, 0]
    cov = coverage(q['uv'], S, S)
    def save(a, f, size=S): x = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX)) for c in range(3)], -1); x = pad((np.clip(x, 0, 1) * 255 + .5).astype('u1'), cov); Image.fromarray(x).resize((size, size), Image.LANCZOS if size < S else Image.NEAREST).save(OUT / f)
    save(col, stem + '_basecolor.png'); save(nb * .5 + .5, stem + '_normal.png'); save(orm, stem + '_orm.png'); which == 'Body' and save(mask, 'mm8_m632_region_mask.png', 1024)
    for n in np.unique(q['mat']): c = col[(mat == n) & own]; mx = c.max(1); print(f'{which} {n:8s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.2f} median #%02X%02X%02X' % tuple((np.median(c, 0) * 255).round().astype(int)))
if REG:
    import native; IDX = dict(bracer=[94, 95, 96, 97, 98, 99, 100, 102, 107, 109, 110, 111, 112, 113, 114], linen=[24, 28, 29, 30, 31, 32, 34, 35, 36, 37, 38, 39, 43, 44, 46, 48, 49, 50, 52, 53, 55], violet=[63, 64, 67, 68, 69, 71, 72, 73, 75]); ramps = {v: [] for v in TI}      # the palette rows that change between the three looks
    for r, (lum, c) in REG.items():
        lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum); x = np.linspace(lo, hi, 16); own_mid = srgb_to_linear(np.median(c, 0)); pal = [srgb_to_linear(p[IDX[r]] / 255.) for p in native.palettes]; pm = [np.median(p, 0) for p in pal]
        for v, p in zip(TI, pm):
            mid = own_mid * (p / np.maximum(pm[0], 1e-4)) if v != TI[0] else own_mid; t = T['looks'].get(r, {}).get(v); mid = srgb_to_linear(rgb(t)) if t else mid; rel = (np.maximum(x / med, 1e-3)) ** T['looks'].get('gamma', 1.); o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .10 if r == 'bracer' else .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; ramps[v].append(dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())); print(r, v, 'middle #%02X%02X%02X' % tuple((np.clip(mid, 0, 1) ** (1 / 2.2) * 255).round().astype(int)), 'palette #%02X%02X%02X' % tuple((np.clip(p, 0, 1) ** (1 / 2.2) * 255).round().astype(int)))
    (OUT / 'mm8_m632_ramps.json').write_text(json.dumps(dict(ramps=ramps)))
