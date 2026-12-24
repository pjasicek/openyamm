"""Paint, step 4: compose.py -> work/maps/ (thf_*.png body 2K, thf_head_*.png 1K, ramps.json). Settings in tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result."""
import json, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); rig = np.load(P / 'work/frozen/rig.npz'); names = [str(x) for x in rig['parts']]; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); N = 2048; G = ndimage.gaussian_filter
def wide(a, m, s): return G(np.where(m, a, 0), s) / np.maximum(G(m.astype('f4'), s), 1e-3)
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space and not in the picture: chart borders stay invisible"""
    lo = pos[m].min(0) - .03; h = .005; sh = np.ceil((pos[m].max(0) + .03 - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
def near3(c, m, k, pos, sig):
    i = np.flatnonzero(k.ravel()); i = i[::max(1, len(i) // 5000)]; Ps, Cs = pos.reshape(-1, 3)[i], c.reshape(-1, 3)[i]; X = pos[m]; o = np.zeros_like(X)
    for a in range(0, len(X), 4000): e = ((X[a:a + 4000, None] - Ps[None]) ** 2).sum(2); w = np.exp(-(e - e.min(1, keepdims=True)) / (2 * sig ** 2)); o[a:a + 4000] = w @ Cs / w.sum(1)[:, None]
    return o
TONE = np.array(T['skin']['target']) / 255
def stains(col, pos, nor, pn, own, lin):
    """dark star-shaped wear marks of the sprite's cloak: greyscale stamps (references_repaint/stains.png, 3 x 2) laid on in space along the cloth, places in tune.json: part, x, y direction (azimuth), z, size m, cell, turn, strength"""
    im = 1 - np.asarray(Image.open(P / 'references_repaint/stains.png').convert('L').resize((1254, 1254), Image.LANCZOS), 'f4') / 255; im = np.clip((im - .05) / .70, 0, 1); win = np.minimum(ss(0, 45, np.minimum(np.arange(627), 626 - np.arange(627)))[:, None], ss(0, 30, np.minimum(np.arange(418), 417 - np.arange(418)))[None]); cell = lambda k: G(im[(k // 3) * 627:(k // 3 + 1) * 627, (k % 3) * 418:(k % 3 + 1) * 418] * win, T['stains'].get('blur', 5)); dark = np.array(T['stains']['colour']) / 255; D = np.zeros(pn.shape, 'f4')
    for part, az, off, z, size, k, turn, s in T['stains']['at']:
        e = np.radians(az); d = np.array([np.sin(e), -np.cos(e), 0]); right = np.array([np.cos(e), np.sin(e), 0]); m = np.flatnonzero((pn == part) & own & ~lin & ((nor @ d) > .15) & (np.abs(pos[..., 2] - z) < size)); X = pos.reshape(-1, 3)[m]; c = X[np.argmin(np.abs(X @ right - off) + np.abs(X[:, 2] - z) - .05 * X @ d)]; u, v = (X - c) @ right, X[:, 2] - c[2]
        a = np.radians(turn); u, v = u * np.cos(a) - v * np.sin(a), u * np.sin(a) + v * np.cos(a); q = cell(k); cy, cx = ndimage.center_of_mass(q); g_ = ndimage.map_coordinates(q, [cy - v / size * 418, cx + u / size * 418], order=1, cval=0.) * (np.linalg.norm(X - c, axis=1) < .8 * size) * ss(.15, .5, nor.reshape(-1, 3)[m] @ d); D.reshape(-1)[m] = np.maximum(D.reshape(-1)[m], g_ * s)
    D = D[..., None]; return col * (1 - D) + dark * (.6 + .4 * np.clip(col @ L / .3, .5, 1.6))[..., None] * D
def eyes(col, pos, part, orm):
    """round iris whatever the mesh's rim does: dull white, fibres, soft dark limbal ring, pupil, one small light"""
    E = T['eye']; V, F, fm = rig['v'], rig['f'], rig['mat']; mats = [str(x) for x in rig['mats']]
    for s in 'LR':
        i = names.index('Eye.' + s); k = rig['part'][F[:, 0]] == i; pu, ir = (V[np.unique(F[k & (fm == mats.index(m))])] for m in ('sole', 'iris')); c = (pu.min(0) + pu.max(0)) / 2; m = part == i; X = pos[m] - c; r = np.hypot(X[:, 0], X[:, 2]); a = np.arctan2(X[:, 2], X[:, 0]); ri = np.percentile(np.hypot(*(ir - c)[:, [0, 2]].T), 97); rp = np.percentile(np.hypot(*(pu - c)[:, [0, 2]].T), 90)
        fib = .86 + .10 * np.sin(a * 23 + 3 * np.sin(a * 5)) + .09 * np.sin(a * 41 + 1.3) + .22 * ss(rp * 1.0, rp * 1.7, r) * (1 - ss(ri * .75, ri, r)); white, iris, ring = (np.array(E[x]) / 255 for x in ('white', 'iris', 'ring')); up = ss(-.0005, .0032, X[:, 2])
        q = iris[None] * fib[:, None] * (1 - .30 * up)[:, None]; t = (ss(.72 * ri, .95 * ri, r) * .85)[:, None]; q = q * (1 - t) + ring * t; w = white[None] * (1 - E['lid_shade'] * up - .25 * ss(.0085, .0125, np.abs(X[:, 0])))[:, None]; w = w * np.array([1, 1, 1]) ; t = ss(ri * .90, ri * 1.12, r)[:, None]; q = q * (1 - t) + w * t; t = (1 - ss(rp * .82, rp * 1.12, r))[:, None]; q = q * (1 - t) + np.array([.035, .028, .025]) * t
        h = np.exp(-((X[:, 0] + .36 * ri) ** 2 + (X[:, 2] - .38 * ri) ** 2) / (.17 * ri) ** 2)[:, None] * E['light']; col[m] = q * (1 - h) + np.array([.86, .86, .88]) * h; print('eye', s, 'iris mm', round(ri * 1000, 2), 'pupil', round(rp * 1000, 2))
REG = {}
for which, stem, S in (('Body', 'thf', 2048), ('Head', 'thf_head', 1024)):
    if os.environ.get('ONLY', which) != which: continue
    q = np.load(P / f'work/geo_{which}.npz'); R = raster.load(which, N); part, pos, nor = R['part'], R['pos'], R['nor']; own = part >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, nor = part[near], pos[near], nor[near]; z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h, mat, lin = z['col'].copy(), z['h'], z['mat'][near], z['lin'][near]; mn = [str(x) for x in np.load(P / f'work/{which}_mat.npz')['names']]; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; pn = np.array(names)[part]
    if which == 'Body':                                    # single tunic faces start inside the trousers and bake black, the jerkin's chest lies in the cloak's shade: floors
        z_ = pos[..., 2]; k = pn == 'Tunic'; ao[k] = np.maximum(ao[k], (.35 + .45 * (1 - ss(.80, .90, z_)))[k]); k = np.isin(pn, ('Vest', 'Skirt')); ao[k] = np.maximum(ao[k], .35)
    orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4'); skin = mat == mn.index('skin')
    for s in ('Skin',) if which == 'Head' else ('Hand.L', 'Hand.R'):       # broad patches of another tone are evened out, pores, creases, blush and spots stay; then the middle tone goes to the target
        m = own & (pn == s) & skin; lum = col @ L; rb = col[..., 0] / np.maximum(col[..., 2], .02); hairy = m & (rb < .72 * np.median(rb[m])); k = m & (lum > .55 * np.median(lum[m])) & ~hairy
        b = wide3(col, m, k, pos, .016 if s == 'Skin' else .010); md = np.median(col[k], 0); f = (md / np.maximum(b, .03)) ** T['skin']['even']; col[m] *= np.where(hairy[m][:, None], 1, np.clip(f, .6, 1.7))
        ref = k if s != 'Skin' else k & (pos[..., 1] < -.07) & (pos[..., 2] > 1.58); md = np.median(col[ref], 0); g = TONE / md; w = np.ones((N, N, 1), 'f4') if s != 'Skin' else (1 - G(hairy.astype('f4'), .8) * .9)[..., None]; col[m] = (col * (1 + (g - 1) * w))[m]; print(s, 'median before', (md * 255).round(), 'after', (np.median(col[ref], 0) * 255).round(), 'hairs on the skin', round(float(hairy[m].mean()), 3))
    for i, n in enumerate(mn):
        m = mat == i
        if not (m & own).any() or n == 'eye' and which == 'Body': continue
        t = {**T['mats']['default'], **T['mats'].get('eye' if which == 'Head' and n in ('iris',) else n, {})}
        if t.get('even') and (m & own & ~lin).sum() > 500:                                  # sheen painted into every view is evened out in space
            k = m & own & ~lin; b = wide3(col, m, k, pos, .025); md = np.median(col[k], 0); col[m] *= np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7)
        c = col[m]; g_ = (np.array(t['target']) / 255 / np.maximum(np.median(col[m & own & ~lin], 0), .02)) if 'target' in t else 1.; c = c * g_; lum = c @ L; mid = np.median(lum); c = c * (np.clip(mid + t['contrast'] * (lum - mid), 0, 1) * t['gain'] / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); col[m] = c * (1 - t['ao'] * (1 - ao[m]))[:, None]; orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    if which == 'Head':
        e = np.char.startswith(pn, 'Eye'); eyes(col, pos, part, orm); orm[e] = [T['mats']['eye']['spec'], T['mats']['eye']['rough'], 0]; relief[e] = 0; no = (pn == 'Skin') & (mat == mn.index('sole')); col[no] = np.minimum(col[no], np.array([.085, .040, .032])); d = ndimage.distance_transform_edt(~(no & own)); r = ss(7, 1, d) * (pn == 'Skin'); orm[..., 0] *= 1 - .85 * r; orm[..., 1] = orm[..., 1] * (1 - r) + .95 * r; col *= (1 - .35 * r * ~no)[..., None]
    if which == 'Body':
        for i_, (n, ms) in enumerate((('cloak', ('cloak',)), ('green', ('green',)))): mm = np.isin(mat, [mn.index(x) for x in ms]); mask[..., i_] = G(mm.astype('f4'), .6); m = own & (mask[..., i_] > .9); REG[n] = (luminance(np.clip(col[m], 0, 1)), np.clip(col[m], 0, 1), ~lin[m])
        col = stains(col, pos, nor, pn, own, lin)
    nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; nb[lin] = [0, 0, 1]; nb[..., :2] *= 1.; bad = np.linalg.norm(nb, axis=2) < .5; nb[bad] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[np.char.startswith(pn, 'Eye')] = [0, 0, 1]
    if which == 'Body':                                    # turned twins (cover.py) of a garment's inner side look outwards right behind its outer side and come through it where the two are cut into different triangles: they wear the outer side's colours
        T_ = q['v'][q['f']]; n_ = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); n_ /= np.linalg.norm(n_, axis=1)[:, None] + 1e-12; ce = T_.mean(1); fp = np.array(names)[q['part']]; tw = rig['twin'][q['fid']]; fc = np.maximum(R['face'], 0)
        for p in ('Tunic', 'Skirt', 'BootCuff.L', 'BootCuff.R'):
            k = fp == p; r_ = (ce - q['v'][np.unique(q['f'][k])].mean(0)) * [1, 1, 0]; out = (n_ * r_).sum(1) > .1 * np.linalg.norm(r_, axis=1); A = own & (k & tw & out)[fc]; B = own & (k & ~q['lin'] & out)[fc]
            if A.any(): i = np.flatnonzero(B)[cKDTree(pos[B]).query(pos[A])[1]]; col[A], orm[A], mask[A] = (x.reshape(-1, x.shape[2])[i] for x in (col, orm, mask)); nb[A] = [0, 0, 1]; print(p, 'twins that look out:', int((k & tw & out).sum()), 'faces', int(A.sum()), 'texels take the outer side')
        col, orm, mask, nb = (x[near] for x in (col, orm, mask, nb))
    print(which, 'empty normals', int((bad & own).sum())); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)      # per channel: Pillow would multiply a mask by its empty alpha
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', 1024); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); which == 'Body' and save(mask, f'{stem}_region_mask.png', 1024); np.savez(P / f'work/repaint/graded_{which}.npz', col=(np.clip(col, 0, 1) * 255).astype('u1'))
    for i, n in enumerate(mn):
        m = (mat == i) & own & ~lin
        if m.any(): c = col[m]; mx = c.max(1); print(f'{which} {n:9s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
ramps = {v: {} for v in ('thf_a', 'thf_b', 'thf_c')}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for r, (lum, c, main) in REG.items():
    lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum[main]); x = np.linspace(lo, hi, 16); bins = np.round(np.clip((lum - lo) / (hi - lo), 0, 1) * 15).astype(int); own_ = np.stack([[np.median(srgb_to_linear(c[bins == b])[:, j]) if (bins == b).sum() > 40 else np.nan for j in range(3)] for b in range(16)]); [np.copyto(own_[:, j], np.interp(np.arange(16), np.flatnonzero(np.isfinite(own_[:, j])), own_[np.isfinite(own_[:, j]), j])) for j in range(3)]
    for v in ramps:
        t = T['tiers'][r].get(v, T['tiers'][r]['thf_a']); mid = srgb_to_linear(np.array(t['mid']) / 255.); rel = np.maximum(x / med, 1e-3) ** t['g']
        if v == 'thf_a' or v not in T['tiers'][r]: o = own_ * (mid / np.array([np.interp(med, x, own_[:, j]) for j in range(3)])) ** t.get('pull', .8)      # tier A keeps the painted colours, moved to the native tone
        else: o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; o = np.where(o > .8, .8 + (o - .8) * .3, o)
        ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())
    print(r, 'range', round(float(lo), 4), round(float(hi), 4), 'median', round(float(med), 4), {v: (enc(np.array([np.interp(med, x, np.array(ramps[v][r]['colors'])[:, j]) for j in range(3)])) * 255).round().tolist() for v in ramps})
if REG: json.dump(dict(variants=list(ramps), materials=[dict(base='Thf', prefix='Thf', mask='thf_region_mask.png', ramps={v: [ramps[v]['cloak'], ramps[v]['green']] for v in ramps})]), open(OUT / 'ramps.json', 'w'))
