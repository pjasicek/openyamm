"""Paint, step 3: painted views (proj_<set>.npz of project.py), the sari's pattern (weave.py) and the metals -> work/maps/ (mfp_*.png body 2K, mfp_head_*.png 1K, ramps.json). Settings: paint.json. Always starts from the projections."""
import json, os, sys
from pathlib import Path
os.environ.setdefault('UVDIR', 'frozen')
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster, weave
from uvsets import *
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/paint.json').read_text()); G_ = np.load(D / 'rig.npz'); NAMES = [str(x) for x in G_['parts']]; L = np.array([.2126, .7152, .0722]); N = 2048; G = ndimage.gaussian_filter; rgb = lambda k: np.array(k) / 255
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
MAT = np.array([material(n) for n in NAMES]); FAM = np.array([fam(n) for n in NAMES]); LIN = np.array([islining(n) for n in NAMES]); SETS = dict(Head=('face', 'hair'), Body=('braid', 'blouse', 'skin', 'arml', 'armr'))
def noise3(p, mm, seed):
    """smooth noise in space, cells of mm millimetres (or three sizes), about -1..1"""
    r = G(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p / (np.asarray(mm) / 1000)).T % 64, order=1, mode='grid-wrap'), -1.3, 1.3)
def wide3(c, k, pos, sig):
    """mean colour round each texel of k in space, not in the picture: chart borders stay invisible"""
    lo = pos[k].min(0) - .03; h = .005; sh = np.ceil((pos[k].max(0) + .03 - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[k] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
def metal(l):
    """gold from its brightness: brown in the creases, pale at the top"""
    x = [0, .12, .36, .62, .85, 1]; r = np.array([[28, 15, 5], [98, 58, 16], [178, 116, 30], [226, 168, 58], [250, 214, 118], [255, 242, 190]]) / 255; return np.stack([np.interp(l, x, r[:, j]) for j in range(3)], -1)
def eyes(col, pos, part):
    """round iris whatever the mesh's rim does: dull white, fibres, soft dark limbal ring, pupil, one small light, shade of the lid, kohl at the rim"""
    E = T['eye']; H = np.load(D / 'head.npz')
    for s in 'LR':
        m = part == NAMES.index('Eye.' + s); v = H[f'Iris.{s}|v']; c = (v.min(0) + v.max(0)) / 2; W = H[f'White.{s}|v']; X = pos[m] - c; r = np.hypot(X[:, 0], X[:, 2]); a = np.arctan2(X[:, 2], X[:, 0]); ri = E['iris_mm'] / 1000; rp = E['pupil_mm'] / 1000
        fib = .86 + .10 * np.sin(a * 23 + 3 * np.sin(a * 5)) + .09 * np.sin(a * 41 + 1.3) + .30 * ss(rp, rp * 1.7, r) * (1 - ss(ri * .75, ri, r)); white, iris, ring = (rgb(E[x]) for x in ('white', 'iris', 'ring')); up = ss(-.0005, .0045, X[:, 2])
        q = iris[None] * fib[:, None] * (1 - .30 * up)[:, None]; t = (ss(.72 * ri, .95 * ri, r) * .85)[:, None]; q = q * (1 - t) + ring * t; w = white[None] * (1 - E['lid_shade'] * up - .28 * ss(.0085, .0140, np.abs(X[:, 0])))[:, None]; t = ss(ri * .90, ri * 1.12, r)[:, None]; q = q * (1 - t) + w * t; t = (1 - ss(rp * .82, rp * 1.12, r))[:, None]; q = q * (1 - t) + np.array([.035, .028, .025]) * t
        h = np.exp(-((X[:, 0] + .36 * ri) ** 2 + (X[:, 2] - .38 * ri) ** 2) / (.18 * ri) ** 2)[:, None] * E['light']; col[m] = q * (1 - h) + np.array([.86, .86, .88]) * h
def compose(which, stem, S):
    q = np.load(D / f'geo_{which}.npz'); R = raster.load(which, N); own = R['part'] >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, nor = R['part'][near], R['pos'][near], R['nor'][near]; lin = q['lin'][R['face']][near] | LIN[part]
    up = lambda f, m: np.asarray(Image.open(D / f).convert(m).resize((N, N), Image.LANCZOS), 'f4'); ao = up(f'{which}_ao.png', 'L') / 255; nb = up(f'{which}_normal.png', 'RGB') / 127.5 - 1; mat = MAT[part]; fa = FAM[part]; col = np.zeros((N, N, 3), 'f4'); orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); h = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4'); w = np.zeros((N, N), 'f4')
    for m_ in np.unique(MAT): col[mat == m_] = rgb(T['mats'].get(m_, {}).get('target', [120, 90, 70]))
    for s in SETS[which]:
        f = D / 'views' / f'proj_{s}.npz'
        if not f.exists(): print('no paint for', s); continue
        z = np.load(f); i = z['idx']; col.reshape(-1, 3)[i] = z['C']; w.reshape(-1)[i] = ss(.04, .22, z['best'])
    for i in sorted(set(part[own])):                       # what no view saw: colours of the nearest seen places of the same part, blended in
        if MAT[i] not in ('skin', 'hair', 'blouse') or LIN[i]: continue
        k = own & (part == i); a, b = k & (w > .8), k & (w < .999)
        if a.sum() < 200 or not b.any(): continue
        j = np.random.default_rng(1).permutation(np.flatnonzero(a.ravel()))[:150000]; d, n = cKDTree(pos.reshape(-1, 3)[j]).query(pos[b] + .0030 * np.random.default_rng(2).normal(size=(int(b.sum()), 3)), k=12, workers=6); c = col.reshape(-1, 3)[j[n]].mean(1); t = w[b][:, None]; col[b] = col[b] * t + c * (1 - t); print(which, NAMES[i], 'filled share', round(float((w[k] < .5).mean()), 3))
    col = col[near]; lum = col @ L; h = np.clip((G(lum, .8) - G(lum, 5)) * 5, -.5, .5); eps = np.unique(part[own])
    for m_ in np.unique(mat):
        m = (mat == m_) & ~lin; k = m & own
        if not k.any() or m_ in ('eye', 'lining', 'skirt', 'waistband', 'sash'): continue
        t = {**T['mats']['default'], **T['mats'].get(m_, {})}; c = col[m]
        if m_ in ('gold', 'bead', 'sandal'):
            n1, n2 = noise3(pos[m], 7, 5), noise3(pos[m], 1.6, 6); nz = nor[m][:, 2] * .5 + .5; sl = np.hypot(nb[m][:, 0], nb[m][:, 1])
            if m_ == 'gold': c = metal(np.clip(T['gold']['mid'] + .10 * (nz - .5) + .07 * n1 + .06 * n2 - .30 * (1 - ao[m]) - .22 * ss(.25, .8, sl), 0, 1))
            else: c = rgb(t['target'])[None] * np.clip(1 + .10 * n1 + .12 * n2 , .3, 1.4)[:, None]
            if m_ == 'bead':                                 # 66 pearls along the rope, by the way round the neck
                X = pos[m]; a_ = np.arctan2(X[:, 0], -(X[:, 1] + .035)); b_ = np.linspace(-np.pi, np.pi, 181); i_ = np.digitize(a_, b_) - 1; o_ = own[m]; cv = np.array([X[o_ & (i_ == q_)].mean(0) if (o_ & (i_ == q_)).any() else [np.nan] * 3 for q_ in range(180)]); ok = np.isfinite(cv[:, 0]); mid_ = (b_[1:] + b_[:-1]) / 2; cv = np.stack([np.interp(mid_, mid_[ok], cv[ok][:, q_]) for q_ in range(3)], 1); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cv, axis=0), axis=1))]; st = s_[-1] * 180 / 179 / 66; t_ = np.abs(np.mod(np.interp(a_, mid_, s_) / st, 1) - .5) * 2; print('pearls every mm', round(1000 * st, 1)); c *= (1 - .68 * ss(.62, .98, t_))[:, None]
            if m_ == 'gold' and which == 'Body':             # the coins are struck: a rim, a ring of dots, a boss
                j = fa[m] == 'Coins'; X = pos[m][j]; F_ = G_['f'][G_['part'][G_['f'][:, 0]] == NAMES.index('Coins')]; 
                from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
                _, wv = np.unique(G_['v'][F_].reshape(-1, 3).round(5), axis=0, return_inverse=True); wv = wv.reshape(-1, 3); lb = connected_components(coo_matrix((np.ones(6 * 0 + 2 * len(wv)), (np.r_[wv[:, 0], wv[:, 0]], np.r_[wv[:, 1], wv[:, 2]])), shape=(wv.max() + 1,) * 2), False)[1]; V_ = np.zeros((wv.max() + 1, 3)); V_[wv.ravel()] = G_['v'][F_].reshape(-1, 3); C_ = np.array([(V_[lb == i].min(0) + V_[lb == i].max(0)) / 2 for i in np.unique(lb)]); rr = np.median([np.ptp(V_[lb == i][:, 2]) / 2 for i in np.unique(lb)]); d_, i_ = cKDTree(C_).query(X); a_ = np.arctan2(X[:, 2] - C_[i_, 2], np.linalg.norm((X - C_[i_])[:, :2], axis=1) * np.sign((X - C_[i_])[:, :2] @ [1., .3])); r_ = d_ / rr; e = 1 - .45 * np.exp(-((r_ - .74) / .07) ** 2) + .22 * np.exp(-((r_ - .56) / .09) ** 2) * np.sign(np.sin(a_ * 10)) - .45 * np.exp(-((r_ - .34) / .06) ** 2) + .12 * (r_ < .26); c[j] *= e[:, None]; print('coins', len(C_), 'radius mm', round(1000 * rr, 1))
            h[m] = np.sqrt(np.clip(1 - t_ ** 2, .0, 1)) if m_ == 'bead' else .06 * n2
            if m_ == 'bead': nb[m] = [0, 0, 1]
        else:
            if t.get('even'): b = wide3(col, k, pos, t.get('even_m', .035)); md = np.median(col[k], 0); g = np.ones((N, N, 3), 'f4'); g[k] = np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7); col[m] *= g[near][m]; c = col[m]
            if 'target' in t:
                for x in np.unique(fa[m]): j = fa[m] == x; c[j] = c[j] * rgb(t['target']) / np.maximum(np.median(col[k & (fa == x) & (w > .5)] if (k & (fa == x) & (w > .5)).any() else col[k & (fa == x)], 0), .02)      # arms, legs, belly and face are one skin
            lu = c @ L; mid = np.median(lu); c = c * (np.clip(mid + t['contrast'] * (lu - mid), .006, 1) / np.maximum(lu, 1e-4))[:, None]; lu = c @ L; c = lu[:, None] + t['sat'] * (c - lu[:, None])
        col[m] = np.clip(c, 0, 1) * (1 - t['ao'] * (1 - ao[m]))[:, None]; orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .30 * h[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    k = (mat == 'skin') & own & ~lin & (pos[..., 2] > 1.27) & (pos[..., 2] < 1.37) & (pos[..., 1] < .02)
    if k.sum() > 500:                                      # base of the neck: the bars where the painting ran out under the necklace go into the tone round them
        t = (ss(1.275, 1.290, pos[k][:, 2]) * (1 - ss(1.338, 1.360, pos[k][:, 2])) * .92)[:, None]; col[k] = col[k] * (1 - t) + wide3(col, k, pos, .011) * t; h[k] *= 1 - t[:, 0]; nb[k, :2] *= 1 - t; print(which, 'neck base smoothed', int(k.sum()))
    if which == 'Body':
        k = np.isin(fa, ['Skirt', 'Waistband', 'Sash']) & own; t = {**T['mats']['default'], **T['mats']['sari']}; kinds = np.array([FAM[i] + ('.lining' if l else '') for i, l in zip(part[k], lin[k])]); base = fa[k]; NT = weave.skirt_net(P); j = base == 'Skirt'; fc = R['face'][near][k][j]; F_ = q['f'][fc]; A = q['v'][F_].astype(float); uz = np.empty((len(fc), 3, 2)); l_ = lin[k][j]; miss = []
        for side in ('outer', 'lining'):
            r = l_ == (side == 'lining'); dd, ii = cKDTree(NT[side][0]).query(A[r]); uz[r] = NT[side][1][ii]; miss.append(round(float(np.quantile(dd, .995)) * 1000, 2))
        X = pos[k][j]; e0, e1, e2 = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0], X - A[:, 0]; d00, d01, d11, d20, d21 = ((a * b).sum(1) for a, b in ((e0, e0), (e0, e1), (e1, e1), (e2, e0), (e2, e1))); den = np.maximum(d00 * d11 - d01 ** 2, 1e-20); b1, b2 = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den; SK = weave.folded(uz[:, 0] * (1 - b1 - b2)[:, None] + uz[:, 1] * b1[:, None] + uz[:, 2] * b2[:, None]); print('skirt vertices off the net mm', miss)
        c = weave.paint(pos[k], base, np.zeros((k.sum(), 3)), SK); th = np.zeros(k.sum())
        for n in ('Skirt', 'Waistband', 'Sash'):           # threads and uneven dye along the cloth's own coordinates
            j = base == n; x = SK if n == 'Skirt' else weave.at(n, pos[k][j]); v = x[:, 1] * (1 if n == 'Skirt' else .05 if n == 'Waistband' else .09); u = x[:, 0]; o = np.zeros(j.sum()); a, b = noise3(np.c_[u, v, o], (.75, 7, 9), 11), noise3(np.c_[u, v, o], (7, .75, 9), 12); th[j] = .5 * (a + b); c[j] *= (1 + t['thread'] * th[j] + t['dye'] * noise3(np.c_[u, v, o], 22, 13))[:, None]
        l = lin[k]; back = c @ L; c[l] = (.45 * c[l] + .55 * rgb(T['linings']['sari'])) * T['linings']['dark']; c = np.clip(c * np.array(t['gain']), 0, 1); c = weave.shaded(c, t['ao'] * (1 - np.maximum(ao[k], .3))); col[k] = c; orm[k] = np.c_[np.where(l, .03, t['spec']), np.clip(t['rough'] - .12 * th, .2, 1), np.zeros(k.sum())]; h[k] = th * .12; relief[k] = np.where(l, 0, t['relief'])
        m = np.isin(fa, ['Blouse']) & lin; bt = rgb(T['mats']['blouse']['target']); col[m] = (bt * T['linings']['blouse'] * (1 + .10 * noise3(pos[m], 1.2, 21))[:, None]) * (1 - .5 * (1 - ao[m]))[:, None]; orm[m] = [.03, .95, 0]
        sari = np.isin(fa, ['Skirt', 'Waistband', 'Sash']); col[~own] = col[near][~own]; orm[~own] = orm[near][~own]; sm = (col[own & sari & ~lin].mean(0) * 255).round().tolist(); (OUT / 'sari_mean.json').write_text(json.dumps(sm)); print('sari mean', sm)
        mask[..., 0] = G((fa == 'Blouse').astype('f4'), .6); kk = own & (mask[..., 0] > .9); cc = np.clip(col[kk], 0, 1); REG['blouse'] = (luminance(cc), cc)
    else:
        st = (fa == 'Pendant') & (np.hypot(pos[..., 0], pos[..., 2] - 1.5252) < .0054); e = noise3(pos[st], 2.2, 31); col[st] = rgb(T['stone'])[None] * (1 + .35 * e + 1.4 * np.exp(-((pos[st][:, 0] + .0016) ** 2 + (pos[st][:, 2] - 1.5272) ** 2) / .0012 ** 2))[:, None]; orm[st] = [.7, .2, 0]; relief[st] = 0
        e = np.char.startswith(fa.astype(str), 'Eye'); eyes(col, pos, part); orm[e] = [.5, .28, 0]; relief[e] = 0
    nb[lin] = [0, 0, 1]; bad = np.linalg.norm(nb, axis=2) < .5; nb[bad] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[np.char.startswith(fa.astype(str), 'Eye')] = [0, 0, 1]
    cov = coverage(q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1], S, S); keep = lambda a: a[near]
    def save(a, f, size=S): a = keep(a); im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png'); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); which == 'Body' and save(mask, f'{stem}_region_mask.png', 1024); print(which, 'mm per texel', round(float(np.median(np.linalg.norm(R['dx'][own], axis=1))) * 1000 * N / S, 2))
    for m_ in np.unique(mat):
        m = (mat == m_) & own & ~lin
        if m.any(): c = col[m]; mx = c.max(1); print(f'{which} {m_:9s} luma {(c @ L).mean():.3f} sd {(c @ L).std():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
REG = {}
if __name__ == '__main__':
    for a in (('Body', 'mfp', 2048), ('Head', 'mfp_head', 1024)):
        if os.environ.get('ONLY', a[0]) == a[0]: compose(*a)
    TI = ('mfp_a', 'mfp_b', 'mfp_c'); ramps = {v: {} for v in TI}; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
    for r, (lum, c) in REG.items():
        lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum); x = np.linspace(lo, hi, 16)
        for v in TI:
            t = T['regions'][r]; mid = srgb_to_linear(rgb(t[v])); rel = np.maximum(x / med, 1e-3) ** t['g']; o = mid[None] * rel[:, None]; top = np.clip((rel - 1.5) / 5, 0, .35)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist())
        print(r, 'range', round(float(lo), 4), round(float(hi), 4), {v: (enc(np.array([np.interp(med, x, np.array(ramps[v][r]['colors'])[:, j]) for j in range(3)])) * 255).round().tolist() for v in TI})
    if REG: json.dump(dict(variants=list(TI), materials=[dict(base='PeasantF3', prefix='PeasantF3', mask='mfp_region_mask.png', ramps={v: [ramps[v][r] for r in REG] for v in TI})]), open(OUT / 'ramps.json', 'w'))
