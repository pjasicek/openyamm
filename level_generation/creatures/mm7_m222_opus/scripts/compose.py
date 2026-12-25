"""Paint, step 4: compose.py [Head] [Body] -> work/maps/m222_*.png (body 2K), m222_head_*.png (1K), region masks and ramps_<set>.json. Settings in tune.json. Always starts from work/repaint/paint_<set>.npz and the bake.
ORM: red = strength of the shine (openyamm_specular_mask), green = roughness, blue = 0. The mail's rings, the eyes, the dark gaps of the belt and the black bands of greaves and shoes are laid by rule, the rest is the painted picture."""
import json, sys
from pathlib import Path
import os
import raster, rules
from sets import *
from PIL import Image
from scipy import ndimage
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
# M222_MAPS, M222_PAINT: other folders, only to try things
MAPS = Path(os.environ.get('M222_MAPS', OUT / 'maps')); MAPS.mkdir(exist_ok=True); PAINT = Path(os.environ.get('M222_PAINT', OUT / 'repaint')); T = json.loads((P / 'scripts/tune.json').read_text()); N = 2048; G = ndimage.gaussian_filter; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
JNT = lambda n: g['head'][J.index(n)]
def noise3(p, mm, seed, sc=(1, 1, 1)): r = G(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p * np.array(sc) / (mm / 1000)).T % 64, order=1, mode='grid-wrap'), -1.3, 1.3)
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space, so chart borders stay invisible"""
    h = max(.005, sig / 4); lo = pos[m].min(0) - 4 * h; sh = np.ceil((pos[m].max(0) + 4 * h - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); bl = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(bl(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T; return np.stack([ndimage.map_coordinates(bl(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
def tone(c, target, contrast): md = np.maximum(np.median(c, 0), .02); t = np.array(target) / 255; c = c * (t / md); lum = c @ L; mid = t @ L; return c * (np.clip(mid + contrast * (lum - mid), .004, 1) / np.maximum(lum, 1e-4))[:, None]
def eyes(col, orm, pos, em, lids):
    """a round iris on every eyeball whatever the lids do: dull white with a few veins, fibres, dark rim, pupil, one small light, the lid's shade on top"""
    import headgear; from shapes import Skin
    K = Skin(); c, rad = headgear.ball(K); E = T['eye']; w, ir, ring = (np.array(E[k]) / 255 for k in ('white', 'iris', 'ring')); ri, rp = headgear.IRIS, .0024
    for x in (1, -1):
        m = em & (pos[..., 0] * x > 0); q = pos[m] - c * [x, 1, 1]; X, Z = q[:, 0], q[:, 2] - headgear.GAZE; r = np.hypot(X, Z); a = np.arctan2(Z, X); up = ss(-.0012, .0030, Z)
        fib = .86 + .10 * np.sin(a * 23 + 3 * np.sin(a * 5)) + .08 * np.sin(a * 41 + 1.3) + .28 * ss(rp, rp * 1.7, r) * (1 - ss(ri * .75, ri, r)); o = ir * fib[:, None] * (1 - .38 * up)[:, None]; t = (ss(.74 * ri, .97 * ri, r) * .85)[:, None]; o = o * (1 - t) + ring * t; vein = np.clip(noise3(pos[m], 1.1, 3, (1, 1, 3)), 0, 1) * ss(.007, .012, r); wh = w * (1 - .45 * up - .25 * ss(.008, .014, r))[:, None] * (1 - vein[:, None] * [.05, .18, .18])
        t = ss(ri * .93, ri * 1.10, r)[:, None]; o = o * (1 - t) + wh * t; t = (1 - ss(rp * .85, rp * 1.12, r))[:, None]; o = o * (1 - t) + np.array([.03, .028, .028]) * t; h = np.exp(-((X + .36 * ri) ** 2 + (Z - .30 * ri) ** 2) / (.17 * ri) ** 2)[:, None] * E['light']; col[m] = o * (1 - h) + np.array([.90, .90, .92]) * h; orm[m] = [.6, .22, 0]; print('eye', x, 'seen texels', int(m.sum()))
        e = lids & (pos[..., 0] * x > 0); q = pos[e] - c * [x, 1, 1]; near = np.exp(-(np.maximum(np.linalg.norm(q, axis=1) - rad - .0004, 0) / .0009) ** 2) * (q[:, 1] < -.002) * ss(.0165, .0135, np.abs(q[:, 0])) * ss(.0105, .0085, np.abs(q[:, 2])); u_ = ss(-.0012, .0008, q[:, 2]); edge = np.array([.085, .062, .052]) * u_[:, None] + np.array([.42, .27, .235]) * (1 - u_)[:, None]; w_ = (near * (.55 + .40 * u_))[:, None]; col[e] = col[e] * (1 - w_) + edge * w_
def rings(u, v):
    """height 0..1 of woven rings; u along the row, v across, both in ring steps; odd rows are shifted by half a step and lean the other way. Also which part of the ring looks up."""
    best = np.zeros(len(u)); top = np.zeros(len(u)); r0 = np.floor(v)
    for dr in (-1, 0, 1):
        r = r0 + dr; s = (r % 2) * .5; k0 = np.round(u - s)
        for dk in (-1, 0, 1):
            x = u - s - k0 - dk; y = (v - r - .5) * .86; d = np.hypot(x, y); lean = np.where(r % 2 > 0, 1., -1.); prof = np.exp(-((d - .50) / .135) ** 2); h = prof * (.72 + .28 * np.clip(lean * x / .5, -1, 1)); b = h > best; best = np.where(b, h, best); top = np.where(b, y / .5, top)
    return best, top
def mail(pos, trunks):
    """ring coordinates: rows run round the trunk, round the sleeves and round the legs of the trunks"""
    SU, SV = .0112, .0092; x, y, z = pos.T; o = np.zeros((len(pos), 2)); n = round(2 * np.pi * .135 / SU); o[:, 0] = np.arctan2(x, -(y - .0)) / (2 * np.pi) * n; o[:, 1] = z / SV
    if not trunks:
        for s in 'LR':
            a, b = JNT(f'B_{s}_UpperArm'), JNT(f'B_{s}_Forearm'); ax = nrm(b - a); t = (pos - a) @ ax; q = pos - a - t[:, None] * ax; e1 = nrm(np.cross(ax, [0, 1., 0])); e2 = np.cross(ax, e1); m = (t > .030) & (np.linalg.norm(q, axis=1) < .11); k = round(2 * np.pi * .058 / SU); o[m] = np.c_[np.arctan2(q[m] @ e1, q[m] @ e2) / (2 * np.pi) * k, t[m] / SV]
    else:
        for s in (1, -1):
            a = JNT('B_L_Thigh') * [s, 1, 1]; m = (x * s > 0) & (z < a[2] - .035); k = round(2 * np.pi * .092 / SU); o[m, 0] = np.arctan2(x[m] - a[0], -(y[m] - a[1])) / (2 * np.pi) * k
    return o
def rim(col, orm, rel, R, own, is_, pos, raw):
    """the helmet: rust spots back to steel, a gold edge of 6 mm round the brim"""
    import headgear; from shapes import Skin
    m = is_('helmet'); c = headgear.C0(Skin()); B = np.load(OUT / 'bake_Head.npz'); X = pos[m]
    p = X - c; a = np.arctan2(p[:, 0], -p[:, 1]); w, _ = headgear.brim(a); q = np.hypot(p[:, 0], p[:, 1]) - headgear.dome_r(a) - w; lum = (col[m] @ L)[:, None]; tint = np.array([.99, 1.0, 1.04]); tint = tint / (tint @ L); s = col[m]; t = ss(-.0072, -.0056, q)[:, None]; gold = np.array(T['gold']['target']) / 255; k = np.clip(lum / np.median(lum), .65, 1.4); s = s * (1 - .55 * np.exp(-((q[:, None] + .0074) / .0010) ** 2)); col[m] = s * (1 - t) + gold * (.92 + .20 * noise3(X, 5, 21) + .10 * noise3(X, 1.6, 22))[:, None] * k ** .5 * t
def run(which):
    S = dict(Body=2048, Head=1024)[which]; stem = dict(Body='m222', Head='m222_head')[which]; q = GEO[which]; R = raster.load(which); part = R['part']; own = R['face'] >= 0; Z = np.load(PAINT / f'paint_{which}.npz'); B = np.load(OUT / f'bake_{which}.npz'); col = Z['col'].astype(float); pos, nor = R['pos'].astype(float), R['nor']; ao, cav, hit = B['ao'].astype(float), B['cav'].astype(float), B['ok']; orm = np.zeros((N, N, 3)); rel = np.zeros((N, N)); ring_h = np.zeros((N, N)); flat = np.zeros((N, N), bool); is_ = lambda *n: np.isin(part, [NAMES.index(x) for x in n])
    near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); lum = col @ L; hf = (lum / np.maximum(G(lum[near], 5), .03) - 1).clip(-.4, .4); hf[~own] = 0; em = own & (g['eye'][q['tri']] == 1)[np.maximum(R['face'], 0)]; raw = col.copy(); brow = np.zeros((N, N))
    for n, t in T.items():
        if 'parts' not in t: continue
        for p in ([t['parts']] if n not in ('skin',) else [[x] for x in t['parts']]):
            m = own & is_(*[x for x in p if x in NAMES]) & ~em
            if not m.any(): continue
            u = {**t, **t.get('head', {})} if p == ['head'] else t; c = col[m]
            if 'rag' in p:                                # painted skin on the band's cloth (its hem was moved): back to green
                r_ = part[m] == NAMES.index('rag'); k = np.zeros((N, N), bool); k[m] = r_ & (c[:, 1] < .97 * c[:, 0]); k = ndimage.binary_dilation(k, iterations=4) & own & is_('rag'); gd = own & is_('rag') & ~k; w = wide3(col, k, gd, pos, .012); print('rag: skin colour taken off', int(k.sum()), 'of', int((own & is_('rag')).sum())); lo_ = np.clip(ao[k], .5, 1)[:, None]; col[k] = w * (.9 + .1 * lo_) * (1 + .05 * noise3(pos[k], 1.3, 62))[:, None]; hf[k] *= .3; c = col[m]
            if n == 'skin':
                if p == ['arm_L']: sp = rules.spill(c, pos[m], ss); k = np.zeros((N, N), bool); k[m] = sp < .01; Q_ = np.zeros((N, N, 3)); Q_[m] = c; w = wide3(Q_, m, k, pos, .020); c = c * (1 - sp)[:, None] + w * (1 + .05 * noise3(pos[m], 1.6, 61))[:, None] * sp[:, None]; hf[m] *= 1 - sp; print('arm_L: green or torn shadow taken off', round(float(sp.mean()), 3))
                lu = c @ L; k = np.zeros((N, N), bool); k[m] = (lu > .55 * np.median(lu)) & (lu < 1.35 * np.median(lu)); w = wide3(col, m, k, pos, .035); md = np.median(c, 0); c = c * np.clip((md / np.maximum(w, .05)) ** u['even'], .75, 1.35)
                if p == ['head']: e = pos[m]; yy = (np.abs(np.abs(e[:, 0]) - .031) < .024) & (np.abs(e[:, 2] - g['V'][np.unique(g['F'][g['eye'] == 1])][:, 2].mean() - .0165) < .0095) & (e[:, 1] < -.05); brow[m] = yy * ss(.80, .55, lu / np.maximum(w @ L, .05))
            if p == ['head']:                             # under the jaw no picture sees the skin squarely: broad colour with a little of the painted grain
                e = pos[m]; ez = g['V'][np.unique(g['F'][g['eye'] == 1])][:, 2].mean(); j_ = ss(-.10, -.55, nor[m][:, 2]) * ss(ez - .070, ez - .082, e[:, 2]) * (e[:, 1] < .02); Q_ = np.zeros((N, N, 3)); Q_[m] = c; w = wide3(Q_, m, m, pos, .008); c = c + (w * (1 + .5 * hf[m][:, None]) - c) * (j_ * .9)[:, None]
            c = tone(c, u['target'], u['contrast'])
            if n == 'mail':
                low = G(lum[near], 9); tr = part[m] == NAMES.index('trunks'); c = np.zeros((m.sum(), 3)); h = np.zeros(m.sum()); r0 = (lum[near] / np.maximum(low, .02))[m]
                for k, s_, box in ((~tr, 'trunk', ((-.100, .100), (1.125, 1.255))), (tr, 'hips', ((-.100, .100), (.850, .965)))): c[k], h[k], new = rules.mail(pos[m][k], nor[m][k], r0[k], Z['best'][m][k], s_ == 'hips', t, rules.Swatch(s_, *box, PAINT)); print('mail', s_, 'from the swatch', round(float(new.mean()), 3))
                hf[m] = np.clip(h - 1, -.5, .6)
            col[m] = c * ((1 - u['ao'] * (1 - ao[m])) * (1 - u['cav'] * (1 - cav[m])))[:, None]; orm[m] = np.c_[np.full(m.sum(), u['spec']), np.clip(u['rough'] - .3 * hf[m], .1, 1), np.zeros(m.sum())]; rel[m] = u['relief']
            if n == 'mail': orm[m, 0] = .25 + .75 * ss(.7, 1.3, h); orm[m, 1] = .55 - .27 * ss(.7, 1.4, h)
            if n in ('helmet', 'belt', 'wrap', 'tasset'):
                a = getattr(rules, n)(pos[m], nor[m], t, *([noise3] if n != 'belt' else [])); col[m] = a[0] * (1 - .5 * u['ao'] * (1 - ao[m]))[:, None]; ring_h[m] = a[1] * t['height']; hf[m] = 0; flat |= m
                if n == 'belt': orm[m] = np.c_[.05 + .95 * a[2], .85 - .55 * a[2], 0 * a[2]]
                if n == 'tasset': orm[m] = np.c_[.30 + .45 * a[2], np.clip(.54 - .18 * a[2], .1, 1), 0 * a[2]]
                if n == 'wrap': orm[m] = np.c_[.20 + .55 * a[1], .60 - .20 * a[1], 0 * a[1]]
    # rules: gaps of the belt, black bands, the helmet's gold edge, gold rims against steel
    if which == 'Body':
        rules.ankle(col, orm, pos, lambda *n: own & is_(*n))
        extra = sys.modules[__name__].__dict__.get('bands'); extra and extra(col, orm, rel, R, own, is_, pos, raw)
        mask = [is_('collar', 'sash', 'rag').astype(float)]
    else:
        extra = sys.modules[__name__].__dict__.get('rim'); extra and extra(col, orm, rel, R, own, is_, pos, raw); eyes(col, orm, pos, em, own & is_('head') & ~em); rel[em] = 0; mask = [np.maximum(is_('hair').astype(float), brow)]
        rules.behind(col, hf, pos, nor, Z['best'], lambda *n: own & is_(*n) & ~em, wide3, noise3, g['V'][np.unique(g['F'][g['eye'] == 1])][:, 2].mean(), T['hair'])
        z0 = pos[..., 2]; h = is_('hair'); root = .30 * ss(1.500, 1.545, z0); col[h] *= (1 - root[h])[:, None]
    n = np.where(flat[..., None], nor, B['n'].astype(float)); z = np.zeros((N, N, 3)); z[..., 2] = 1; z[own] = raster.encode(nrm(n[own]), R, own); z[em] = [0, 0, 1]; z = z[near]; z[..., 2] = np.maximum(z[..., 2], .2); hh = G(hf[near], .8); d = np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * rel[near][..., None]; hm = G(ring_h[near], .6); d += np.stack([-ndimage.sobel(hm, 1), ndimage.sobel(hm, 0)], -1) / 8 * 1.5; z[..., :2] += d; z = nrm(z)
    cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S):
        a = a[near] if a.ndim == 3 else a[near][..., None]; im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX)) if S < N else a[..., c] for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov) if im.shape[2] == 3 else (np.clip(im, 0, 1) * 255 + .5).astype('u1'); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if size < S else Image.NEAREST) for c in range(im.shape[2])]
        if len(ch) == 1: e = Image.new('L', (size, size), 0); ch = [ch[0], e, e, e]
        Image.merge('RGBA' if len(ch) == 4 else 'RGB', ch).save(MAPS / f)
    save(np.clip(col, 0, 1), f'{stem}_basecolor.png'); save(z * .5 + .5, f'{stem}_normal.png'); save(orm, f'{stem}_orm.png', S // 2 if which == 'Body' else S); np.savez(PAINT / f'final_{which}.npz', col=col.astype('f4'), z=z.astype('f4'), orm=orm.astype('f4'), mask=mask[0].astype('f4'))
    for x in np.unique(part[own]): m = part == x; c = col[m]; print(f'{which} {NAMES[x]:9s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
    save(G(mask[0], .6), f'{stem}_region_mask.png', 1024 if which == 'Body' else 1024); key = 'cloth' if which == 'Body' else 'hair'; m = own & (mask[0] > .9) & (is_('hair') if which == 'Head' else own); c = np.clip(col[m], 0, 1); lu = luminance(c); lo, hi = np.percentile(lu, [.5, 99.5]); out = (nor[m] * nrm((pos[m] - [0, .015, 0]) * [1, 1, 0])).sum(1) > 0 if key == 'hair' else np.ones(len(lu), bool); med = np.median(lu[out]); x = np.linspace(lo, hi, 16); t = T['tiers']; ramps = {}
    for v in ('m222_a', 'm222_b', 'm222_c'):
        mid = srgb_to_linear(np.array(t[key][v]) / 255.); r_ = np.maximum(x / med, 1e-3) ** t['g']; o = mid[None] * r_[:, None]; tp = np.clip((r_ - 1.5) / 6, 0, .30)[:, None]; o = o * (1 - tp) + (o @ L)[:, None] * tp
        if key == 'hair': o = o * np.array([1., 1., 1.]) ** 0 * np.where(r_[:, None] < 1, np.array([1.08, .98, .86]) ** (1 - r_[:, None]), 1)      # darker strands are warmer
        ramps[v] = [dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())]
    json.dump(dict(variants=['m222_a', 'm222_b', 'm222_c'], materials=[dict(base='M222' if which == 'Body' else 'M222Head', prefix='M222' if which == 'Body' else 'M222Head', mask=f'{stem}_region_mask.png', ramps=ramps)]), open(MAPS / f'ramps_{which}.json', 'w')); print('RAMPS', key, round(float(lo), 4), round(float(med), 4), round(float(hi), 4))
if __name__ == '__main__': [run(w) for w in sys.argv[1:] or ('Head', 'Body')]
