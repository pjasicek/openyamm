"""Paint, step 4: compose.py -> work/maps/ (m174_*.png body 2K, m174_head_*.png 1K, ramps.json). Settings in tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result."""
import json, os
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
import lines, raster, sets
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); rig = np.load(P / 'work/frozen/rig.npz'); names = sets.NAMES; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); N = 2048; G = ndimage.gaussian_filter; rgb = lambda k: np.array(k) / 255
def noise3(p, mm, seed):
    """smooth noise in space, cells of mm millimetres, about -1..1"""
    r = G(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p / (mm / 1000)).T % 64, order=1, mode='grid-wrap'), -1.2, 1.2)
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space and not in the picture: chart borders stay invisible"""
    lo = pos[m].min(0) - .03; h = .005; sh = np.ceil((pos[m].max(0) + .03 - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
def eyes(col, pos, part):
    """round iris whatever the mesh's rim does: dull white, fibres, soft dark limbal ring, pupil, one small light"""
    E = T['eye']; V, F, fm = rig['v'], rig['f'], np.array([str(x) for x in rig['mats']])[rig['mat']]
    for s in 'LR':
        i = names.index('Eye.' + s); k = rig['part'][F[:, 0]] == i; pu, ir = (V[np.unique(F[k & (fm == m)])] for m in ('dark', 'iris')); ir = ir if len(ir) else pu; c = (pu.min(0) + pu.max(0)) / 2; m = part == i; X = pos[m] - c; r = np.hypot(X[:, 0], X[:, 2]); a = np.arctan2(X[:, 2], X[:, 0]); ri = E['iris_mm'] / 1000; rp = E['pupil_mm'] / 1000
        fib = .86 + .10 * np.sin(a * 23 + 3 * np.sin(a * 5)) + .09 * np.sin(a * 41 + 1.3) + .22 * ss(rp, rp * 1.7, r) * (1 - ss(ri * .75, ri, r)); white, iris, ring = (rgb(E[x]) for x in ('white', 'iris', 'ring')); up = ss(-.0005, .0040, X[:, 2])
        q = iris[None] * fib[:, None] * (1 - .30 * up)[:, None]; t = (ss(.72 * ri, .95 * ri, r) * .85)[:, None]; q = q * (1 - t) + ring * t; w = white[None] * (1 - E['lid_shade'] * up - .25 * ss(.0085, .0125, np.abs(X[:, 0])))[:, None]; t = ss(ri * .90, ri * 1.12, r)[:, None]; q = q * (1 - t) + w * t; t = (1 - ss(rp * .82, rp * 1.12, r))[:, None]; q = q * (1 - t) + np.array([.035, .028, .025]) * t
        h = np.exp(-((X[:, 0] + .36 * ri) ** 2 + (X[:, 2] - .38 * ri) ** 2) / (.17 * ri) ** 2)[:, None] * E['light']; col[m] = q * (1 - h) + np.array([.86, .86, .88]) * h; print('eye', s, 'mesh iris mm', round(float(np.hypot(*(ir - c)[:, [0, 2]].T).max() * 1000), 2), 'white mm', round(float(r.max() * 1000), 1))
def woven(col, m, w, A, Bc, grain, bump=None):
    """two colours whose border is known exactly: colour from the line function, only the thread grain comes from the paint (its lines sit a pixel or two beside ours)"""
    lum = col @ L; near = lambda k: G(np.where(k, lum, 0), 3) / np.maximum(G(k.astype('f4'), 3), 1e-3); a, b = m & (w < .25), m & (w > .75); g = np.where(w < .5, lum / np.maximum(near(a), .02), lum / np.maximum(near(b), .02)); g = np.clip(g, .72, 1.28); f = (1 + (g - 1) * grain)[m][:, None]; t = w[m][:, None]; c = A * (1 - t) + Bc * t; col[m] = c * f * (1 if bump is None else bump[m][:, None])
def metal(c, k):
    """the colour of the gold follows from its brightness (k: how strictly): the painted views tint it blue at the back and pale at the tips"""
    l = np.clip(c @ L, 0, 1); x = [0, .12, .36, .62, .85, 1]; r = np.array([[24, 13, 4], [92, 54, 14], [172, 110, 24], [224, 160, 46], [250, 206, 100], [255, 238, 176]]) / 255; q = np.stack([np.interp(l, x, r[:, j]) for j in range(3)], -1); return c * (1 - k) + q * k
REG = {}
for which, stem, S in (('Body', 'm174', 2048), ('Head', 'm174_head', 1024)):
    if os.environ.get('ONLY', which) != which: continue
    q = np.load(P / f'work/frozen/geo_{which}.npz'); R = raster.load(which, N); part, pos, nor = R['part'], R['pos'], R['nor']; own = part >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, nor = part[near], pos[near], nor[near]; z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h, mat, lin = z['col'].copy(), z['h'].copy(), z['mat'][near], z['lin'][near]; mn = [str(x) for x in np.load(P / f'work/{which}_mat.npz')['names']]
    ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; pn = np.array(names)[part]; fam = np.array([n.split('.')[0] for n in names])[part]; is_ = lambda *n: np.isin(mat, [mn.index(x) for x in n if x in mn]); orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4')
    nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1
    if which == 'Body': t_ = np.isin(fam, ['Mantle']) & ~lin & (pos[..., 2] > 1.44); print('mantle top: shadow lifted on', int((t_ & own & (ao < .8)).sum()), 'texels'); ao = np.where(t_, np.maximum(ao, .80), ao)      # the bake left a hard dark wedge under the collar's front corner
    if which == 'Body':
        ln = np.load(P / 'work/Body_lines.npz'); ma, dr = ln['mantle'][near], ln['dress'][near]; M_ = T['mantle']; m = is_('mantle', 'groove') & ~lin; big = 1 + .10 * noise3(pos.reshape(-1, 3), 55, 4).reshape(N, N) * M_['mottle']; woven(col, m, ma, rgb(M_['gold']), rgb(M_['groove']), M_['grain'], big); h[m] = np.clip(h[m] * .5, -.2, .2)
        D_ = T['dress']; m = is_('dress', 'stripe') & ~lin & np.isin(fam, ['Skirt', 'Bodice']); deep = ss(.9, .1, pos[..., 2]) * .06 + 1; woven(col, m, dr, rgb(D_['red']), rgb(D_['stripe']), D_['grain'], deep); mat = np.where(is_('groove'), mn.index('mantle'), mat); mat = np.where(m, mn.index('stripe'), mat)      # from here on 'stripe' is the woven dress, 'dress' only the collar
    for i, n in enumerate(mn):
        m = (mat == i) & ~lin
        if not (m & own).any() or n in ('iris', 'eye') or n == 'dark' and which == 'Head': continue
        t = {**T['mats']['default'], **T['mats'].get(n, {})}; g = m; c = col[g]
        if t.get('even'): k = g & own; b = wide3(col, g, k, pos, t.get('even_m', .03)); md = np.median(col[k], 0); col[g] *= np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7); c = col[g]
        if n not in ('mantle', 'stripe'):
            tg = t.get('target_head' if which == 'Head' else 'target', t.get('target')); c = c * ((rgb(tg) / np.maximum(np.median(col[g & own], 0), .02)) if tg else 1.); lum = c @ L; mid = np.median(lum); c = c * (np.clip(mid + t['contrast'] * (lum - mid), .004, min(1, t.get('cap', 99) * mid)) / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None])
        if n in ('gold', 'stud'): ry = np.char.startswith(pn[g], 'Ray'); rm = np.char.startswith(pn[g], 'Rim'); c = metal(np.clip(c * np.where(rm, T['rim'], np.where(ry, T['ray'], 1.))[:, None], 0, 1), np.where(ry | rm, .95, .7)[:, None])
        elif n in ('dress', 'mantle', 'stripe', 'edge'): c[:, 2] = np.minimum(c[:, 2], c[:, 0] * (.72 if n == 'edge' else .42))      # no blue ground in the reds
        col[g] = c * (1 - t['ao'] * (1 - ao[g]))[:, None]; orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    g3 = G(np.random.default_rng(3).normal(size=(N, N)), 1.2).astype('f4')
    for key, sel in (('lining', np.isin(fam, ['Mantle'])), ('dressin', ~np.isin(fam, ['Mantle']))): m = lin & sel; c = rgb(T['linings'][key]); dk = .62 + .38 * ao[m]; dk = dk if key == 'lining' else dk * .60 + (1 - dk * .60) * ss(.16, .40, pos[..., 2][m]); col[m] = (c * (1 + (.45 if key == 'lining' else .15) * g3[m])[:, None]) * dk[:, None]; orm[m] = [.03, .95, 0]; relief[m] = 0      # above the hem the lining is as red as the dress: where a pleat folds over it shows
    if which == 'Head': e = np.char.startswith(pn, 'Eye'); eyes(col, pos, part); orm[e] = [.5, .28, 0]; relief[e] = 0
    else: mask[..., 0] = G((is_('green') & ~lin).astype('f4'), .6); k = own & (mask[..., 0] > .9); c = np.clip(col[k], 0, 1); REG['cloth'] = (luminance(c), c); mask = mask[tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True))]
    nb[lin] = [0, 0, 1]; bad = np.linalg.norm(nb, axis=2) < .5; nb[bad] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[np.char.startswith(pn, 'Eye')] = [0, 0, 1]
    print(which, 'empty normals', int((bad & own).sum())); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', S if S == 1024 else T['normal_px']); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); which == 'Body' and save(mask, f'{stem}_region_mask.png', 1024)
    for i, n in enumerate(mn):
        m = (mat == i) & own & ~lin
        if m.any(): c = col[m]; mx = c.max(1); print(f'{which} {n:7s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
TI = ('m174_a', 'm174_b', 'm174_c'); ramps = {v: {} for v in TI}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for r, (lum, c) in REG.items():
    lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum); x = np.linspace(lo, hi, 16)
    for v in TI:
        t = T['regions'][r]; mid = srgb_to_linear(rgb(t[v])); rel = np.maximum(x / med, 1e-3) ** t['g']; o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; o = np.where(o > .8, .8 + (o - .8) * .3, o); ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())
    print(r, 'range', round(float(lo), 4), round(float(hi), 4), 'median', round(float(med), 4), {v: (enc(np.array([np.interp(med, x, np.array(ramps[v][r]['colors'])[:, j]) for j in range(3)])) * 255).round().tolist() for v in TI})
if REG: json.dump(dict(variants=list(TI), materials=[dict(base='M174', prefix='M174', mask='m174_region_mask.png', ramps={v: [ramps[v][r] for r in REG] for v in TI})]), open(OUT / 'ramps.json', 'w'))
