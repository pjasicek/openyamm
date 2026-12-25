"""Paint, step 4: compose.py -> work/maps/ (m460_*.png body 2K, m460_head_*.png 1K, m460_head_glow.png, ramps.json). Settings in tune.json. Always starts from work/repaint/paint_<set>.npz, never from an
earlier result. Only the hair changes with the tier (sprites); its base is a middle brown so that black, red-brown and blond keep the strands. Eyes: yellow light, no iris."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster, face
from scipy.spatial import cKDTree
from ramps import ramp
from weave import weave
P = Path(__file__).resolve().parents[1]; W_, FZ = raster.W_, raster.FZ; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance
Image.MAX_IMAGE_PIXELS = None; OUT = W_ / 'maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); rig = np.load(FZ / 'rig_0.npz'); names = [str(x) for x in rig['parts']]; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); N = 2048; G = ndimage.gaussian_filter
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space and not in the picture: chart borders stay invisible"""
    lo = np.minimum(pos[m].min(0), pos[k].min(0)) - .03; h = .005; sh = np.ceil((np.maximum(pos[m].max(0), pos[k].max(0)) + .03 - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
def near(X, Ps, Cs, sig):
    st = max(1, len(Ps) // 4000); Ps, Cs = Ps[::st], Cs[::st]; o = np.zeros_like(X); dm = np.zeros(len(X))
    for a in range(0, len(X), 4000): e = ((X[a:a + 4000, None] - Ps[None]) ** 2).sum(2); dm[a:a + 4000] = np.sqrt(e.min(1)); w = np.exp(-(e - e.min(1, keepdims=True)) / (2 * sig ** 2)); o[a:a + 4000] = w @ Cs / w.sum(1)[:, None]
    return o, dm
def raw(p, f, seed): r = np.random.default_rng(seed).random((48, 48, 48), dtype='f4'); return ndimage.map_coordinates(r, (p * f % 48).T, order=3, mode='grid-wrap', prefilter=False)      # smooth 3D noise round .5, f = cells per metre (per axis)
def noise(p, f, seed): return np.clip(raw(p, f, seed) * 1.7 - .35, 0, 1)
TONE = np.array(T['skin']['target']) / 255; D = {}
def eyes(col, glow, pos, part):
    """the whole ball between the lids is one yellow light, deeper to its rim and a little under the upper lid"""
    E = T['eye']
    for s in 'LR':
        m = part == names.index('Eye.' + s)
        if not m.any(): continue                      # both eyes share the right one's piece
        m = part == names.index('Eye.' + s); X = pos[m]; c = (X.min(0) + X.max(0)) / 2; hw = np.maximum((X.max(0) - X.min(0)) / 2, 1e-4); r = np.hypot((X[:, 0] - c[0]) / hw[0], (X[:, 2] - c[2]) / hw[2] * .9); t = ss(.35, 1.05, r)[:, None]; up = ss(.1, 1., (X[:, 2] - c[2]) / hw[2])[:, None] * E['lid_shade']; core, rim = np.array(E['core']) / 255, np.array(E['rim']) / 255
        col[m] = (core * (1 - t) + rim * t) * (1 - up); glow[m] = ((1 - .55 * t) * (1 - up))[:, 0]; print('eye', s, 'width mm', round(hw[0] * 2000, 1), 'height mm', round(hw[2] * 2000, 1), 'texels', int(m.sum()))
def round_line(pos, pn, lin, own, col, ao, was):
    """The skin's triangles inside the armhole are lining; their saw-toothed edge becomes an even line round the arm: the share of lining within 22 mm decides per texel, new skin and new lining take the colours beside them."""
    q = np.load(W_ / 'geo_Body_0.npz'); v, f = q['v'], q['f']; c = v[f].mean(1); k = (np.array(names)[q['part']] == 'Skin') & (np.abs(c[:, 0]) > .10) & (c[:, 2] > 1.05) & (c[:, 2] < 1.53); ar = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) * k; g = np.random.default_rng(5); j = g.choice(len(f), 120000, p=ar / ar.sum()); b = g.dirichlet([1, 1, 1], len(j)); X = (v[f[j]] * b[..., None]).sum(1); I = q['lin'][j].astype(float)
    z = (pn == 'Skin') & (np.abs(pos[..., 0]) > .10) & (pos[..., 2] > 1.05) & (pos[..., 2] < 1.53); d, i = cKDTree(X).query(pos[z], 220, workers=6); w = np.exp(-(d / .022) ** 2); s = (w * I[i]).sum(1) / np.maximum(w.sum(1), 1e-9); new = np.zeros_like(lin); new[z] = s > .5; a, b_ = z & lin & ~new, z & ~lin & new; so, lo = z & own & ~lin & (ao > .35), z & own & lin
    for m, src in ((a, so), (b_, lo)):
        if m.any(): dd, i = cKDTree(pos[src]).query(pos[m], 24, workers=6); w = 1 / (dd + .002) ** 2; col[m] = (col[src][i] * w[..., None]).sum(1) / w.sum(1)[:, None]
    ao[a] = np.maximum(ao[a], .7); was |= a; lin = lin & ~a | b_; print('armhole line: to skin', int(a.sum()), 'to lining', int(b_.sum()), 'texels'); return lin
for which in ('Body', 'Head'):
    q = np.load(W_ / f'geo_{which}.npz'); R = raster.load(which, N); part, pos = R['part'], R['pos']; own = part >= 0; nr = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos = part[nr], pos[nr]; z = np.load(W_ / f'repaint/paint_{which}.npz'); col, h, mat, lin = z['col'].copy(), z['h'], z['mat'][nr], z['lin'][nr]; mn = [str(x) for x in np.load(W_ / f'{which}_mat.npz')['names']]; ao = np.asarray(Image.open(W_ / f'{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; pn = np.array(names)[part]; f1 = W_ / f'geo_{which}_first.npz'; was = own & np.load(f1)['lin'][R['face']] & ~lin if f1.exists() else np.zeros_like(own); ao[was] = np.maximum(ao[was], .75)      # skin that was baked as lining (fix_frozen.py)
    if which == 'Body': l0 = lin; lin = round_line(pos, pn, lin, own, col, ao, was); mat = np.where(l0 & ~lin, mn.index('skin'), mat)
    mat = np.where(lin, mn.index('lining'), mat)
    orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4'); glow = np.zeros((N, N), 'f4'); hc = np.zeros((N, N), 'f4'); sk = mn.index('face' if which == 'Head' else 'skin')
    for s in (('Skin',) if which == 'Head' else ('Skin', 'Hand.L', 'Hand.R', 'Foot.L', 'Foot.R')):      # broad patches of another tone are evened out, pores, creases, blush and spots stay; then the middle tone goes to the one target of all bare skin
        m = (pn == s) & (mat == sk); lum = col @ L; k = m & own & (lum > .55 * np.median(lum[m & own])); b = wide3(col, m, k, pos, .010 if s[:4] in ('Hand', 'Foot') else .020); md = np.median(col[k], 0); col[m] *= np.clip((md / np.maximum(b, .03)) ** T['skin']['even'], .6, 1.7); k = k & (pos[..., 1] < -.075) & (pos[..., 2] > 1.57) & (pos[..., 2] < 1.725) if which == 'Head' else k; g = TONE * (.97 if s[:4] == 'Foot' else 1) / np.median(col[k], 0); col[m] *= g; print(which, s, 'median before', (md * 255).round(), 'gain', g.round(2))
    for i, n in enumerate(mn):
        m = mat == i
        if not (m & own).any() or n in ('eye', 'iris'): continue
        t = {**T['mats']['default'], **T['mats'].get(n, {})}; w = m & own
        if t.get('even'): b = wide3(col, m, w, pos, .025); md = np.median(col[w], 0); col[m] *= np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7)      # sheen painted into every view is evened out in space
        c = col[m]; c = c * (np.array(t['target']) / 255 / np.maximum(np.median(col[w], 0), .02)) if 'target' in t else c; lum = c @ L; mid = np.median(lum); c = c * (np.clip(mid + t['contrast'] * (lum - mid), 0, 1) * t['gain'] / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); col[m] = c * (1 - t['ao'] * (1 - ao[m]))[:, None]; orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
        if n == 'robe':                                    # the gold thread shines a little more than the cloth, and the skirt gets lighter and more golden towards the hem
            c = col[m]; au = ss(.02, .16, c[:, 1] - c[:, 2] - .25 * c[:, 0] + .10) * ss(.18, .38, c @ L); orm[m] = np.c_[t['spec'] + .22 * au, np.clip(orm[m][:, 1] - .16 * au, .3, 1), 0 * au]; u = ss(.80, .08, pos[m][:, 2]) * (pn[m] == 'Skirt') * T['hem_gold']; col[m] = c * (1 + u[:, None] * np.array([1., .95, .55]))
            K = T['weave']; p = pos[m]; sk_ = pn[m] == 'Skirt'; o_ = (sk_ | np.char.startswith(pn[m], 'Top')) & ~lin[m]; H, G_ = np.zeros(len(p)), np.ones(len(p)); H[o_], G_[o_] = weave(p[o_], R['nor'][nr][m][o_], K); c = col[m]; C_ = lambda k: np.array(K[k]) / 255
            b = wide3(col, m, w, pos, .016); fl = (b @ L) / np.maximum(np.median(b @ L), 1e-3); fl = np.clip(fl, .40, 1.5)[:, None] ** K['fold']; y = p[:, 2]      # b: folds and shade without the thread
            share = np.where(sk_, K['top'] + (K['hem'] - K['top']) * ss(.80, .06, y), K['vest']); a = np.where(sk_, K['cover_top'] + (1 - K['cover_top']) * ss(.80, .45, y), K['cover_vest']) * o_      # share of gold strokes, and how much the weave covers the cloth
            lt = (ss(.17, .07, np.abs(p[:, 0])) * ss(.62, .46, y) * ss(.12, .26, y) * (p[:, 1] < 0) * sk_ * K['light'])[:, None]; g = ss(-.10, .10, share - G_)[:, None]; h_ = ss(.10, .75, H)[:, None]      # lt: softer and lighter below the front cloth
            th = ((C_('red') * (1 - lt) + C_('rose') * lt) * (1 - g) + (C_('gold') * (1 - .35 * lt) + C_('rose') * .45 * lt) * g) * (.62 + .70 * ((G_ * 7.31) % 1))[:, None]; n_ = C_('dark') * (1 - h_) + th * h_; col[m] = c * (1 - a[:, None]) + n_ * fl * a[:, None]
            g = g[:, 0] * h_[:, 0] * a; hc[m] = a * (H - .5); orm[m] = np.c_[orm[m][:, 0] + K['shine'] * g, np.clip(orm[m][:, 1] - K['shine'] * g, .3, 1), 0 * a]
    if which == 'Body':                                    # cuffs: pale gold with one white light along the arm, as the sprite's
        for s, k_ in (('L', 1), ('R', -1)):
            m = pn == 'Cuff.' + s; n_ = R['nor'][nr][m]; d_ = np.array([.35 * k_, -.85, .40]); lt = ss(.80, .985, n_ @ (d_ / np.linalg.norm(d_)))[:, None]; c = col[m]; c = c * (np.array(T['cuff']['target']) / 255 / np.maximum(np.median(col[m & own], 0), .02)); col[m] = np.clip(c * (1 - .60 * lt) + np.array(T['cuff']['light']) / 255 * .60 * lt, 0, 1); orm[m] = [.60, .38, 0]
    if which == 'Body':                                    # the cloth under every stone has the stone's own colour: a far level may drop the stone
        from scipy.spatial import cKDTree; st = own & (pn == 'Stones'); uq = own & (pn != 'Stones') & (pos[..., 1] < 0) & np.isin(pn, ('Band', 'Tab')); d_, j_ = cKDTree(pos[st][:, [0, 2]]).query(pos[uq][:, [0, 2]]); k_ = d_ < .0012; w_ = np.zeros_like(uq); w_[uq] = k_; col[w_] = col[st][j_[k_]]; orm[w_] = orm[st][j_[k_]]; relief[w_] = 0; under = w_; print('texels under stones', int(k_.sum()))
    if which == 'Head':
        e = np.char.startswith(pn, 'Eye'); eyes(col, glow, pos, part); orm[e] = [.35, .30, 0]; relief[e] = 0; no = (pn == 'Skin') & (mat == mn.index('sole')); col[no] = np.minimum(col[no], np.array([.085, .040, .032])); d = ndimage.distance_transform_edt(~(no & own)); r = ss(7, 1, d) * (pn == 'Skin'); orm[..., 0] *= 1 - .85 * r; orm[..., 1] = orm[..., 1] * (1 - r) + .95 * r; col *= (1 - .35 * r * ~no)[..., None]
        hm = mat == mn.index('hair'); mask[..., 0] = G(hm.astype('f4'), .6) * ~e; m = own & hm; lum = col @ L; k_ = m.astype('f4'); lo = G(lum * k_, 9) / np.maximum(G(k_, 9), 1e-3); col[hm] *= (np.clip((lum / np.maximum(lo, .01)) ** T['hair_strands'], .45, 2.1) * np.clip((np.median(lum[m]) / np.maximum(lo, .01)) ** .35, .6, 1.6))[hm][:, None];      # single strands must survive the 1K set and the tier ramp
        hair = luminance(np.clip(col[m], 0, 1))
        FC = face.paint(col, orm, mask, relief, pos, pn == 'Skin', np.char.startswith(pn, 'Brow'), own, ao, hair, T, noise, G)
        FH = face.fronthair(col, h, pos, hm, own, hair, T, noise)
        m = (mat == sk); m[m] = cKDTree(D['neck'][0]).query(pos[m], distance_upper_bound=.080, workers=6)[0] < .080; b0, d0 = near(pos[m], *D['neck'], .012); w = m & own & (pos[..., 2] < D['neck'][0][:, 2].max() + .05); a0, _ = near(pos[m], pos[w], col[w], .012); f = (1 - ss(.005, .075, d0))[:, None]; col[m] *= np.clip(b0 / np.maximum(a0, .03), .6, 1.6) ** f; print('neck line: head to body tone', np.median((b0 / np.maximum(a0, .03))[d0 < .01], 0).round(3))      # the two sets meet in one tone
    else: hd = rig['v'][rig['f'][(np.array(names)[rig['part'][rig['f'][:, 0]]] == 'Skin') & (rig['mat'] == [str(x) for x in rig['mats']].index('face'))]].reshape(-1, 3); w = own & (mat == sk) & (pn == 'Skin'); X, C = pos[w], col[w]; from scipy.spatial import cKDTree; k = cKDTree(hd).query(X)[0] < .020; assert k.sum() > 300, 'no neck line'; D['neck'] = (X[k], C[k])
    nb = np.asarray(Image.open(W_ / f'{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; nb[lin | was] = [0, 0, 1]; bad = np.linalg.norm(nb, axis=2) < .5; nb[bad] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; hh = G(hc, .8); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * T['weave']['relief']; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Body': nb[under] = [0, 0, 1]; face.chest(col, nb, pos, (pn == 'Skin') & (mat == sk), own)
    if which == 'Body': import armhole; armhole.shade(col, nb, pos, (pn == 'Skin') & (mat == sk), (pn == 'Skin') & (mat == mn.index('lining')), own)
    if which == 'Head': nb[np.char.startswith(pn, 'Eye')] = [0, 0, 1]; k = (1 - T['face']['flat'] * FC['hollow'])[:, None] * (1 - .8 * FC['cover'])[:, None]; v = nb[FC['F']]; v[:, :2] *= k; nb[FC['F']] = v / np.linalg.norm(v, axis=1)[:, None]
    stem, S = ('m460', 2048) if which == 'Body' else ('m460_head', 1024); print(which, 'empty normals', int((bad & own).sum())); cov = coverage(q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)      # per channel: Pillow would multiply a mask by its empty alpha
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', 1024); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512)
    if which == 'Head': save(mask, 'm460_head_region_mask.png', 1024); save(np.repeat(glow[..., None], 3, 2), 'm460_head_glow.png', 1024)
    np.savez(W_ / f'repaint/graded_{which}.npz', col=(np.clip(col, 0, 1) * 255).astype('u1'))
    for i, n in enumerate(mn):
        m = (mat == i) & own
        if m.any(): c = col[m]; mx = c.max(1); print(f'{which} {n:9s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
V = ('m460_a', 'm460_b', 'm460_c'); json.dump(dict(variants=list(V), materials=[dict(base='M460Head', prefix='M460Head', mask='m460_head_region_mask.png', ramps={v: [ramp(hair, T['hair'][v])] for v in V})]), open(OUT / 'ramps.json', 'w')); print('hair brightness of the base, p10 p50 p90', np.percentile(hair, [10, 50, 90]).round(4))
