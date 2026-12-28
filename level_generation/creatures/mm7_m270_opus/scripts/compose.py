"""Paint, step 4: compose.py [Body|Head|Staff ...] -> work/maps/ (m270_*.png body 2K, m270_head_*.png and m270_staff_*.png 1K, crystal glow, ramps.json). Settings in tune.json.
Always starts from work/repaint/paint_<set>.npz and the bakes, never from an earlier result. The mail's rings come from the baked relief (every view agrees on them), only its tone is painted."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster, newpaint
from sets import FAM
from mailrows import rows
from plates import steel, rust_spots
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear, write_mask
OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); L = np.array([.2126, .7152, .0722]); N = 2048; G = ndimage.gaussian_filter; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); REG = json.loads((OUT / 'reg.json').read_text()) if (OUT / 'reg.json').exists() else {}; Image.MAX_IMAGE_PIXELS = None
def blur(a, m, s): w = np.maximum(G(m.astype('f4'), s), 1e-3); return np.stack([G(a[..., c] * m, s) / w for c in range(a.shape[2])], -1) if a.ndim == 3 else G(a * m, s) / w      # inside one material only
for which, stem, S in (('Body', 'm270', 2048), ('Head', 'm270_head', 1024), ('Staff', 'm270_staff', 1024)):
    if sys.argv[1:] and which not in sys.argv[1:]: continue
    q = np.load(P / f'work/frozen/geo_{which}.npz'); names = [str(x) for x in q['parts']]; R = raster.load(which, N); own = R['part'] >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, nor = R['part'][near], R['pos'][near], R['nor'][near]; fam = np.array([FAM(n) for n in names])[part]; pn = np.array(names)[part]; LIN = np.zeros(len(names), bool); LIN[np.unique(q['part'][q['lin']])] = True; lin = LIN[part]
    z = np.load(P / f'work/repaint/paint_{which}.npz'); col, h, seen = z['col'].astype('f4').copy(), z['h'], z['best'] > .5; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255
    if (P / f'work/{which}_ao_open.png').exists(): ao = np.where(lin, ao, np.asarray(Image.open(P / f'work/{which}_ao_open.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255)          # outer surfaces: AO without the linings
    nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB'), 'f4') / 127.5 - 1; K = nb.shape[0] // N; px = lambda a: a.reshape(N, K, N, K, -1).mean((1, 3)) if K > 1 else a
    if which == 'Head': newpaint.branch(pn, pos, nor, own, col, h, ao, nb, K)
    cu = np.gradient(nb[..., 0], axis=1) - np.gradient(nb[..., 1], axis=0); cu = px(G(cu, .6)[..., None])[..., 0]; nb = px(nb)          # bumps positive, creases negative
    orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4')
    for n in np.unique(fam[own]):
        t = {**T['mats']['default'], **T['mats'].get(n, {})}; m = fam == n; k = m & own & ~lin
        if not k.any(): k = m & own
        if n == 'Mail':                                      # rows of scales by calculation (mailrows.py), folds and colour from the paint
            r = T['scales']; A = rows(which, N, {a_: tuple(b_) for a_, b_ in r['size'].items()}, r['relief']); on = A['on'] & own; out_ = k & on; tone = blur(col, k, r['tone']); lum = tone @ L; md = np.median(lum[out_]); slv = np.char.startswith(pn, 'Sleeve'); shade_edge = np.isin(pn, ('CoifEdge', 'SleeveEdge.L', 'SleeveEdge.R', 'SkirtEdge')); fold = np.clip((np.maximum(lum, .01) / md) ** np.where(slv, r['fold'] * .5, r['fold']), *r['fold_range']); shade = np.where(on, np.clip(r['body'] + r['rim'] * A['rim'] - r['dish'] * A['dish'] + r['odd'] * (A['rnd'] - .5), .05, 2) * (1 - r['gap'] * A['gap']), np.where(shade_edge, np.where(pn == 'SkirtEdge', r['hem'], r['edge']), .8))
            v = tone[..., 2] - tone[..., :2].mean(-1); vio = ss(T['violet']['lo'], T['violet']['hi'], v / np.maximum(tone.max(-1), .02)); one = ss(-.08, .08, vio * r['violet'][0] - A['rnd']); vio = np.where(on, np.maximum(one, A['gap'] * ss(.05, .45, vio) * r['violet'][1]), vio); inside = lin & np.isin(pn, ('CoifIn', 'SleeveIn.L', 'SleeveIn.R', 'SkirtIn')); vio = np.where(inside, 1, vio); mask[..., 1] = np.where(m, vio, 0); mask[..., 0] = np.where(m, 1 - vio, 0)
            hue = np.array(T['mats']['Mail']['target']) / 255; mail_hue = hue / (hue @ L); mail_md = float(md); col[m] = ((hue / (hue @ L))[None] * (md * fold * shade)[m][:, None]); dark_in = np.where(inside, np.where(pn == 'CoifIn', r['inside'][0], r['inside'][1]) * shade, 0); print('violet share', round(float(vio[k].mean()), 3))
        if n == 'MailOld':
            r = T['ring']; tone = blur(col, k, r['tone']); lum = tone @ L; sc = max(np.percentile(np.abs(cu[k]), 90), 1e-4); c_ = np.clip(cu / sc, -1.5, 1.5); gr = np.clip(col @ L / np.maximum(lum, .02), .6, 1.5); f = 1 + np.where(c_ < 0, r['groove'] * c_ / 1.5, r['crest'] * c_ / 1.5) + r['grain'] * (gr - 1); print('mail rings: relief', round(float(sc), 4))
            v = tone[..., 2] - tone[..., :2].mean(-1); vio = ss(T['violet']['lo'], T['violet']['hi'], v / np.maximum(tone.max(-1), .02)); mask[..., 1] = np.where(m & ~lin, vio, 0); mask[..., 0] = np.where(m & ~lin, 1 - vio, 0); col[m] = tone[m] * np.clip(f[m], .25, 1.7)[:, None]; print('violet share', round(float(vio[k].mean()), 3))
        if t['even']: b = blur(col, k, 60); md = np.median(col[k], 0); col[m] *= np.clip((md / np.maximum(b[m], .02)) ** t['even'], .7, 1.4)
        o_ = k & seen & (ao > .6); o_ = o_ if o_.sum() > 3000 else k; l0 = col @ L; o_ = o_ & (l0 >= np.percentile(l0[o_], 25)); c = col[m]; md = np.median(col[o_], 0)          # open, seen surface without holes and grooves
        if 'ramp' in t: g_ = np.clip(np.array(t['target']) / 255 @ L / max(md @ L, .02), *t['gain']); l_ = np.clip(c @ L * g_, 0, 1); r_ = np.array(t['ramp'], float); c = c * g_ * (1 - t['strict']) + np.stack([np.interp(l_, r_[:, :3] @ L / 255, r_[:, j] / 255) for j in range(3)], -1) * t['strict']          # the metal's hue follows from its brightness: one gold on crown, trims and staff
        elif t['target']: tg = np.array(t['target']) / 255; g_ = tg @ L / max(md @ L, .02); c = c * np.clip(g_ * (tg / np.maximum(md, .02) / g_) ** t['hue'], *t['gain'])
        lum = c @ L; mid = np.median(col[o_] @ L) if not t['target'] else np.array(t['target']) / 255 @ L; c = c * (np.maximum(mid + t['contrast'] * (lum - mid), .2 * lum) / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None])
        if 'one' in t: lum = c @ L; w = t['one'] * (1 - ss(.02, .14, (c[:, 0] - c[:, 2]) / np.maximum(c[:, 0], .02)))[:, None]; tg = np.array(t['target']) / 255; c = c * (1 - w) + lum[:, None] * (tg / (tg @ L)) * w          # one steel on all plates; only rust keeps its own hue
        if 'top' in t: lum = c @ L; c = c * (np.where(lum > t['top'], t['top'] + (1 - t['top']) * .7 * np.tanh((lum - t['top']) / ((1 - t['top']) * .7)), lum) / np.maximum(lum, 1e-4))[:, None]          # soft shoulder: bright steel keeps its scratches
        if n != 'Mail': sc = max(np.percentile(np.abs(cu[k]), 95), 1e-4); c_ = np.clip(cu[m] / sc, -1, 1); c = c * (1 + np.where(c_ < 0, t['cav'], t['wear']) * c_)[:, None]
        if n == 'Steel': c = steel(c, pn[m], pos[m], T['plates'])
        ao_ = blur(ao, own & ~lin, 9) if n == 'Mail' else ao; c = c * (1 - t['ao'] * (1 - ao_[m]))[:, None]; col[m] = np.clip(c, 0, 1); rust = ss(.10, .30, (c[:, 0] - c[:, 2]) / np.maximum(c[:, 0], .02)) if n in ('Steel', 'Shoe') else 0          # rust is neither metal nor smooth
        orm[m] = np.c_[t['spec'] * (1 - .8 * rust) * np.ones(m.sum()), np.clip(t['rough'] - .35 * h[m] + .35 * rust, .10, 1), t['metal'] * (1 - .9 * rust) * np.ones(m.sum())]; relief[m] = t['relief']
        if n == 'Steel': col, orm = rust_spots(col, orm, pn, pos, m, T['plates'])
        if n == 'Mail': a_ = on & m; orm[a_] = np.c_[t['spec'] * (1 - .8 * A['gap'][a_]) * (.7 + .5 * A['rim'][a_]), np.clip(t['rough'] - r['polish'] * A['rim'][a_] + .1 * A['gap'][a_], .1, 1), t['metal'] * np.ones(a_.sum())]
    if lin.any(): col[lin] = np.minimum(col[lin], .75) * np.array(T['lining']['shade']); orm[lin] = [.04, .92, 0]; relief[lin] = 0
    if which == 'Body': q_ = np.char.startswith(pn, 'Tier.shelf'); col[q_] = np.array([15, 13, 17]) / 255; orm[q_] = [.04, .92, 0]          # the dark return under the breastplate
    if which == 'Body': q_ = dark_in > 0; col[q_] = mail_hue[None] * (mail_md * dark_in)[q_][:, None]; orm[q_] = [.10, .85, 0]
    if which == 'Head':                                      # sockets, nose and mouth run to black with depth, in any light
        s_ = np.isin(fam, ('Skull',)); d = T['socket']; dark = np.where(s_, 1 - ss(d['nose'][1], d['nose'][0], G(ao, 1.5)), 0); ex, ez, rx, rz, pit = d['eye']; e_ = np.hypot((np.abs(pos[..., 0]) - ex) / rx, (pos[..., 2] - ez) / rz); zone = s_ & (pos[..., 1] < 0) & (e_ < 2.4) & (pos[..., 2] > ez - .030)      # eyes: a round black hole of the bitmap's size, the bone round it stays pale
        bone = np.array(d['bone'], 'f4') / 255; pale = np.where(zone, ss(d['depth'][0] * 3.2, d['depth'][0], G(ao, 1.5)) * d['fill'], 0)[..., None]; col = col * (1 - pale) + bone * pale; dark = np.where(zone, (1 - ss(.45, 1.35, e_)) * pit, dark)[..., None]; col = col * (1 - dark) + np.array(d['colour'], 'f4') / 255 * dark; orm[..., 0] *= 1 - dark[..., 0]; thr = np.char.startswith(pn, 'Throat'); col[thr] = np.array(d['throat']) / 255
    if which == 'Head': sk = fam == 'Skin'; calm = blur(col, sk, 26); cb = np.array(T['cheek']['colour'], 'f4') / 255; v_ = (col[sk] @ L) / np.maximum(calm[sk] @ L, .02); w_ = ss(-.066, -.030, pos[..., 1][sk]); col[sk] = np.clip(cb * (np.clip(v_, .6, 1.4) ** T['cheek']['grain'])[:, None] * (1 - T['cheek']['back'] * w_)[:, None] * (.75 + .25 * G(ao, 2)[sk])[:, None], 0, 1)          # dried skin the colour of old bone, darker towards the back
    if which == 'Staff': g_ = T['crystal_glow']; cr = fam == 'Crystal'; lum = col.max(-1); a, b = np.percentile(lum[cr & own], [5, 97]); gl = np.where(cr, g_['low'] + (g_['high'] - g_['low']) * np.clip((lum - a) / (b - a), 0, 1), 0)
    hh = G(h, .7); nb[np.linalg.norm(nb, axis=2) < .5] = [0, 0, 1]; nb[lin] = [0, 0, 1]; nb[(fam == 'Skin') & own] *= [.35, .35, 1]
    if which == 'Body': f_ = (fam == 'Mail') & own & ~lin; s_ = blur(nb, f_, 9); nb[f_] = s_[f_]; sl = np.char.startswith(pn, 'Sleeve'); nb[sl & f_] = nb[sl & f_] * [.35, .35, 1]; sm = np.maximum(np.hypot(A['sx'], A['sy']) / T['scales']['steepest'], 1); nb[..., 0] -= np.where(A['on'] & own, A['sx'] / sm, 0); nb[..., 1] += np.where(A['on'] & own, A['sy'] / sm, 0)
    nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6); cov = coverage(q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S, way=Image.LANCZOS): x = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); x = pad((np.clip(x, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(x[..., c]).resize((size, size), way) for c in range(x.shape[2])]; Image.merge({1: 'L', 3: 'RGB', 4: 'RGBA'}[len(ch)] if len(ch) > 1 else 'L', ch).save(OUT / f) if len(ch) > 1 else ch[0].save(OUT / f)
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png'); save(orm, f'{stem}_orm.png', S // 2)
    if which == 'Staff': save(np.repeat(gl[..., None], 3, 2), 'm270_crystal_glow.png', 512)
    if which == 'Body':
        save(mask, 'm270_region_mask.png', 1024, Image.BOX); REG = {}
        for j, r in enumerate(('grey', 'violet')): k = own & (mask[..., j] > .8); lum = luminance(np.clip(col[k], 0, 1)); o_ = lum[~lin[k] & (A['gap'][k] < .3)]; REG[r] = [float(x) for x in (*np.percentile(lum, [.5, 99.8]), np.median(o_))]; print(r, 'texels', int(k.sum()), 'range and median', np.round(REG[r], 4))
        (OUT / 'reg.json').write_text(json.dumps(REG))
    for n in np.unique(fam[own]): m = (fam == n) & own & ~lin; m = m if m.any() else (fam == n) & own; c = col[m]; mx = c.max(1); print(f'{which} {n:8s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
if REG:
    ramps = {}
    for v, t in T['tiers'].items():
        ramps[v] = []
        for r in ('grey', 'violet'): lo, hi, med = REG[r]; x = np.linspace(lo, hi, 16); mid = srgb_to_linear(np.array(t[r]) / 255); rel = np.maximum(x / med, 1e-3) ** t['g']; o = mid[None] * rel[:, None]; top = np.clip((rel - 1.8) / 6, 0, .3)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; ramps[v].append(dict(range=[round(lo, 6), round(hi, 6)], colors=np.round(np.where(o > .8, .8 + (o - .8) * .3, o).clip(0, 1), 6).tolist()))
    (OUT / 'ramps.json').write_text(json.dumps(dict(variants=list(T['tiers']), ramps=ramps)))
