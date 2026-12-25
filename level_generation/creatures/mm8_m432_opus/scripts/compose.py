"""Paint, step 4: compose.py -> work/maps/ (m432_*.png body 2K, m432_head_*.png 1K, ramps.json). Settings in tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result."""
import json, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster, sets
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); rig = np.load(P / 'work/frozen/rig.npz'); names = sets.NAMES; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); N = 2048; G = ndimage.gaussian_filter
def noise3(p, mm, seed):
    """smooth noise in space, cells of mm millimetres, about -1..1"""
    r = G(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p / (mm / 1000)).T % 64, order=1, mode='grid-wrap'), -1.2, 1.2)
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space and not in the picture: chart borders stay invisible"""
    lo = pos[m].min(0) - .03; h = .005; sh = np.ceil((pos[m].max(0) + .03 - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
TONE = np.array(T['skin']['target']) / 255
def eyes(col, pos, part, orm):
    """round iris whatever the mesh's rim does: dull white, fibres, soft dark limbal ring, pupil, one small light"""
    E = T['eye']; V, F, fm = rig['v'], rig['f'], np.array([str(x) for x in rig['mat']])
    for s in 'LR':
        i = names.index('Eye.' + s); k = rig['part'][F[:, 0]] == i; pu, ir = (V[np.unique(F[k & (fm == m)])] for m in ('pupil', 'iris')); c = (pu.min(0) + pu.max(0)) / 2; m = part == i; X = pos[m] - c; r = np.hypot(X[:, 0], X[:, 2]); a = np.arctan2(X[:, 2], X[:, 0]); ri = np.percentile(np.hypot(*(ir - c)[:, [0, 2]].T), 97); rp = np.percentile(np.hypot(*(pu - c)[:, [0, 2]].T), 90)
        fib = .86 + .10 * np.sin(a * 23 + 3 * np.sin(a * 5)) + .09 * np.sin(a * 41 + 1.3) + .22 * ss(rp * 1.0, rp * 1.7, r) * (1 - ss(ri * .75, ri, r)); white, iris, ring = (np.array(E[x]) / 255 for x in ('white', 'iris', 'ring')); up = ss(-.0005, .0032, X[:, 2])
        q = iris[None] * fib[:, None] * (1 - .30 * up)[:, None]; t = (ss(.72 * ri, .95 * ri, r) * .85)[:, None]; q = q * (1 - t) + ring * t; w = white[None] * (1 - E['lid_shade'] * up - .25 * ss(.0085, .0125, np.abs(X[:, 0])))[:, None]; t = ss(ri * .90, ri * 1.12, r)[:, None]; q = q * (1 - t) + w * t; t = (1 - ss(rp * .82, rp * 1.12, r))[:, None]; q = q * (1 - t) + np.array([.035, .028, .025]) * t
        h = np.exp(-((X[:, 0] + .36 * ri) ** 2 + (X[:, 2] - .38 * ri) ** 2) / (.17 * ri) ** 2)[:, None] * E['light']; col[m] = q * (1 - h) + np.array([.86, .86, .88]) * h; sk = part == names.index('Skin'); e_ = V[np.unique(F[k])]; dd, ii = cKDTree(e_).query(pos[sk], distance_upper_bound=.006); up2 = np.isfinite(dd) & (pos[sk][:, 2] > c[2] + .0015); q2 = col[sk]; q2[up2] *= (1 - (1 - E['lid_line']) * (1 - ss(.0008, .0030, dd[up2])))[:, None]; col[sk] = q2; print('eye', s, 'lid texels', int((up2 & (dd < .003)).sum()), 'iris mm', round(ri * 1000, 2), 'pupil', round(rp * 1000, 2))
cap_ = lambda n, g, t: t.get('cap', 99)
REG = {}
for which, stem, S in (('Body', 'm432', 2048), ('Head', 'm432_head', 1024)):
    if os.environ.get('ONLY', which) != which: continue
    q = np.load(P / f'work/frozen/geo_{which}.npz'); R = raster.load(which, N); part, pos, nor = R['part'], R['pos'], R['nor']; own = part >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, nor = part[near], pos[near], nor[near]; z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h, mat, lin = z['col'].copy(), z['h'].copy(), z['mat'][near], z['lin'][near]; mn = [str(x) for x in np.load(P / f'work/{which}_mat.npz')['names']]; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; pn = np.array(names)[part]; fam = np.array([n.split('.')[0] for n in names])[part]; is_ = lambda *n: np.isin(mat, [mn.index(x) for x in n])
    if which == 'Head': k = np.isin(pn, ['Hair']); ao[k] = np.maximum(ao[k], .85 * (1 - ss(1.42, 1.46, pos[k][:, 2]))); inw = k & ((nor[..., :2] * pos[..., :2]).sum(2) < 0)
    else: inw = None
    orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4')
    if which == 'Head':                                    # broad patches of another tone are evened out; pores, veins, stubble stay; then the middle tone goes to the target
        m = own & (pn == 'Skin') & is_('skin'); lum = col @ L; k = m & (lum > .6 * np.median(lum[m])) & (pos[..., 2] > 1.385) & (nor[..., 1] < .2); b = wide3(col, m, k, pos, .018); md = np.median(col[k], 0); f = (md / np.maximum(b, .05)) ** T['skin']['even']; jaw = 1 - ss(1.402, 1.420, pos[..., 2][m]); f = 1 + (f - 1) * (1 - .8 * jaw)[:, None]; col[m] *= np.clip(f, .7, 1.5); cheek = k & (pos[..., 2] > 1.44) & (pos[..., 1] < -.06); md = np.median(col[cheek], 0); col[own & (pn == 'Skin')] *= TONE / md; print('Skin median before', (md * 255).round())
    for i, n in enumerate(mn):
        m = (mat == i) & ~lin
        if not (m & own).any() or n in ('pupil', 'iris', 'eye'): continue
        t = {**T['mats']['default'], **T['mats'].get(n, {})}; grp = [(m, t.get('target'))]
        for g, target in grp:
            if not (g & own).any(): continue
            if t.get('even'):                              # sheen painted into every view is evened out in space
                k = g & own; b = wide3(col, g, k, pos, .03); md = np.median(col[k], 0); col[g] *= np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7)
            c = col[g]; c = c * ((np.array(target) / 255 / np.maximum(np.median(col[g & own], 0), .02)) if target else 1.); lum = c @ L; mid = np.median(lum); c = c * (np.clip(mid + t['contrast'] * (lum - mid), .004, min(1, cap_(n, g, t) * mid)) / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); c = c * t.get('gain', 1)
            if t.get('cool'): hl = ss(1.15, 2.6, (c @ L) / mid)[:, None] * t['cool']; c = c * (1 - hl + hl * np.array([.95, .94, 1.28]))      # violet-blue only in the lights, the base stays black
            if t.get('mottle'): am, sc = t['mottle']; c = c * (1 + am * .6 * noise3(pos[g], sc, 11) + am * .6 * noise3(pos[g], sc * .4, 12))[:, None]      # the sprite's blotchy leather and cloth
            col[g] = c * (1 - t['ao'] * (1 - ao[g]))[:, None]
        orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    if inw is not None: col[inw] *= (1 + .35 * (1 - ss(1.40, 1.52, pos[inw][:, 2])))[:, None]                   # their inner sides are never lit
    g3 = ndimage.gaussian_filter(np.random.default_rng(3).normal(size=(N, N)), 1.2).astype('f4'); col[lin] = (np.array([.118, .108, .100]) * (1 + .5 * g3[lin])[:, None]) * (.45 + .55 * ao[lin])[:, None]; orm[lin] = [.03, .95, 0]; relief[lin] = 0
    if which == 'Head':
        e = np.char.startswith(pn, 'Eye'); eyes(col, pos, part, orm); orm[e] = [T['mats']['eye']['spec'], T['mats']['eye']['rough'], 0]; relief[e] = 0; no = (pn == 'Skin') & is_('pupil'); col[no] = np.array([.085, .040, .032]); orm[no] = [.02, .95, 0]
    else:
        for r, n in enumerate(('cloth', 'disca', 'discb')):   # the three tier colours: arm bands, green and turquoise half of the disc
            mask[..., r] = G((is_(n) & ~lin).astype('f4'), .6); k = own & (mask[..., r] > .9); c = np.clip(col[k], 0, 1); REG[n] = (luminance(c), c)
        near2 = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); mask = mask[near2]
    nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; nb[lin] = [0, 0, 1]; bad = np.linalg.norm(nb, axis=2) < .5; nb[bad] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[np.char.startswith(pn, 'Eye')] = [0, 0, 1]
    print(which, 'empty normals', int((bad & own).sum())); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', 1024); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); which == 'Body' and save(mask, f'{stem}_region_mask.png', 1024)
    if which == 'Body':                                    # LOD2 and LOD3 have no buckles and bosses: painted here on the surface under them
        import nb; far = col.copy(); k = own & np.isin(fam, ['Boot', 'Pauldron', 'Strap', 'Breast']); a_ = np.zeros(len(pos[k]))
        bo = rig['f'][np.isin(rig['part'][rig['f'][:, 0]], [i for i, n in enumerate(names) if n.split('.')[0] == 'Bosses'])]; w_ = np.unique(rig['v'].round(5), axis=0, return_inverse=True)[1].ravel()[bo]; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; cc = connected_components(coo_matrix((np.ones(2 * len(w_)), (np.r_[w_[:, 0], w_[:, 1]], np.r_[w_[:, 1], w_[:, 2]])), shape=(w_.max() + 1,) * 2), directed=False)[1][w_[:, 0]]
        for j in np.unique(cc): bv = rig['v'][np.unique(bo[cc == j])]; m_ = bv.mean(0); r_ = np.linalg.norm(bv - m_, axis=1).max(); a_ = np.maximum(a_, 1 - ss(.62 * r_, .86 * r_, np.linalg.norm(pos[k] - m_, axis=1)))      # the whole foot of each stud, not only its rim
        for x in ('LimbStuds', 'Buckle'): fa = rig['f'][np.array([n.split('.')[0] == x for n in names])[rig['part'][rig['f'][:, 0]]]]; d = np.linalg.norm(nb.Tree(rig['v'], np.c_[fa, np.full(len(fa), -1)]).near(pos[k].astype(float))[0] - pos[k], axis=1); a_ = np.maximum(a_, 1 - ss(*T['far_radius'][x], d))
        a_ = a_[:, None]; far[k] = far[k] * (1 - a_) + np.array(T['far_brass']) / 255 * a_; save(far, 'm432_far_basecolor.png'); save(mask, 'm432_far_region_mask.png', 1024)
    else:                                                  # far levels: the coarse hair bares the nape and shows its dark inner sides
        far = col.copy(); nk = (pn == 'Skin') & (pos[..., 1] > .0) & (pos[..., 2] < 1.47); far[nk] = np.array([.26, .26, .30]); hk = pn == 'Hair'; hl_ = far[hk] @ L; fl = .62 * np.median(hl_); far[hk] *= np.maximum(1, (fl + .4 * hl_) / np.maximum(hl_, .02))[:, None]; save(far, 'm432_head_far_basecolor.png'); print('nape texels', int(nk.sum()))
    for i, n in enumerate(mn):
        m = (mat == i) & own & ~lin
        if m.any(): c = col[m]; mx = c.max(1); print(f'{which} {n:7s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
TI = ('m432_a', 'm432_b', 'm432_c'); ramps = {v: {} for v in TI}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for r, (lum, c) in REG.items():
    lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum); x = np.linspace(lo, hi, 16); bins = np.round(np.clip((lum - lo) / (hi - lo), 0, 1) * 15).astype(int); own_ = np.stack([[np.median(srgb_to_linear(c[bins == b])[:, j]) if (bins == b).sum() > 40 else np.nan for j in range(3)] for b in range(16)]); [np.copyto(own_[:, j], np.interp(np.arange(16), np.flatnonzero(np.isfinite(own_[:, j])), own_[np.isfinite(own_[:, j]), j])) for j in range(3)]
    for v in TI:
        t = T['regions'][r]; mid = srgb_to_linear(np.array(t[v]) / 255.); rel = np.maximum(x / med, 1e-3) ** t['g']
        if v == TI[0]: o = own_ * (mid / np.array([np.interp(med, x, own_[:, j]) for j in range(3)])) ** t.get('pull', .85)      # tier A keeps the painted colours, moved to the native tone
        else: o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; o = np.where(o > .8, .8 + (o - .8) * .3, o)
        ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())
    print(r, 'range', round(float(lo), 4), round(float(hi), 4), 'median', round(float(med), 4), {v: (enc(np.array([np.interp(med, x, np.array(ramps[v][r]['colors'])[:, j]) for j in range(3)])) * 255).round().tolist() for v in TI})
if REG: json.dump(dict(variants=list(TI), materials=[dict(base='M432', prefix='M432', mask='m432_region_mask.png', ramps={v: [ramps[v][r] for r in REG] for v in TI})]), open(OUT / 'ramps.json', 'w'))
