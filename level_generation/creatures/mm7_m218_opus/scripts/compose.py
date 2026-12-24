"""Paint, step 4: compose.py [Head] [Body] -> work/maps/m218_*.png (body 2K, normal and orm 1K... see SIZE), m218_head_*.png (1K), ramps.json. Settings in tune.json. Always starts from work/repaint/paint_<set>.npz and the bake.
ORM: red = strength of the shine (openyamm_specular_mask), green = roughness, blue = 0."""
import json, sys
import raster, sets, plants
from sets import *
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); N = 2048; G = ndimage.gaussian_filter; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
def noise3(p, mm, seed, sc=(1, 1, 1)): r = G(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p * np.array(sc) / (mm / 1000)).T % 64, order=1, mode='grid-wrap'), -1.3, 1.3)
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space, so chart borders stay invisible"""
    h = max(.005, sig / 4); lo = pos[m].min(0) - 4 * h; sh = np.ceil((pos[m].max(0) + 4 * h - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); bl = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(bl(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T; return np.stack([ndimage.map_coordinates(bl(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
def tone(c, ref, target, contrast): md = np.maximum(np.median(ref, 0), .02); c = c * (np.array(target) / 255 / md) if target else c; lum = c @ L; mid = np.median(ref @ L) if not target else np.array(target) / 255 @ L; return c * (np.clip(mid + contrast * (lum - mid), .004, 1) / np.maximum(lum, 1e-4))[:, None]
def eyes(col, orm, R, em):
    """round iris on every eyeball whatever the lids do: dull white with a few veins, fibres, dark rim, pupil, one small light"""
    import headgear; from shapes import Skin
    K = Skin(); E = T['eye']; w, ir, ring = (np.array(E[k]) / 255 for k in ('white', 'iris', 'ring'))
    for s, x in (('.L', 1), ('.R', -1)):
        e = K.J['eye' + s][0]; m = em & (R['pos'][..., 0] * x > 0); d = nrm(R['pos'][m] - e); gaze = nrm(np.array([-.02 * x, -1, -.02])); X, Z = d[:, 0] - gaze[0], d[:, 2] - gaze[2]; rad = np.linalg.norm(R['pos'][m] - e, axis=1).mean(); r = np.hypot(X, Z) * rad; a = np.arctan2(Z, X); ri, rp = .0060, .0023
        fib = .84 + .12 * np.sin(a * 23 + 3 * np.sin(a * 5)) + .10 * np.sin(a * 41 + 1.3) + .30 * ss(rp, rp * 1.7, r) * (1 - ss(ri * .75, ri, r)); up = ss(-.0005, .0030, Z * rad); q = ir * fib[:, None] * (1 - .35 * up)[:, None]; t = (ss(.74 * ri, .97 * ri, r) * .9)[:, None]; q = q * (1 - t) + ring * t; vein = np.clip(noise3(R['pos'][m], 1.1, 3, (1, 1, 3)), 0, 1) * ss(.007, .012, r); wh = w * (1 - .50 * up - .20 * ss(.008, .012, r))[:, None] * (1 - vein[:, None] * [.05, .22, .22])
        t = ss(ri * .93, ri * 1.10, r)[:, None]; q = q * (1 - t) + wh * t; t = (1 - ss(rp * .85, rp * 1.12, r))[:, None]; q = q * (1 - t) + np.array([.03, .028, .025]) * t; h = np.exp(-((X * rad + .36 * ri) ** 2 + (Z * rad - .34 * ri) ** 2) / (.17 * ri) ** 2)[:, None] * E['light']; col[m] = q * (1 - h) + np.array([.88, .88, .90]) * h; orm[m] = [.6, .22, 0]; print('eye', s, 'ball radius mm', round(rad * 1000, 1), 'seen texels', int(m.sum()))
def leaves16(col, orm, R, g_, q_):
    """the sixteen painted twig leaves: folded kites, foot at their first corner; colour from the painted sheet, stretched past the kite so that no edge of the sheet shows"""
    S = plants.sheet(); tw = NAMES.index('twigs'); fs = np.flatnonzero(q_['part'] == tw)[:32]; pick = [0, 1, 3, 4, 2, 6, 3, 1, 5, 4, 0, 2, 3, 4, 8, 1]
    for i in range(16):
        f = fs[2 * i:2 * i + 2]; a, b, c = q_['v'][q_['f'][f[0]][0]], q_['v'][q_['f'][f[0]][1]], None; tri4 = np.unique(q_['f'][f]); V4 = q_['v'][tri4]; foot, l_, tip, r_ = V4[np.argsort(tri4)]; m = np.isin(R['face'], f); X = R['pos'][m] - foot; d = tip - foot; le = np.linalg.norm(d); d = d / le; w = (l_ - r_); w -= d * (w @ d); wl = np.linalg.norm(w); w /= wl; u, v = X @ d / le, X @ w / (wl / 2); C, A, fx = S[pick[i]]; H, W = A.shape; half = np.interp(np.clip(u, .02, .98), np.arange(H)[::-1] / (H - 1), [max(1, (A[j] > .5).sum() / 2) for j in range(H)]); mid = np.interp(np.clip(u, .02, .98), np.arange(H)[::-1] / (H - 1), [np.mean(np.nonzero(A[j] > .5)[0]) if (A[j] > .5).any() else fx for j in range(H)][::1])
        k = np.where(u < .42, np.clip(u / .42, .05, 1), np.clip((1 - u) / .58, .05, 1)); y, x = (H - 1) * (1 - np.clip(u, .02, .98)), mid + np.clip(v / k, -1, 1) * half * .94; t = np.stack([ndimage.map_coordinates(C[..., j], [y, x], order=1, mode='nearest') for j in range(3)], -1); col[m] = t * [.74, .74, .95] * (.62 + .34 * ((i * 7) % 5) / 4); orm[m] = [.22, .58, 0]
def wood(X, a, b, seed, base, dark):
    """long grain along the axis a to b, light and dark years, small knots"""
    ax = nrm(b - a); u = (X - a) @ ax; q = X - a - u[:, None] * ax; p = q + ax * (u * .08)[:, None]; g = noise3(p, 1.5, seed) * .6 + noise3(p, .7, seed + 1) * .4; t = ss(-.5, 1.1, g)[:, None]; return np.array(dark) / 255 * (1 - t) + np.array(base) / 255 * t, u
def skin():
    """skin of both sets in one tone: broad patches of another tone are evened out in space, then the two sets are brought together over 40 mm at the neck"""
    t = T['skin']; o = {}
    for which in ('Head', 'Body'):
        q = GEO[which]; R = raster.load(which); own = R['face'] >= 0; Z = np.load(P / f'work/repaint/paint_{which}.npz'); col = Z['col'].astype(float); pos = R['pos'].astype(float); sk = own & (R['part'] == NAMES.index('skin')) & ~Z['cloth']; u = t['head'] if which == 'Head' else t
        if which == 'Head': sk &= ~(g['eye'][q['tri']] == 1)[np.maximum(R['face'], 0)]
        lum = col @ L; green = (col[..., 1] > col[..., 0] * 1.02) & (which == 'Head'); k = sk & ~green & (lum > .35 * np.median(lum[sk])); w = wide3(col, sk, k, pos, u.get('sigma', .035)); ref = k & (pos[..., 1] < -.045) & (pos[..., 2] > 1.47) if which == 'Head' else k; md = np.median(col[ref], 0); f = np.clip((md / np.maximum(w, .05)) ** u['even'], .7, 1.45); f[green[sk]] = np.clip(f[green[sk]].mean(1, keepdims=True), .8, 1.2); col[sk] = tone(col[sk] * f, col[ref], u['target'], u['contrast']); o[which] = [col, sk, k, pos]
    a, b = o['Head'], o['Body']; z0 = 1.434; na = a[2] & (a[3][..., 2] < z0 + .030); nb = b[2] & (b[3][..., 2] > z0 - .030); ma = a[1] & (a[3][..., 2] < z0 + .07); mb = b[1] & (b[3][..., 2] > z0 - .07)

    for x, n_, m in ((a, na, ma), (b, nb, mb)):
        Y = x[3][m]; st = np.random.default_rng(0).permutation; ia, ib = np.flatnonzero(na.ravel()), np.flatnonzero(nb.ravel()); ia, ib = st(ia)[:20000], st(ib)[:20000]; mean = lambda P_, C_: (lambda d, i: C_[i].mean(1))(*cKDTree(P_).query(Y, k=200, workers=6)); A, B_ = mean(a[3].reshape(-1, 3)[ia], a[0].reshape(-1, 3)[ia]), mean(b[3].reshape(-1, 3)[ib], b[0].reshape(-1, 3)[ib]); goal = (A + B_) / 2; own_ = A if x is a else B_; fall = 1 - ss(.012, .065, np.abs(Y[:, 2] - z0)); x[0][m] *= np.clip(goal / own_, .6, 1.6) ** fall[:, None]
    h = a[1] & (a[3][..., 1] > -.004) & (a[3][..., 2] < 1.482); X = a[3][h]; bk = b[1] & (b[3][..., 2] > 1.36) & (b[3][..., 1] > -.03); Y = b[3][bk]; C_ = b[0][bk]; t_ = cKDTree(Y); d0, _ = t_.query(X, workers=6); far = (d0[:, None] * 1.0) ; _, i = t_.query(X - np.c_[0 * d0, 0 * d0, 1.6 * d0 + .006], workers=6); w_ = (ss(-.004, .014, X[:, 1]) * (1 - ss(1.462, 1.482, X[:, 2])))[:, None]; a[0][h] = a[0][h] * (1 - w_) + C_[i] * w_      # the nape: the back's own skin goes on under the hair
    return {k: v[0] for k, v in o.items()}
SKIN = {}
def run(which):
    S = dict(Body=2048, Head=1024)[which]; stem = dict(Body='m218', Head='m218_head')[which]; q = GEO[which]; R = raster.load(which); own = R['face'] >= 0; Z = np.load(P / f'work/repaint/paint_{which}.npz'); B = np.load(P / f'work/bake_{which}.npz'); col, cloth = Z['col'].astype(float), Z['cloth']; pos, nor, part = R['pos'].astype(float), R['nor'], R['part']; ao, cav = B['ao'].astype(float), B['cav'].astype(float); orm = np.zeros((N, N, 3)); rel = np.zeros((N, N)); mask = np.zeros((N, N)); is_ = lambda n: part == NAMES.index(n)
    raw = col.copy(); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); lum = raw @ L; hf = (lum / np.maximum(G(lum[tuple(near)], 5), .03) - 1).clip(-.4, .4); hf[~own] = 0
    sk = is_('skin') & ~cloth; em = np.zeros((N, N), bool)
    if which == 'Head': em = own & (g['eye'][q['tri']] == 1)[np.maximum(R['face'], 0)]; sk &= ~em
    if not SKIN: SKIN.update(skin())
    col[sk] = SKIN[which][sk]
    jobs = [('skin', sk)] + [(n, is_(n)) for n in ('hair', 'band', 'bracers', 'belt', 'mount', 'gem')] + [('cloth', is_('cloth') | cloth)]
    for n, m in jobs:
        if not (m & own).any(): continue
        t = T[n]
        if n != 'skin': col[m] = tone(col[m], col[m], t.get('target'), t['contrast'])
        col[m] *= ((1 - t['ao'] * (1 - ao[m])) * (1 - t['cav'] * (1 - cav[m])))[:, None]; orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .3 * hf[m], .1, 1), np.zeros(m.sum())]; rel[m] = t['relief']
    if which == 'Body':
        J_ = lambda n: q['v'][np.unique(q['f'][np.array(NAMES)[q['part']] == n])]
        m = is_('stick'); v = J_('stick'); c = v.mean(0); ax = np.linalg.svd(v - c, full_matrices=False)[2][0]; ax *= np.sign(ax[2]); h = ((v - c) @ ax).max(); a, b = c - ax * h, c + ax * h; cc, u = wood(pos[m], a, b, 21, (206, 190, 146), (128, 106, 66)); u /= 2 * h; ring = np.zeros(len(u)); [np.maximum(ring, np.exp(-((u - x) / .006) ** 2), out=ring) for x in (.10, .27, .47, .66, .85)]; cc = cc * (1 - .55 * ring)[:, None]; cc *= (1 - .35 * ss(.985, 1., u) - .35 * ss(.015, 0, u))[:, None]; col[m] = cc * (1 - .4 * (1 - ao[m]))[:, None]; orm[m] = [.22, .55, 0]
        m = is_('strap'); x = noise3(pos[m], 2.2, 31); col[m] = np.array([58, 44, 36]) / 255 * (1 + .28 * x)[:, None] * (1 - .5 * (1 - cav[m]))[:, None]; orm[m] = [.25, .60, 0]
        import gear; from shapes import Skin, tri; lace, lf = gear.all_(Skin(), True)['lace']; m = is_('sheath'); d = cKDTree(lace).query(B['p'][m])[0]; x = noise3(pos[m], 2.5, 41); c = np.array([34, 30, 30]) / 255 * (1 + .30 * x)[:, None]; t = ss(.0016, .0008, d)[:, None]; col[m] = (c * (1 - t) + np.array([186, 164, 126]) / 255 * (1 + .15 * x)[:, None] * t) * (1 - .5 * (1 - cav[m]))[:, None]; orm[m] = np.c_[np.where(t[:, 0] > .5, .12, .45), np.where(t[:, 0] > .5, .8, .42), 0 * d]
        m = is_('knife'); X = pos[m]; v = J_('knife'); c = v.mean(0); ax = np.linalg.svd(v - c, full_matrices=False)[2][0]; ax *= np.sign(ax[2]); u = (X - c) @ ax; u = (u - u.min()) / np.ptp(u); x = noise3(X, 1.6, 51); c = np.array([70, 48, 34]) / 255 * (1 + .3 * x)[:, None] * (1 - .35 * (np.sin(u * 75) > .55) * (u > .22))[:, None]; t = ((u < .2) | (u > .93))[:, None]; col[m] = np.where(t, np.array([150, 144, 134]) / 255 * (1 + .12 * x)[:, None], c) * (1 - .5 * (1 - cav[m]))[:, None]; orm[m] = np.where(t, [.7, .35, 0], [.25, .6, 0])
        m = is_('mount'); X = pos[m]; x = noise3(X, 2.0, 71); c = np.array([122, 30, 20]) / 255 * (1 + .22 * x)[:, None]; up = X[:, 2] > .9955; c[up] = np.array([104, 72, 46]) / 255 * (1 + .2 * x[up])[:, None]; col[m] = c * (.45 + .55 * ao[m] * cav[m])[:, None] * (1 + .35 * np.clip(nor[m][:, 2], 0, 1))[:, None]; orm[m] = [.6, .36, 0]
        m = is_('gem'); c = col[m]; v = nor[m]; hl = np.exp(-((v[:, 0] + .28) ** 2 + (v[:, 2] - .45) ** 2) / .02)[:, None] * .75; col[m] = c * (1 - hl) + np.array([.86, 1., .88]) * hl
    else:
        eyes(col, orm, R, em); rel[em] = 0; m = is_('stalks'); x = noise3(pos[m], 2.0, 61, (1, 1, .3)); col[m] = np.array([96, 66, 44]) / 255 * (1 + .35 * x)[:, None] * (1 - .4 * (1 - cav[m]))[:, None]; orm[m] = [.12, .8, 0]; leaves16(col, orm, R, g, q)
    # plants on the skin: their colour, the skin's own light and dark under them
    pc, pa, dk = plants.layer(R); t = T['plants']; pa = pa * sk; dk = dk * sk
    if which == 'Head': pa *= pos[..., 2] < 1.475
    md = np.median(col[sk] @ L); sh = (np.maximum(col @ L, .01) / md) ** t['shade']; sh = np.clip(sh, .35, 1.35)[..., None]; col = col * (1 - dk[..., None] * .96) + np.array([.085, .075, .07]) * sh * dk[..., None] * .96; col = col * (1 - pa[..., None] * .97) + pc * t['gain'] * sh * pa[..., None] * .97; orm[pa > .5] = [t['spec'], t['rough'], 0]
    if which == 'Body': mask = np.maximum(is_('cloth'), cloth).astype(float)
    # normals: the bake plus the painted grain
    n = B['n'].astype(float); z = np.zeros((N, N, 3)); z[..., 2] = 1; z[own] = raster.encode(nrm(n[own]), R, own); z[is_('twigs')] = [0, 0, 1]; z = z[tuple(near)]; hh = G(hf[tuple(near)] * (1 - pa), .8); z[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * rel[tuple(near)][..., None]; z = nrm(z)
    cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S):
        a = a[tuple(near)] if a.ndim == 3 else a[tuple(near)][..., None]; im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX)) if S < N else a[..., c] for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov) if im.shape[2] == 3 else (np.clip(im, 0, 1) * 255 + .5).astype('u1'); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if size < S else Image.NEAREST) for c in range(im.shape[2])]
        if len(ch) == 1: e = Image.new('L', (size, size), 0); ch = [ch[0], e, e, e]
        Image.merge('RGBA' if len(ch) == 4 else 'RGB', ch).save(OUT / f)
    save(np.clip(col, 0, 1), f'{stem}_basecolor.png'); save(z * .5 + .5, f'{stem}_normal.png'); save(orm, f'{stem}_orm.png', S // 2); np.savez(P / f'work/repaint/final_{which}.npz', col=col.astype('f4'), z=z.astype('f4'), orm=orm.astype('f4'), mask=mask.astype('f4'), plant=pa.astype('f4'))
    for x in np.unique(part[own]): m = part == x; c = col[m]; print(f'{which} {NAMES[x]:8s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
    if which == 'Body':
        save(G(mask, .6), 'm218_region_mask.png', 1024); m = own & (mask > .9); c = np.clip(col[m], 0, 1); lu = luminance(c); lo, hi = np.percentile(lu, [.5, 99.5]); med = np.median(lu); x = np.linspace(lo, hi, 16); t = T['tiers']; bins = np.round(np.clip((lu - lo) / (hi - lo), 0, 1) * 15).astype(int); cl = srgb_to_linear(c); o_ = np.stack([[np.median(cl[bins == b, j]) if (bins == b).sum() > 40 else np.nan for j in range(3)] for b in range(16)]); [np.copyto(o_[:, j], np.interp(np.arange(16), np.flatnonzero(np.isfinite(o_[:, j])), o_[np.isfinite(o_[:, j]), j])) for j in range(3)]; ramps = {}
        for v in ('m218_a', 'm218_b', 'm218_c'):
            mid = srgb_to_linear(np.array(t[v]) / 255.); r_ = np.maximum(x / med, 1e-3) ** t['g']; o = mid[None] * r_[:, None]; tp = np.clip((r_ - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - tp) + (o @ L)[:, None] * tp
            if v == 'm218_b': o = o_ * (mid / np.array([np.interp(med, x, o_[:, j]) for j in range(3)])) ** .85
            ramps[v] = [dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())]
        json.dump(dict(variants=['m218_a', 'm218_b', 'm218_c'], materials=[dict(base='M218', prefix='M218', mask='m218_region_mask.png', ramps=ramps)]), open(OUT / 'ramps.json', 'w')); print('RAMPS', round(float(lo), 4), round(float(med), 4), round(float(hi), 4))
if __name__ == '__main__': [run(w) for w in sys.argv[1:] or ('Head', 'Body')]
