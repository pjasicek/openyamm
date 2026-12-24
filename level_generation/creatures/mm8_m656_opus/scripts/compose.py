"""Paint, step 4: compose.py -> work/maps/ (m656_*.png body 2K, m656_head_*.png 1K, ramps.json). Settings in tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result."""
import json, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import coarse, raster, sets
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
        h = np.exp(-((X[:, 0] + .36 * ri) ** 2 + (X[:, 2] - .38 * ri) ** 2) / (.17 * ri) ** 2)[:, None] * E['light']; col[m] = q * (1 - h) + np.array([.86, .86, .88]) * h; print('eye', s, 'iris mm', round(ri * 1000, 2), 'pupil', round(rp * 1000, 2))
def studs():
    """middle and radius of every stud on tunic, tabs and gloves (rest pose)"""
    o = []
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    F, V = rig['f'], rig['v']
    for n in ('Studs', 'LimbStuds'):
        k = F[rig['part'][F[:, 0]] == names.index(n)]; _, w = np.unique(V.round(5), axis=0, return_inverse=True); w = w.ravel(); e = np.vstack([k[:, [0, 1]], k[:, [1, 2]]]); _, l = connected_components(coo_matrix((np.ones(len(e)), w[e].T), (len(V), len(V))), False)
        for j in np.unique(l[w[k[:, 0]]]):
            f = k[l[w[k[:, 0]]] == j]; x = V[np.unique(f)]; ed = np.sort(np.vstack([w[f][:, [0, 1]], w[f][:, [1, 2]], w[f][:, [2, 0]]]), 1); u, c = np.unique(ed, axis=0, return_counts=True); rim = np.unique(u[c == 1]); bp = np.array([V[np.flatnonzero(w == r)[0]] for r in rim]) if len(rim) > 2 else x; m = (bp.min(0) + bp.max(0)) / 2 if len(rim) > 2 else x.mean(0); o.append(np.r_[bp.mean(0), np.linalg.norm(bp - bp.mean(0), axis=1).mean()])
    return np.vstack(o)
cap_ = lambda n, g, t: t.get('cap', 99)
REG = {}
for which, stem, S in (('Body', 'm656', 2048), ('Head', 'm656_head', 1024)):
    if os.environ.get('ONLY', which) != which: continue
    q = np.load(P / f'work/frozen/geo_{which}.npz'); R = raster.load(which, N); part, pos, nor = R['part'], R['pos'], R['nor']; own = part >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, nor = part[near], pos[near], nor[near]; z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h, mat, lin = z['col'].copy(), z['h'].copy(), z['mat'][near], z['lin'][near]; mn = [str(x) for x in np.load(P / f'work/{which}_mat.npz')['names']]; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; pn = np.array(names)[part]; fam = np.array([n.split('.')[0] for n in names])[part]; is_ = lambda *n: np.isin(mat, [mn.index(x) for x in n])
    if which == 'Head': k = np.isin(pn, ['Hair', 'Locks']); ao[k] = np.maximum(ao[k], .85 * (1 - ss(1.42, 1.46, pos[k][:, 2]))); inw = k & ((nor[..., :2] * pos[..., :2]).sum(2) < 0) & (pos[..., 2] < 1.44)      # tips at the collar keep the brown of the locks
    else: k = coarse.texels(q, R, R['face'] < 0); ao[k] = np.maximum(ao[k], .8); inw = None
    orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4')
    if which == 'Head':                                    # broad patches of another tone are evened out; pores, veins, stubble stay; then the middle tone goes to the target
        m = own & (pn == 'Skin') & is_('skin'); lum = col @ L; k = m & (lum > .6 * np.median(lum[m])) & (pos[..., 2] > 1.42) & (nor[..., 1] < .2); b = wide3(col, m, k, pos, .018); md = np.median(col[k], 0); f = (md / np.maximum(b, .05)) ** T['skin']['even']; jaw = 1 - ss(1.452, 1.470, pos[..., 2][m]); f = 1 + (f - 1) * (1 - .8 * jaw)[:, None]; col[m] *= np.clip(f, .7, 1.5); cheek = k & (pos[..., 2] > 1.47) & (pos[..., 1] < -.06); md = np.median(col[cheek], 0); col[own & (pn == 'Skin')] *= TONE / md; print('Skin median before', (md * 255).round())
    for i, n in enumerate(mn):
        m = (mat == i) & ~lin
        if not (m & own).any() or n in ('pupil', 'iris', 'eye'): continue
        t = {**T['mats']['default'], **T['mats'].get(n, {})}; grp = [(m, t.get('target'))]
        if n == 'steel' and which == 'Body': grp = [(m & (fam == f), T['steels'].get(f)) for f in np.unique(fam[m & own])]
        if n == 'rim': grp = [(m & (fam == 'Tabs'), T['tabrim']), (m & (fam != 'Tabs'), t['target'])]
        for g, target in grp:
            cap_ = lambda n, g, t: T['collar_cap'] if n == 'steel' and which == 'Body' and target == T['steels']['Collar'] else t.get('cap', 99)
            if not (g & own).any(): continue
            if t.get('even'):                              # sheen painted into every view is evened out in space
                k = g & own; b = wide3(col, g, k, pos, .03); md = np.median(col[k], 0); col[g] *= np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7)
            c = col[g]; c = c * ((np.array(target) / 255 / np.maximum(np.median(col[g & own], 0), .02)) if target else 1.); lum = c @ L; mid = np.median(lum); c = c * (np.clip(mid + t['contrast'] * (lum - mid), .004, min(1, cap_(n, g, t) * mid)) / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); c = c * t.get('gain', 1)
            if t.get('mottle'): am, sc = t['mottle']; c = c * (1 + am * .6 * noise3(pos[g], sc, 11) + am * .6 * noise3(pos[g], sc * .4, 12))[:, None]      # the sprite's blotchy leather and cloth
            col[g] = c * (1 - t['ao'] * (1 - ao[g]))[:, None]
        orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    if inw is not None: col[inw] *= 1.35                   # their inner sides are never lit
    g3 = ndimage.gaussian_filter(np.random.default_rng(3).normal(size=(N, N)), 1.2).astype('f4'); col[lin] = (np.array([.118, .108, .100]) * (1 + .5 * g3[lin])[:, None]) * (.45 + .55 * ao[lin])[:, None]; orm[lin] = [.03, .95, 0]; relief[lin] = 0
    if which == 'Head':
        e = np.char.startswith(pn, 'Eye'); eyes(col, pos, part, orm); orm[e] = [T['mats']['eye']['spec'], T['mats']['eye']['rough'], 0]; relief[e] = 0; no = (pn == 'Skin') & is_('pupil'); col[no] = np.array([.085, .040, .032]); orm[no] = [.02, .95, 0]
    else:
        B = studs(); m = own & is_('tunic', 'glove', 'rim') & ~lin; d, i = cKDTree(B[:, :3]).query(pos[m]); rr = B[i, 3]; w = (1 - ss(rr * .95, rr * .95 + T['ring']['width'], d)); col[m] *= (1 - (1 - T['ring']['dark']) * w)[:, None]; print('studs', len(B), 'radius mm', (np.median(B[:, 3]) * 1000).round(1), 'ringed', float((w > .3).mean()).__round__(3))      # dark ring round each stud
        sb = own & ~lin & is_('tunic', 'glove', 'rim'); sb[m] = d < rr * .80; sc_ = np.array(T['mats']['stud']['target']) / 255; col[sb] = sc_ * (.80 + .45 * (1 - (d / rr)[sb[m]]))[:, None]; orm[sb] = [T['mats']['stud']['spec'], T['mats']['stud']['rough'], 0]; brass = sb      # hidden under the stud; the far levels drop the bodies and show this
        FAR = (np.zeros((N, N), bool), (np.isin(fam, ['Tunic', 'Tabs']) & lin)); FAR[0][m] = d < rr * 1.0
        for r, (n, ms) in enumerate((('tunic', ('tunic', 'glove')), ('pants', ('pants',)), ('boot', ('boot',)))):
            mask[..., r] = G((is_(*ms) & ~lin & ~brass).astype('f4'), .6); k = own & (mask[..., r] > .9); c = np.clip(col[k], 0, 1); REG[n] = (luminance(c), c)
        near2 = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); mask = mask[near2]
    nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; nb[lin] = [0, 0, 1]; bad = np.linalg.norm(nb, axis=2) < .5; nb[bad] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[np.char.startswith(pn, 'Eye')] = [0, 0, 1]
    print(which, 'empty normals', int((bad & own).sum())); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', 1024); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); which == 'Body' and save(mask, f'{stem}_region_mask.png', 1024)
    if which == 'Body':                                    # what LOD2 and LOD3 are filled from: larger studs, and the inside of skirt and tabs in cloth colour, so that a coarse triangle that cuts through it shows nothing black
        sd, li = FAR; fc, fm = col.copy(), mask.copy(); fc[li] = np.median(col[own & is_('tunic') & ~lin], 0) * .8; fm[li] = [1, 0, 0, 0]; fc[sd] = np.array(T['mats']['stud']['target']) / 255; fm[sd] = 0; save(fc, 'm656_far_basecolor.png'); save(fm, 'm656_far_region_mask.png', 1024)
    for i, n in enumerate(mn):
        m = (mat == i) & own & ~lin
        if m.any(): c = col[m]; mx = c.max(1); print(f'{which} {n:7s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
TI = ('mercenary_a', 'mercenary_b', 'mercenary_c'); ramps = {v: {} for v in TI}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for r, (lum, c) in REG.items():
    lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum); x = np.linspace(lo, hi, 16); bins = np.round(np.clip((lum - lo) / (hi - lo), 0, 1) * 15).astype(int); own_ = np.stack([[np.median(srgb_to_linear(c[bins == b])[:, j]) if (bins == b).sum() > 40 else np.nan for j in range(3)] for b in range(16)]); [np.copyto(own_[:, j], np.interp(np.arange(16), np.flatnonzero(np.isfinite(own_[:, j])), own_[np.isfinite(own_[:, j]), j])) for j in range(3)]
    for v in TI:
        t = T['regions'][r]; mid = srgb_to_linear(np.array(t[v]) / 255.); rel = np.maximum(x / med, 1e-3) ** t['g']
        if v == TI[0]: o = own_ * (mid / np.array([np.interp(med, x, own_[:, j]) for j in range(3)])) ** t.get('pull', .85)      # tier A keeps the painted colours, moved to the native tone
        else: o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; o = np.where(o > .8, .8 + (o - .8) * .3, o)
        ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())
    print(r, 'range', round(float(lo), 4), round(float(hi), 4), 'median', round(float(med), 4), {v: (enc(np.array([np.interp(med, x, np.array(ramps[v][r]['colors'])[:, j]) for j in range(3)])) * 255).round().tolist() for v in TI})
if REG: json.dump(dict(variants=list(TI), materials=[dict(base='M656', prefix='M656', mask='m656_region_mask.png', ramps={v: [ramps[v][r] for r in REG] for v in TI})]), open(OUT / 'ramps.json', 'w'))
