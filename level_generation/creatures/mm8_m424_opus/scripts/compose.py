"""Paint, step 4: compose.py -> work/maps/ (m424_*.png body 2K, m424_head_*.png 1K, ramps.json). Settings in tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result."""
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
TONE = np.array(T['skin']['target']) / 255
def eyes(col, pos, part, orm):
    """round iris whatever the mesh's rim does: dull white, fibres, soft dark limbal ring, pupil, one small light"""
    E = T['eye']; V, F, fm = rig['v'], rig['f'], rig['mat']; mats = [str(x) for x in rig['mats']]
    for s in 'LR':
        i = names.index('Eye.' + s); k = rig['part'][F[:, 0]] == i; pu, ir = (V[np.unique(F[k & (fm == mats.index(m))])] for m in ('sole', 'iris')); c = (pu.min(0) + pu.max(0)) / 2; m = part == i; X = pos[m] - c; r = np.hypot(X[:, 0], X[:, 2]); a = np.arctan2(X[:, 2], X[:, 0]); ri = np.percentile(np.hypot(*(ir - c)[:, [0, 2]].T), 97); rp = np.percentile(np.hypot(*(pu - c)[:, [0, 2]].T), 90)
        fib = .86 + .10 * np.sin(a * 23 + 3 * np.sin(a * 5)) + .09 * np.sin(a * 41 + 1.3) + .22 * ss(rp * 1.0, rp * 1.7, r) * (1 - ss(ri * .75, ri, r)); white, iris, ring = (np.array(E[x]) / 255 for x in ('white', 'iris', 'ring')); up = ss(-.0005, .0032, X[:, 2])
        q = iris[None] * fib[:, None] * (1 - .30 * up)[:, None]; t = (ss(.72 * ri, .95 * ri, r) * .85)[:, None]; q = q * (1 - t) + ring * t; w = white[None] * (1 - E['lid_shade'] * up - .25 * ss(.0085, .0125, np.abs(X[:, 0])))[:, None]; w = w * np.array([1, 1, 1]) ; t = ss(ri * .90, ri * 1.12, r)[:, None]; q = q * (1 - t) + w * t; t = (1 - ss(rp * .82, rp * 1.12, r))[:, None]; q = q * (1 - t) + np.array([.035, .028, .025]) * t
        h = np.exp(-((X[:, 0] + .36 * ri) ** 2 + (X[:, 2] - .38 * ri) ** 2) / (.17 * ri) ** 2)[:, None] * E['light']; col[m] = q * (1 - h) + np.array([.86, .86, .88]) * h; print('eye', s, 'iris mm', round(ri * 1000, 2), 'pupil', round(rp * 1000, 2))
def hairline(col, pos, nor, pn, own):
    """Single silver hairs from the edge of the hair out over the skin, and gaps between the hairs on the hair's own rim, so that the edge of the mesh carries no line."""
    H = T['hairline']; from scipy.sparse import coo_matrix; V, F = rig['v'], rig['f']; fp = rig['part'][F[:, 0]]; hi, si = names.index('Hair'), names.index('Skin'); A = V[np.unique(F[fp == hi])]; r = np.random.default_rng(424)
    hf = F[fp == hi]; w = np.unique(np.round(V, 5), axis=0, return_inverse=True)[1].reshape(-1); e = np.sort(np.r_[w[hf[:, :2]], w[hf[:, 1:]], w[hf[:, [2, 0]]]], 1); u, k = np.unique(e, axis=0, return_counts=True); at = np.zeros((w.max() + 1, 3)); at[w] = V; E = at[u[k == 1]]; mid = E.mean(1); E = E[(mid[:, 1] < -.045) & (mid[:, 2] > 1.625)]; print('hairline edges', len(E), 'length mm', round(1000 * np.linalg.norm(E[:, 1] - E[:, 0], axis=1).sum()))
    L_ = np.linalg.norm(E[:, 1] - E[:, 0], axis=1); n1 = int(H['per_mm'] * 1000 * L_.sum()); n = n1 + int(H['short_per_mm'] * 1000 * L_.sum()); i = r.choice(len(E), n, p=L_ / L_.sum()); p0 = E[i, 0] + r.random(n)[:, None] * (E[i, 1] - E[i, 0]); c = np.array([0, -.035, 1.66]); sk = own & (pn == 'Skin') & (pos[..., 2] > 1.58) & (pos[..., 1] < .0); X = pos[sk]; N_ = nor[sk]; t = cKDTree(X); acc = np.zeros(len(X)); shade = np.zeros(len(X))
    out = np.stack([.45 * p0[:, 0], np.full(n, -.06), np.full(n, -.055)], -1) + np.stack([0 * p0[:, 0], -.10 * np.abs(p0[:, 0]) * 6, -.16 * np.abs(p0[:, 0]) * 6], -1); q = p0.copy(); d, j = t.query(q); nn = N_[j]; dr = out - (out * nn).sum(1)[:, None] * nn; dr /= np.linalg.norm(dr, axis=1)[:, None]; side = np.cross(nn, dr); a0 = r.normal(0, H['spread'], n); dr = dr * np.cos(a0)[:, None] + side * np.sin(a0)[:, None]; ln = r.gamma(2.2, H['length'] / 2.2, n).clip(.0015, .016); bend = r.normal(0, 60, n); st = 26; wd = H['width'] * r.uniform(.6, 1.2, n); al = r.uniform(.45, 1, n)
    late = np.arange(n) >= n1; ln[late] = r.gamma(1.6, H['short'] / 1.6, late.sum()).clip(.0004, .006); al[late] = r.uniform(.3, .85, late.sum()); p = p0 + dr * np.where(late, r.uniform(-.004, .0006, n), -.002)[:, None]; dr0 = dr.copy()      # the late ones: short hairs. The sheet's open edge is tucked under: the line where it leaves the skin lies about 5 mm above it
    step = (ln + .002) / st; cap = .0009
    for s in range(st):
        d, j = t.query(p); nn = N_[j]; p = p - ((p - X[j]) * nn).sum(1)[:, None] * nn; side = np.cross(nn, dr); dr = dr + side * (bend * step)[:, None]; dr -= (dr * nn).sum(1)[:, None] * nn; dr /= np.linalg.norm(dr, axis=1)[:, None]; w_ = wd * (1 - .6 * s / st); a_ = al * (1 - (s / st) ** 3); ok = d < .006
        for z in np.flatnonzero(ok):
            b = t.query_ball_point(p[z], w_[z] * 1.8); acc[b] = np.maximum(acc[b], a_[z] * np.exp(-(np.linalg.norm(X[b] - p[z], axis=1) / w_[z]) ** 2))
        p = p + dr * step[:, None]
    c_ = col[sk]; tone = np.array(H['tone']) / 255; dist, near = cKDTree(p0).query(X); below = ((X - p0[near]) * dr0[near]).sum(1); root = (H['root'] * ss(.004, 0, dist))[:, None]; c_ = c_ * (1 - root) + root * np.array([.36, .24, .21]); u_ = np.arctan2(X[:, 0], X[:, 2] - 1.655) * 50; noise = G(np.random.default_rng(7).random(4096), 5); noise = (noise - noise.min()) / np.ptp(noise); streak = np.interp(u_ * 12, np.arange(4096) - 2048, noise); foot = (X[:, 1] < -.05) * (1 - ss(H['foot'][0], H['foot'][1], below + .0022 * (1 - streak))) * (1 - ss(.012, .016, dist)); acc = np.maximum(acc, foot * (.46 + .24 * streak)); w_ = ((X[:, 1] < -.05) * (1 - ss(.007, .012, dist)))[:, None]; l0 = (c_ @ L)[:, None]; c_ = c_ * (1 + (np.clip(.92 * (TONE @ L) / np.maximum(l0, .05), 1, 2.6) - 1) * w_);      # the shade baked under the hair reached 2 mm out of it: a dark line between hair and strands
    k = np.clip(acc * H['alpha'], 0, 1)[:, None]; col[sk] = c_ * (1 - k) + tone * k; m = np.zeros(own.shape, 'f4'); m[sk] = np.maximum(acc, root[:, 0]); print('hairline: hairs', n, 'texels', int((acc > .3).sum())); return m
def lockshade(col, pos, pn):
    """the straight top of the lock behind the ear lies in the shade of the hair above it"""
    t = ss(T['lock']['z0'], T['lock']['z1'], pos[..., 2]) * (1 - ss(1.658, 1.664, pos[..., 2])) * ss(-.034, -.026, pos[..., 1]) * (1 - ss(.002, .012, pos[..., 1])) * (np.abs(pos[..., 0]) > .06) * (pn == 'Hair'); col *= (1 - T['lock']['shade'] * t)[..., None]
def faceshade(col, pos, pn, own, mat, mn):
    """At play distance brow, socket and lid ran together into one black bar and the cheek hollow into a hole: the socket between brow and lid, the brows and the hollow's core are lifted, their drawing stays."""
    H = T['faceshade']; sk = own & (pn == 'Skin') & (pos[..., 1] < -.07); X = pos[sk]; ax = np.abs(X[:, 0]); z = X[:, 2]; lum = (col @ L)[sk]
    bz = np.interp(ax, [.008, .016, .026, .040, .050, .058], [1.652, 1.6535, 1.6585, 1.6635, 1.6645, 1.6605])                       # middle line of the brow
    near = 1 - ss(.0045, .0085, np.abs(z - bz)); near *= ss(.006, .012, ax) * (1 - ss(.056, .062, ax)); rb = col[sk][:, 0] / np.maximum(col[sk][:, 2], .02); md = np.median(lum[(z > 1.67) & (z < 1.69) & (ax < .04)])
    dark = 1 - ss(.55, .9, lum / md); brow = near * dark
    lidz = np.interp(ax, [.012, .016, .022, .030, .038, .044, .050], [1.6455, 1.6465, 1.6490, 1.6498, 1.6490, 1.6465, 1.645]); sock = ss(lidz - .0015, lidz + .0005, z) * (1 - ss(bz - .003, bz + .001, z)) * ss(.0, .010, ax) * (1 - ss(.050, .058, ax)) * (1 - brow)
    bridge = (1 - ss(.012, .018, ax)) * ss(1.643, 1.647, z) * (1 - ss(1.655, 1.660, z)); sock = np.maximum(sock, bridge * dark)
    m = np.zeros(own.shape, 'f4'); a = np.zeros(own.shape, 'f4'); m[sk] = sock * (1 - .8 * ss(.75, 1.0, lum / md)); a[sk] = brow; m, a = G(m, 3), G(a, 2); f = 1 + H['socket'] * m + H['brow'] * a; hol = np.zeros(own.shape, 'f4')
    low = wide3(col, sk, sk, pos, .006) @ L; ref = wide3(col, sk, sk, pos, .022) @ L; w = ss(.030, .042, ax) * (1 - ss(.074, .082, ax)) * ss(1.565, 1.580, z) * (1 - ss(1.618, 1.630, z)); hol[sk] = w * np.clip(np.maximum(ref, H['cheek_ref'] * md) / np.maximum(low, .05) - 1, 0, 1) * H['cheek']; f = f * (1 + G(hol, 4)); col *= f[..., None]
    print('face: socket texels', int((m > .5).sum()), 'brow', int((a > .5).sum()), 'hollow lift mean', round(float(hol[sk][w > .5].mean()), 3), 'most', round(float(hol.max()), 3)); return m
REG = {}
for which, stem, S in (('Body', 'm424', 2048), ('Head', 'm424_head', 1024)):
    if os.environ.get('ONLY', which) != which: continue
    q = np.load(P / f'work/geo_{which}.npz'); R = raster.load(which, N); part, pos, nor = R['part'], R['pos'], R['nor']; own = part >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, nor = part[near], pos[near], nor[near]; z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h, mat, lin = z['col'].copy(), z['h'], z['mat'][near], z['lin'][near]; mn = [str(x) for x in np.load(P / f'work/{which}_mat.npz')['names']]; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; pn = np.array(names)[part]
    orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4'); skin = mat == mn.index('skin')
    for s in ('Skin',) if which == 'Head' else ('Hand.L', 'Hand.R'):       # broad patches of another tone are evened out, pores, creases, blush and spots stay; then the middle tone goes to the target
        m = own & (pn == s) & skin; lum = col @ L; rb = col[..., 0] / np.maximum(col[..., 2], .02); hairy = m & (rb < .72 * np.median(rb[m])); k = m & (lum > .55 * np.median(lum[m])) & ~hairy
        b = wide3(col, m, k, pos, .016 if s == 'Skin' else .010); md = np.median(col[k], 0); f = (md / np.maximum(b, .03)) ** T['skin']['even']; col[m] *= np.where(hairy[m][:, None], 1, np.clip(f, .6, 1.7))
        ref = k if s != 'Skin' else k & (pos[..., 1] < -.09) & (pos[..., 2] > 1.58); md = np.median(col[ref], 0); g = TONE / md; w = np.ones((N, N, 1), 'f4') if s != 'Skin' else (1 - G(hairy.astype('f4'), .8) * .9)[..., None]; col[m] = (col * (1 + (g - 1) * w))[m]; print(s, 'median before', (md * 255).round(), 'after', (np.median(col[ref], 0) * 255).round(), 'silver hairs on the skin', round(float(hairy[m].mean()), 3))
    steel = np.zeros((N, N), 'f4')
    if which == 'Body': cuffz = np.char.endswith(pn, '_cuff') & ~lin; sm = col @ L; steel = G(((sm > .42) & cuffz & (mat == mn.index('boot'))).astype('f4'), .8); print('steel edge texels', int((steel > .5).sum()))
    for i, n in enumerate(mn):
        m = mat == i
        if not (m & own).any() or n == 'eye' and which == 'Body': continue
        t = {**T['mats']['default'], **T['mats'].get('eye' if which == 'Head' and n in ('iris',) else n, {})}
        if t.get('even'):                                  # sheen painted into every view is evened out in space
            k = m & own & ~lin; b = wide3(col, m, k, pos, .025); md = np.median(col[k], 0); col[m] *= np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7)
        c = col[m]; g_ = (np.array(t['target']) / 255 / np.maximum(np.median(col[m & own & ~lin], 0), .02)) if 'target' in t else 1.; c = c * g_; lum = c @ L; mid = np.median(lum); c = c * (np.clip(mid + t['contrast'] * (lum - mid), 0, 1) * t['gain'] / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); col[m] = c * (1 - t['ao'] * (1 - ao[m]))[:, None]; orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    st = T['mats']['steel']; orm = orm * (1 - steel[..., None]) + np.array([st['spec'], st['rough'], 0]) * steel[..., None]
    if which == 'Head':
        hm = hairline(col, pos, nor, pn, own); orm[..., 1] = np.maximum(orm[..., 1], .75 * (hm > .3)); lockshade(col, pos, pn); faceshade(col, pos, pn, own, mat, mn); e = np.char.startswith(pn, 'Eye'); eyes(col, pos, part, orm); orm[e] = [T['mats']['eye']['spec'], T['mats']['eye']['rough'], 0]; relief[e] = 0; no = (pn == 'Skin') & (mat == mn.index('sole')); col[no] = np.minimum(col[no], np.array([.085, .040, .032])); d = ndimage.distance_transform_edt(~(no & own)); r = ss(7, 1, d) * (pn == 'Skin'); orm[..., 0] *= 1 - .85 * r; orm[..., 1] = orm[..., 1] * (1 - r) + .95 * r; col *= (1 - .35 * r * ~no)[..., None]
        inside = (pn == 'Skin') & (nor[..., 2] < -.45) & (np.abs(pos[..., 0]) < .022) & (pos[..., 1] < -.13) & (pos[..., 2] > 1.585) & (pos[..., 2] < 1.625); orm[..., 0] *= 1 - .7 * G(inside.astype('f4'), 2); orm[..., 1] = np.maximum(orm[..., 1], .9 * G(inside.astype('f4'), 2)); print('nose underside texels', int((inside & own).sum()))
    else: mask[..., 0] = G((mat == mn.index('vest')).astype('f4'), .6); m = own & (mask[..., 0] > .9); REG['vest'] = (luminance(np.clip(col[m], 0, 1)), np.clip(col[m], 0, 1), ~lin[m])
    if which == 'Head':      # the hair's own rim: thin hair with skin showing through, no baked shadow or crease, or a dark line runs along the hairline
        hf = rig['f'][rig['part'][rig['f'][:, 0]] == names.index('Hair')]; w_ = np.unique(np.round(rig['v'], 5), axis=0, return_inverse=True)[1].reshape(-1); e_ = np.sort(np.r_[w_[hf[:, :2]], w_[hf[:, 1:]], w_[hf[:, [2, 0]]]], 1); u_, k_ = np.unique(e_, axis=0, return_counts=True); at = np.zeros((w_.max() + 1, 3)); at[w_] = rig['v']; E_ = at[u_[k_ == 1]]; m_ = E_.mean(1); E_ = E_[(m_[:, 1] < -.03) & (m_[:, 2] > 1.615)]; pts = (E_[:, None, 0] + np.linspace(0, 1, 12)[None, :, None] * (E_[:, None, 1] - E_[:, None, 0])).reshape(-1, 3); hs = (pn == 'Hair') & own; rim = np.zeros((N, N), 'f4'); rim[hs] = 1 - ss(.0045, .0095, cKDTree(pts).query(pos[hs])[0])      # the open edge is tucked 3 mm under the skin: the hairline one sees lies 3 to 5 mm in
        thin = np.array(T['hairline']['rim']) / 255; l_ = col @ L; f_ = np.clip(l_ / np.maximum(G(l_ * hs, 6) / np.maximum(G(hs.astype('f4'), 6), .05), .05), .8, 1.25); col = col * (1 - rim[..., None] * .8) + thin * f_[..., None] * rim[..., None] * .8; relief *= 1 - rim; print('hair rim texels', int((rim > .5).sum()))
        dr = np.full((N, N), 1., 'f4'); dr[hs] = cKDTree(pts).query(pos[hs])[0]; l_ = col @ L; low = np.zeros((N, N), 'f4'); low[hs] = wide3(col, hs, hs, pos, .006) @ L; lift = np.clip(T['hairline']['band'] / np.maximum(low, .05), 1, 1.8); k_ = hs * (1 - ss(.010, .018, dr)); col = col * (1 + (lift - 1) * k_)[..., None]; print('band behind the rim: luma', round(float(np.median(l_[hs & (dr > .002) & (dr < .005)])), 3), 'after', round(float(np.median((col @ L)[hs & (dr > .002) & (dr < .005)])), 3))      # and the shaded band behind it
    nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; nb[lin] = [0, 0, 1]; bad = np.linalg.norm(nb, axis=2) < .5; nb[bad] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[np.char.startswith(pn, 'Eye')] = [0, 0, 1]; nb = nb * (1 - rim[..., None]) + np.array([0, 0, 1], 'f4') * rim[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    print(which, 'empty normals', int((bad & own).sum())); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)      # per channel: Pillow would multiply a mask by its empty alpha
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', 1024); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); which == 'Body' and save(mask, f'{stem}_region_mask.png', 1024); np.savez(P / f'work/repaint/graded_{which}.npz', col=(np.clip(col, 0, 1) * 255).astype('u1'))
    for i, n in enumerate(mn):
        m = (mat == i) & own & ~lin
        if m.any(): c = col[m]; mx = c.max(1); print(f'{which} {n:9s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
ramps = {v: {} for v in ('m424_a', 'm424_b', 'm424_c')}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for r, (lum, c, main) in REG.items():
    lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum[main]); x = np.linspace(lo, hi, 16); bins = np.round(np.clip((lum - lo) / (hi - lo), 0, 1) * 15).astype(int); own_ = np.stack([[np.median(srgb_to_linear(c[bins == b])[:, j]) if (bins == b).sum() > 40 else np.nan for j in range(3)] for b in range(16)]); [np.copyto(own_[:, j], np.interp(np.arange(16), np.flatnonzero(np.isfinite(own_[:, j])), own_[np.isfinite(own_[:, j]), j])) for j in range(3)]
    for v in ramps:
        t = T[r][v]; mid = srgb_to_linear(np.array(t['mid']) / 255.); rel = np.maximum(x / med, 1e-3) ** t['g']
        if v == 'm424_a': o = own_ * (mid / np.array([np.interp(med, x, own_[:, j]) for j in range(3)])) ** t.get('pull', .8)      # tier A keeps the painted colours, moved to the native tone
        else: o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; o = np.where(o > .8, .8 + (o - .8) * .3, o)
        ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())
    print(r, 'range', round(float(lo), 4), round(float(hi), 4), 'median', round(float(med), 4), {v: (enc(np.array([np.interp(med, x, np.array(ramps[v][r]['colors'])[:, j]) for j in range(3)])) * 255).round().tolist() for v in ramps})
if REG: json.dump(dict(variants=list(ramps), materials=[dict(base='M424', prefix='M424', mask='m424_region_mask.png', ramps={v: [ramps[v]['vest']] for v in ramps})]), open(OUT / 'ramps.json', 'w'))
