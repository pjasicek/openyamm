"""Step 6c: compose.py: painted sheets on the UVs + bakes + relief -> runtime maps in work/maps (m246*, m246_head*, m246_sword*: basecolor, normal, orm, region mask)
and ramps.json (three tiers from the native palettes 247, 248, 249). Settings: tune.json. Always from the paint, never from an earlier result."""
import sys
from tex import *
from maps0 import relief
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad
import ast, re
T = json.loads((P / 'scripts/tune.json').read_text()); OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); O = P / 'work/paint'; txt = (P / 'scripts/helpers.py').read_text(); COL = ast.literal_eval(re.search(r'COL = (\{.*?\})', txt, re.S)[1]); CN = list(COL); CC = np.array([COL[k] for k in CN]) ** (1 / 2.2)
lin = lambda a: np.where(a <= .04045, a / 12.92, ((np.maximum(a, 0) + .055) / 1.055) ** 2.4); blur = ndimage.gaussian_filter
OF = dict(vest='Body', trousers='Body', sleeve='Body', armour='Body', legs='Body', belt='Body', helmet='Body', plume='Body', arm='Body', hands='Body', locks='Head', head='Head', face='Head', sword='Sword'); STEM = dict(Body='m246', Head='m246_head', Sword='m246_sword'); REG = {}
ALLOW = dict(Head='skin hair beard tusk eye pupil sclera'.split(), Body='skin vest navy gold golddark leather sole belt cord plume scab'.split(), Sword='steel gold golddark belt'.split())
FOLD = dict(eye='eye', pupil='eye', sclera='eye', golddark='gold')
skin_t = np.array(T['skin']['rgb'])
for s in SIZE:
    N = SIZE[s]; face, pos, nor = raster(s); own = face >= 0; q = geo(s); fi = np.maximum(face, 0); pn = np.where(own, names(s)[fi], ''); idc = np.asarray(Image.open(P / f'work/{s}_id1.png').convert('RGB'), 'f4') / 255; cd = np.abs(idc[own][:, None] - CC[None]).sum(2); cd[:, [k not in ALLOW[s] for k in CN]] = 9; cl = cd.argmin(1); cls = np.full((N, N), '', dtype=object); cls[own] = np.array([FOLD.get(k, k) for k in CN], dtype=object)[cl]
    col = np.zeros((N * N, 3), 'f4'); w = np.zeros(N * N, 'f4'); cf = cls.ravel()
    for n in [k for k, v in OF.items() if v == s]:
        z = np.load(O / f'p_{n}.npz'); i, c, a = z['idx'], z['col'], z['w'].copy(); m = (cf[i] == 'skin') & (a > .4)
        if m.sum() > 500: g = skin_t / np.median(c[m], 0); k = cf[i] == 'skin'; c[k] = np.clip(c[k] * (1 + T['skin']['hue'] * (g - 1)), 0, 1); print(n, 'skin gain', g.round(2))      # face, head, arm and hands become one skin
        if n == 'face': a = a * 1.6                        # the large front view wins on the face
        t = (a / np.maximum(a + w[i], 1e-6)); p_ = t ** 3 / np.maximum(t ** 3 + (1 - t) ** 3, 1e-9); col[i] = col[i] * (1 - p_[:, None]) + c * p_[:, None]; w[i] = np.maximum(w[i], a)
    col = col.reshape(N, N, 3); w = np.minimum(w, 1).reshape(N, N); lum0 = col @ LUM; grain = np.where(own & (w > .4), lum0, 0); k = (own & (w > .4)).astype('f4'); grain = np.where(k > 0, lum0 / np.maximum(blur(grain, 6) / np.maximum(blur(k, 6), 1e-3), .02), 1.)
    for x in np.unique(pn[own]):                           # what no view shows: near colour of the same part and material, with that material's grain
        for c_ in np.unique(cls[pn == x].astype(str)):
            m = (pn == x) & (cls == c_); ok = m & (w > .45); bad = m & (w <= .45)
            if ok.sum() < 200: ok = (cls == c_) & (w > .45)
            if not bad.any() or ok.sum() < 2: continue
            A = np.flatnonzero(ok.ravel())[::max(1, ok.sum() // 60000)]; B = np.flatnonzero(bad.ravel()); X = pos.reshape(-1, 3); d, i = cKDTree(X[A]).query(X[B], k=min(16, len(A))); h = 1 / (d + .004) ** 2; base_ = (col.reshape(-1, 3)[A][i] * h[..., None]).sum(1) / h.sum(1)[:, None]; r_ = np.random.default_rng(1).integers(0, len(A), len(B)); g = grain.ravel()[A]; tex_ = np.ones(len(B)); nz = ndimage.gaussian_filter(np.random.default_rng(3).standard_normal((N, N)), 1.1); tex_ += nz.ravel()[B] / nz.std() * min(float(np.std(g)), .03 if c_ == 'skin' else .07); t = ss(.12, .45, w.ravel()[B])[:, None]; cr = col.reshape(-1, 3); cr[B] = base_ * tex_[:, None] * (1 - t) + cr[B] * t
    ao = np.asarray(Image.open(P / f'work/{s}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; ao = blur(ao, 1.2); det = np.load(P / 'work/detail_Body.npz') if s == 'Body' else None; raw = col.copy(); orm = np.zeros((N, N, 3), 'f4'); rel = np.zeros((N, N), 'f4')
    # recess and edge from the baked shape: curvature of the normal map
    a = np.asarray(Image.open(P / f'work/{s}_normal1.png').convert('RGB'), 'f4') / 255 * 2 - 1; inn = ndimage.binary_erosion(own, iterations=2); div = lambda sg: (blur(a[..., 0], sg, order=(0, 1)) - blur(a[..., 1], sg, order=(1, 0))) * sg; cur = np.where(inn, div(1.4) + .8 * div(3.5), 0)
    for c_ in sorted(set(cls[own].astype(str))):
        t = {**T['default'], **T.get(c_, {})}; m = cls == c_; c = col[m]; med = np.median(c[(w[m] > .4)] if (w[m] > .4).sum() > 50 else c, 0)
        if c_ == 'eye': c = np.clip(c * t.get('gain', 1.), 0, 1)
        if s == 'Head' and c_ == 'skin': c = c * T['skin'].get('head_gain', 1.)
        if 'rgb' in t and c_ != 'skin': g = np.array(t['rgb']) / np.maximum(med, .01); gl = (np.array(t['rgb']) @ LUM) / max(med @ LUM, .01); c = c * (gl + t['hue'] * (g - gl))
        if t.get('detail'): l_ = np.where(m, 0, 0).astype('f4'); l_[m] = c @ LUM; m_ = m.astype('f4'); lo_f = blur(l_, 3) / np.maximum(blur(m_, 3), 1e-3); c = c * np.clip(1 + (t['detail'] - 1) * ((c @ LUM) / np.maximum(lo_f[m], .02) - 1), .6, 1.5)[:, None]
        l = c @ LUM; mid = np.median(l); l2 = np.maximum(mid * (np.maximum(l, 1e-4) / mid) ** t['contrast'], 0); c = c * (l2 / np.maximum(l, 1e-4))[:, None]; l = (c @ LUM)[:, None]; c = l + t['sat'] * (c - l); f = 1 - t['ao'] * (1 - ao[m])
        if s == 'Body': f = f * (1 - t['pit'] * det['pit'][m]) * (1 + t['tone'] * det['tone'][m]) + t['tip'] * det['tip'][m] * .5
        if c_ == 'gold': e = np.clip(cur[m] * 1.6, -1, 1); f = f * (1 - .55 * np.clip(-e, 0, 1)) * (1 + .75 * np.clip(e, 0, 1))      # dark recesses, bright worn edges
        elif c_ != 'eye': f = f * (1 + .22 * np.clip(cur[m] * 1.4, -1, 1))
        c = c * f[:, None]; top = c.max(1); lim = t.get('max', .92); k = np.where(top > lim * .75, (lim * .75 + lim * .25 * np.tanh((top - lim * .75) / (lim * .25))) / np.maximum(top, 1e-4), 1); col[m] = np.clip(c * k[:, None], 0, 1); hl = np.clip(grain[m] - 1, -.4, .4); orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * hl, .2, 1), np.zeros(m.sum())]; rel[m] = t['relief']
    ref = raw @ LUM; ref = blur(np.where(own, ref, 0), .7) / np.maximum(blur(np.where(own, ref, 0), 5) / np.maximum(blur(own.astype('f4'), 5), 1e-3), .03) - 1; h = np.where(inn, np.clip(ref, -.3, .3), 0) * rel * np.where(w > .4, 1, .3); r = relief(h, 1.0) * 1.9; r[~inn] = 0; a[..., :2] += np.clip(r, -.6, .6); a /= np.linalg.norm(a, axis=2)[..., None]
    cov = coverage(q['uv'] * [1, -1] + [0, 1], N, N) if True else own; stem = STEM[s]; fill = lambda x: pad(x, cov & own); b8 = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype('u1'); Image.fromarray(fill(b8(col))).save(OUT / f'{stem}_basecolor.png'); half = lambda x: np.asarray(Image.fromarray(x).resize((N // 2, N // 2), Image.BOX)) if s == 'Body' else x
    Image.fromarray(half(fill(b8(a * .5 + .5)))).save(OUT / f'{stem}_normal.png'); Image.fromarray(half(fill(b8(orm)))).save(OUT / f'{stem}_orm.png')
    if s == 'Body':
        mk = [np.where(cls == k, 255, 0).astype('u1') for k in ('vest', 'navy')]; mk = [np.where(own, x, 0) for x in mk]; mk = [half(fill(x)) for x in mk]; Image.fromarray(np.dstack([*mk, mk[0] * 0, mk[0] * 0 + 255]), 'RGBA').save(OUT / f'{stem}_region_mask.png'); REG = {k: lin(col[(cls == k) & (w > .3)]) for k in ('vest', 'navy')}
    np.savez_compressed(P / f'work/paint/cls_{s}.npz', cls=np.where(own, cls, '').astype('U8'), w=w)
    for c_ in sorted(set(cls[own].astype(str))): m = cls == c_; l = col[m] @ LUM; print(f'{s} {c_:8s} luma {np.median(l):.3f} sd {l.std() * 255:.0f} p5 {np.percentile(l, 5):.2f} p95 {np.percentile(l, 95):.2f} rgb {np.median(col[m], 0).round(2)}')
# ---- tiers: the paint's own light and dark, hue and brightness from the native palettes
R_ = P.parents[2]; src = json.loads((P.parent / 'mm7_m246/sources.json').read_text()); pal = {k: np.frombuffer((R_ / src['palette_sources'][str(k)]['path']).read_bytes()[:768], 'u1').reshape(256, 3) / 255. for k in (247, 248, 249)}; H = np.zeros(256)
for x in src['sources'].values(): H += np.bincount(np.array(Image.open(R_ / 'reference/mmerge_data_forus/Data/mm7.sprites.lod' / Path(x['path']).name)).ravel(), minlength=256)
ramps = {v: [] for v in ('m246_a', 'm246_b', 'm246_c')}
for k, (lo_, hi_) in (('vest', (156, 181)), ('navy', (181, 255))):
    c = REG[k]; l = c @ LUM; lo, hi = np.percentile(l, [.5, 99.5]); xs = np.linspace(lo, hi, 16); own_ = np.array([np.median(c[np.abs(l - x) <= (hi - lo) / 22], 0) if (np.abs(l - x) <= (hi - lo) / 22).sum() > 40 else [np.nan] * 3 for x in xs])
    for i in range(3): ok = np.isfinite(own_[:, i]); own_[:, i] = np.interp(xs, xs[ok], own_[ok, i])
    own_ *= (xs / np.maximum(own_ @ LUM, 1e-5))[:, None]; ids = np.arange(lo_, hi_); wt = H[ids]; nat = lambda p: lin(pal[p][ids]); B = nat(248); med = lambda a: np.average(a @ LUM, weights=wt); order = np.argsort(B @ LUM); cum = np.cumsum(wt[order]) / wt.sum(); rank = np.array([(l < x).mean() for x in xs])
    for v, p in (('m246_a', 247), ('m246_b', 248), ('m246_c', 249)):
        if p == 248: out = own_
        else:
            C = nat(p)[order]; ch = C / np.maximum(C @ LUM, 1e-3)[:, None]; mean = np.average(C, axis=0, weights=wt[order]); mean = mean / (mean @ LUM); loc = np.array([np.average(ch, axis=0, weights=wt[order] * np.exp(-((cum - r) / .18) ** 2) * (C @ LUM)) for r in rank]); g = np.clip(med(nat(p)) / med(B), .7, 1.6); ch = .6 * mean + .4 * loc; ch /= (ch @ LUM)[:, None]; out = ch * (xs * g)[:, None]
            if v == 'm246_a' or v == 'm246_c': y = (out @ LUM)[:, None]; out = y + T.get('ramp_sat', {}).get(v + '_' + k, 1.0) * (out - y)
        out = np.clip(out, 0, 1); ramps[v].append(dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=out.round(6).tolist())); print(k, v, 'mid sRGB', (out[6] ** (1 / 2.2)).round(2), 'range', round(float(lo), 4), round(float(hi), 4))
Image.fromarray(np.dstack([np.zeros((256, 256, 3), 'u1'), np.full((256, 256), 255, 'u1')]), 'RGBA').save(OUT / 'm246_head_region_mask.png')
(OUT / 'ramps.json').write_text(json.dumps(dict(variants=list(ramps), materials=[dict(base='M246', prefix='M246', mask='m246_region_mask.png', ramps=ramps), dict(base='M246Head', prefix='M246Head', mask='m246_head_region_mask.png', ramps=ramps)])))
