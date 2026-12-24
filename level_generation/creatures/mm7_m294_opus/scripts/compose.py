"""Step 6: runtime maps from the projected paint, the own paint, the bakes and the exact panel fields of the tunic: compose.py [Body|Head] -> work/maps/ (m294_*.png body 2K, m294_head_*.png 1K, ramps.json, glow mask of the eyes).
Settings in paint.json. Never works on an earlier result. Purple and black of the tunic come from the pattern fields (suit.py), the paint gives only light, dark and grain: so the dye mask is exact."""
import json, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'claude_shared'), str(P / 'scripts')]
from gutter_fill import coverage, pad
from region_variants import luminance, write_mask
from region_names import MATS
import suit as SU
from hair import band, C as HC
Image.MAX_IMAGE_PIXELS = None; OUTFIT = os.environ.get('OUTFIT') == '1'; OUT = P / (os.environ.get('MAPS_OUT') or ('work/outfit/maps' if OUTFIT else 'work/maps')); OUT.mkdir(parents=True, exist_ok=True); g = np.load(P / 'work/final.npz'); L = np.array([.2126, .7152, .0722]); T = json.loads((P / 'scripts/paint.json').read_text()); N = 2048; gf = ndimage.gaussian_filter
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); lin = lambda s: np.where(np.asarray(s) <= .04045, np.asarray(s) / 12.92, ((np.asarray(s) + .055) / 1.055) ** 2.4)
def load(p, cov, mode='RGB'):
    a = np.asarray(Image.open(p).convert(mode)); k = a.shape[0]; c = cov if k == N else np.asarray(Image.fromarray(cov).resize((k, k), Image.NEAREST)); a = pad(a, c); return np.asarray(Image.fromarray(a).resize((N, N), Image.LANCZOS), 'f4') / 255
def save(a, n, cov, size): im = Image.fromarray(pad((np.clip(a, 0, 1) * 255 + .5).astype('u1'), cov)); (im if size == N else im.resize((size, size), Image.LANCZOS)).save(OUT / n)
def black(p):
    """how far a point of the tunic lies inside a black piece (m, positive inside), and the distance to a panel seam"""
    out, seam = [], []
    for q in np.array_split(p.astype(float), max(1, len(p) // 60000)):
        w = SU.armshare(q); d = SU.panels(q, w); b = np.where(w > .5, -9, d + .0022); x, z = q[:, 0], q[:, 2]
        for k, sg in (('L', 1), ('R', -1)):
            i = np.flatnonzero((w > .5) & (x * sg > 0))
            if len(i): A = SU.ARM[k]; s, a, _ = A.local(q[i]); c = SU.sleeve_lines(s, a * sg, A); b[i] = np.maximum(.0019 - c, s - (A.Lw - .034) + .001)
        nk = SU.NECK_Z + (q[:, 1] + .06) * .22 - z; col = (w < .5) & (z > 1.36) & (np.abs(x) < .09); b = np.where(col, np.maximum(b, .030 - nk), b); c = col & (q[:, 1] < -.03) & (nk < .085); b = np.where(c, np.maximum(b, .012 - np.abs(x)), b); out.append(b); seam.append(np.where(w < .5, np.abs(d), 9))
    return np.concatenate(out), np.concatenate(seam)
def tunic(col, own, pn, pos, see):
    """hue from the pattern, light and dark from the paint; where the paint has the other material (its line lies a hair beside the seam) the tone of the same material nearby"""
    m = own & np.isin(pn, ('Trunk', 'Sleeve')); b, seam = black(pos[m]); dark = np.zeros(own.shape, 'f4'); dark[m] = ss(-.0006, .0006, b); lum = calm(col @ L, m, pos, see); pur = (col[..., 0] + col[..., 2]) / 2 / np.maximum(col[..., 1], .02) > 1.35; T_ = T['tunic']; out = {}
    for n, want, is_ in (('purple', dark < .5, pur), ('black', dark >= .5, ~pur)):
        k = m & want & ndimage.binary_erosion(is_ | ~own, iterations=1); med = np.median(lum[k]); f = np.where(k, lum, 0); w = k.astype('f4'); near = gf(f, 5) / np.maximum(gf(w, 5), 1e-4); near = np.where(gf(w, 5) > .02, near, med); v = np.where(k, lum, near) / med; out[n] = 1 + T_['contrast'][n] * (np.clip(v, .35, 2.2) - 1); print('tunic', n, 'texels', int((m & want).sum()), 'other material in the paint', round(float((m & want & ~is_).sum() / max((m & want).sum(), 1)), 3), 'median', round(float(med), 3))
    p_ = np.array(T_['purple']) * out['purple'][..., None]; k_ = np.array(T_['black']) * out['black'][..., None]; c = p_ * (1 - dark[..., None]) + k_ * dark[..., None]; sd = np.full(own.shape, 9., 'f4'); sd[m] = seam; line = np.exp(-(sd / .0010) ** 2) * T_['piping']; val = np.exp(-((sd - .0031) / .0012) ** 2) * T_['groove']; c = c * (1 - val[..., None]) + (np.array([.27, .26, .28]) - c * (1 - val[..., None])) * line[..., None]
    col[m] = c[m]; dye = np.zeros(own.shape, 'f4'); dye[m] = (1 - dark[m]) * (1 - line[m]); return dye
def calm(lum, m, pos, see):
    """tunic: where no picture looked, and round the front of the armholes, the light runs on from the cloth around, as in space; the grain of the weave stays"""
    d = np.minimum(np.linalg.norm(pos - [.140, -.080, 1.302], axis=2), np.linalg.norm(pos - [-.140, -.080, 1.302], axis=2)); t = np.where(m, np.maximum(1 - ss(.35, .80, ndimage.minimum_filter(np.where(m, see, 1), 5)), ss(.060, .030, d)), 0); w = np.maximum(gf(m.astype('f4'), 6), 1e-3); low = gf(np.where(m, lum, 0), 6) / w
    k = m & (see > .8) & (t < .05) & (np.abs(lum / np.maximum(low, .01) - 1) < .5); n = t > .02; q = pos[k][::7]; dd, i = cKDTree(q).query(pos[n], k=150); g_ = 1 / (dd + .008) ** 2; want = (low[k][::7][i] * g_).sum(1) / g_.sum(1); out = lum.copy(); grain = np.clip(lum[n] / np.maximum(gf(np.where(m, lum, 0), 2)[n] / np.maximum(gf(m.astype('f4'), 2)[n], 1e-3), .01), .8, 1.2); out[n] = lum[n] + (want * grain - lum[n]) * t[n]; print('tunic calmed', int(n.sum()), 'texels'); return out
def fingertips(col, rel, own, pn, see, pos):
    """fingers beyond the knuckles where no picture looked: the tone of the skin around"""
    J = {str(n): p for n, p in zip(g['names'], g['pos'])}; out = np.zeros(own.shape, 'f4'); seen = ndimage.minimum_filter(np.where(own, see, 1), 9)
    for s in 'LR':
        k = np.mean([J[f'B_{s}_Finger{i}1'] for i in (2, 3, 4, 5)], 0); d = k - J[f'B_{s}_Hand']; d /= np.linalg.norm(d); m = own & (pn == 'Hand') & (pos[..., 0] * (1 if s == 'L' else -1) > 0); f = m & (((pos - k) @ d) > .012); src = m & (seen > .97) & (((pos - k) @ d) > -.03); c = gf(col, (2, 2, 0))[src][::5]; q = pos[f]; dd, i = cKDTree(pos[src][::5]).query(q, k=60); w = 1 / (dd + .003) ** 2; base = (c[i] * w[..., None]).sum(1) / w.sum(1)[:, None]; t = 1 - ss(.55, .97, seen[f]); col[f] = col[f] * (1 - t)[:, None] + base * t[:, None]; rel[f] *= 1 - t; o = np.zeros(own.shape, 'f4'); o[f] = np.maximum(t, .55); out = np.maximum(out, o)
    return gf(out, 1.5)
def even(col, m, own, pos, see, r=.006):
    """skin: the colour runs on over chart borders and where no picture looked, as in space, not as in the atlas"""
    d = ndimage.distance_transform_edt(own & m); k = m & own & (see > .5); f_ = (pos[..., 1] < -.02) & (np.abs(pos[..., 0]) < .055) & (pos[..., 2] > 1.50) & (pos[..., 2] < 1.62); near = m & own & ((d < 24) | (see < .5)) & ~f_; w0 = np.maximum(gf((m & own).astype('f4'), 7), 1e-3)[..., None]; low = gf(np.where((m & own)[..., None], col, 0), (7, 7, 0)) / w0
    src, c = pos[k][::9], col[k][::9]; dd, i = cKDTree(src).query(pos[near], k=60); w = 1 / (dd + r * .5) ** 2; want = (c[i] * w[..., None]).sum(1) / w.sum(1)[:, None]; t = np.maximum(1 - ss(6, 24, d[near]), 1 - ss(.35, .75, see[near]))[:, None]; col[near] *= 1 + (np.clip(want / np.maximum(low[near], .02), .6, 1.7) - 1) * t; print('evened', int(near.sum()), 'texels')
def mouth(col, h, own, pn, pos):
    """the left half of the mouth is the mirrored right one: front and left picture did not agree at its corner"""
    m = own & (pn == 'Head') & (pos[..., 1] < -.08); t = ss(.001, .004, pos[..., 0]) * ss(.034, .027, pos[..., 0]) * ss(1.508, 1.514, pos[..., 2]) * ss(1.552, 1.545, pos[..., 2]); to = m & (t > 0); src = m & (pos[..., 0] < .002) & (pos[..., 2] > 1.50) & (pos[..., 2] < 1.56); d, i = cKDTree(pos[src]).query(pos[to] * [-1, 1, 1], k=4); w = 1 / (d + 1e-4) ** 2; w /= w.sum(1)[:, None]; c, g, t = (col[src][i] * w[..., None]).sum(1), (h[src][i] * w).sum(1), t[to]; col[to] += (c - col[to]) * t[:, None]; h[to] += (g - h[to]) * t; print('mouth mirrored', int(to.sum()))
def main(which):
    stem = MATS[which][1]; size = 2048 if which == 'Body' else 1024; q = np.load(P / f'work/geo_{which}.npz'); z = np.load(P / f'work/repaint/paint_{which}.npz'); O = np.load(P / ('work/outfit' if OUTFIT else 'work/repaint') / f'own_{which}.npz'); col, h, own, see = z['col'].astype('f4'), z['h'].astype('f4'), z['own'], z['see']; cov = coverage(q['uv'] * [1, -1] + [0, 1], N, N)
    i = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); PT = np.array([str(x) for x in z['names']]); part, pos = z['part'][i], z['pos'][i]; pn = np.array([n if 'lining' in n or n.startswith('Jewel') else n.split('.')[0] for n in PT])[part]; mine = O['mask'][i] > 0; tips = 0; dye = np.zeros((N, N), 'f4'); bl = None
    F = None
    if OUTFIT and which == 'Body':
        import outfit; tips = fingertips(col, h, own, pn, see, pos); even(col, pn == 'Hand', own, pos, see, .004); F = outfit.body(col, own, pn, pos, z['nor'], see, h, black, T); F = {k: (v if k == 'bad' else v[i]) for k, v in F.items()}; dye = F['dye']; h[F['mask']] = 0; up = 0
    elif which == 'Body': dye = tunic(col, own, pn, pos, see)[i]; tips = fingertips(col, h, own, pn, see, pos); even(col, pn == 'Hand', own, pos, see, .004)
    else: even(col, pn == 'Head', own, pos, see); mouth(col, h, own, pn, pos)
    col = np.where(mine[..., None], O['col'][i], col[i]); h = np.where(mine, 0, h[i]); up = np.where(mine, O['up'][i], 0); mine = mine & ~F['mask'] if F else mine; up = np.where(F['mask'], F['up'], up) if F else up
    ao = gf(load(P / f'work/{which}_ao.png', cov, 'L'), 1.5); a = load(P / f'work/{which}_normal.png', cov) * 2 - 1; bad = (1 - ss(.30, .55, a[..., 2]))[..., None]; a = a * (1 - bad) + np.array([0, 0, 1]) * bad      # where the bake met its own back side the surface keeps its shape
    if which == 'Head': m = pn == 'Head'; a[m] = np.stack([ndimage.median_filter(a[..., c_], 5) for c_ in range(3)], -1)[m]; ao = np.where(m, ndimage.median_filter(ao, 9), ao)
    else: w = (.8 * tips)[..., None]; a = a * (1 - w) + np.array([0, 0, 1]) * w
    if F: a, ao = regrown(a, ao, own, pn, pos, F)
    if OUTFIT and which == 'Head': j = np.isin(pn, ('Jewel.gold', 'Jewel.stone')); a[j] = [0, 0, 1]
    for n_, r_ in (('Hair', 7), ('Locks', 7), ('Cape', 4), ('Capelet', 4)):         # only the broad shape of the bake, the strands and yarns are our own
        m = pn == n_
        if m.any(): k = gf((m & own).astype('f4'), r_); b_ = np.stack([gf(np.where(m & own, a[..., c_], 0), r_) for c_ in range(3)], -1) / np.maximum(k, 1e-3)[..., None]; b_[np.linalg.norm(b_, axis=2) < .2] = [0, 0, 1]; a[m] = b_[m] / np.linalg.norm(b_[m], axis=1)[:, None]
    if which == 'Body':         # over the headband the bake still carries the eleven locks of the detailed model: broad stripes
        m = pn == 'Hair'; k = ss(-.004, .006, pos[m][:, 2] - band(np.arctan2(pos[m][:, 0], -(pos[m][:, 1] - HC[1])), 0., 0.)[:, 2]); a[m] = a[m] * (1 - k)[:, None] + np.array([0, 0, 1]) * k[:, None]; ao[m] = 1 - (1 - ao[m]) * (1 - .75 * k)
    if which == 'Body':         # the fold under the raised arm: the bake holds the cut between sleeve and trunk as a square step
        w = own & np.isin(pn, ('Trunk', 'Sleeve')); d = np.minimum(np.linalg.norm(pos - [.140, -.080, 1.302], axis=2), np.linalg.norm(pos - [-.140, -.080, 1.302], axis=2)); k = np.maximum(gf(w.astype('f4'), 9), 1e-3); b_ = np.stack([gf(np.where(w, a[..., c_], 0), 9) for c_ in range(3)], -1) / k[..., None]; t = (w * ss(.045, .020, d))[..., None]; a = a * (1 - t) + b_ * t; h = h * (1 - .6 * t[..., 0]); ao = ao * (1 - t[..., 0]) + gf(np.where(w, ao, 0), 9) / k * t[..., 0]
    def curve(s): nx, ny = gf(a[..., 0], s), gf(a[..., 1], s); return (np.gradient(nx, axis=1) - np.gradient(ny, axis=0)) * s
    rim = ndimage.distance_transform_edt(own); cav = sum(np.clip(curve(s) / T['cavity_scale'], -1, 1) * ss(s, 3 * s, rim) for s in (1.5, 4, 10)) / 3; orm = np.zeros((N, N, 3), 'f4'); detail = np.zeros((N, N), 'f4')
    dk = dye < .5; key_ = pn.copy().astype('U24')
    if F: key_ = np.where(F['mask'], F['mat'], key_); O = {**{k: O[k] for k in O.files}}; O['spec'], O['rough'] = (np.where(F['mask'], F[k], O[k][i]) for k in ('spec', 'rough'))
    for n in np.unique(key_):
        for sub in (0, 1) if n in ('Trunk', 'Sleeve') else (None,):
            key = n if sub is None else ('Wool', 'Panel')[sub]; m = key_ == n if sub is None else (pn == n) & (dk == bool(sub)); t = {**T['default'], **T['parts'].get(key, {})}; c = col[m]
            if not m.any(): continue
            lum = c @ L; mid = np.median(lum); s = np.clip(mid + t['contrast'] * (lum - mid), .004, 1); c = c * (s / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); c = c * np.array(t['gain']) * (1 + t.get('pores', 0) * np.clip(h[m], -.05, .05))[:, None]; shade = (1 - t['ao'] * (1 - ao[m])) * (1 + t['cavity'] * cav[m]); tint = np.array(t.get('valley', [1, 1, 1])) ** np.clip(1 - shade, 0, 1)[:, None]; wear = np.clip(cav[m], 0, 1)[:, None] * t.get('wear', 0); c = c * shade[:, None] * tint; col[m] = c * (1 - wear) + np.array(t.get('wear_rgb', [.42, .41, .43])) * wear
            sp, ro = np.full(m.sum(), t['spec']), np.full(m.sum(), t['rough']); mm = (mine | F['mask'])[m] if F else mine[m]; sp, ro = (np.where(mm, O[k][m] if F else O[k][i][m], q_) for k, q_ in (('spec', sp), ('rough', ro))); orm[m] = np.c_[sp, np.clip(ro - .35 * h[m] - .10 * cav[m], .12, 1), 0 * sp]; detail[m] = t['relief']
    if which == 'Head': fp_head(col, orm, own, pn, pos)
    sob = lambda x: np.stack([-ndimage.sobel(x, 1), ndimage.sobel(x, 0)], -1) / 8; a[..., :2] += sob(gf(h, .7)) * detail[..., None] + sob(gf(up, .6)) * T['own_relief'] * ss(.8, 3.2, rim)[..., None]; a /= np.linalg.norm(a, axis=2)[..., None]
    save(a * .5 + .5, f'{stem}_normal.png', cov, size); save(col, f'{stem}_basecolor.png', cov, size); save(orm, f'{stem}_orm.png', cov, 1024); np.savez_compressed(OUT / f'{stem}_part.npz', part=part.astype('i2'), names=PT, pos=pos, cov=cov, dye=dye.astype('f2'))
    if which == 'Body':
        e_ = np.where(F['skin'] > .02, dye, ndimage.maximum_filter(dye, 3)) if F else dye; k = pad((np.stack([e_] * 3, -1) * 255).astype('u1'), cov)[..., 0]; write_mask([np.asarray(Image.fromarray(k).resize((1024, 1024), Image.BOX), float) / 255], OUT / f'{stem}_region_mask.png', 1024); ramps(luminance(np.clip(col, 0, 1)[(dye > .9) & cov]))
    else: e = np.where(pn == 'Eye', np.clip(col @ L / .80, 0, 1) ** 1.6 * O['metal'][i], 0.); Image.fromarray((pad((np.stack([e] * 3, -1) * 255).astype('u1'), cov))).convert('L').resize((512, 512), Image.BOX).save(OUT / 'eye_glow.png')
    for n in np.unique(pn): m = (pn == n) & cov; c = np.clip(col[m], 0, 1); mx = c.max(1); print(f'{which} {n:16s} luma {(c @ L).mean():.3f} sd {255 * (c @ L).std():.1f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} rough {orm[m][:, 1].mean():.2f}')
def regrown(a, ao, own, pn, pos, F):
    """the outfit of the bitmaps: the cords and seams of the baked tunic grow over from the cloth beside them; the bare arm keeps nothing of the sleeve"""
    w = own & np.isin(pn, ('Trunk', 'Sleeve')); ok = (w & ~ndimage.binary_dilation(F['bad'], iterations=2)).astype('f4'); f = lambda x, s: gf(x * ok, s) / np.maximum(gf(ok, s), 1e-4); near = gf(ok, 4) > .06; fill = np.where(near[..., None], np.stack([f(a[..., c], 4) for c in range(3)], -1), [0, 0, 1]); fao = np.where(near, f(ao, 4), f(ao, 20)); t = gf((w & (ok < .5)).astype('f4'), 1.2) * w; t = np.clip(t * 1.6, 0, 1); a = a * (1 - t[..., None]) + fill * t[..., None]; ao = ao * (1 - t) + fao * t
    w9 = np.stack([ndimage.median_filter(a[..., c], 9) for c in range(3)], -1); a = np.where((w & (ndimage.distance_transform_edt(own) > 5))[..., None], w9, a)      # thin lines of the old stitching
    t = (.8 * F['calm'] * w)[..., None]; a = a * (1 - t) + np.array([0, 0, 1]) * t
    t = (F['flat'] * w)[..., None]; a = a * (1 - t) + np.array([0, 0, 1]) * t; k = np.maximum(gf(w.astype('f4'), 16), 1e-3); wide = gf(np.where(w, ao, 0), 16) / k; ao = ao * (1 - t[..., 0]) + np.clip(wide, .55, 1) * t[..., 0]; return a / np.linalg.norm(a, axis=2)[..., None], ao
def fp_head(col, orm, own, pn, pos):
    """scalp under the hair in the shade; the rest as painted"""
    m = (pn == 'Head') & (pos[..., 2] > 1.635); col[m] *= (1 - .5 * ss(1.635, 1.65, pos[..., 2][m]))[:, None]
def ramps(x):
    """the purple of the three native palettes 295-297 over the range of the weave"""
    lo, hi = np.percentile(x, [.5, 99.5]); med = np.median(x); r = {}
    for v in 'abc': D = T['dye'][v]; t = np.linspace(lo, hi, 16) / med; k = np.clip(t ** D['gamma'], .15, 3)[:, None]; c = lin(np.array(D['rgb']) / 255) * k; r[f'm294_{v}'] = [dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(c, 0, 1), 6).tolist())]
    print('dye range', lo, hi, 'median', med); json.dump(dict(variants=list(r), materials=[dict(base='Necromancer', prefix='Necromancer', mask='m294_region_mask.png', ramps=r)]), open(OUT / 'ramps.json', 'w'))
if __name__ == '__main__': [main(w) for w in (sys.argv[1:] or ('Body', 'Head'))]; print('MAPS')
