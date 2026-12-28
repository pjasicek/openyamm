"""dark.py [out dir]: last step of the paint, after compose.py. Dark places are dark, not black (user, 28 Dec; opus_wave/lead_messages/ALL_dark_paint.md, "Recipe"). Reads the pictures as compose.py leaves them from work/maps_plain/ (base colours, region mask, ramps), writes the same names to work/maps. Numbers: paint_tune.json `dark`, sRGB of the brightest channel.
Lining of the mouth, inside of the lips, gums, tongue: from the lip edge into the throat by the distance to the lip. Inside of vest and trousers, lids in the trouser legs, belt: one curve per material (middle, slope), the trouser lining takes only a part of the tier's colour, or it would be as bright as the red outside. Everything else: soft floor (x^4 + f^4)^(1/4). Trousers: same floor in the ramps, every stop at the percentile it had."""
import json, sys
from geo import *
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
I = P / 'work/maps_plain'; O = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/maps'; O.mkdir(parents=True, exist_ok=True); T = json.loads((P / 'scripts/paint_tune.json').read_text()); D = T['dark']; N = 2048; soft = lambda m, f: (m ** 4 + f ** 4) ** .25; enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055); show = lambda c: np.percentile(c.max(1) * 255, [5, 50, 95]).round().astype(int).tolist()
def noise3(p, mm, seed): r = ndimage.gaussian_filter(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p / (mm / 1000)).T % 64, order=1, mode='grid-wrap'), -1.2, 1.2)
for which, stem, S in (('Body', 'm468', 2048), ('Head', 'm468_head', 1024)):
    q = np.load(P / f'work/frozen/geo_{which}.npz'); R = raster.load(which, N); own = R['part'] >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); pos = R['pos'][near].astype(float); F_ = R['face'][near]; zm = np.load(P / f'work/{which}_mat.npz'); mn = [str(x) for x in zm['names']]; mat = zm['mat'][near]
    src = Image.open(I / f'{stem}_basecolor.png').convert('RGB'); col = np.asarray(src.resize((N, N), Image.NEAREST), 'f8') / 255; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4')[near] / 255
    if which == 'Head':
        # seam: edges between faces that look into the mouth (work/mouth_faces.json) and the outer skin, compose.py fades there; lip: the edge of the lips as seen from the front
        IN = np.array(json.load(open(P / 'work/mouth_faces.json'))); PAL = np.isin(F_, IN); f3 = q['f'].reshape(-1, 3); vk = np.unique(np.round(q['v'][f3.ravel()] * 1e5).astype(int), axis=0, return_inverse=True)[1].reshape(-1, 3); ed = lambda f: {tuple(sorted((int(vk[k][i]), int(vk[k][(i + 1) % 3])))): (int(k), i) for k in f for i in range(3)}
        e1, e2 = ed(IN), ed(np.setdiff1d(np.nonzero(q['lab'].astype(str) == 'Head')[0], IN)); sh = [e1[k] for k in e1 if k in e2]; A = np.array([q['v'][f3[k][i]] for k, i in sh]); B = np.array([q['v'][f3[k][(i + 1) % 3]] for k, i in sh]); seam = cKDTree((A[:, None] + (B - A)[:, None] * np.linspace(0, 1, 60)[None, :, None]).reshape(-1, 3)); M = D['mouth']; sys.path.insert(0, str(P / 'scripts/reduce')); import mouth; e = mouth.oval(90); lip = cKDTree((e[:, None] + (np.roll(e, -1, 0) - e)[:, None] * np.linspace(0, 1, 12)[None, :, None]).reshape(-1, 3))
        def tone(k, n): d = lip.query(pos[k])[0]; v = (M['deep'] + (M['near'] - M['deep']) * np.exp(-(d / M['reach']) ** 1.3)) * M[n][0] * (1 + .07 * noise3(pos[k], 9, 41) + .05 * noise3(pos[k], 2.2, 42)) * (.88 + .12 * ao[k]); return np.array(M[n][1]) * v[:, None] / 255, d
        c, d = tone(PAL, 'mouth'); old = np.median(col[(mat == mn.index('mouth')) & own & (pos[..., 1] > -.140)], 0); col[PAL] += (c - old) * ss(0, .003, seam.query(pos[PAL])[0])[:, None]; print('inside of the lips', show(col[PAL & own]))
        for n in ('mouth', 'gum', 'tongue'): k = (mat == mn.index(n)) & ~PAL; col[k], d = tone(k, n); print(n, 'brightest channel 5/50/95', show(col[k & own]), 'depth mm', round(d.max() * 1000))
    for i, n in enumerate(mn):
        k = mat == i
        if not (k & own).any() or n in ('mouth', 'gum', 'tongue'): continue
        c = col[k]; m = c.max(1); L_ = D['lining'].get(n); was = show(col[k & own])
        if L_: v = soft(L_['mid'] / 255 * (np.maximum(m, 1e-3) / np.median(col[k & own].max(1))) ** L_['slope'], L_['floor'] / 255); h = c / np.maximum(m, 1e-3)[:, None]; h = .25 * h + .75 * np.array(L_['hue']) if 'hue' in L_ else h; col[k] = h / np.maximum(h.max(1), .1)[:, None] * v[:, None]
        else: col[k] = c + (soft(m, D['floor'] / 255) - m)[:, None] * np.array(D['hue'].get(n, D['hue']['default']))
        print(which, n, was, '->', show(col[k & own]))
    cov = coverage(q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1], S, S); im = np.stack([np.asarray(Image.fromarray(col[..., j].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for j in range(3)], -1); Image.fromarray(pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov)).save(O / f'{stem}_basecolor.png')
    if which == 'Body':
        m0 = Image.open(I / f'{stem}_region_mask.png'); a = np.asarray(m0).copy(); k = np.asarray(Image.fromarray((mat == mn.index('clothin')).astype('f4')).resize(m0.size, Image.BOX)); a[..., 1] = np.round(a[..., 0] * k); a[..., 0] = np.round(a[..., 0] * (1 - k));      # red: trousers outside, green: their lining, each with its own ramp
        Image.merge('RGBA', [Image.fromarray(a[..., j]) for j in range(4)]).save(O / f'{stem}_region_mask.png')
        k = own & (mat == mn.index('cloth')); l0, l1 = (np.sort(luminance(x)) for x in (np.asarray(src, 'f8')[k] / 255, np.clip(col[k], 0, 1))); lo, hi = np.percentile(l1, [.5, 99.5]); x = np.linspace(lo, hi, 16); at = np.interp(x, l1[::40], l0[::40]); J = json.loads((I / 'ramps.json').read_text())
        for v, rr in J['materials'][0]['ramps'].items(): r = rr[0]; e = enc(np.stack([np.interp(at, np.linspace(*r['range'], 16), np.array(r['colors'])[:, j]) for j in range(3)], -1)); m = e.max(1); e = e / np.maximum(m, 1e-3)[:, None] * soft(m, D['ramp_floor'] / 255)[:, None]; rr[0] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(srgb_to_linear(np.clip(e, 0, 1)), 6).tolist())
        l2 = np.sort(luminance(np.clip(col[own & (mat == mn.index('clothin'))], 0, 1))); show_ = lambda r, l: np.stack([np.interp(l, np.linspace(*r['range'], 16), np.array(r['colors'])[:, j]) for j in range(3)], -1); val = lambda r, l: enc(show_(r, l)).max(1) * 255; make = lambda l, hue, v: dict(range=[round(float(l[0]), 6), round(float(l[-1]), 6)], colors=np.round(srgb_to_linear(hue / np.maximum(hue.max(1), 1e-3)[:, None] * v[:, None] / 255), 6).tolist())
        for v, rr in J['materials'][0]['ramps'].items():
            if v in D['cloth']: l = np.linspace(np.percentile(l1, .5), np.percentile(l1, D['cloth_top']), 16); e = enc(show_(rr[0], l)); rr[0] = make(l, e, np.interp(e.max(1) * 255, *np.array(D['cloth'][v], float).T))      # shown value now -> new: folds up, streaks down, same hue
            md = np.median(val(rr[0], l1)); l = np.linspace(*np.percentile(l2, [1, 98]), 16); q = np.interp(l, l2[::20], np.linspace(0, 100, len(l2[::20]))); hue = enc(show_(rr[0], np.full(16, np.median(l1)))); rr.append(make(l, hue, md * np.interp(q, *np.array(D['trouser_lining'], float).T)))
            print(v, 'cloth 1/5/50/95 %', np.percentile(val(rr[0], l1), [1, 5, 50, 95]).round(1).tolist(), 'below 32: %.1f %%' % (100 * (val(rr[0], l1) < 32).mean()), 'lining', np.percentile(val(rr[1], l2), [5, 50, 95]).round(1).tolist())
        json.dump(J, open(O / 'ramps.json', 'w'))
