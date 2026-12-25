"""Paint, step 4: compose.py -> work/maps/ (dwa1_*.png body 2K, dwa1_head_*.png 1K, ramps.json). Settings in tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result. After mm7_m174_opus/scripts/compose.py.
Metal is painted (metallic 0); the checks of the hems and the laces have their exact borders from the detailed mesh."""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
import geo, touch
P = geo.P; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); N = 2048; G = ndimage.gaussian_filter; rgb = lambda k: np.array(k) / 255
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space and not in the picture: chart borders stay invisible"""
    lo = pos[m].min(0) - .03; h = .005; sh = np.ceil((pos[m].max(0) + .03 - lo) / h).astype(int); k = k & (pos >= lo).all(-1) & (pos < lo + h * sh).all(-1); i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
def eyes(col, pos, part, q):
    """round iris whatever the mesh's rim does: dull white, fibres, soft dark limbal ring, pupil, one small light"""
    E = T['eye']
    for s in 'LR':
        k = q['part'] == 'Eye.' + s; pu, ir = (q['v'][np.unique(q['f'][k & (q['mat'] == x)])] for x in ('pupil', 'iris')); c = (pu.min(0) + pu.max(0)) / 2; m = part == 'Eye.' + s; X = pos[m] - c; r = np.hypot(X[:, 0], X[:, 2]); a = np.arctan2(X[:, 2], X[:, 0]); ri = E['iris_mm'] / 1000; rp = E['pupil_mm'] / 1000
        fib = .86 + .10 * np.sin(a * 23 + 3 * np.sin(a * 5)) + .09 * np.sin(a * 41 + 1.3) + .22 * ss(rp, rp * 1.7, r) * (1 - ss(ri * .75, ri, r)); white, iris, ring = (rgb(E[x]) for x in ('white', 'iris', 'ring')); up = ss(-.0005, .0040, X[:, 2])
        w = white[None] * (1 - E['lid_shade'] * up - .25 * ss(.0085, .0125, np.abs(X[:, 0])))[:, None]; y = iris[None] * fib[:, None] * (1 - .30 * up)[:, None]; t = (ss(.72 * ri, .95 * ri, r) * .85)[:, None]; y = y * (1 - t) + ring * t; t = ss(ri * .90, ri * 1.12, r)[:, None]; y = y * (1 - t) + w * t; t = (1 - ss(rp * .82, rp * 1.12, r))[:, None]; y = y * (1 - t) + np.array([.030, .026, .024]) * t
        h = np.exp(-((X[:, 0] + .36 * ri) ** 2 + (X[:, 2] - .38 * ri) ** 2) / (.17 * ri) ** 2)[:, None] * E['light']; col[m] = y * (1 - h) + np.array([.86, .86, .88]) * h; print('eye', s, 'mesh iris mm', round(float(np.hypot(*(ir - c)[:, [0, 2]].T).max() * 1000), 2), 'white mm', round(float(r.max() * 1000), 1))
def metal(c, k, x, r):
    """the colour of metal follows from its brightness (k: how strictly)"""
    l = np.clip(c @ L, 0, 1); r = np.array(r) / 255; q = np.stack([np.interp(l, x, r[:, j]) for j in range(3)], -1); return c * (1 - k) + q * k
GOLD = ([0, .12, .36, .62, .85, 1], [[24, 14, 6], [84, 52, 18], [158, 106, 36], [208, 156, 66], [240, 202, 118], [255, 238, 184]]); STEEL = ([0, .2, .5, .8, 1], [[14, 15, 18], [54, 57, 64], [128, 131, 138], [206, 210, 216], [246, 248, 250]]); REG = {}; masks = {}
for which, stem, S in (('Body', 'dwa1', 2048), ('Head', 'dwa1_head', 1024)):
    if os.environ.get('ONLY', which) != which: continue
    q = geo.load(which); R = geo.raster(which, N); own = R['face'] >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); face, pos = R['face'][near], R['pos'][near]; pn = q['part'][face]; fam = np.array([p.split('.')[0] for p in q['part']])[face]; pz = np.load(P / f'work/repaint/paint_{which}.npz'); col, h = pz['col'].astype('f4').copy(), pz['h'].copy(); z = np.load(geo.U / f'{which}_mat.npz'); mn = [str(x) for x in z['names']]; mat, lin = z['mat'][near], z['lin'][near]
    im = lambda f, m='L': np.asarray(Image.open(geo.U / f'{which}_{f}.png').convert(m).resize((N, N), Image.BOX), 'f4') / 255; ao, cav = im('ao'), im('cav'); nb = im('normal', 'RGB') * 2 - 1; orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4')
    touch.before(which, q, R, own, near, col, h, ao, cav, nb, mat, lin, mn, pn, fam, pos)
    for i, n in enumerate(mn):
        m = mat == i
        if not (m & own).any() or n in ('eye', 'iris', 'pupil'): continue
        t = {**T['mats']['default'], **T['mats'].get('cloth' if n in ('trimL', 'trimD') else n, {})}
        if n in ('trimL', 'trimD'): l = col @ L; b = G(np.where(m, l, 0), 3) / np.maximum(G(m.astype('f4'), 3), 1e-3); g = np.clip(l / np.maximum(b, .02), .7, 1.3); base = rgb(T['check']['light' if n == 'trimL' else 'dark']); col[m] = base * (1 + (g[m] - 1) * T['check']['grain'])[:, None]
        else:
            k = m & own & ~lin
            if t['even']: b = wide3(col, m, k, pos, .03); md = np.median(col[k], 0); col[m] *= np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7)
            c = col[m]; c = c * (rgb(t['target']) / np.maximum(np.median(col[k], 0), .02)); lum = c @ L; mid = rgb(t["target"]) @ L; c = c * (np.clip(mid + t['contrast'] * (lum - mid), .004, 1) / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None])
            if n == 'gold': c = metal(np.clip(c, 0, 1), .75, *GOLD)
            if n == 'steel': c = metal(np.clip(c, 0, 1), .75, *STEEL)
            col[m] = c
        cv = 1 - t['cav'] * (1 - np.clip(cav[m] / .80, 0, 1)); col[m] = col[m] * (cv * (1 - t['ao'] * (1 - ao[m])))[:, None]; orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    rg = np.load(P / 'work/rig.npz'); touch.after(which, q, own, col, pn, pos, lin, rg['w'], [str(x) for x in rg['names']], face, ao)
    if which == 'Head':
        e = np.char.startswith(pn, 'Eye'); eyes(col, pos, pn, q); orm[e] = [.5, .28, 0]; relief[e] = 0
        m = fam == 'HairRings'; V = q['v'][np.unique(q['f'][q['part'] == 'HairRings'])]; c0 = V.mean(0); u_ = np.linalg.svd(V - c0, full_matrices=False)[2]; print('rings: spread along the axes mm', (np.ptp((V - c0) @ u_.T, axis=0) * 1000).round(1).tolist())
    else:
        col[lin] *= T['lining']['shade']; orm[lin] = [.03, .95, 0]; relief[lin] = 0
        for j, (r, nm) in enumerate((('tunic', 'cloth'), ('hose', 'hose'))): mask[..., j] = G((mat == mn.index(nm)).astype('f4'), .6); k = own & (mask[..., j] > .9); c = np.clip(col[k], 0, 1); REG[r] = (luminance(c), c)
    bad = np.linalg.norm(nb, axis=2) < .5; nb[bad] = [0, 0, 1]; nb[lin] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[np.char.startswith(pn, 'Eye')] = [0, 0, 1]
    cov = coverage(q['uv'], S, S)
    def save(a, f, size=S): x = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); x = pad((np.clip(x, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(x[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(x.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png'); save(orm, f'{stem}_orm.png', S // 2); which == 'Body' and save(mask, f'{stem}_region_mask.png', 1024)
    for i, n in enumerate(mn):
        m = (mat == i) & own & ~lin
        if m.any(): c = col[m]; mx = c.max(1); print(f'{which} {n:7s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
TI = ('dwa1_a', 'dwa1_b', 'dwa1_c'); ramps = {v: {} for v in TI}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for r, (lum, c) in REG.items():
    lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum); x = np.linspace(lo, hi, 16)
    for v in TI: t = T['regions'][r]; mid = srgb_to_linear(rgb(t[v])); rel = np.maximum(x / med, 1e-3) ** t['g']; o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())
    print(r, 'range', round(float(lo), 4), round(float(hi), 4), 'median', round(float(med), 4))
if REG: json.dump(dict(variants=list(TI), materials=[dict(base='Dwa1', prefix='Dwa1', mask='dwa1_region_mask.png', ramps={v: [ramps[v][r] for r in REG] for v in TI})]), open(OUT / 'ramps.json', 'w'))
