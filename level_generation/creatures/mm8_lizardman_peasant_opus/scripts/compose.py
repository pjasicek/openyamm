"""Paint, step 3: runtime maps from the projected paint, the bakes and the part of every texel. Always starts from the projections, never from an earlier result; settings in tune.json.
compose.py -> work/maps/m400[_head]_{basecolor,orm,normal,region_mask}.png, ramps.json, and a table of every material's tone."""
import json, sys, glob
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'claude_shared')]; from sets import *; from region_variants import write_mask; from gutter_fill import coverage, pad; from project_paint import tri_raster
OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); O = P / 'work/repaint'; L = np.array([.2126, .7152, .0722]); T = json.loads((P / 'scripts/tune.json').read_text()); names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
MAT = dict(Skin='skin', Head='skin', FinSpine='skin', FinRib='skin', Fin='membrane', Fang='ivory', Tooth='ivory', Claw='ivory', Eye='eye', Tunic='cloth', Skirt='cloth', Plug='cloth', PlugSkirt='cloth', Belt='trim', Bind='trim', Cord='trim', Scarf='scarf', Rings='gold', Ruff='feather', Fringe='feather', Gorget='feather', Apron='apron')
lin = lambda v: np.where(v <= .04045, v / 12.92, ((np.maximum(v, 0) + .055) / 1.055) ** 2.4)
def bl(a, s, k): return ndimage.gaussian_filter(a * k, s) / np.maximum(ndimage.gaussian_filter(k.astype('f4'), s), 1e-3)
def write_dye(m, q, path, which, mt):
    """Two dye channels, each resized on its own (alpha is 0: Pillow's RGBA resize would wipe the colours), gutters filled again at the final size; the saved file is read back."""
    write_mask([m[..., 0], m[..., 1]], path, 1024); a = np.asarray(Image.open(path)).copy(); c = coverage(q['uv'] * [1, -1] + [0, 1], 1024, 1024); a = np.dstack([pad(a[..., :3], c), np.zeros((1024, 1024), 'u1')]); Image.merge('RGBA', [Image.fromarray(a[..., i]) for i in range(4)]).save(path, optimize=True)
    z = np.asarray(Image.open(path)); assert z.shape == (1024, 1024, 4); s = np.asarray(Image.fromarray(z[..., 0]).resize(mt.shape, Image.NEAREST)), np.asarray(Image.fromarray(z[..., 1]).resize(mt.shape, Image.NEAREST)); print(f'mask {which}: garment {(z[..., 0][c] > 127).mean():.3f} trim {(z[..., 1][c] > 127).mean():.3f} of the charts, both at once {((z[..., 0][c] > 90) & (z[..., 1][c] > 90)).mean():.4f}')
    for n in np.unique(mt[mt != '']): k = mt == n; k = ndimage.binary_erosion(k, iterations=3); print(f'   {n:9s} garment {(s[0][k] > 127).mean():.3f} trim {(s[1][k] > 127).mean():.3f}') if k.any() else None
def feathers(q, part, pos, col, see, mt):
    """A feather that no view saw takes the paint of the best seen ones of its kind, quill on quill (position along and across the feather)."""
    fc = q['part'][q['f'][:, 0]]; fn = np.array([fam(names[i]) for i in fc]); own_f = np.full(mt.size, -1, 'i4')
    for i, r, c, b in tri_raster((q['uv'] * [1, -1] + [0, 1]) * mt.shape[0], *mt.shape): own_f[r * mt.shape[1] + c] = i
    _, w = np.unique((q['v'] * 1e5).round().astype('i8'), axis=0, return_inverse=True); w = w.ravel()[q['f']]; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    for kind in ('Fringe', 'Ruff', 'Gorget'):
        fi = np.flatnonzero(fn == kind); e = w[fi]; n = w.max() + 1; g = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 2]])), (n, n)); lab = connected_components(g, False)[1]; comp = np.full(len(fn), -1); comp[fi] = lab[e[:, 0]]; tc = np.where(own_f >= 0, comp[own_f], -1); C = {}
        for k in np.unique(comp[fi]):
            t = np.flatnonzero(tc == k)
            if len(t) < 30: continue
            X = pos.reshape(-1, 3)[t]; ctr = X.mean(0); ev = np.linalg.svd(X[::3] - ctr, full_matrices=False)[2]; a = ev[0] * (1 if (ev[0][2] > 0) == (kind == 'Ruff') else -1); u = (X - ctr) @ a; u = (u - u.min()) / np.ptp(u); v = (X - ctr) @ ev[1]; b = np.clip((u * 12).astype(int), 0, 11); hw = np.array([np.abs(v[b == j]).max() if (b == j).any() else np.nan for j in range(12)]); hw = np.interp(np.arange(12), np.flatnonzero(~np.isnan(hw)), hw[~np.isnan(hw)]); v = v / np.maximum(np.interp(u * 12 - .5, np.arange(12), hw), 1e-4); s = see.ravel()[t]; nl = (s > .55).mean(); C[k] = (t, u, v, s, nl * len(t) ** .5)
        for j, (k, (t, u, v, s, _)) in enumerate(C.items()):
            u = 1 - u if False else u; rnd = np.random.default_rng(int(k)); c = np.zeros((len(t), 3)); sw = j % 2 == 1
            for left in (True, False):
                m = (v < 0) == left; c[m] = plume(kind, u[m], np.abs(v[m]), left != sw)
            col.reshape(-1, 3)[t] = c * rnd.uniform(.93, 1.05); see.ravel()[t] = 1
        print(f'feathers {kind}: {len(C)}')
def plume(kind, u, v, left):
    """Colour at u (root 0 .. tip 1) and |v| (quill 0 .. edge 1) of one cleanly painted feather of the sheets: half feathers with their quill and edge lines in sheet pixels."""
    H = dict(ruff=('band_sheet', [(640 + y / 4.579, 780 + (q - 920) / 4.583, 780 + (e - 920) / 4.583) for y, q, e in ((850, 1204, 1022), (750, 1202, 985), (560, 1199, 940), (400, 1195, 1016), (230, 1187, 1099), (92, 1176, 1170))]),
             a=('fringe_sheet', [(130 + y / 3.125, 195 + q / 3.125, 195 + e / 3.125) for y, q, e in ((75, 208, 122), (180, 196, 75), (300, 186, 36), (470, 180, 54), (600, 178, 92), (700, 176, 130), (838, 175, 170))]),
             b=('fringe_sheet', [(680 + y / 2.734, 180 + (q - 400) / 2.733, 180 + (e - 400) / 2.733) for y, q, e in ((62, 579, 655), (120, 571, 690), (230, 555, 712), (400, 535, 682), (560, 518, 632), (700, 506, 562), (850, 494, 499))]))
    f, pts = H['ruff' if kind == 'Ruff' else 'a' if left else 'b']; pts = np.array(pts); im = np.asarray(Image.open(P / f'references_repaint/{f}.png').convert('RGB'), 'f4') / 255; w = np.linspace(0, 1, len(pts)); y0, y1 = pts[0, 0], pts[-1, 0]; y = y0 + (y1 - y0) * np.clip(u, 0, 1); o = np.argsort(pts[:, 0]); q = np.interp(y, pts[o, 0], pts[o, 1]); e = np.interp(y, pts[o, 0], pts[o, 2]); x = q + (e - q) * .94 * np.clip(v, 0, 1)
    return np.stack([ndimage.map_coordinates(im[..., c], [y, x], order=1) for c in range(3)], -1)
RAW = {}
for which, stem, N in (('Head', 'm400_head', 1024), ('Body', 'm400', 2048)):
    if which == 'Body' and sys.argv[1:] == ['Head']: sys.exit()
    q = np.load(P / f'work/geo_{which}.npz'); RC = P / f'work/raster_{which}.npz'
    if not RC.exists():
        part = np.full((N, N), -1, 'i2'); pos = np.zeros((N, N, 3), 'f4'); fam_ = q['part'][q['f'][:, 0]]
        for i, r, c, b in tri_raster((q['uv'] * [1, -1] + [0, 1]) * N, N, N): part[r, c] = fam_[i]; pos[r, c] = b @ q['v'][q['f'][i]]
        np.savez_compressed(RC, part=part, pos=pos)
    z = np.load(RC); part, pos = z['part'], z['pos']; cov = coverage(q['uv'] * [1, -1] + [0, 1], N, N); own = part >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); pn = np.array([fam(n) for n in names]); mt = np.where(own, np.array([MAT[x] for x in pn])[part], '')
    ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L'), 'f4') / 255; ao = ndimage.gaussian_filter(pad((ao * 255).astype('u1')[..., None].repeat(3, 2), cov)[..., 0].astype('f4') / 255, 1.0); nraw = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1
    col = np.zeros((N * N, 3), 'f4'); see = np.zeros(N * N, 'f4'); sid = np.full(N * N, -1); nor = np.zeros((N * N, 3), 'f4'); order = [s for s in SETS if SETS[s][0] == which and (O / f'proj_{s}.npz').exists()]
    for si, s in enumerate(order):
        z = np.load(O / f'proj_{s}.npz'); w = (z['W'] / np.maximum(z['W'].max(1, keepdims=True), 1e-6)) ** 24; col[z['ids']] = (z['C'] * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-9)[:, None]; see[z['ids']] = z['W'].max(1); nor[z['ids']] = z['N']; sid[z['ids']] = si
    col = col.reshape(N, N, 3); see = see.reshape(N, N); sid = sid.reshape(N, N); cav = ndimage.sobel(nraw[..., 0], 1) - ndimage.sobel(nraw[..., 1], 0); cav = ndimage.gaussian_filter(cav, .8) / 8      # + in grooves, for texels no view saw
    if which == 'Body': feathers(q, part, pos, col, see, mt)
    for m in np.unique(mt[own]):                           # what no view saw takes its neighbourhood's colour in space, with the grooves of the bake
        k = own & (mt == m); ok = k & (see > .30)
        if not ok.any(): print('unseen', which, m); continue
        bad = k & (see <= .30); src = np.flatnonzero(ok)[::3]; X = pos.reshape(-1, 3)[src]; c = col.reshape(-1, 3)[src]; med = np.median(c, 0); keep = np.abs(c - med).max(1) < .35; X, c = X[keep], c[keep]
        if bad.any(): d, i = cKDTree(X).query(pos[bad], k=min(20, len(X))); w = 1 / (d + .003) ** 2; f = (c[i] * w[..., None]).sum(1) / w.sum(1)[:, None]; f = f * np.clip(1 - 1.2 * cav[bad], .7, 1.15)[:, None]; t = ss(.08, .30, see[bad])[:, None]; col[bad] = f * (1 - t) + col[bad] * t
        print(f'{which} {m:9s} texels {k.sum():7d} filled {bad.sum() / k.sum():.2f}')
    if which == 'Body':                                    # every skin set gets the same middle tone, its own pattern stays
        k0 = own & (mt == 'skin') & (sid == order.index('leg')); ref = np.median(col[k0], 0)
        for s in ('arm', 'hand', 'foot'): k = own & (mt == 'skin') & (sid == order.index(s)); g = ref / np.median(col[k], 0); col[k] *= g ** .8; print('skin tone', s, g.round(2))
        RAW['ref'] = ref
        sk_ = own & (mt == 'skin'); Xs = pos[sk_]; ss_ = sid[sk_]; cs = col[sk_]; fac = np.ones_like(cs)
        for a_, b_, r_ in (('foot', 'leg', .09), ('hand', 'arm', .08)):      # wrists and ankles: both sides meet at the same tone
            ia, ib = order.index(a_), order.index(b_); A_, B_ = np.flatnonzero(ss_ == ia), np.flatnonzero(ss_ == ib); TA, TB = cKDTree(Xs[A_]), cKDTree(Xs[B_]); dab, _ = TB.query(Xs[A_], distance_upper_bound=r_); dba, _ = TA.query(Xs[B_], distance_upper_bound=r_)
            na, nb = dab < .03, dba < .03; ma, mb = np.median(cs[A_][na], 0), np.median(cs[B_][nb], 0); mid_ = (ma * mb) ** .5; wa, wb = ss(r_, 0, np.minimum(dab, r_))[:, None], ss(r_, 0, np.minimum(dba, r_))[:, None]; fac[A_] *= (mid_ / ma) ** wa; fac[B_] *= (mid_ / mb) ** wb; print('meet', a_, b_, ma.round(3), mb.round(3))
        col[sk_] = cs * fac
    skinref = RAW.get('ref')
    grain = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4'); orm = np.zeros((N, N, 3), 'f4'); rel = np.zeros((N, N), 'f4')
    for m in np.unique(mt[own]):
        t = {**T['default'], **T[m]}; k = own & (mt == m); c = col[k]; lum = c @ L
        if m == 'apron':                                   # the check: green squares belong to the garment's dye, brown ones to the trim's
            gr = ss(-.02, .04, c[:, 1] - c[:, 0]); mask[k, 0] = gr; mask[k, 1] = 1 - gr
            for sel in (gr > .5, gr <= .5): c[sel] *= t['luma'] / max(np.median(c[sel] @ L), .02)
            lum = c @ L
        mid = np.median(lum); s = np.clip(mid + t['contrast'] * (lum - mid), .01, 1); c = c * (s / np.maximum(lum, 1e-3))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); c = c * np.array(t.get('gain', [1, 1, 1])); c = c * (t['luma'] / max(np.median(c @ L), .02)) if 'luma' in t else c
        if m == 'skin':                                    # darker back and crown, paler belly side, palest throat
            nn_ = nor.reshape(N, N, 3)[k]; X_ = pos[k]; hz_ = .9 if which == 'Head' else 0.; c = c * (1 - .18 * ss(.1, .9, .8 * nn_[:, 1] + hz_ * nn_[:, 2]) + .14 * ss(.1, .9, -(0 if hz_ else .8) * nn_[:, 1] - hz_ * nn_[:, 2]))[:, None]
            if which == 'Head': th = ss(.05, .6, -nn_[:, 2] - .35 * nn_[:, 1]) * ss(.02, -.05, X_[:, 1] - np.median(X_[:, 1])) + ss(1.60, 1.54, X_[:, 2]) * ss(.1, .6, -nn_[:, 1]); th = np.clip(th, 0, 1)[:, None] * T['throat']['mix']; c = c * (1 - th) + th * (.55 * c + .45 * np.array(T['throat']['colour']) * (c @ L)[:, None] / T['skin']['luma'])
        full = np.zeros((N, N), 'f4'); full[k] = c @ L; hp = full / np.maximum(bl(full, 4 if N == 2048 else 3, k), .03) - 1; grain[k] = np.clip(hp[k], -.4, .4); rel[k] = t['relief']; c = c * (1 - t['ao'] * (1 - ao[k]))[:, None]; col[k] = c; orm[k] = np.c_[np.full(k.sum(), t['spec']), np.clip(t['rough'] - .25 * grain[k], .15, 1), np.zeros(k.sum())]
        if 'dye' in t: mask[k, t['dye']] = 1
    a = nraw.copy(); a[~own] = [0, 0, 1]; a[mt == 'feather', :2] *= .4; h = ndimage.gaussian_filter(grain, .7); a[..., 0] -= ndimage.sobel(h, 1) / 8 * rel; a[..., 1] += ndimage.sobel(h, 0) / 8 * rel; a /= np.linalg.norm(a, axis=2)[..., None]; a = a[near]
    save = lambda x, n, size=N: Image.fromarray(pad((np.clip(x, 0, 1) * 255 + .5).astype('u1'), cov)).resize((size, size), Image.LANCZOS if size != N else Image.NEAREST).save(OUT / n)
    col = col[near]; save(col, f'{stem}_basecolor.png'); save(orm[near], f'{stem}_orm.png', 1024); save(a * .5 + .5, f'{stem}_normal.png', 1024 if N == 1024 else 2048); write_dye(mask[near], q, OUT / f'{stem}_region_mask.png', which, mt); RAW[which] = (np.clip(col, 0, 1), mask, own)
    for m in np.unique(mt[own]): k = own & (mt == m); c = np.clip(col[k], 0, 1); mx = c.max(1); print(f'{which} {m:9s} luma {np.median(c @ L):.3f} sd {(c @ L).std():.3f} colour {np.median(c, 0).round(3)}')
# --- tier ramps from the native palettes 401/402/403: pixels that change between them, garment (green in 401) and trim, sorted by their 401 brightness
nat = {k: [] for k in ('401', '402', '403')}
for f in sorted(glob.glob(str(P.parent / 'mm8_m400/native_variants/*_401.png'))):
    im = {k: np.asarray(Image.open(f.replace('_401', '_' + k)).convert('RGBA')).reshape(-1, 4).astype('f4') for k in nat}; ch = (im['401'][:, 3] > 0) & ~((im['401'][:, 0] < 9) & (im['401'][:, 1] > 200) & (im['401'][:, 2] > 200)) & (np.maximum(np.abs(im['401'] - im['402'])[:, :3].max(1), np.abs(im['401'] - im['403'])[:, :3].max(1)) > 6)
    for k in nat: nat[k].append(im[k][ch, :3] / 255)
nat = {k: np.concatenate(v) for k, v in nat.items()}; a = nat['401']; green = a[:, 1] > a[:, 0] * 1.12; base, mask, own = RAW['Body']; ramps = {v: [] for v in ('m400_a', 'm400_b', 'm400_c')}; lb = lin(base) @ L; report = {}
for ch, (reg, sel) in enumerate((('cloth', green), ('trim', a[:, 0] > a[:, 1] * 1.3))):
    tex = lb[own & (mask[..., ch] > .9)]; lo, hi = np.percentile(tex, [.5, 99.7]); stops = np.linspace(lo, hi, 16); qs = np.interp(stops, np.sort(tex), np.linspace(0, 1, len(tex))); la = lin(a[sel]) @ L; od = np.argsort(la, kind='stable'); n = len(od); lit = slice(n // 3, None); base_l = np.median(la[od][lit])
    for v, k in zip(ramps, nat):                           # hue of the native pixels at the same rank, brightness of the texture times the native brightness ratio of the tier
        c = lin(nat[k][sel])[od]; r_ = np.clip((np.median(c[lit] @ L) / base_l) ** .7, .7, 1.9) * T['tiers'][reg] * T['tiers'].get(v, {}).get(reg, 1); C = np.array([c[max(0, int((q_ - .10) * n)):max(20, int((q_ + .10) * n))].mean(0) for q_ in np.clip(qs, .35, .90)]); C = ndimage.gaussian_filter1d(C / (C @ L)[:, None], 1.5, axis=0, mode='nearest'); C = 1 + T['tiers']['sat'] * (C - 1); C = np.clip(C, .02, None); C /= (C @ L)[:, None]; C = np.clip(C * (stops * r_)[:, None], 0, .92)
        ramps[v].append(dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(C, 6).tolist())); srgb = lambda C: np.where(C <= .0031308, C * 12.92, 1.055 * C ** (1 / 2.4) - .055); m_ = np.array([np.interp(np.median(tex), stops, C[:, q]) for q in range(3)]); print('ramp', v, reg, 'ratio', round(float(r_), 2), 'native middle', np.median(nat[k][sel][od][lit], 0).round(2), 'here dark', srgb(C[1]).round(2), 'median', srgb(m_).round(2), 'light', srgb(C[14]).round(2))
json.dump(dict(variants=list(ramps), materials=[dict(base='Lizardman', prefix='Lizardman', mask='m400_region_mask.png', ramps=ramps), dict(base='LizardmanHead', prefix='LizardmanHead', mask='m400_head_region_mask.png', ramps=ramps)]), open(OUT / 'ramps.json', 'w'))
