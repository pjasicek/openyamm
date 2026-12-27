"""Paint, step 3: painted views (proj_<set>.npz of project.py), gold, stones and red leather from the relief -> work/maps/ (bar1_*.png body 2K, bar1_head_*.png 1K, masks, ramps.json). Settings: paint.json. Always starts from the projections.
Region masks: R plate steel, G scales and fur, B leather, A stones; the ramps are read off the native palettes (palette pairs of the three tiers: work/tmp/pal.py -> scripts/tiers.json)."""
import json, os, sys
from pathlib import Path
os.environ.setdefault('UVDIR', 'frozen')
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
from uvsets import *
from paint import paint
import suit as SU
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear, write_mask
OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/paint.json').read_text()); G_ = np.load(D / 'rig.npz'); NAMES = [str(x) for x in G_['parts']]; L = np.array([.2126, .7152, .0722]); N = 2048; G = ndimage.gaussian_filter; rgb = lambda k: np.array(k) / 255
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
MAT = np.array([material(n) for n in NAMES]); FAM = np.array([fam(n) for n in NAMES]); LIN = np.array([islining(n) for n in NAMES]); SETS = dict(Head=('face', 'hair'), Body=('body', 'armour', 'flapf', 'flapb', 'glovel', 'glover', 'boot'))
def noise3(p, mm, seed):
    """smooth noise in space, cells of mm millimetres (or three sizes), about -1..1"""
    r = G(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p / (np.asarray(mm) / 1000)).T % 64, order=1, mode='grid-wrap'), -1.3, 1.3)
def wide3(c, k, pos, sig):
    """mean colour round each texel of k in space, not in the picture: chart borders stay invisible"""
    lo = pos[k].min(0) - .03; h = .005; sh = np.ceil((pos[k].max(0) + .03 - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[k] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
def metal(l):
    """gold from its brightness: brown in the creases, pale at the top"""
    x = [0, .12, .36, .62, .85, 1]; r = np.array([[30, 14, 4], [92, 52, 12], [162, 94, 10], [208, 134, 12], [238, 174, 32], [255, 216, 88]]) / 255; return np.stack([np.interp(l, x, r[:, j]) for j in range(3)], -1)
def eyes(col, pos, part):
    """round iris whatever the mesh's rim does: dull white, fibres, soft dark limbal ring, pupil, one small light, shade of the lid"""
    E = T['eye']; H = np.load(D / 'suit.npz')
    for s in 'LR':
        m = part == NAMES.index('Eye.' + s); v = H[f'Iris.{s}|v']; c = (v.min(0) + v.max(0)) / 2; X = pos[m] - c; r = np.hypot(X[:, 0], X[:, 2]); a = np.arctan2(X[:, 2], X[:, 0]); ri = E['iris_mm'] / 1000; rp = E['pupil_mm'] / 1000
        fib = .86 + .10 * np.sin(a * 23 + 3 * np.sin(a * 5)) + .09 * np.sin(a * 41 + 1.3) + .30 * ss(rp, rp * 1.7, r) * (1 - ss(ri * .75, ri, r)); white, iris, ring = (rgb(E[x]) for x in ('white', 'iris', 'ring')); up = ss(-.0005, .0045, X[:, 2])
        q = iris[None] * fib[:, None] * (1 - .30 * up)[:, None]; t = (ss(.72 * ri, .95 * ri, r) * .85)[:, None]; q = q * (1 - t) + ring * t; w = white[None] * (1 - E['lid_shade'] * up - .28 * ss(.0085, .0140, np.abs(X[:, 0])))[:, None]; t = ss(ri * .90, ri * 1.12, r)[:, None]; q = q * (1 - t) + w * t; t = (1 - ss(rp * .82, rp * 1.12, r))[:, None]; q = q * (1 - t) + np.array([.035, .028, .025]) * t
        h = np.exp(-((X[:, 0] + .36 * ri) ** 2 + (X[:, 2] - .38 * ri) ** 2) / (.18 * ri) ** 2)[:, None] * E['light']; col[m] = q * (1 - h) + np.array([.86, .86, .88]) * h
def compose(which, stem, S):
    q = np.load(D / f'geo_{which}.npz'); R = raster.load(which, N); own = R['part'] >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, nor = R['part'][near], R['pos'][near], R['nor'][near]; lin = LIN[part]
    up = lambda f, m: np.asarray(Image.open(D / f).convert(m).resize((N, N), Image.LANCZOS), 'f4'); ao = up(f'{which}_ao.png', 'L') / 255; nb = up(f'{which}_normal.png', 'RGB') / 127.5 - 1; mat = MAT[part].copy(); fa = FAM[part]; col = np.zeros((N, N, 3), 'f4'); orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); h = np.zeros((N, N), 'f4'); w = np.zeros((N, N), 'f4')
    # what the preview cuts inside a part: gold rims, belt stones, skin between the laces, sole, dark cloth. Soft shares, 0..1
    base = np.full((len(NAMES), 3), .5); f = paint(NAMES); X = pos[own].astype(float); i = part[own]; ident = f(X, i, np.tile([.31, .31, .31], (len(X), 1)).astype(float)); flat = np.array([.31] * 3); cut = {}
    for n, c_, fams in (('gold', (.86, .66, .20), ('Cuirass', 'Pad')), ('stone', (.55, .30, .32), ('Belt',)), ('skin', G_['col'][NAMES.index('Body')], ('Boot',)), ('sole', (.05, .035, .03), ('Boot',)), ('brief', (.16, .22, .32), ('Body',))):
        d_ = np.array(c_, float) - flat; s_ = np.clip(((ident - flat) @ d_) / (d_ @ d_), 0, 1) * (np.linalg.norm(ident - flat - np.clip(((ident - flat) @ d_) / (d_ @ d_), 0, 1)[:, None] * d_, axis=1) < .12) * np.isin(FAM[i], fams); a = np.zeros((N, N), 'f4'); a[own] = s_; cut[n] = a[near]
    cut['gold'][:] = np.maximum(cut['gold'], 0); cut['plate'] = np.zeros((N, N), 'f4')
    if which == 'Body':                                    # the pointed plate below the fur, inside the line of the relief (suit.boot_relief)
        for s_ in 'LR':
            m = part == NAMES.index('Boot.' + s_); k_ = SU.BTS[s_]; v = pos[m].astype(float); d_ = v - k_.org(v[:, 2]); ln = np.abs(np.arctan2(d_ @ k_.sd, d_ @ k_.fw)); lap = np.interp(ln, [0, .30, .62, .80], [.340, .346, .392, .412]); cut['plate'][m] = ss(.0016, .0030, v[:, 2] - lap) * (ln < .80)
    for m_ in np.unique(MAT): col[mat == m_] = rgb(T['mats'].get(m_, {}).get('target', [120, 90, 70]))
    for s in SETS[which]:
        p_ = D / 'views' / f'proj_{s}.npz'
        if not p_.exists(): print('no paint for', s); continue
        z = np.load(p_); i = z['idx']; col.reshape(-1, 3)[i] = z['C']; w.reshape(-1)[i] = ss(.04, .22, z['best'])
    if which == 'Body':                                    # the right boot takes the left one's paint, mirrored
        for a_ in ('Boot', 'Fur'):
            l_, r_ = own & (part == NAMES.index(a_ + '.L')) & (w > .5), own & (part == NAMES.index(a_ + '.R'))
            if l_.sum() > 200: d, i = cKDTree(pos[l_]).query(pos[r_] * [-1, 1, 1], k=3, workers=6); col[r_] = col[l_][i[:, 0]]; w[r_] = 1 - ss(.004, .012, d[:, 0]); print(a_, 'mirrored, mm away', round(float(np.median(d[:, 0])) * 1000, 2))
    if which == 'Body':                                    # skin that took paint of the pieces in front of it (blue scales, steel, dark outlines) counts as unseen
        k = own & (part == NAMES.index('Body')) & (w > .02); g_ = np.stack([G(np.where(k, col[..., j], 0), 1.2) for j in range(3)], -1) / np.maximum(G(k.astype('f4'), 1.2), .05)[..., None]; lu_ = g_ @ L; md = np.median(lu_[k]); bad_ = k & (((g_[..., 0] - g_[..., 2]) / np.maximum(g_.max(-1), .02) < .40) | (lu_ < .50 * md)); bad_ = ndimage.binary_dilation(ndimage.binary_opening(bad_, iterations=1), iterations=7) & k; w[bad_] = 0; print('skin repainted, share', round(float(bad_.sum() / k.sum()), 3))
    for i in sorted(set(part[own])):                       # what no view saw: colours of the nearest seen places of the same part, blended in
        if MAT[i] not in T['mats'] or LIN[i]: continue
        like = np.flatnonzero((MAT == MAT[i]) & ~LIN & (FAM == FAM[i])) if FAM[i] in ('FlapF', 'FlapB', 'Fur', 'Hair', 'Locks') else [i]
        if FAM[i] in ('Hair', 'Locks'): like = np.flatnonzero(MAT == 'hair')
        k = own & (part == i); a, b = own & np.isin(part, like) & (w > .8), k & (w < .999)
        if MAT[i] == 'skin': a &= cut['brief'] < .02
        if a.sum() < 200 or not b.any(): print('not filled', NAMES[i], int(a.sum())); continue
        j = np.random.default_rng(1).permutation(np.flatnonzero(a.ravel()))[:150000]; d, n = cKDTree(pos.reshape(-1, 3)[j]).query(pos[b] + .0030 * np.random.default_rng(2).normal(size=(int(b.sum()), 3)), k=6 if MAT[i] != 'skin' else 12, workers=6); c = col.reshape(-1, 3)[j[n]]; c = c.mean(1) if MAT[i] == 'skin' else c[:, 0]; t = w[b][:, None]; col[b] = col[b] * t + c * (1 - t); print(which, NAMES[i], 'filled share', round(float((w[k] < .5).mean()), 3))
    col = col[near]; lum = col @ L; h = np.clip((G(lum, .8) - G(lum, 5)) * 5, -.5, .5); nz = nor[..., 2] * .5 + .5; sl = np.hypot(nb[..., 0], nb[..., 1])
    def gold(m, hint=None):
        n1, n2 = noise3(pos[m], 9, 5), noise3(pos[m], 1.8, 6); l = T['gold']['mid'] + T['gold']['amp'] * (.22 * (nz[m] - .5) + .08 * n1 + .06 * n2 - .34 * (1 - ao[m]) - .26 * ss(.22, .8, sl[m]))
        return metal(np.clip(l if hint is None else l + .5 * hint, 0, 1))
    def stone(m, c): n1 = noise3(pos[m], 5, 9); up_ = nb[m][:, 1] * .5 + nor[m][:, 2] * .35; return rgb(c)[None] * np.clip(.80 + .16 * n1 + 1.1 * up_ - .4 * (1 - ao[m]), .25, 2.4)[:, None]
    for m_ in ('skin', 'hair', 'leather', 'steel', 'scale', 'fur'):
        m = (mat == m_) & ~lin; k = m & own
        if not k.any(): continue
        for x in np.unique(fa[k]):                         # a small steel band no view painted: light and dark patches of its own
            j = m & (fa == x)
            if m_ == 'steel' and (w[j & own] > .5).mean() < .05: l = .50 + .30 * noise3(pos[j], 16, 31) + .10 * noise3(pos[j], 3, 32) + .25 * (nz[j] - .5) - .3 * ss(.25, .8, sl[j]); col[j] = np.stack([np.interp(l, [0, .35, .6, .85, 1], np.array(q_) / 255) for q_ in ([22, 52, 104, 184, 230], [48, 96, 152, 216, 244], [82, 140, 190, 236, 252])], -1); w[j] = 1; print('own steel', x)
        t = {**T['mats']['default'], **T['mats'][m_]}; ref = k & (w > .5) & (cut['gold'] < .05) & (cut['skin'] < .05) & (cut['sole'] < .05) & (cut['brief'] < .05)
        if t.get('even'): b = wide3(col, k, pos, t.get('even_m', .035)); md = np.median(col[ref], 0); g = np.ones((N, N, 3), 'f4'); g[k] = np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7); col[m] *= g[near][m]
        for grp in ([['Head'], ['Body']] if m_ == 'skin' else [['Hair', 'Locks']] if m_ == 'hair' else [[x] for x in np.unique(fa[m])]):      # every piece to its target: head and body are one skin
            j = m & np.isin(fa, grp); r = ref & j
            if not j.any(): continue
            md = np.median(col[r if r.sum() > 100 else (k & j)], 0); col[j] = col[j] * rgb(t['target']) / np.maximum(md, .02)
        if t.get('detail'): l_ = col @ L; col[m] = np.clip(col[m] * (1 + t['detail'] * (l_ - G(l_, 2.5))[m] / np.maximum(l_[m], .08))[:, None], 0, 1)      # pores and freckles a little stronger
        if m_ == 'skin' and which == 'Head': col[m] = np.clip(col[m] * T['head_gain'], 0, 1)
        c = col[m]; lu = c @ L; mid = np.median(col[ref if ref.any() else k] @ L); c = c * (np.clip(mid + t['contrast'] * (lu - mid), .010, 1) / np.maximum(lu, 1e-4))[:, None]; lu = c @ L; c = lu[:, None] + t['sat'] * (c - lu[:, None]); a_ = t['ao'] * (1 - (np.maximum(ao[m], .6) if m_ == 'scale' else ao[m]))      # the inner side of the back piece shows between the legs
        if m_ == 'skin':                                   # folds go red-brown, not grey; what looks up is lit warm, as on the sprite
            z_ = pos[m][:, 2]; a_ = a_ * (1 - .75 * ss(.60, .66, z_) * (1 - ss(.99, 1.03, z_)) * (which == 'Body'))      # the shade of a hanging piece must not stay on the thigh when the piece moves
            f_ = t['form'] * (.13 * ss(.5, 1., nz[m]) - .16 * ss(.5, .05, nz[m])) * (1 if which == 'Body' else .5); g_ = np.clip(1 - a_ + f_, .2, 1.4)[:, None]; c = np.clip(c, 0, 1) * g_ ** np.array([.80, 1.05, 1.30])
        elif m_ == 'fur': c = np.clip(c, 0, 1) * np.clip(1 - 1.0 * a_ + .20 * (nz[m] - .5), .2, 1.3)[:, None]
        else: c = np.clip(c, 0, 1) * (1 - a_)[:, None]
        col[m] = np.clip(c, 0, 1)
        if m_ == 'leather' and which == 'Body':            # the shoe is dull leather: the painted highlight of the toe cap goes, little gloss
            b_ = m & (fa == 'Boot'); tt = ss(.125, .085, pos[b_][:, 2]) * (1 - ss(.1, .5, cut['skin'][b_])); k_ = own & b_; wd = np.ones((N, N, 3), 'f4'); wd[k_] = wide3(col, k_, pos, .010); bl = wd[near][b_] @ L; md = np.median(bl[tt > .9]); q_ = np.minimum((md / np.maximum(bl, .01)) ** 1.0, 1.); print('toe: luma of the bright places', round(float(np.percentile(bl[tt > .9], 98) / md), 2), 'times the middle'); col[b_] *= (1 - tt + tt * q_ * T['toe']['dark'])[:, None]
        orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .30 * h[m], .12, 1), np.zeros(m.sum())]; relief[m] = t['relief']
        if m_ == 'leather' and which == 'Body': f_ = ss(.125, .085, pos[b_][:, 2])[:, None]; orm[b_] = orm[b_] * (1 - f_) + np.array([T['toe']['spec'], T['toe']['rough'], 0]) * f_
    if which == 'Body':
        j = own & (cut['skin'] > .01); r = own & (mat == 'skin') & (pos[..., 2] < .50); md = np.median(col[r], 0) if r.any() else rgb(T['mats']['skin']['target']); a = cut['skin'][..., None]; boot_skin = md * (1 + .06 * noise3(pos.reshape(-1, 3), 4, 3).reshape(N, N))[..., None] * (1 - .5 * (1 - ao))[..., None]; col = col * (1 - a) + boot_skin * a; orm = orm * (1 - a) + np.array([.22, .58, 0]) * a
        a = cut['sole'][..., None]; col = col * (1 - a) + rgb(T['sole']) * (1 + .25 * noise3(pos.reshape(-1, 3), 3, 4).reshape(N, N))[..., None] * a
        a = cut['brief'][..., None]; col = col * (1 - a) + rgb(T['brief']) * ((1 + .18 * noise3(pos.reshape(-1, 3), (1, 6, 1), 7).reshape(N, N)) * (1 - .5 * (1 - ao)))[..., None] * a; orm = orm * (1 - a) + np.array([.08, .85, 0]) * a
    gd = (mat == 'gold') & ~lin; a = np.maximum(gd, cut['gold']); m = a > .003
    if m.any(): hint = np.clip((G(lum, .8) - G(lum, 12))[m] * 2, -.25, .25) * (~gd[m]); c = gold(m, hint); t = a[m][:, None]; col[m] = col[m] * (1 - t) + c * t; orm[m] = orm[m] * (1 - t) + np.array([.40, .36, 0]) * t; relief[gd] = .6
    st = np.maximum((mat == 'stone') & ~lin, cut['stone']); m = st > .003
    if m.any(): c = stone(m, T['stone']); t = st[m][:, None]; col[m] = col[m] * (1 - t) + c * t; orm[m] = orm[m] * (1 - t) + np.array([.75, .22, 0]) * t; relief[(mat == 'stone')] = 0
    m = cut['plate'] > .003
    if m.any(): t = cut['plate'][m][:, None]; e = (ss(.3812, .3826, pos[m][:, 2]) * .9)[:, None]; g_ = (1 + .10 * noise3(pos[m], 14, 51) + .06 * noise3(pos[m], 2, 52) + .30 * (nz[m] - .5) - .35 * (1 - ao[m]))[:, None]; c = (rgb(T['plate']) * (1 - e) + rgb(T['plate_rim']) * e) * np.clip(g_, .4, 1.4); col[m] = col[m] * (1 - t) + c * t; orm[m] = orm[m] * (1 - t) + np.array([.30, .48, 0]) * t; st = np.maximum(st, cut['plate']); print('plate texels left, right', [int((own & (part == NAMES.index(x)) & (cut['plate'] > .5)).sum()) for x in ('Boot.L', 'Boot.R')])
    m = (mat == 'turquoise') & ~lin
    if m.any(): col[m] = stone(m, T['turquoise']); orm[m] = [.7, .22, 0]
    m = (mat == 'red') & ~lin
    if m.any(): n1, n2, n3 = noise3(pos[m], 26, 41), noise3(pos[m], 2.2, 42), noise3(pos[m], (1.2, 1.2, 60), 43); l = 1 + .16 * n1 + .13 * n2 + .12 * n3 + .5 * (nz[m] - .5) - .5 * (1 - ao[m]); c = rgb(T['red'])[None] * np.clip(l, .25, 1.6)[:, None]; e = ss(.55, 1.0, n1 * .5 + n2 * .6)[:, None] * .35; col[m] = c * (1 - e) + np.array([.74, .30, .17]) * e; orm[m] = np.c_[np.full(m.sum(), .35), np.clip(.5 - .12 * n2, .2, 1), 0 * n1]; relief[m] = 1.; h[m] = .10 * n2
    if which == 'Head': e = np.char.startswith(fa.astype(str), 'Eye'); eyes(col, pos, part); orm[e] = [.5, .28, 0]; relief[e] = 0
    lc = {'Glove': 'leather', 'Boot': 'leather', 'Hair': 'hair', 'Belt': 'gold', 'HipStrap': 'red', 'Cuirass': 'steel', 'FlapF': 'scale', 'FlapB': 'scale', 'Fur': 'fur'}; m = lin
    if m.any(): b_ = np.array([rgb(T['mats'][lc[x]]['target'] if lc.get(x) in T['mats'] else T['red'] if lc.get(x) == 'red' else [150, 100, 30]) if x in lc else rgb([60, 50, 45]) for x in FAM]); col[m] = b_[part[m]] * (.50 * (1 + .10 * noise3(pos[m], 2, 21)) * (1 - .4 * (1 - ao[m])))[:, None]; orm[m] = [.03, .95, 0]; nb[m] = [0, 0, 1]; relief[m] = 0
    bad = np.linalg.norm(nb, axis=2) < .5; nb[bad] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[np.char.startswith(fa.astype(str), 'Eye')] = [0, 0, 1]
    cov = coverage(q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1], S, S); keep = lambda a: a[near]
    def save(a, f, size=S): a = keep(a); im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(3)], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); Image.merge('RGB', [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS) for c in range(3)]).save(OUT / f)
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png'); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512)
    inv = (1 - np.maximum.reduce([cut['gold'], cut['skin'], cut['sole'], cut['brief'], cut['plate']])); lk = np.array([lc.get(x) if l else m_ for x, l, m_ in zip(FAM, LIN, MAT)], object)[part]; reg = [(lk == 'steel') * inv, (lk == 'scale') | (lk == 'fur'), (lk == 'leather') * inv, st]; reg = [keep(G(r.astype('f4'), .5)) for r in reg]; write_mask(reg, OUT / f'{stem}_region_mask.png', 1024 if S == 2048 else 512); lum_ = luminance(np.clip(keep(col), 0, 1))
    for n, r in zip(('steel', 'soft', 'leather', 'stone'), reg):
        k = (r > .9) & own
        if k.sum() > 30: REG[which, n] = lum_[k]
    print(which, 'mask cover', [round(float(r.mean()), 3) for r in reg], 'mm per texel', {x: round(float(np.median(np.linalg.norm(R['dx'][own & (mat == x)], axis=1))) * 1000 * N / S, 2) for x in np.unique(mat[own])})
    for m_ in np.unique(mat):
        for x in (['Head', 'Body'] if m_ == 'skin' else [None]):
            m = (mat == m_) & own & ~lin & (inv > .9) & ((fa == x) if x else True)
            if m.any(): c = col[m]; mx = c.max(1); print(f'{which} {m_:9s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
REG = {}
if __name__ == '__main__':
    for a in (('Body', 'bar1', 2048), ('Head', 'bar1_head', 1024)): compose(*a)
    TI = json.loads((P / 'scripts/tiers.json').read_text()); VN = ('bar1_a', 'bar1_b', 'bar1_c'); mats = []
    for which, name, stem in (('Body', 'Barbarian', 'bar1'), ('Head', 'BarbarianHead', 'bar1_head')):
        R_ = {v: [] for v in VN}
        for n in ('steel', 'soft', 'leather', 'stone'):
            lum = REG.get((which, n)); lum = lum if lum is not None else REG.get(('Body', n)); lo, hi = np.percentile(lum, [.3, 99.7]); x = np.linspace(lo, hi, 16); K = TI['soft' if n == 'soft' else n]; lx = np.array(K['lum']); g = K.get('gain', dict(a=1., b=1., c=1.))
            # luminance of the paint -> the native palette at the same luminance (in screen values, as the palette is spaced)
            enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
            for v in VN: c = np.array(K[v[-1]]) / 255; o = np.stack([np.interp(enc(x) * 255, lx, c[:, j]) for j in range(3)], -1); R_[v].append(dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip((lambda li: (li @ L)[:, None] + T['tier_sat'][v[-1]] * (li - (li @ L)[:, None]))(srgb_to_linear(o) * g[v[-1]]), 0, 1), 6).tolist()))
            print(which, n, 'range', round(float(lo), 4), round(float(hi), 4))
        mats.append(dict(base=name, prefix=name, mask=f'{stem}_region_mask.png', ramps=R_))
    json.dump(dict(variants=list(VN), materials=mats), open(OUT / 'ramps.json', 'w'))
