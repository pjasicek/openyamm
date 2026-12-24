"""Paint, step 4: compose.py -> work/maps/ (m444_*.png body 2K, m444_head_*.png 1K, ramps.json). Settings in tune.json. Always starts from work/repaint/paint_<set>.npz, never from an earlier result."""
import json, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
from ledge import ledge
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
def eyes(col, pos, part, orm):
    """round iris whatever the mesh's rim does: dull white, fibres, soft dark limbal ring, pupil, one small light"""
    E = T['eye']; V, F, fm = rig['v'], rig['f'], rig['mat']; mats = [str(x) for x in rig['mats']]
    for s in 'LR':
        i = names.index('Eye.' + s); k = rig['part'][F[:, 0]] == i; pu, ir = (V[np.unique(F[k & (fm == mats.index(m))])] for m in ('sole', 'iris')); c = (pu.min(0) + pu.max(0)) / 2; m = part == i; X = pos[m] - c; r = np.hypot(X[:, 0], X[:, 2]); a = np.arctan2(X[:, 2], X[:, 0]); ri = np.percentile(np.hypot(*(ir - c)[:, [0, 2]].T), 97); rp = np.percentile(np.hypot(*(pu - c)[:, [0, 2]].T), 90)
        fib = .86 + .10 * np.sin(a * 23 + 3 * np.sin(a * 5)) + .09 * np.sin(a * 41 + 1.3) + .22 * ss(rp * 1.0, rp * 1.7, r) * (1 - ss(ri * .75, ri, r)); white, iris, ring = (np.array(E[x]) / 255 for x in ('white', 'iris', 'ring')); up = ss(-.0005, .0032, X[:, 2])
        q = iris[None] * fib[:, None] * (1 - .30 * up)[:, None]; t = (ss(.72 * ri, .95 * ri, r) * .85)[:, None]; q = q * (1 - t) + ring * t; w = white[None] * (1 - E['lid_shade'] * up - .25 * ss(.0085, .0125, np.abs(X[:, 0])))[:, None]; w = w * np.array([1, 1, 1]) ; t = ss(ri * .90, ri * 1.12, r)[:, None]; q = q * (1 - t) + w * t; t = (1 - ss(rp * .82, rp * 1.12, r))[:, None]; q = q * (1 - t) + np.array([.035, .028, .025]) * t
        h = np.exp(-((X[:, 0] + .36 * ri) ** 2 + (X[:, 2] - .38 * ri) ** 2) / (.17 * ri) ** 2)[:, None] * E['light']; col[m] = q * (1 - h) + np.array([.86, .86, .88]) * h; print('eye', s, 'iris mm', round(ri * 1000, 2), 'pupil', round(rp * 1000, 2))
REG = {}
for which, stem, S in (('Body', 'm444', 2048), ('Head', 'm444_head', 1024)):
    if os.environ.get('ONLY', which) != which: continue
    q = np.load(P / f'work/geo_{which}.npz'); R = raster.load(which, N); part, pos, nor = R['part'], R['pos'], R['nor']; own = part >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, nor = part[near], pos[near], nor[near]; z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h, mat, lin = z['col'].copy(), z['h'], z['mat'][near], z['lin'][near]; mn = [str(x) for x in np.load(P / f'work/{which}_mat.npz')['names']]; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; pn = np.array(names)[part]
    orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4'); skin = mat == mn.index('skin')
    for s in ('Skin',) if which == 'Head' else ('Hand.L', 'Hand.R'):       # broad patches of another tone are evened out, pores, creases, blush and spots stay; then the middle tone goes to the target
        m = own & (pn == s) & skin; lum = col @ L; rb = col[..., 0] / np.maximum(col[..., 2], .02); hairy = m & (rb < .72 * np.median(rb[m])); k = m & (lum > .55 * np.median(lum[m])) & ~hairy
        b = wide3(col, m, k, pos, .016 if s == 'Skin' else .010); md = np.median(col[k], 0); f = (md / np.maximum(b, .03)) ** T['skin']['even']; col[m] *= np.where(hairy[m][:, None], 1, np.clip(f, .6, 1.7))
        ref = k if s != 'Skin' else k & (pos[..., 1] < -.07) & (pos[..., 2] > 1.59); md = np.median(col[ref], 0); g = TONE / md; w = np.ones((N, N, 1), 'f4') if s != 'Skin' else (1 - G(hairy.astype('f4'), .8) * .9)[..., None]; col[m] = (col * (1 + (g - 1) * w))[m]; print(s, 'median before', (md * 255).round(), 'after', (np.median(col[ref], 0) * 255).round(), 'hairs on the skin', round(float(hairy[m].mean()), 3))
    for i, n in enumerate(mn):
        m = mat == i
        if not (m & own).any() or n == 'eye' and which == 'Body': continue
        t = {**T['mats']['default'], **T['mats'].get('eye' if which == 'Head' and n in ('iris',) else n, {})}
        if t.get('even'):                                  # sheen painted into every view is evened out in space
            k = m & own & ~lin; b = wide3(col, m, k, pos, .025); md = np.median(col[k], 0); col[m] *= np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7)
        c = col[m]; g_ = (np.array(t['target']) / 255 / np.maximum(np.median(col[m & own & ~lin], 0), .02)) if 'target' in t else 1.; c = c * g_; lum = c @ L; mid = np.median(lum); c = c * (np.clip(mid + t['contrast'] * (lum - mid), 0, 1) * t['gain'] / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); col[m] = c * (1 - t['ao'] * (1 - ao[m]))[:, None]; orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    if which == 'Head':
        e = np.char.startswith(pn, 'Eye'); eyes(col, pos, part, orm); orm[e] = [T['mats']['eye']['spec'], T['mats']['eye']['rough'], 0]; relief[e] = 0; no = (pn == 'Skin') & (mat == mn.index('sole')); col[no] = np.minimum(col[no], np.array([.085, .040, .032])); d = ndimage.distance_transform_edt(~(no & own)); r = ss(7, 1, d) * (pn == 'Skin'); orm[..., 0] *= 1 - .85 * r; orm[..., 1] = orm[..., 1] * (1 - r) + .95 * r; col *= (1 - .35 * r * ~no)[..., None]
    else: mask[..., 0] = G((mat == mn.index('dye')).astype('f4'), .6); m = own & (mask[..., 0] > .9); REG['dye'] = (luminance(np.clip(col[m], 0, 1)), np.clip(col[m], 0, 1), ~lin[m])
    if which == 'Head':                                    # between the brows: the painted frown lines go most of the way to the skin's tone, so that a gap stays between the brows at ten steps
        X = pos; w = np.exp(-(X[..., 0] / T['frown']['x']) ** 4) * ss(1.626, 1.636, X[..., 2]) * (1 - ss(1.664, 1.682, X[..., 2])) * ss(-.09, -.11, X[..., 1]) * (pn == 'Skin') * T['frown']['lift']; col = col * (1 - w[..., None]) + np.maximum(TONE * T['frown']['gain'], col) * w[..., None]; relief *= 1 - w; frown = w
    if which == 'Head':                                    # the straight upper ends of the beard's locks sink into the colour of the hair they grow from
        bm = own & (pn == 'Beard') & ~lin; lk = np.char.startswith(pn, 'Lock')
        for s in sorted(set(pn[lk])): m = pn == s; top = pos[m & own][:, 2].max(); m &= pos[..., 2] > top - .045; c0 = pos[m].mean(0); bk = bm & (np.linalg.norm(pos - c0, axis=2) < .09); bk = bk if bk.sum() > 200 else bm; f = (1 - ss(.012, .042, top - pos[m][:, 2]))[:, None]; b = near3(col, m, bk, pos, .010); col[m] = col[m] * (1 - f) + b * (.45 + .55 * np.clip(col[m] @ L / max(np.median(col[m] @ L), .02), .5, 1.6))[:, None] * f; relief[m] *= 1 - .5 * f[:, 0]
    else:                                                  # collar and cuffs where no view saw them squarely: the blotches of the stretched paint are calmed, stitches and weave in the well seen parts stay
        k = own & (np.char.startswith(pn, 'Collar') | np.char.startswith(pn, 'Cuff')) & (mat == mn.index('dye')) & ~lin; b = wide3(col, k, k, pos, .010); f = (1 - ss(.45, .85, z['best'][near][k]))[:, None] * .75; col[k] = col[k] * (1 - f) + b * f; relief[k] *= 1 - f[:, 0]
    nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; nb[lin] = [0, 0, 1]; nb[..., :2] *= 1 - (T['frown']['flat'] * frown[..., None] if which == 'Head' else (.85 * ledge(pos) * (pn == 'Jumper'))[..., None]); bad = np.linalg.norm(nb, axis=2) < .5; nb[bad] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[np.char.startswith(pn, 'Eye')] = [0, 0, 1]
    print(which, 'empty normals', int((bad & own).sum())); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)      # per channel: Pillow would multiply a mask by its empty alpha
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', 1024); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); which == 'Body' and save(mask, f'{stem}_region_mask.png', 1024); np.savez(P / f'work/repaint/graded_{which}.npz', col=(np.clip(col, 0, 1) * 255).astype('u1'))
    for i, n in enumerate(mn):
        m = (mat == i) & own & ~lin
        if m.any(): c = col[m]; mx = c.max(1); print(f'{which} {n:9s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
ramps = {v: {} for v in ('m444_a', 'm444_b', 'm444_c')}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for r, (lum, c, main) in REG.items():
    lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum[main]); x = np.linspace(lo, hi, 16); bins = np.round(np.clip((lum - lo) / (hi - lo), 0, 1) * 15).astype(int); own_ = np.stack([[np.median(srgb_to_linear(c[bins == b])[:, j]) if (bins == b).sum() > 40 else np.nan for j in range(3)] for b in range(16)]); [np.copyto(own_[:, j], np.interp(np.arange(16), np.flatnonzero(np.isfinite(own_[:, j])), own_[np.isfinite(own_[:, j]), j])) for j in range(3)]
    for v in ramps:
        t = T[r][v]; mid = srgb_to_linear(np.array(t['mid']) / 255.); rel = np.maximum(x / med, 1e-3) ** t['g']
        if v == 'm444_a': o = own_ * (mid / np.array([np.interp(med, x, own_[:, j]) for j in range(3)])) ** t.get('pull', .8)      # tier A keeps the painted colours, moved to the native tone
        else: o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; o = np.where(o > .8, .8 + (o - .8) * .3, o)
        ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())
    print(r, 'range', round(float(lo), 4), round(float(hi), 4), 'median', round(float(med), 4), {v: (enc(np.array([np.interp(med, x, np.array(ramps[v][r]['colors'])[:, j]) for j in range(3)])) * 255).round().tolist() for v in ramps})
if REG: json.dump(dict(variants=list(ramps), materials=[dict(base='M444', prefix='M444', mask='m444_region_mask.png', ramps={v: [ramps[v]['dye']] for v in ramps})]), open(OUT / 'ramps.json', 'w'))
