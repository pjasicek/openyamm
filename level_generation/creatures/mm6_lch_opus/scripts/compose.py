"""Paint, step 4: compose.py -> work/maps/ (lch_*.png body 2K, lch_head_*.png 1K, eye glow mask, ramps.json). Settings in tune.json. Always starts from work/repaint/paint_<set>.npz."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
from fams import FAM, TIER
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear, write_mask
OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); g = np.load(P / 'work/rig.npz'); names = [str(x) for x in g['parts']]; base = np.array([FAM(n) for n in names]); L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); N = 2048; G = ndimage.gaussian_filter; REG = {}
eye = cKDTree(g['v'][np.unique(g['f'][np.isin(g['part'][g['f'][:, 0]], [i for i, n in enumerate(names) if n.startswith('Eye')])])])
for which, stem, S in (('Body', 'lch', 2048), ('Head', 'lch_head', 1024)):
    q = np.load(P / f'work/geo_{which}.npz'); R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); part, pos = part[tuple(near)], pos[tuple(near)]; z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h = z['col'].astype('f8'), z['h']; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; pn = base[part]
    orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4')
    for n in np.unique(pn):
        t = {**T['parts']['default'], **T['parts'].get(n, {})}; m = pn == n; mo = m & own; c = col[m]; lum = c @ L; mid = np.median(col[mo] @ L)
        c = c * (np.maximum(mid + t['contrast'] * (lum - mid), .15 * lum) / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None])
        if 'mid' in t: tg = np.array(t['mid']) / 255; md = np.median(c[own[m]], 0); c = c * (tg / np.maximum(md, .01)) ** t['pull']
        if n == 'Cuirass':                                   # the two copper bats: large red areas, brought back to copper red (the rust spots are small and stay)
            q_ = np.zeros((N, N), 'f4'); q_[m] = ss(.24, .40, (c[:, 0] - c[:, 2]) / np.maximum(c[:, 0], .02)); k_ = (ss(.45, .70, G(q_, 10)) * np.minimum(1, G(q_, 1.5) * 1.3))[m][:, None]; l_ = c @ L; c = c * (1 - .8 * k_) + np.array(T['bat']) / 255 * (l_ / np.median(l_))[:, None] * .8 * k_; print('bat share', round(float(k_.mean()), 3))
        a = 1 - t['ao'] * (1 - ao[m]); c = c * a[:, None] * (np.array(t['cavity']) ** (1 - ao[m])[:, None])         # hollows go brown, not grey
        col[m] = np.clip(c, 0, 1); orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    mask = np.zeros((N, N, 3), 'f4'); mask[..., 0] = np.isin(pn, TIER); m = own & (mask[..., 0] > .5); REG[which] = (luminance(np.clip(col[m], 0, 1)), np.clip(col[m], 0, 1))
    if which == 'Head':                                    # the embers and the light they throw on the socket wall
        d = eye.query(pos[own], distance_upper_bound=.03)[0]; gl = np.zeros((N, N), 'f4'); e = T['eye']; isk = pn[own] == 'Skull'; gl[own] = np.where(pn[own] == 'Eye', 1., np.where(isk, e['wall'] * ss(e['reach'], 0, np.minimum(d, .03)), 0)); ey = own & (pn == 'Eye'); c0 = np.array([pos[ey & (pos[..., 0] > 0)].mean(0), pos[ey & (pos[..., 0] < 0)].mean(0)]); dd = np.linalg.norm(pos[ey][:, None] - c0[None], axis=2).min(1); rr = dd / np.percentile(dd, 98)
        fire = (1 - .72 * ss(.25, 1.0, rr))[:, None]; col[ey] = np.array([1, .20, .025]) * fire + np.array([0, .42, .10]) * ss(.55, .0, rr)[:, None]; gl[ey] = e['wall'] + (1 - e['wall']) * ss(1.0, .0, rr) ** 1.4; w = (gl * (pn == 'Skull'))[..., None]; col = col * (1 - .75 * w) + np.array([.62, .07, .015]) * .75 * w * np.clip(col @ L * 2.2, .3, 1.3)[..., None]; relief[pn == 'Eye'] = 0
    nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1
    for n in np.unique(pn[own]):                             # nblur: the baked relief of a material softened (the loincloth's fine swirls read as wood)
        k = T['parts'].get(n, {}).get('nblur')
        if k: m = own & (pn == n); w_ = np.maximum(G(m.astype('f4'), k), 1e-3); nb[m] = np.stack([G(nb[..., c] * m, k) / w_ for c in range(3)], -1)[m]
    hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6); nb[pn == 'Eye'] = [0, 0, 1]; cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S):
        im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); im = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS) for c in range(3)]; Image.merge('RGB', im).save(OUT / f); return np.stack([np.asarray(x) for x in im], -1)
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png'); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512)
    k = np.stack([np.asarray(Image.fromarray(mask[..., 0]).resize((S, S), Image.BOX if S < N else Image.NEAREST))] * 3, -1); k = pad((k * 255 + .5).astype('u1'), cov)[..., 0] / 255.; w4 = np.zeros((S, S, 4), 'f4'); w4[..., 0] = k; write_mask([w4[..., i] for i in range(4)], OUT / f'{stem}_region_mask.png', 1024 if S == 2048 else 512); b = np.asarray(Image.open(OUT / f'{stem}_region_mask.png')); print(stem, 'mask', b.shape, 'coverage per channel', [round(float((b[..., i] > 127).mean()), 4) for i in range(b.shape[2])])
    if which == 'Head': save(np.repeat(gl[..., None], 3, 2), 'eye_glow.png', 512)
    for n in np.unique(pn[own]): m = (pn == n) & own; c = col[m]; mx = c.max(1); print(f'{which} {n:11s} luma {(c @ L).mean():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int)}')
V = ('lch_a', 'lch_b', 'lch_c'); ramps = {v: {} for v in V}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for r, (lum, c) in REG.items():
    lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum); x = np.linspace(lo, hi, 16); bins = np.round(np.clip((lum - lo) / (hi - lo), 0, 1) * 15).astype(int); own_ = np.stack([[np.median(srgb_to_linear(c[bins == b])[:, j]) if (bins == b).sum() > 20 else np.nan for j in range(3)] for b in range(16)]); [np.copyto(own_[:, j], np.interp(np.arange(16), np.flatnonzero(np.isfinite(own_[:, j])), own_[np.isfinite(own_[:, j]), j])) for j in range(3)]
    for v in V:
        t = T['tier'][v]; mid = srgb_to_linear(np.array(t['mid']) / 255.); rel = np.maximum(x / med, 1e-3) ** t['g']
        if v == 'lch_a': o = own_ * (mid / np.array([np.interp(med, x, own_[:, j]) for j in range(3)]))
        else: o = mid[None] * rel[:, None]; top = np.clip((rel - 2) / 8, 0, .22)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top      # scratched ridges turn paler
        o = np.where(o > .8, .8 + (o - .8) * .3, o); ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())
    print(r, 'range', round(float(lo), 4), round(float(hi), 4), 'median', round(float(med), 4), {v: (enc(np.array([np.interp(med, x, np.array(ramps[v][r]['colors'])[:, j]) for j in range(3)])) * 255).round().tolist() for v in V})
json.dump(dict(variants=list(V), materials=[dict(base='Lich', prefix='Lich', mask='lch_region_mask.png', ramps={v: [ramps[v]['Body']] for v in V}), dict(base='LichHead', prefix='LichHead', mask='lch_head_region_mask.png', ramps={v: [ramps[v]['Head']] for v in V})]), open(OUT / 'ramps.json', 'w'))
