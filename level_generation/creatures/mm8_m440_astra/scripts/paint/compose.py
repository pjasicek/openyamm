"""Paint, step 9: paint_<atlas>.npz + tune.json -> work/t/maps/m440_{skin,gear,head,club}_{color,normal,orm}.png, m440_gear_mask.png, ramps.json. Always starts from the merged pictures. The grade sets hue and
brightness per material (middle tone to the target), evens out broad patches in space and sets sheen; it adds no pattern of its own."""
import sys
from base import *
from PIL import Image
from scipy import ndimage
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
OUT = WD / 'maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/paint/tune.json').read_text()); m = load(); lab = m['part'].astype(str); MATS = json.loads((WD / 'mats.json').read_text()); LU = A([.2126, .7152, .0722]); G = ndimage.gaussian_filter; REG = SREF = None
def wide3(c, k, pos, use, sig):
    """mean colour round each texel of k in space, not in the picture: chart borders stay invisible"""
    lo = pos[k].min(0) - .18; h = .012; use = use & (pos > lo + .02).all(-1) & (pos < pos[k].max(0) + .16).all(-1); sh = np.ceil((pos[k].max(0) + .18 - lo) / h).astype(int); i = tuple(((pos[use] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(use.sum())), 1e-6); u = ((pos[k] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[use][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
for w, S in ATL.items():
    R = raster(w); own = R['face'] >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); f = R['face'][near]; pos = R['pos'][near]; z = np.load(WD / f'paint_{w}.npz'); col, h = z['col'].copy(), z['h'].copy(); mat = np.load(WD / f'{w}_mat.npz')['mat'][near]; part = lab[f]; fam = np.char.partition(part, '.')[..., 0]; ao = np.asarray(Image.open(WD / f'{w}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); skin = []; raw = col.copy(); SREF = np.median(raw[(mat == MATS.index('Skin')) & own], 0) if w == 'Skin' else SREF
    for i, n in enumerate(MATS):
        for fm in np.unique(fam[(mat == i) & own]):
            g = (mat == i) & (fam == fm); o = g & own; fx = T['families'].get(fm, {}); t = {**T['default'], **T.get(n, {}), **fx.get('*', {}), **fx.get(n, {})}
            if o.sum() < 30: continue
            one = n == 'Skin' and w in ('Skin', 'Head'); body = (mat == i) & own if one else None
            if t.get('even'): src = body if one else o; b = wide3(raw if one else col, g, pos, src, .06); md = SREF if one else np.median(col[src], 0); r = np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7); col[g] *= r
            tg = A(t['target']) / 255 if t.get('target') else None; ref = SREF if one else np.median(col[o], 0); c = col[g]; lum = c @ LU; c = lum[:, None] + t['sat'] * (c - lum[:, None])
            if tg is not None: c = c * (tg / np.maximum(ref, .02))
            c = c * t.get('gain', 1.)
            lum = c @ LU; mid = tg @ LU if one else np.median(c[own[g]] @ LU); new = mid * (np.maximum(lum, 1e-4) / mid) ** t['contrast']; new = np.where(new > .82, .82 + (new - .82) * .35, new); col[g] = c * (new / np.maximum(lum, 1e-4))[:, None] * (1 - t['ao'] * (1 - ao[g]))[:, None]
            orm[g] = np.c_[np.full(g.sum(), t['spec']), np.clip(t['rough'] - .30 * h[g], .12, 1), np.zeros(g.sum())]; relief[g] = t['relief']
            if one: skin.append((g, o, tg)); continue                  # skin of trunk, arms, hands and legs is graded as one piece further down: a middle tone per part leaves a step where they meet
            if tg is not None: q = col[g]; q = q * (tg / np.maximum(np.median(q[own[g]], 0), .02)); l = q @ LU; col[g] = q * (np.where(l > .82, .82 + (l - .82) * .35, l) / np.maximum(l, 1e-4))[:, None]      # the target is the middle tone as it ends up, or a hand with little cavity shading comes out lighter than the trunk
            c = np.clip(col[o], 0, 1); print(f"{w} {fm:14s} {n:8s} median {(np.median(c, 0) * 255).round().astype(int).tolist()} luma sd {(c @ LU).std():.3f} rough {t['rough']}")
    if skin:
        if w == 'Skin':                                              # the head comes later and takes over the very same factors
            lit = np.zeros((N, N), bool)
            for g, o, tg in skin: lit |= o & (ao > .85)
            TG = skin[0][2]; KG = TG / np.maximum(np.median(col[lit], 0), .02)
        for g, o, tg in skin:
            foot = tg.sum() / TG.sum(); q = col[g] * KG * foot; l = q @ LU; col[g] = q * (np.where(l > .82, .82 + (l - .82) * .35, l) / np.maximum(l, 1e-4))[:, None]; c = np.clip(col[o], 0, 1); print(f"{w} skin {lab[f[o][0]]:8s} median {(np.median(c, 0) * 255).round().astype(int).tolist()} lit {(np.median(np.clip(col[o & (ao > .85)], 0, 1), 0) * 255).round().astype(int).tolist()} luma sd {(c @ LU).std():.3f}")
    nb = np.asarray(Image.open(WD / f'{w}_nor.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; st = np.char.endswith(fam.astype(str), 'stud'); nz = np.bincount(f[own & st], nb[..., 2][own & st], minlength=len(lab)) / np.maximum(np.bincount(f[own & st], minlength=len(lab)), 1); nb[st & (nz[f] < .6)] = [0, 0, 1];      # small studs whose bake caught the wrong side stay plain
    hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb = unit(nb); cov = coverage(m['UV'][m['atlas'] == w] * [1, -1] + [0, 1], S, S); stem = f'm440_{w.lower()}'
    def save(a, name, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / name)
    save(col, f'{stem}_color.png'); save(nb * .5 + .5, f'{stem}_normal.png', 1024); save(orm, f'{stem}_orm.png', S // 2)
    if w == 'Gear': mk = np.zeros((N, N, 4), 'f4'); mk[..., 0] = G((mat == MATS.index('Green')).astype('f4'), .6); save(mk, 'm440_gear_mask.png', 1024); k = own & (mk[..., 0] > .9); c = np.clip(col[k], 0, 1); REG = luminance(c)
TI = ('m440_a', 'm440_b', 'm440_c'); lo, hi, med = *np.percentile(REG, [.5, 99.5]), np.median(REG); x = np.linspace(lo, hi, 16); ramps = {}
for v in TI: mid = srgb_to_linear(A(T['green'][v]) / 255.); rel = np.maximum(x / med, 1e-3); o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 6, 0, .3)[:, None]; o = o * (1 - top) + (o @ LU)[:, None] * top; ramps[v] = [dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())]
json.dump(dict(variants=list(TI), materials=[dict(base='m440', prefix='m440', mask='m440_gear_mask.png', ramps=ramps)]), open(OUT / 'ramps.json', 'w'))
