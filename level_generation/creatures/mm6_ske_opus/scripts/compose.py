"""Paint, step 7: compose.py [Body Head Sword] -> work/maps/: ske_* (2K), ske_head_* (1K), ske_sword_* (1K): basecolor, normal, orm (R specular, G roughness, B metal), region mask (R the whole material, G old stain on it, B the Lord's light lines: only skin C has a ramp for them),
the glow of the eyes, and ramps.json with the three tiers from the native palettes 816/817/818. Settings in tune.json; always starts from work/repaint/paint_<set>.npz, never from an earlier result."""
import json, sys
import numpy as np
from PIL import Image
from scipy import ndimage
import raster, sets, ridge
P, WD = sets.P, sets.WD; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
Image.MAX_IMAGE_PIXELS = None; OUT = WD / 'maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); N = 2048; L = np.array([.2126, .7152, .0722]); G = ndimage.gaussian_filter
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); STEM = dict(Body='ske', Head='ske_head', Sword='ske_sword'); V = ('ske_a', 'ske_b', 'ske_c'); enc = lambda o: np.where(o <= .0031308, o * 12.92, 1.055 * np.maximum(o, 1e-9) ** (1 / 2.4) - .055) * 255
PAL = [srgb_to_linear(np.frombuffer((P.parents[2] / f'assets_dev/worlds/mm6/textures/pal{p}.act').read_bytes()[:768], 'u1').reshape(256, 3) / 255.) for p in (816, 817, 818)]
def tiers(kind, lum, col, w):
    """ramps of one region: A keeps the painted colour of every brightness; B and C take the palettes' colour and brightness at the same native brightness"""
    C = T['tiers'][kind]; lo, hi = np.percentile(lum, [.3, 99.7]); x = np.linspace(lo, hi, 16); ids = np.r_[14:26, 37:143] if kind != 'copper' else np.arange(144, 176); a = PAL[0][ids]; ids = ids[(np.abs(a[:, 0] - a[:, 1]) < .45 * a[:, 0]) if kind != 'copper' else (a[:, 0] > 1.25 * a[:, 1])]; base = np.maximum(PAL[0][ids] @ L, 1e-4)
    lin = srgb_to_linear(np.clip(col, 0, 1)); own = []
    for y in x: k = np.exp(-((lum - y) / (.05 * (hi - lo) + .012)) ** 2) * w + 1e-9; own.append((lin * k[:, None]).sum(0) / k.sum())
    own = np.array(own); own *= (x / np.maximum(own @ L, 1e-6))[:, None]; out = {V[0]: own}
    for v, p, key in ((V[1], 1, 'b'), (V[2], 2, 'c')):
        c = C[key]; t = PAL[p][ids]; tl = np.maximum(t @ L, 1e-5); good = tl > .002; y = np.minimum(x * C['gain'], base.max()); slope, off = np.polyfit(np.log(base[good]), np.log(tl[good]), 1); new = np.exp(off) * y ** (slope * c.get('soft', 1.)) * c['bright'] * (np.median(base) ** (slope * (1 - c.get('soft', 1.))))
        k = np.exp(-((np.log(base[good])[None] - np.log(np.maximum(y, c.get('tone_from', .03)))[:, None]) / .3) ** 2) + 1e-7; tone = (k @ t[good]) / k.sum(1)[:, None]; tone /= (tone @ L)[:, None]; tone = np.maximum(1 + (tone - 1) * c['chroma'], .02) * np.array(c.get('tint', [1, 1, 1])); tone /= (tone @ L)[:, None]
        if kind == 'stain': r = own / (np.array(T['mats']['bone']['target']) / 255 @ L); s = own / (own @ L)[:, None]; b0 = srgb_to_linear(np.array(T['mats']['bone']['target']) / 255); b0 = b0 / (b0 @ L); tone = tone * (s / b0) ** c['stain']; tone /= (tone @ L)[:, None]
        out[v] = np.maximum(tone, 0) * new[:, None]
    rank = np.interp(x, np.sort(lum)[::max(1, len(lum) // 4000)], np.linspace(0, 1, len(np.sort(lum)[::max(1, len(lum) // 4000)])))      # only the light end: 'light' = from which share of the surface on, how much brighter (linear), and its tint
    for v, key in zip(V, 'abc'):
        l = C.get(key, {}).get('light')
        if l: k = ss(l[0], l[1], rank)[:, None]; o = out[v]; y = (o @ L)[:, None]; t_ = o * np.array(l[3]); out[v] = o * (1 - k) + k * t_ / np.maximum((t_ @ L)[:, None], 1e-6) * y * l[2]
    m = np.median(lum); print(kind, 'middle', {v: enc(np.array([np.interp(m, x, o[:, j]) for j in range(3)])).round().astype(int).tolist() for v, o in out.items()}, 'dark', {v: enc(np.array([np.interp(np.percentile(lum, 8), x, o[:, j]) for j in range(3)])).round().astype(int).tolist() for v, o in out.items()}, 'light', {v: enc(np.array([np.interp(np.percentile(lum, 90), x, o[:, j]) for j in range(3)])).round().astype(int).tolist() for v, o in out.items()})
    return {v: dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist()) for v, o in out.items()}
keep = {}
for which in sys.argv[1:] or list(sets.SIZE):
    S, stem = sets.SIZE[which], STEM[which]; q = np.load(WD / f'frozen/geo_{which}.npz'); R = raster.load(which, N); own = R['part'] >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); z = np.load(WD / f'repaint/paint_{which}.npz')
    names = sets.source(which)['parts'].astype('U20'); pn = names[R['part'][near]]; mat = sets.mats(q, which)[R['face'][near]]; lin = q['lin'][R['face'][near]]; col = z['col'].astype('f8'); h = z['h'].copy(); size = lambda a, f: np.asarray(a.resize((N, N), Image.LANCZOS), 'f4') / f
    ao = size(Image.open(WD / f'{which}_ao.png').convert('L'), 255)
    if which == 'Body':      # contact shade of the rest pose must not stay on ends that come into sight
        limb = np.char.startswith(pn, 'Humerus') | np.any([np.char.startswith(pn, k) for k in ('Femur', 'Kneecap', 'Tibia', 'Fibula', 'Ulna', 'Radius', 'Meta', 'Finger', 'Toe', 'Foot', 'Collar', 'Scapula')], 0); ao = np.maximum(ao, size(Image.open(WD / 'Body_ao_alone.png').convert('L'), 255) * np.where(limb, .78, .42))
    nb = size(Image.open(WD / f'{which}_normal.png').convert('RGB'), 127.5) - 1; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    ds = lambda a, ax: ndimage.sobel(G(a, 1.2), ax) / 8; k = ds(nb[..., 0], 1) - ds(nb[..., 1], 0); k[~ndimage.binary_erosion(own, iterations=3)] = 0; cav, wear = ss(.008, .06, -k), ss(.008, .06, k)      # hollow and raised places of the detailed model
    orm = np.zeros((N, N, 3)); relief = np.zeros((N, N)); mask = np.zeros((N, N, 4)); glow = np.zeros((N, N))
    for i, n in enumerate(sets.MATS):
        m = (mat == i) & ~lin
        if not (m & own).any() or n in ('dark', 'eye'): continue
        t = T['mats'][n]; raw = col[m]; brown = (raw[:, 0] - raw[:, 2]) / np.maximum(raw[:, 0], .03); clean = own[m] & (ao[m] > .6) & (z['best'][m] > .35); clean = clean & (brown < np.percentile(brown[clean], 60)) if n == 'bone' else clean
        c = raw; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); med = np.maximum(np.median(c[clean], 0), .02); tg = np.array(t['target']) / 255; c = c * (tg / med); lum = np.maximum(c @ L, 1e-4); mid = tg @ L; new = mid * (lum / mid) ** t['contrast']; new = np.where(new > .84, .84 + (new - .84) * .4, new); c = c * (new / lum)[:, None]
        a = ao[m]; dirt = t['cav'] * cav[m]; shade = (1 - t['ao'] * (1 - a)) * (1 - .55 * dirt); warm = np.array([1., .93, .82]) if n in ('bone', 'teeth') else np.ones(3); c = c * shade[:, None] * (1 - (1 - warm) * (1 - shade)[:, None] * 1.4); c = c + t['wear'] * (wear[m] * a)[:, None] * (np.minimum(c * 1.6, .88) - c); col[m] = c
        metal = np.full(m.sum(), float(t['metal'])); rough = np.full(m.sum(), float(t['rough']))
        if t['metal']: metal *= 1 - .6 * dirt; rough += .25 * dirt - .10 * wear[m] * t['wear']
        orm[m] = np.c_[t['spec'] * (.35 + .65 * a), np.clip(rough - .30 * h[m], .22, 1), np.clip(metal, 0, 1)]; relief[m] = t['relief']; mask[m, 0] = n not in ('grip',)
        if n in ('bone', 'teeth'):                         # stain: browner than the clean bone of the same painting, soft
            b = (c[:, 0] - c[:, 2]) / np.maximum(c[:, 0], .03); b0 = (tg[0] - tg[2]) / tg[0]; mask[m, 1] = ss(b0 + T['stain']['lo'], b0 + T['stain']['hi'], b)
        if n in ('bone', 'teeth'):                         # never grey: bone gets browner as it gets darker (limits of green and blue against red, brightness kept)
            y0 = np.maximum(c @ L, 1e-4); k = ss(.08, .62, y0)[:, None]; lim = np.array(T['warm']['dark']) * (1 - k) + np.array(T['warm']['light']) * k; r_ = np.maximum(c[:, :1], 1e-4); cc = np.c_[c[:, :1], np.minimum(c[:, 1:] / r_, lim) * r_]; c = cc * (y0 / np.maximum(cc @ L, 1e-4))[:, None]; col[m] = c
        cl = own[m]; q_ = c[cl]; l_ = q_ @ L; print(f"{which} {n:8s} luma {l_.mean():.3f} sd {l_.std():.3f} p5 {np.percentile(l_, 5):.2f} p95 {np.percentile(l_, 95):.2f} median {(np.median(q_, 0) * 255).round().astype(int).tolist()} stain {mask[m, 1][cl].mean():.2f}")
    if which == 'Body':      # small bones: joints brown, not black bands; shafts: no single dark smudges (thin cracks stay)
        J = T['joints']; y = np.maximum(col @ L, 1e-4); mid = np.array(T['mats']['bone']['target']) / 255 @ L; bone = (mat == sets.MATS.index('bone')) & ~lin; tiny = np.any([np.char.startswith(pn, k) for k in ('Meta', 'Finger', 'Thumb', 'Toe', 'Foot', 'Carpal', 'Hand')], 0) & bone
        new = np.where(y < mid, mid * (y / mid) ** np.where(tiny, J['small'], J['rest']), y); new = np.where(bone, new, y)
        for n in np.unique(pn):
            if not n.startswith(('Humerus', 'Radius', 'Ulna', 'Femur', 'Tibia', 'Fibula')): continue
            e = pn == n; x = R['pos'][near][e]; x = x - x.mean(0); ax = np.linalg.svd(x[::97], full_matrices=False)[2][0]; u = x @ ax; u = (u - u.min()) / np.ptp(u); inner = np.zeros(e.shape); inner[e] = ss(.12, .22, u) * ss(.12, .22, 1 - u)
            w = (e & own).astype(float); lg = np.log(new) * w; near_, far_ = G(lg, 3.) / np.maximum(G(w, 3.), 1e-3), G(lg, 30.) / np.maximum(G(w, 30.), 1e-3); lift = np.clip(far_ - near_ - J['smudge'], 0, 1.5) * inner; new = new * np.exp(lift); print(f'  {n:12s} smudge lifted on {(lift[e & own] > .05).mean() * 100:.1f} % of it') if (lift[e & own] > .05).mean() > .005 else None
        col = np.where(bone[..., None], col * (new / y)[..., None], col)
        k = ss(.08, .62, new)[..., None]; lim = np.array(T['warm']['dark']) * (1 - k) + np.array(T['warm']['light']) * k; r_ = np.maximum(col[..., :1], 1e-4); cc = np.concatenate([col[..., :1], np.minimum(col[..., 1:] / r_, lim) * r_], -1); col = np.where(bone[..., None], cc * (new / np.maximum(cc @ L, 1e-4))[..., None], col)
    if which == 'Head':
        jw = (pn == 'Jaw') & (mat == sets.MATS.index('bone')); w = (jw & own).astype(float); y = np.maximum(col @ L, 1e-4); lg = np.log(y); far_ = G(lg * w, 9.) / np.maximum(G(w, 9.), 1e-3); col[jw] *= np.exp((far_ - lg)[jw] * T['jaw_calm'])[:, None]; h = np.where(jw, h * (1 - T['jaw_calm']), h)      # the long grain on the chin looked like stubble
        K = T['grin']; X_ = R['pos'][near]; rng = np.random.default_rng(11); wob = lambda x, s_, a: np.interp(x, np.linspace(-.05, .05, 41), G(rng.normal(size=41), s_) / .45 * a)      # uneven from tooth to tooth
        g0 = sets.source(which); vv = lambda n: g0['v'][g0['part'] == list(names).index(n)]; up_ = vv('Teeth.up'); xs = np.linspace(-.05, .05, 41); edge = lambda v, f: np.interp(xs, *(lambda q: q[:, np.argsort(q[0])])(np.array([(x, f(v[abs(v[:, 0] - x) < .004][:, 2])) for x in xs if (abs(v[:, 0] - x) < .004).any()]).T))
        gum = np.interp(X_[..., 0], xs, G(edge(up_, np.max), 2.)); sk_ = (pn == 'Skull') & (mat == sets.MATS.index('bone')) & (X_[..., 1] < up_[:, 1].min() + .035) & (abs(X_[..., 0]) < .034); hi = X_[..., 2] - gum; ww = ((pn == 'Skull') & own).astype(float); y = np.maximum(col @ L, 1e-4); lg = np.log(y); far_ = G(lg * ww, 11.) / np.maximum(G(ww, 11.), 1e-3)
        ln = K['root'] * (1 + wob(X_[..., 0], .6, .55)); k = ss(ln * .5, ln, hi) * (1 - ss(.020, .030, hi)) * sk_; lift = np.clip(far_ - lg, 0, 2) * k * K['calm']; col *= np.exp(lift)[..., None]; h = h * (1 - k * .7)
        te = np.char.startswith(pn, 'Teeth') & (mat == sets.MATS.index('teeth')); face = ss(.35, .75, ao) * (1 - .8 * cav); col[te] *= (1 + (K['tooth'] * (1 + wob(X_[..., 0], .5, .8)))[te] * face[te])[:, None]
        rim = np.interp(X_[..., 0], xs, G(edge(vv('Jaw')[vv('Jaw')[:, 1] < vv('Jaw')[:, 1].min() + .030], np.max), 1.5)); q_ = rim - X_[..., 2]; k = np.exp(-((q_ - K['lip'][0]) / K['lip'][1]) ** 2) * ((pn == 'Jaw') & (mat == sets.MATS.index('bone')) & (X_[..., 1] < vv('Jaw')[:, 1].min() + .034)) * (1 - ss(.026, .038, abs(X_[..., 0]))); y = np.maximum(col @ L, 1e-4); goal = K['lip'][2] * (np.array(T['mats']['bone']['target']) / 255); col = col * (1 - k[..., None]) + k[..., None] * np.maximum(col, goal * (.8 + .2 * np.clip(y / y[k > .5].mean(), .5, 1.5))[..., None])
        a0, a1, lo = T['skull_dark']; sk = np.char.startswith(pn, 'Skull') | np.char.startswith(pn, 'Jaw'); col[sk] *= (lo + (1 - lo) * ss(a0, a1, ao[sk]))[:, None]; orm[sk, 0] *= ss(a0, a1, ao[sk])      # sockets, nose and mouth nearly black
        g0 = sets.source(which); E = T['eye']
        for s_ in 'LR':
            e = np.char.startswith(pn, 'Eye.' + s_); w = g0['v'][g0['part'] == list(names).index('Eye.' + s_)]; ce = (w.min(0) + w.max(0)) / 2; ra = np.ptp(w, axis=0).max() / 2; d = R['pos'][near][e] - ce; r = np.hypot((d[:, 0] - (1 if s_ == 'L' else -1) * E['out'] * ra) / 1.06, d[:, 2]) / ra; f = np.where(d[:, 1] < .1 * ra, 1 - ss(*E['size'], r), 0); sp = np.where(d[:, 1] < 0, 1 - ss(.07, .25, np.hypot(d[:, 0] - (1 if s_ == 'L' else -1) * E['out'] * ra, d[:, 2] - .12 * ra) / ra), 0)      # dark at the rim, one small bright spot
            c = np.array(E['rim']) + (np.array(E['core']) - np.array(E['rim'])) * f[:, None]; col[e] = (c + (np.array(E['spot']) - c) * sp[:, None]) / 255; glow[e] = E['base'] * f + (1 - E['base']) * sp; orm[e] = [.04, .6, 0]; nb[e] = [0, 0, 1]
            dist = np.linalg.norm(R['pos'][near] - ce, axis=2) - ra; col[sk] *= (.10 + .90 * ss(E['black'][0], E['black'][1], dist[sk]))[:, None]; k = sk & (dist < .012); glow[k] = np.maximum(glow[k], E['spill'] * (1 - ss(0, .012, dist[k])))      # a little red on the socket
    g3 = G(np.random.default_rng(3).normal(size=(N, N)), 1.2); dk = lin | (mat == sets.MATS.index('dark')); col[dk] = np.array([.050, .036, .030]) * (1 + .5 * g3[dk])[:, None] * (.45 + .55 * ao[dk])[:, None]; orm[dk] = [.02, .95, 0]; nb[dk] = [0, 0, 1]
    hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    half = 1024 if which == 'Body' else S; mask[..., 1] = G(mask[..., 1], 1.) * (mask[..., 0] > 0); mask[..., 2] = G(ridge.ridge(which, R, near, pn, R['nor'][near]), .8) * (mask[..., 0] > 0); save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', half); save(orm, f'{stem}_orm.png', half // (1 if which == 'Body' else 2)); save(mask, f'{stem}_mask.png', half if which == 'Body' else 512)
    if which == 'Head': save(np.repeat(glow[..., None], 3, 2), f'{stem}_glow.png', 512)
    k_ = own & (mask[..., 0] > .9); keep[which] = (np.clip(col[k_], 0, 1), mask[k_][:, 1]); np.savez(OUT / f'keep_{which}.npz', c=keep[which][0].astype('f4'), s=keep[which][1].astype('f4'))
if all((OUT / f'keep_{w}.npz').exists() for w in ('Body', 'Head', 'Sword')):      # body and head share their ramps: no step in colour at the neck
    z = {w: np.load(OUT / f'keep_{w}.npz') for w in ('Body', 'Head', 'Sword')}; c = np.concatenate([z['Body']['c'][::5], z['Head']['c'][::5]]); s = np.concatenate([z['Body']['s'][::5], z['Head']['s'][::5]]); lum = luminance(c); a = tiers('bone', lum, c, 1 - s); b = tiers('stain', lum, c, s ** 3 + 1e-4); c = z['Sword']['c'][::3]; d = tiers('copper', luminance(c), c, np.ones(len(c)))
    def line(r, kind):
        """the Lord's third ramp: the lines, from their dark to their light end (sRGB in tune.json), over the same brightness of the painting"""
        k = np.linspace(0, 1, 16)[:, None] ** .8; q = srgb_to_linear(np.array(T['ridge'][kind]) / 255); return dict(range=r['range'], colors=np.round(q[0] * (1 - k) + q[1] * k, 6).tolist())
    json.dump(dict(bone={v: [a[v], b[v]] + ([line(a[v], 'bone')] if v == V[2] else []) for v in V}, copper={v: [d[v]] + ([d[v], line(d[v], 'copper')] if v == V[2] else []) for v in V}, eyes=T['eye']['glow']), open(OUT / 'ramps.json', 'w'))
