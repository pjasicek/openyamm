"""Paint, step 4: compose.py [Head] [Body] -> work/maps/m214_*.png (body 2K), m214_head_*.png (1K), region masks and ramps.json. Settings in tune.json. Always starts from work/pt/paint_<set>.npz and the bake, never from an earlier result.
ORM: red = strength of the shine (openyamm_specular_mask), green = roughness, blue = 0. Only the eyeballs are laid by rule (round iris whatever the lids do); everything else is the painted picture. PT_MAPS, PT_TUNE: other files, to try things."""
import json, sys
import raster
from sets import *
from PIL import Image
from scipy import ndimage
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
MAPS = Path(os.environ.get('PT_MAPS', P / 'work/maps')); MAPS.mkdir(exist_ok=True); T = json.loads(Path(os.environ.get('PT_TUNE', P / 'scripts/pt/tune.json')).read_text()); N = 2048; G = ndimage.gaussian_filter; L = np.array([.2126, .7152, .0722]); VAR = ('m214_a', 'm214_b', 'm214_c')
REG = dict(cloth=('vest', 'trousers', 'pocket'), hair=('hair',), fur=('fur',), leather=('quiver', 'guardL', 'guardR', 'pouch', 'bow_wood', 'bow_wrap', 'cord'))
def noise3(p, mm, seed, sc=(1, 1, 1)): r = G(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p * np.array(sc) / (mm / 1000)).T % 64, order=1, mode='grid-wrap'), -1.3, 1.3)
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space, so chart borders stay invisible"""
    h = max(.005, sig / 4); lo = pos[m].min(0) - 4 * h; sh = np.ceil((pos[m].max(0) + 4 * h - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); bl = lambda w: G(np.bincount(np.ravel_multi_index(i, sh, mode='clip'), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(bl(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T; return np.stack([ndimage.map_coordinates(bl(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
def tone(c, target, contrast, md=None): md = np.maximum(np.median(c, 0) if md is None else md, .02); t = np.array(target) / 255; c = c * (t / md); lum = c @ L; mid = t @ L; return c * (np.clip(mid + contrast * (lum - mid), .004, 1.1) / np.maximum(lum, 1e-4))[:, None]
def fix_face(c, x, n, best, p):
    """lips darker and redder inside their outline; the painted white stubble at the hairline becomes shaved skin, else it looks like frost and stays white in every look"""
    F_ = T['face']; lp = g['lip4']; pt = np.vstack([lp, lp * [-1, 1, 1]]); ce = pt.mean(0); A = lambda q: np.arctan2(q[:, 2] - ce[2], q[:, 0]); o = np.argsort(A(pt)); r = np.interp(A(x), A(pt)[o], np.hypot(pt[o, 0], pt[o, 2] - ce[2]), period=2 * np.pi); d = np.hypot(x[:, 0], x[:, 2] - ce[2]) - r
    red = c[:, 0] / np.maximum(c[:, 1], .02); k = ss(.0022, -.0012, d) * (x[:, 1] < ce[1] + .022) * ss(1.38, 1.62, red); t = (k * F_['lips'])[:, None]; tg = np.array(F_['lip']) / 255; lu = c @ L; ref = np.median(lu[k > .7]) if (k > .7).sum() > 50 else tg @ L; c = c * (1 - t) + tg * (np.clip(lu / ref, .35, 1.6) ** 1.15)[:, None] * t
    ch = (c[:, 0] - c[:, 2]) / np.maximum(c[:, 0], .02); k = ss(.30, .20, ch) * ((x[:, 2] > EYE[2] + .028) | (x[:, 1] > EYE[1] + .045)); t = (k * F_['stubble'])[:, None]; md = np.array(F_['target']) / 255; lu = c @ L; return c * (1 - t) + md * (.84 + .25 * (lu / max(np.median(lu), .05) - 1.2))[:, None].clip(.6, .98) * t
def cloth(c, u, best, lining=.5):
    """painted light on cloth is cut to a soft shoulder and takes the cloth's own hue (else twill looks like satin, and white spill from the fur gives mint edges); what no picture saw is lining in the shade"""
    tg = np.array(u['target']) / 255; r = c @ L / (tg @ L); r2 = np.where(r > 1.25, 1.25 + .30 * (r - 1.25), r).clip(0, 1.55); sat = (c.max(1) - c.min(1)) / np.maximum(c.max(1), .02); s0 = np.median(sat); h = np.maximum(ss(1.05, 1.5, r), ss(.85, .55, sat / s0) * ss(.5, .9, r))[:, None] * .9; c = c * (r2 / np.maximum(r, 1e-3))[:, None]; c = c * (1 - h) + tg * r2[:, None] * h; return c * (1 - lining + lining * ss(.05, .30, best))[:, None]
def seat(x):
    """crotch and fold below the seat: the crease of the detailed mesh (normals up to 22 degrees off) and the painted shade there read as a stain by day"""
    return ss(.115, .075, np.abs(x[..., 0])) * ss(.785, .82, x[..., 2]) * ss(.975, .935, x[..., 2])
def fix_vest(c, x, n, best, p): return cloth(c, T['vest'], best, .35)
def fix_wool(c, x, n, best, p): return cloth(c, T['wool'], best, 0)
def eyes(col, orm, pos, em, lids):
    """round iris on every eyeball: green-grey with fibres, dark rim, pupil, one small light; off-white with a few veins, redder in the inner corner; the lid's shade on top; the wet edge of the lids"""
    rad = float(g['eyer']); E = T['eye']; w, ir, ring = (np.array(E[k]) / 255 for k in ('white', 'iris', 'ring')); ri, rp = .0061, .0025
    for x in (1, -1):
        c = EYE * [x, 1, 1]; aim = nrm(np.array([-.03 * x, -1, -.045])); e1 = nrm(np.cross(aim, [0, 0, 1.])); e2 = np.cross(e1, aim); m = em & (pos[..., 0] * x > 0); q = pos[m] - c; X, Z = q @ e1, q @ e2; r = np.hypot(X, Z); a = np.arctan2(Z, X); up = ss(-.0004, .0036, Z)
        fib = .84 + .12 * np.sin(a * 23 + 3 * np.sin(a * 5)) + .09 * np.sin(a * 41 + 1.3) + .32 * ss(rp, rp * 1.7, r) * (1 - ss(ri * .75, ri, r)); o = ir * fib[:, None] * (1 - .35 * up)[:, None]; t = (ss(.74 * ri, .97 * ri, r) * .85)[:, None]; o = o * (1 - t) + ring * t; vein = np.clip(noise3(pos[m], 1.1, 3, (1, 1, 3)), 0, 1) * ss(.007, .012, r); wh = w * (1 - .42 * up - .22 * ss(.008, .014, r))[:, None] * (1 - vein[:, None] * [.05, .2, .2]); inner = ss(.007, .013, -q[:, 0] * x)[:, None]; wh = wh * (1 - inner * [.05, .30, .32])
        t = ss(ri * .93, ri * 1.08, r)[:, None]; o = o * (1 - t) + wh * t; t = (1 - ss(rp * .85, rp * 1.12, r))[:, None]; o = o * (1 - t) + np.array([.03, .028, .028]) * t; h = np.exp(-((X + .36 * ri) ** 2 + (Z - .30 * ri) ** 2) / (.17 * ri) ** 2)[:, None] * E['light']; col[m] = o * (1 - h) + np.array([.92, .92, .94]) * h; orm[m] = [.6, .2, 0]; print('eye', x, 'texels', int(m.sum()), 'median distance to the ball mm', round(1000 * float(np.median(np.linalg.norm(q, axis=1) - rad)), 2))
        e = lids & (pos[..., 0] * x > 0); q = pos[e] - c; near = np.exp(-(np.maximum(np.linalg.norm(q, axis=1) - rad - .0005, 0) / .0007) ** 2) * (q[:, 1] < -.002) * ss(.0185, .0165, np.abs(q[:, 0])) * ss(.0105, .0085, np.abs(q[:, 2])); u_ = ss(-.0012, .0008, q[:, 2]); edge = np.array([.075, .055, .048]) * u_[:, None] + np.array([.44, .27, .235]) * (1 - u_)[:, None]; w_ = (near * (.50 + .34 * u_))[:, None]; col[e] = col[e] * (1 - w_) + edge * w_
def run(which):
    S = SIZE[which]; stem = dict(Body='m214', Head='m214_head')[which]; q = GEO[which]; R = raster.load(which); own = R['face'] >= 0; grp = np.where(own, q['grp'][np.maximum(R['face'], 0)], -1); Z = np.load(OUT / f'paint_{which}.npz'); B = np.load(OUT / f'bake_{which}.npz'); col = Z['col'].astype(float); pos, nor = R['pos'].astype(float), R['nor']; ao, cav = B['ao'].astype(float), B['cav'].astype(float); orm = np.zeros((N, N, 3)); rel = np.zeros((N, N)); is_ = lambda *n: np.isin(grp, [NAMES.index(x) for x in n if x in NAMES])
    if which == 'Body':                                    # one twill over the trousers: twill.py
        import twill
        m = is_('trousers'); w = wide3(col, m, m, pos, .0055); r_ = (col[m] @ L) / np.maximum(w @ L, .01); a_ = float(np.percentile(np.abs(r_ - 1), 68)); print('painted twill, sd', round(a_, 3)); col[m] = twill.lay(m, pos, w, noise3, min(.62 * a_, .12))
    near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); lum = col @ L; hf = (lum / np.maximum(G(lum[near], 5), .03) - 1).clip(-.4, .4); hf[~own] = 0; em = is_('eye')
    H_ = np.load(OUT / 'paint_Head.npz'); hg = raster.load('Head')['face']; hm = (hg >= 0) & (GEO['Head']['grp'][np.maximum(hg, 0)] == NAMES.index('face')) & (H_['best'] > .5); MD = np.median(H_['col'][hm], 0).astype(float)     # one middle tone for the skin of all parts, else every part gets its own brightness and the borders show
    for n, u in T.items():
        if 'groups' not in u: continue
        for p in [[x] for x in u['groups']] if n == 'skin' else [u['groups']]:
            m = is_(*p)
            if not m.any(): continue
            c = col[m]
            sk = n in ('face', 'skin'); md = MD if sk else np.median(c, 0)
            if 'even' in u:
                if sk: w = Z['wide'][m].astype(float); e = u['even'] + (.88 - u['even']) * ss(1.545, 1.49, pos[m][:, 2]) * ss(1.12, 1.22, pos[m][:, 2]); c = c * np.clip((md / np.maximum(w, .03)) ** e[:, None], .65, 1.5)
                else: lu = c @ L; k = np.zeros((N, N), bool); k[m] = (lu > .6 * np.median(lu)) & (lu < 1.35 * np.median(lu)) & (Z['best'][m] > .3); w = wide3(col, m, k, pos, .035); c = c * np.clip((md @ L / np.maximum(w @ L, .03)) ** u['even'], .6, 1.5)[:, None]
            c = tone(c, u['target'], u['contrast'], md if 'even' in u else None); extra = globals().get('fix_' + n); c = extra(c, pos[m], nor[m], Z['best'][m], p) if extra else c
            x_ = pos[m]; aw = u['ao'] * (1 - .85 * ss(1.10, 1.16, x_[:, 2]) * ss(1.50, 1.46, x_[:, 2]) * (1 if p[0] in ('armL', 'armR') else .70 + .30 * ss(.07, .10, np.abs(x_[:, 0])))) if n == 'skin' and p[0] in ('armL', 'armR', 'trunk') else u['ao']      # the shade of the hanging arm must not stay when she draws the bow
            col[m] = c * ((1 - aw * (1 - ao[m])) * (1 - u['cav'] * (1 - Z['plain'][m] * (n == 'skin')) * (1 - cav[m])))[:, None]; orm[m] = np.c_[np.full(m.sum(), u['spec']), np.clip(u['rough'] - .3 * hf[m], .1, 1), np.zeros(m.sum())]; rel[m] = u['relief'] * (1 - .92 * Z['plain'][m] if n == 'skin' else 1)
            if n == 'face' or (n == 'skin' and p[0] == 'trunk'):            # throat and pit of the neck: the pale specks of the paint go into the skin around them, the shade stays
                k_ = ss(1.41, 1.44, x_[:, 2]) * (x_[:, 1] < .0) if n == 'skin' else G((R['part'] == [str(x) for x in g['parts']].index('Neck')).astype('f4'), 3)[m] * ss(1.535, 1.515, x_[:, 2]); w_ = wide3(col, m, m, pos, .012); q_ = col[m]; up = (q_ @ L) / np.maximum(w_ @ L, .02); s_ = k_ * ss(1.0, 1.035, up); col[m] = q_ * (1 - s_[:, None]) + w_ * s_[:, None]; print('throat: texels evened', int((s_ > .5).sum()))
            if n == 'vest':                                # the inner side and the strip under the fur are lining: dark green, never black
                tg = np.array(u['target']) / 255; q_ = col[m]; f_ = q_ @ L / (tg @ L); k_ = ss(.86, .60, f_)[:, None]; col[m] = q_ * (1 - k_) + tg * (.74 + .10 * np.clip(f_ / .6, 0, 1))[:, None] * k_
            if n == 'wool':                                # crotch and the inner side of the thighs: a soft shade, no black patch
                tg = np.array(u['target']) / 255; q_ = col[m]; f_ = q_ @ L / (tg @ L); print('wool brightness p1 p5 p50', np.percentile(f_, [1, 5, 50]).round(2)); k_ = ss(.72, .45, f_)[:, None]; col[m] = q_ * (1 - k_) + tg * (.60 + .12 * np.clip(f_ / .5, 0, 1))[:, None] * k_
                k_ = seat(pos)[m]; w_ = wide3(col, m, m & (grp == NAMES.index('trousers')), pos, .010) @ L; col[m] *= (1 + k_ * (np.clip(.275 / np.maximum(w_, .05), .8, 1.7) - 1))[:, None]      # crotch and fold below the seat: the shade in the paint is lifted to the tone of the cloth around it, the twill stays
            if n == 'fur':                                 # the under side of the rolls: shaded fur, no brown or black line along the cloth
                tg = np.array(u['target']) / 255; q_ = col[m]; f_ = q_ @ L / (tg @ L); k_ = ss(.78, .50, f_)[:, None]; col[m] = q_ * (1 - k_) + tg * (.62 + .16 * np.clip(f_ / .6, 0, 1))[:, None] * k_
    if which == 'Head': eyes(col, orm, pos, em, is_('face')); rel[em] = 0
    n = B['n'].astype(float); z = np.zeros((N, N, 3)); z[..., 2] = 1; z[own] = raster.encode(nrm(n[own]), R, own); z[em] = [0, 0, 1]; pl_ = (.85 * Z['plain'] * (pos[..., 2] > 1.10))[..., None]; z = nrm(z * (1 - pl_) + np.array([0, 0, 1.]) * pl_); pl_ = (.88 * seat(pos) * is_('trousers'))[..., None]; z = nrm(z * (1 - pl_) + np.array([0, 0, 1.]) * pl_); z = z[near]; z[..., 2] = np.maximum(z[..., 2], .2); hh = G(hf[near], .8); d = np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * rel[near][..., None]; z[..., :2] += d; z = nrm(z); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S):
        a = a[near] if a.ndim == 3 else a[near][..., None]; im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX)) if S < N else a[..., c] for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if size < S else Image.NEAREST) for c in range(im.shape[2])]; Image.merge('RGBA' if len(ch) == 4 else 'RGB', ch).save(MAPS / f)
    mask = np.stack([is_(*REG[k]).astype('f4') for k in REG], -1); mask = np.stack([G(mask[..., j], .6) for j in range(4)], -1); save(np.clip(col, 0, 1), f'{stem}_basecolor.png'); save(z * .5 + .5, f'{stem}_normal.png'); save(orm, f'{stem}_orm.png', 1024); save(mask, f'{stem}_region_mask.png', 1024); np.savez(OUT / f'final_{which}.npz', col=col.astype('f4'), orm=orm.astype('f4'), grp=grp)
    for x in np.unique(grp[own]): m = grp == x; c = col[m]; print(f'{which} {NAMES[x]:10s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()} painted {(Z["best"][m] > .3).mean():.2f}')
def ramps():
    """16 steps over the brightness of each region. Look b is the painted colour itself (mean colour per brightness); a and c put the native colours in its place, with the same steps of brightness."""
    tiers = {v[-1]: [] for v in VAR}; t = T['tiers']
    for k in REG:
        c = np.concatenate([(lambda f: np.clip(f['col'][np.isin(f['grp'], [NAMES.index(x) for x in REG[k] if x in NAMES])], 0, 1))(np.load(OUT / f'final_{w}.npz')) for w in SETS_]); li = srgb_to_linear(c); lu = li @ L; lo, hi = np.percentile(lu, [.5, 99.5]); x = np.linspace(lo, hi, 16); med = np.median(lu); i = np.clip(np.round((lu - lo) / (hi - lo) * 15), 0, 15).astype(int); n = np.bincount(i, minlength=16); own_ = np.stack([np.bincount(i, li[:, j], 16) / np.maximum(n, 1) for j in range(3)], -1); own_ = np.where(n[:, None] > 50, own_, own_[n > 50][-1]); own_ *= (x / np.maximum(own_ @ L, 1e-5))[:, None]
        for v in VAR:
            if v == 'm214_b': o = own_
            else: r = np.maximum(x / med, 1e-3) ** t['g']; o = srgb_to_linear(np.array(t[k][v]) / 255.)[None] * r[:, None]; tp = np.clip((r - 1.5) / 5, 0, .30)[:, None]; o = o * (1 - tp) + (o @ L)[:, None] * tp
            tiers[v[-1]].append(dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist()))
        print('RAMP', k, 'brightness', round(float(lo), 4), round(float(med), 4), round(float(hi), 4))
    (MAPS / 'ramps.json').write_text(json.dumps(dict(tiers=tiers)))
if __name__ == '__main__':
    a = sys.argv[1:] or SETS_; [run(w) for w in a if w in SETS_]
    if 'ramps' in a or len(a) == 2: ramps()
