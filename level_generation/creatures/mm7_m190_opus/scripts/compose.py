"""Step 6c: compose.py: painted sheets on the UVs + bakes + mail rings -> runtime maps in work/maps (m190*, m190_head*: basecolor, normal, orm, region mask) and
ramps.json (three tiers from the native palettes 191, 192, 193). Settings: tune.json. Always from the paint, never from an earlier result."""
import sys
from tex import *
from maps0 import relief, classes
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad
T = json.loads((P / 'scripts/tune.json').read_text()); OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); O = P / 'work/paint'; lin = lambda a: np.where(a <= .04045, a / 12.92, ((np.maximum(a, 0) + .055) / 1.055) ** 2.4); blur = ndimage.gaussian_filter; STEM = dict(Body='m190', Head='m190_head'); REG = {}; skin_t = np.array(T['skin']['rgb'])
def grey(p, N): return np.asarray(Image.open(p).convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255
for s in SIZE:
    N = SIZE[s]; face, pos, nor = raster(s); own = face >= 0; q = geo(s); fi = np.maximum(face, 0); pn = np.where(own, names(s)[fi], ''); cls = classes(s).astype(object); cls[np.isin(cls, ['iris', 'pupil'])] = 'eye'; cls[np.char.endswith(pn.astype(str), '_sole') & own] = 'sole'
    col = np.zeros((N * N, 3), 'f4'); w = np.zeros(N * N, 'f4'); cf = cls.ravel()
    for n in [k for k in SHEETS if (k in HEADSET) == (s == 'Head')]:
        f_ = O / f'p_{n}.npz'
        if not f_.exists(): print('NO PAINT', n); continue
        z = np.load(f_); i, c, a = z['idx'], z['col'], z['w'].copy(); m = (cf[i] == 'skin') & (a > .4)
        if m.sum() > 500: g = skin_t / np.median(c[m], 0); k = cf[i] == 'skin'; c[k] = np.clip(c[k] * (1 + T['skin']['hue'] * (g - 1)), 0, 1); print(n, 'skin gain', g.round(2))      # face, head, arms and hands become one skin
        if n == 'face': a = a * 1.6                        # the large front view wins on the face
        t = (a / np.maximum(a + w[i], 1e-6)); p_ = t ** 3 / np.maximum(t ** 3 + (1 - t) ** 3, 1e-9); col[i] = col[i] * (1 - p_[:, None]) + c * p_[:, None]; w[i] = np.maximum(w[i], a)
    col = col.reshape(N, N, 3); w = np.minimum(w, 1).reshape(N, N); lum0 = col @ LUM; grain = np.where(own & (w > .4), lum0, 0); k = (own & (w > .4)).astype('f4'); grain = np.where(k > 0, lum0 / np.maximum(blur(grain, 6) / np.maximum(blur(k, 6), 1e-3), .02), 1.)
    for x in np.unique(pn[own]):                           # what no view shows: near colour of the same part and material, with that material's grain
        for c_ in np.unique(cls[pn == x].astype(str)):
            if c_ == 'mail': continue
            m = (pn == x) & (cls == c_); ok = m & (w > .45); bad = m & (w <= .45)
            if ok.sum() < 200: ok = (cls == c_) & (w > .45)
            if not bad.any() or ok.sum() < 2: continue
            A = np.flatnonzero(ok.ravel())[::max(1, ok.sum() // 60000)]; B = np.flatnonzero(bad.ravel()); X = pos.reshape(-1, 3); d, i = cKDTree(X[A]).query(X[B], k=min(16, len(A))); h = 1 / (d + .004) ** 2; base_ = (col.reshape(-1, 3)[A][i] * h[..., None]).sum(1) / h.sum(1)[:, None]; g = grain.ravel()[A]; nz = blur(np.random.default_rng(3).standard_normal((N, N)), 1.1); tex_ = 1 + nz.ravel()[B] / nz.std() * min(float(np.std(g)), .03 if c_ == 'skin' else .07); t = ss(.12, .45, w.ravel()[B])[:, None]; cr = col.reshape(-1, 3); cr[B] = base_ * tex_[:, None] * (1 - t) + cr[B] * t
    ao = blur(grey(P / f'work/{s}_ao.png', N), 1.2); cav = grey(P / f'work/{s}_cav.png', N); cav = np.clip(cav / np.percentile(cav[own], 90), 0, 1); det = np.load(P / 'work/detail_Body.npz') if s == 'Body' else None; raw = col.copy(); orm = np.zeros((N, N, 3), 'f4'); rel = np.zeros((N, N), 'f4')
    # recess and edge from the baked shape: curvature of the normal map
    a = np.asarray(Image.open(P / f'work/{s}_normal1.png').convert('RGB'), 'f4') / 255 * 2 - 1; inn = ndimage.binary_erosion(own, iterations=2); div = lambda sg: (blur(a[..., 0], sg, order=(0, 1)) - blur(a[..., 1], sg, order=(1, 0))) * sg; cur = np.where(inn, div(1.4) + .8 * div(3.5), 0)
    for c_ in sorted(set(cls[own].astype(str))):
        t = {**T['default'], **T.get(c_, {})}; m = cls == c_
        if c_ == 'mail':                                   # rings: bright worn wire over dark gaps, stains and rust in soft patches, darker and browner to the hem
            wr, lo_, tn = det['wire'][m], det['low'][m], det['tone'][m]; z_ = pos[m][:, 2]; hem = ss(.62, .53, z_); rust = np.clip(ss(.5, 1.6, lo_) * .55 + .30 * hem, 0, 1); b_ = (.055 + .50 * ss(.10, .95, wr) * (1 + .13 * tn)) * (1 + .13 * np.clip(lo_, -1.5, 1.5)); c = b_[:, None] * (np.array(t['rgb']) / .5 * (1 - rust[:, None]) + np.array(t['rust']) / .5 * rust[:, None]); f = 1 - t['ao'] * (1 - ao[m]); col[m] = np.clip(c * f[:, None], 0, .9); w[m] = 1; orm[m] = np.c_[t['spec'] * ss(.3, .9, wr), np.clip(t['rough'] + .25 * (1 - wr) + .15 * rust, .2, 1), np.zeros(m.sum())]; continue
        c = col[m]; good = w[m] > .4; med = np.median(c[good] if good.sum() > 50 else c, 0)
        if c_ == 'eye': c = np.clip(c * t.get('gain', 1.), 0, 1)
        if s == 'Head' and c_ == 'skin': c = c * T['skin'].get('head_gain', 1.)
        if s == 'Head' and c_ == 'skin':                   # the inner eye corner and the groove beside the nose wing were painted almost black (luma .18 on skin of .51): with the head turned the nose hides what lies between and they join into one dark scratch
            X = np.abs(pos[m]); y_ = pos[m][:, 1]; z_ = np.zeros((N, N), 'f4'); z_[m] = c @ LUM; low = (blur(z_, 1.6) / np.maximum(blur(m.astype('f4'), 1.6), 1e-3))[m]; k = ss(.004, .008, X[:, 0]) * ss(.042, .034, X[:, 0] + ss(1.146, 1.151, X[:, 2]) * .019) * ss(-.100, -.103, y_) * ss(1.116, 1.121, X[:, 2]) * ss(1.168, 1.160, X[:, 2]); g = np.clip(T['skin']['crease'] / np.maximum(low, .02), 1, 2.6); c = c * (1 + k * (g - 1))[:, None]; crease = np.zeros((N, N), 'f4'); crease[m] = k; print('crease texels', int((k * (g > 1.05) > .5).sum()), 'darkest', float(low[k > .5].min().round(3)))
        if 'rgb' in t and c_ != 'skin': g = np.array(t['rgb']) / np.maximum(med, .01); gl = (np.array(t['rgb']) @ LUM) / max(med @ LUM, .01); c = c * (gl + t['hue'] * (g - gl))
        if t.get('neutral'): l_ = (c @ LUM)[:, None]; c = l_ + (1 - t['neutral']) * (c - l_)
        if t.get('detail'): l_ = np.zeros((N, N), 'f4'); l_[m] = c @ LUM; m_ = m.astype('f4'); lo_f = blur(l_, 3) / np.maximum(blur(m_, 3), 1e-3); c = c * np.clip(1 + (t['detail'] - 1) * ((c @ LUM) / np.maximum(lo_f[m], .02) - 1), .6, 1.5)[:, None]
        l = c @ LUM; mid = np.median(l); l2 = np.maximum(mid * (np.maximum(l, 1e-4) / mid) ** t['contrast'], 0); c = c * (l2 / np.maximum(l, 1e-4))[:, None]; l = (c @ LUM)[:, None]; c = l + t['sat'] * (c - l); f = (1 - t['ao'] * (1 - ao[m])) * (1 - t['cav'] * (1 - cav[m]))
        e = np.clip(cur[m] * 1.6, -1, 1); f = f * (1 - t['dark'] * np.clip(-e, 0, 1)) * (1 + t['edge'] * np.clip(e, 0, 1))
        c = c * f[:, None]; top = c.max(1); lim = t.get('max', .92); k = np.where(top > lim * .75, (lim * .75 + lim * .25 * np.tanh((top - lim * .75) / (lim * .25))) / np.maximum(top, 1e-4), 1); col[m] = np.clip(c * k[:, None], 0, 1); hl = np.clip(grain[m] - 1, -.4, .4); orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * hl, .2, 1), np.zeros(m.sum())]; rel[m] = t['relief']
    ref = raw @ LUM; ref = blur(np.where(own, ref, 0), .7) / np.maximum(blur(np.where(own, ref, 0), 5) / np.maximum(blur(own.astype('f4'), 5), 1e-3), .03) - 1; h = np.where(inn, np.clip(ref, -.3, .3), 0) * rel * np.where(w > .4, 1, .3); r = relief(h, 1.0) * 1.9; r[~inn] = 0; a[..., :2] += np.clip(r, -.6, .6); a[..., :2] *= (1 - .65 * crease[..., None]) if s == 'Head' else 1; a /= np.linalg.norm(a, axis=2)[..., None]
    cov = coverage(q['uv'] * [1, -1] + [0, 1], N, N); stem = STEM[s]; fill = lambda x: pad(x, cov & own); b8 = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype('u1'); Image.fromarray(fill(b8(col))).save(OUT / f'{stem}_basecolor.png'); half = lambda x: np.asarray(Image.fromarray(x).resize((N // 2, N // 2), Image.BOX)) if s == 'Body' else x
    Image.fromarray(fill(b8(a * .5 + .5))).save(OUT / f'{stem}_normal.png'); Image.fromarray(half(fill(b8(orm)))).save(OUT / f'{stem}_orm.png')      # normals stay at 2K: the rings need them
    if s == 'Body':
        mk = half(fill(np.where(cls == 'cloth', 255, 0).astype('u1'))); Image.fromarray(np.dstack([mk, mk * 0, mk * 0, mk * 0 + 255]), 'RGBA').save(OUT / f'{stem}_region_mask.png'); REG['cloth'] = lin(col[(cls == 'cloth') & (w > .3)])
    np.savez_compressed(P / f'work/paint/cls_{s}.npz', cls=np.where(own, cls, '').astype('U8'), w=w)
    for c_ in sorted(set(cls[own].astype(str))): m = cls == c_; l = col[m] @ LUM; print(f'{s} {c_:8s} luma {np.median(l):.3f} sd {l.std() * 255:.0f} p5 {np.percentile(l, 5):.2f} p95 {np.percentile(l, 95):.2f} rgb {np.median(col[m], 0).round(2)}')
# ---- tiers: the paint's own light and dark, hue and brightness from the native palettes
R_ = P.parents[2]; src = json.loads((P.parent / 'mm7_m190/sources.json').read_text()); pal = {k: np.frombuffer((R_ / src['palette_sources'][str(k)]['path']).read_bytes()[:768], 'u1').reshape(256, 3) / 255. for k in (191, 192, 193)}; H = np.zeros(256)
for x in src['sources'].values(): H += np.bincount(np.array(Image.open(R_ / 'reference/mmerge_data_forus/Data/mm7.sprites.lod' / Path(x['path']).name)).ravel(), minlength=256)
ramps = {v: [] for v in ('m190_a', 'm190_b', 'm190_c')}; c = REG['cloth']; l = c @ LUM; lo, hi = np.percentile(l, [.5, 99.5]); xs = np.linspace(lo, hi, 16); own_ = np.array([np.median(c[np.abs(l - x) <= (hi - lo) / 22], 0) if (np.abs(l - x) <= (hi - lo) / 22).sum() > 40 else [np.nan] * 3 for x in xs])
for i in range(3): ok = np.isfinite(own_[:, i]); own_[:, i] = np.interp(xs, xs[ok], own_[ok, i])
own_ *= (xs / np.maximum(own_ @ LUM, 1e-5))[:, None]; ids = np.arange(200, 225); wt = H[ids]; nat = lambda p: lin(pal[p][ids]); B = nat(191); order = np.argsort(B @ LUM); cum = np.cumsum(wt[order]) / wt.sum(); rank = np.array([(l < x).mean() for x in xs]); med = lambda a: np.average(a @ LUM, weights=wt)
for v, p in (('m190_a', 191), ('m190_b', 192), ('m190_c', 193)):
    if p == 191: out = own_
    else: C = nat(p)[order]; ch = C / np.maximum(C @ LUM, 1e-3)[:, None]; mean = np.average(C, axis=0, weights=wt[order]); mean = mean / (mean @ LUM); loc = np.array([np.average(ch, axis=0, weights=wt[order] * np.exp(-((cum - r) / .18) ** 2) * (C @ LUM)) for r in rank]); g = np.clip(med(nat(p)) / med(B), .5, 1.6); ch = .6 * mean + .4 * loc; ch /= (ch @ LUM)[:, None]; out = ch * (xs * g)[:, None]; y = (out @ LUM)[:, None]; out = y + T.get('ramp_sat', {}).get(v, 1.0) * (out - y); out *= T.get('ramp_gain', {}).get(v, 1.0)
    out = np.clip(out, 0, 1); ramps[v].append(dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=out.round(6).tolist())); print('cloth', v, 'mid sRGB', (out[6] ** (1 / 2.2)).round(2), 'range', round(float(lo), 4), round(float(hi), 4))
Image.fromarray(np.dstack([np.zeros((256, 256, 3), 'u1'), np.full((256, 256), 255, 'u1')]), 'RGBA').save(OUT / 'm190_head_region_mask.png')
(OUT / 'ramps.json').write_text(json.dumps(dict(variants=list(ramps), materials=[dict(base='M190', prefix='M190', mask='m190_region_mask.png', ramps=ramps), dict(base='M190Head', prefix='M190Head', mask='m190_head_region_mask.png', ramps=ramps)])))
