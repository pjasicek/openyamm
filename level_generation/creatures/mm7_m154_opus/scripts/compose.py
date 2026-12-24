"""Paint, step 3: compose.py -> work/maps/ (m154_*.png body 2K, m154_head_*.png 1K, ramps.json). Settings in tune.json. Always starts from work/repaint/proj_<set>.npz (the painted views on the texels), never from an earlier result.
Mail is computed (mail.py), the white tree is laid on the chest from references_repaint/tree.png. Region R of the body: the dyed wool. Everything else is the same in all tiers."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster, mail
from sets import S as SETS
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); rg = np.load(P / 'work/rig.npz'); names = [str(x) for x in rg['parts']]; fam_of = np.array([n.split('.')[0] for n in names]); NM = np.array(names)
L = np.array([.2126, .7152, .0722]); N = 2048; G = ndimage.gaussian_filter; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); REG = None; STAT = []
def wide(a, m, s): return G(np.where(m, a, 0).astype('f4'), s) / np.maximum(G(m.astype('f4'), s), 1e-3)
def noise(p, f, seed):
    r = np.random.default_rng(seed); q = p * f; o = 0
    for k in range(3): d = r.normal(size=(3, 3)); o = o + np.sin(q @ d[0] * 2 ** k + 1.7 * np.sin(q @ d[1] * 2 ** k) + r.uniform(0, 6)) * np.cos(q @ d[2] * 2 ** k) / 2 ** k
    return o / 1.6
def view(which):
    R = raster.load(which, N); M = json.loads((P / f'work/{which}_id.json').read_text()); mat = np.load(P / f'work/{which}_mat.npy'); return R, M, mat
def painted(which, R, M, mat):
    """colours of the painted views, and near colours with the same grain where no view looks"""
    part, pos = R['part'], R['pos']; own = part >= 0; col, best = np.zeros((N, N, 3), 'f4'), np.zeros((N, N), 'f4')
    for s, (keep, w, _) in SETS.items():
        f = P / f'work/repaint/proj_{s}.npz'
        if w == which and f.exists(): z = np.load(f); r, c = np.unravel_index(z['idx'], (N, N)); col[r, c] = z['C']; best[r, c] = z['best']
    m1 = np.where(own, mat, -1); hi, lo = ndimage.maximum_filter(m1, 7), ndimage.minimum_filter(np.where(own, mat, 99), 7); best[own & (hi != lo) & ~np.isin(fam_of[part], ('Eye', 'Skin', 'Buckle'))] = 0      # the painter's border is never exact to the texel: both sides are filled from beside it
    sat = (col.max(2) - col.min(2)) / np.maximum(col.max(2), .02); mt = np.array(M)[np.clip(mat, 0, None)]; best[own & (mt == 'dark') & (sat > .38)] = 0; best[own & (mt == 'gold') & (sat < .22)] = 0; best[own & (mt == 'tunic') & (col[..., 1] < col[..., 0] * 1.05)] = 0
    grp = np.where(own, np.char.add(np.char.add(fam_of[np.clip(part, 0, None)], '|'), mt), ''); LIKE = T['like']
    for n in np.unique(grp[own]):
        m = own & (grp == n)
        if n.endswith('|mail') or n.startswith('String'): continue
        like = LIKE.get(n); src = m & (best > .35) if not like else own & (grp == like[0]) & (best > .5); k = like[1] if like else 1.; bad = m if like else m & (best <= .35)
        if src.sum() < 60: src = own & (mt == n.split('|')[1]) & (best > .4); bad = m
        if src.sum() < 60: print('NO SOURCE', n, int(m.sum())); continue
        if bad.any():
            P0, C0 = pos[src][::3], col[src][::3]; d, i = cKDTree(P0).query(pos[bad], k=24, workers=6); q = 1 / (d + .005) ** 2; C1 = (C0[i] * q[..., None]).sum(1) / q.sum(1)[:, None] * k; lum = col @ L; ok = src; me = wide(lum, ok, 7); g = np.where(ok & (G(ok.astype('f4'), 7) > .6), lum / np.maximum(me, .01), np.nan)
            if np.isfinite(g).sum() > 5000: H = 40; de = ndimage.uniform_filter(np.isfinite(g).astype('f4'), 2 * H); y, x = np.unravel_index(np.argmax(de), de.shape); Q = np.nan_to_num(g[max(y - H, 0):y + H, max(x - H, 0):x + H], nan=1.); Q = np.r_[Q, Q[::-1]]; Q = np.c_[Q, Q[:, ::-1]]; rr, cc = np.nonzero(bad); C1 = C1 * np.clip(Q[rr % Q.shape[0], cc % Q.shape[1]], .72, 1.32)[:, None]
            t = np.zeros(int(bad.sum())) if like else ss(.10, .35, best[bad]); col[bad] = C1 * (1 - t)[:, None] + col[bad] * t[:, None]
        print(f'{n:18s} texels {int(m.sum()):7d} filled {bad.sum() / m.sum():.2f} colour {(np.median(col[m], 0) * 255).round().astype(int)}')
    return col, best, grp, mt
for which, stem, S in (('Body', 'm154', 2048), ('Head', 'm154_head', 1024)):
    if sys.argv[1:] and which not in sys.argv[1:]: continue
    q = np.load(P / f'work/geo_{which}.npz'); R, M, mat = view(which); part, pos = R['part'], R['pos']; own = part >= 0; col, best, grp, mt = painted(which, R, M, mat); ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; fam = fam_of[np.clip(part, 0, None)]
    nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; cu = np.zeros((N, N), 'f4'); near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True))
    if which == 'Body':                                     # the armhole seam under the arm: the detailed cloth folds over itself there and drew a zigzag; its relief is evened out round both armpits
        w = T['armpit']; m = own & (fam == 'Tunic'); d = np.min([np.linalg.norm((pos - np.array([k * w['at'][0], *w['at'][1:]])) / w['size'], axis=2) for k in (1, -1)], 0); a = ss(1., .55, d) * m; f = np.stack([wide(nb[..., c], m, w['sigma']) for c in range(3)], -1); f[..., :2] *= w['keep']; f /= np.maximum(np.linalg.norm(f, axis=2, keepdims=True), 1e-6); nb = nb * (1 - a[..., None]) + f * a[..., None]
    for s_, w_ in ((1.2, .55), (3.0, .45)): nx, ny = G(nb[..., 0], s_), G(nb[..., 1], s_); cu += w_ * s_ * (ndimage.sobel(nx, 1) - ndimage.sobel(ny, 0)) / 8
    cu *= ndimage.distance_transform_edt(own) > 3; hollow, ridge = np.clip(-cu * 5, 0, 1), np.clip(cu * 5, 0, 1); lum = col @ L; h = (lum / np.maximum(wide(lum, own, 5), .03) - 1).clip(-.4, .4)
    orm, relief, mask = np.zeros((N, N, 3), 'f4'), np.zeros((N, N), 'f4'), np.zeros((N, N, 4), 'f4'); gx, gy = np.zeros((N, N), 'f4'), np.zeros((N, N), 'f4')
    for n in ('Coif', 'Mail.L', 'Mail.R') if which == 'Body' else ():
        i = names.index(n); m = part == i; c, x, y = mail.make(pos[m].astype(float), R['dx'][m].astype(float), R['dy'][m].astype(float), 'coif' if n == 'Coif' else 'limb' + n[-1], 44 if n == 'Coif' else 26); w = T['mail']; f = noise(pos[m], 30., 3) * .5 + .5; v = np.clip((c + .35) / 1.5, 0, 1); col[m] = (np.array(w['hole'])[None] * (1 - v[:, None]) + np.array(w['wire'])[None] * v[:, None]) / 255. * (1 - w['stain'] * f * (1 - v * .6))[:, None]; gx[m], gy[m] = -x * w['slope'], y * w['slope']; h[m] = 0
    if which == 'Head':                                     # broad patches of another tone are evened out; pores, creases and the shade of the sockets stay
        m = own & (fam == 'Skin') & (mt == 'skin'); lum = col @ L; k = m & (lum > .55 * np.median(lum[m])) & (best > .3)
        for c in range(3): b = wide(col[..., c], k, 46); f = (np.median(col[k][:, c]) / np.maximum(b, .03)) ** T['skin']['even']; t = np.clip(G(k.astype('f4'), 46) * 3, 0, 1); col[..., c][m] = (col[..., c] * (1 + (f - 1) * t))[m]
    col[own & (fam == 'String')] = np.array(T['string']) / 255.
    for n in np.unique(grp[own]):
        a, b = n.split('|'); t = {**T['parts']['default'], **T['parts'].get(b, {}), **T['parts'].get(a, {}), **T['parts'].get(n, {})}; m = own & (grp == n); c = col[m]; lu = c @ L; mid = np.median(lu); c = c * (np.clip(mid + t['contrast'] * (lu - mid), .004, 1) / np.maximum(lu, 1e-4))[:, None]; lu = c @ L; c = lu[:, None] + t['sat'] * (c - lu[:, None])
        if 'mid' in t: c = c * (np.array(t['mid']) / 255 / np.maximum(np.median(c, 0), .02)) ** t.get('pull', 1.)
        col[m] = c * (1 - t['ao'] * (1 - ao[m]))[:, None]; orm[m] = np.c_[np.full(int(m.sum()), t['spec']), np.clip(t['rough'] - .3 * h[m], .15, 1), np.zeros(int(m.sum()))]; relief[m] = t['relief']
    if which == 'Body':
        me = np.isin(mt, ('gold', 'dark')) & own; w = T['metal']; f = noise(pos, 38., 5) * .5 + .5; pat = np.where((mt == 'gold')[..., None], np.array(w['patina']), np.array(w['rust'])) / 255.; a = np.clip(w['hollow'] * hollow * (.7 + .6 * f) + w['shade'] * (1 - ao) * (.6 + .8 * f), 0, .85) * me; col = col * (1 - a[..., None]) + pat * a[..., None]; ed = np.clip(ridge * (.5 + f), 0, 1) * me; col = col * (1 - w['edge'] * ed[..., None]) + np.where((mt == 'gold')[..., None], np.array(w['rub_gold']), np.array(w['rub_dark'])) / 255. * w['edge'] * ed[..., None]; orm[..., 0] *= 1 - .6 * a; orm[..., 1] = np.clip(orm[..., 1] + .25 * a - .10 * ed, .15, 1)
        k = own & np.isin(mt, ('tunic', 'suede', 'belt', 'hem', 'fur')); w = T['cloth']; f = noise(pos, 9., 11); col *= (1 + k * (w['ridge'] * ridge - w['hollow'] * hollow + w['wear'] * f))[..., None]      # folds: rubbed crests, deep valleys, slow uneven dye
        # the emblem: seen from the front, exact to the texel
        w = T['tree']; tr = np.asarray(Image.open(P / 'references_repaint' / w['file']).convert('L'), 'f4') / 255; rows, cols = np.nonzero(tr > .5); y0, y1, x0, x1 = rows.min(), rows.max(), cols.min(), cols.max(); tu = own & (fam == 'Tunic') & (mt == 'tunic') & (pos[..., 1] < -.02) & (R['nor'][..., 1] < -.05); p = pos[tu]
        def lay(p): s_ = (y1 - y0) / (w['top'] - w['bottom']); return ndimage.map_coordinates(tr, [y0 + (w['top'] - p[:, 2]) * s_, (x0 + x1) / 2 + (p[:, 0] - w['x']) / w['wide'] * s_], order=1, mode='constant')
        tree = np.zeros((N, N), 'f4'); tree[tu] = sum(lay(p + a * R['dx'][tu] + b * R['dy'][tu]) for a in (-.25, .25) for b in (-.25, .25)) / 4; tree = np.clip((tree - .5) * 1.6 + .5, 0, 1); lu = col @ L; weave = lu / np.maximum(wide(lu, tu, 4), .02); shade = wide(lu, tu, 3) / np.median(lu[tu]); white = np.array(w['mid']) / 255. * (np.clip(weave, .6, 1.5) ** w['weave'] * np.clip(shade, .3, 1.5) ** w['shade'])[..., None]; rim = G(tree, 1.6) * (1 - tree) * 2; col = col * (1 - w['rim'] * np.clip(rim, 0, 1)[..., None] * tu[..., None]); col = col * (1 - tree[..., None]) + white * tree[..., None]; h = h + .25 * G(tree, .8)
        mask[..., 0] = np.isin(mt, ('tunic',)) * own * (1 - tree); m = own & (mask[..., 0] > .95); c = np.clip(col[m], 0, 1); REG = (luminance(c), c, best[m] > .4)
    else:
        w = T['face']; m = own & (fam == 'Skin'); d = np.full((N, N), 9., 'f4'); d[m] = cKDTree(rg['v'][rg['part'] == names.index('Coif')]).query(pos[m], workers=6)[0]; cf = rg['v'][rg['part'] == names.index('Coif')]; tr_ = rg['f'][rg['part'][rg['f'][:, 0]] == names.index('Coif')]; X = np.concatenate([rg['v'][tr_] @ np.eye(3), rg['v'][tr_].mean(1, keepdims=True), (rg['v'][tr_] + np.roll(rg['v'][tr_], 1, 1)) / 2], 1).reshape(-1, 3); d[m] = cKDTree(X).query(pos[m], workers=6)[0]; col *= (1 - w['contact'] * ss(w['reach'], .0015, d) * m)[..., None] ** np.array([.8, 1., 1.1]); col *= (1 - m * w['hollow'] * hollow)[..., None]      # a soft shadow where the mail touches the cheek
    m1 = np.where(own, mat, -1); ed = own & (ndimage.maximum_filter(m1, 3) != ndimage.minimum_filter(np.where(own, mat, 99), 3)); ed = ndimage.binary_dilation(ed, iterations=1) & own & np.isin(fam, ('Helmet', 'Pauldron', 'Belt', 'Buckle', 'Skin')); soft = np.stack([wide(col[..., c], own, .8) for c in range(3)], -1); col[ed] = soft[ed]      # no texel stairs where two materials meet in one part
    hh = G(h, .7); nb[..., 0] += -ndimage.sobel(hh, 1) / 8 * relief + gx; nb[..., 1] += ndimage.sobel(hh, 0) / 8 * relief + gy; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6); nb[own & (fam == 'Eye')] = [0, 0, 1]; col, nb, orm, mask = (a[near] for a in (col, nb, orm, mask)); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)      # per channel: Pillow would multiply a mask by its empty alpha
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', T['normal_size'][which]); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); save(mask, f'{stem}_region_mask.png', 1024) if which == 'Body' else None
    for n in np.unique(grp[own]): m = (grp == n) & own; c = np.clip(col[m], 0, 1); mx = c.max(1); print(f'{which} {n:18s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} rgb {(np.median(c, 0) * 255).round().astype(int)}')
    np.savez(P / f'work/repaint/paint_{which}.npz', best=best)
if REG is None: sys.exit()      # compose.py Head: the ramps come from the body
V = ('m154_a', 'm154_b', 'm154_c'); ramps = {}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055); lum, c, main = REG; lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum[main]); x = np.linspace(lo, hi, 16)
bins = np.round(np.clip((lum - lo) / (hi - lo), 0, 1) * 15).astype(int); o0 = np.stack([[np.median(srgb_to_linear(c[bins == b])[:, j]) if (bins == b).sum() > 40 else np.nan for j in range(3)] for b in range(16)]); [np.copyto(o0[:, j], np.interp(np.arange(16), np.flatnonzero(np.isfinite(o0[:, j])), o0[np.isfinite(o0[:, j]), j])) for j in range(3)]
for v in V:
    t = T['wool'][v]; mid = srgb_to_linear(np.array(t['mid']) / 255.); rel = np.maximum(x / med, 1e-3) ** t['g']
    if v == 'm154_a': o = o0 * (mid / np.array([np.interp(med, x, o0[:, j]) for j in range(3)]))      # tier A keeps the painted greens, moved to the native tone
    else: o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top
    ramps[v] = [dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())]; print(v, 'middle', (enc(np.array([np.interp(med, x, o[:, j]) for j in range(3)])) * 255).round())
json.dump(dict(variants=list(V), materials=[dict(base='M154', prefix='M154', mask='m154_region_mask.png', ramps=ramps)]), open(OUT / 'ramps.json', 'w'))
