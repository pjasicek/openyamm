"""Mail colour (28 Dec, asked by the user): one hue per tier. On the bitmap violet is the SHADE of a grey mail, not a second mail; compose.py had taken it over as a region, one scale grey, the next violet.
Reads work/accepted_mail/ (maps and mesh of before) and writes only work/maps/m270_region_mask.png and ramps.json. Three regions, mixed one after the other by the game: R the mail (one ramp, all scales), G the black linings
(as before), B the shade: a wide smooth field (dark folds of the paint and the lower part of the skirt, averaged over 5 cm in space, so it runs on over seams of the atlas) and the gaps under the scales
(from the grid of the scales). Mean brightness of each tier's mail stays. The base colour is not touched. Run after compose.py. mail_colour.py [set=<python>]"""
import json, sys; from pathlib import Path
import numpy as np; from PIL import Image; from scipy import ndimage; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; A = P / 'work/accepted_mail'; sys.path.insert(0, str(P / 'scripts')); import raster
BASE = dict(m270_a=(73, 74, 85), m270_b=(139, 140, 143), m270_c=(206, 143, 64)); SHADE = dict(m270_a=(46, 38, 86), m270_b=(80, 78, 92), m270_c=(128, 44, 44)); GAMMA = dict(m270_a=1.05, m270_b=.95, m270_c=1.)
LIT, GAP, LOW, SIG, DEEP = .30, .60, .5, .05, .70          # most shade on a lit scale; in a gap; share of the lower skirt; metres; brightness of the shade against the mail at the same place
LIFT = dict(m270_c=1.20)          # C lighter than before (the lead, 28 Dec): light warm gold as on the bitmap
exec(next((a[4:] for a in sys.argv if a.startswith('set=')), '')); L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); lin = lambda c: np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); img = lambda f, n: np.asarray(Image.open(f).convert('RGB').resize((n, n), Image.BOX), 'f8') / 255
N = 1024; old = img(A / 'maps/m270_region_mask.png', N); lum = lin(np.asarray(Image.open(A / 'maps/m270_basecolor.png').convert('RGB'), 'f8') / 255) @ L; l1 = lum.reshape(N, 2, N, 2).mean((1, 3)); cover = np.clip(old[..., 0] + old[..., 1], 0, 1)
g = np.load(A.parent / 'accepted_panel2/geo_Body.npz'); V, F, PN = g['v'], g['f'], np.array([str(x) for x in g['parts']]); uv = (g['uv'] * [1, -1] + [0, 1]) * N; pos, part = np.zeros((N, N, 3)), np.full((N, N), -1); nor = np.zeros((N, N, 3))
for i, r, c, b in raster.tri_raster(uv, N, N): pos[r, c] = b @ V[F[i]]; part[r, c] = g['part'][i]; nor[r, c] = b @ g['n'][i]
near = tuple(ndimage.distance_transform_edt(part < 0, return_distances=False, return_indices=True)); part, pos, nor = part[near], pos[near], nor[near]; name = PN[part]
OUTER = np.isin(name, ('Skirt', 'Sleeve.L', 'Sleeve.R', 'Coif', 'Dome')); INNER = np.isin(name, ('CoifIn', 'SleeveIn.L', 'SleeveIn.R', 'SkirtIn')); mail = OUTER & (cover > .02); grp = np.select([name == 'Skirt', name == 'Sleeve.L', name == 'Sleeve.R'], [0, 1, 2], 3)
med = np.median(l1[mail]); s = np.zeros((N, N))
for k in range(4):          # the paint's folds, averaged in space
    m = mail & (grp == k); X, n, y = pos[m], nor[m], np.log(np.maximum(l1[m], .004) / med); j = np.random.default_rng(1).choice(len(X), min(len(X), 24000), replace=False); Q = np.c_[X, n * .06]; q, idx = np.unique((Q / .02).round().astype(int), axis=0, return_inverse=True); C = np.stack([np.bincount(idx.ravel(), Q[:, a]) for a in range(6)], 1) / np.bincount(idx.ravel())[:, None]; cnt = np.bincount(idx.ravel()); yy = np.bincount(idx.ravel(), y) / cnt
    d, near_ = cKDTree(C).query(C, k=min(220, len(C))); w = np.exp(-(d / SIG) ** 2 / 2) * cnt[near_]; f = (w * yy[near_]).sum(1) / w.sum(1); d2, n2 = cKDTree(C).query(Q, k=8); w2 = np.exp(-(d2 / .02) ** 2 / 2) + 1e-9; f = (w2 * f[n2]).sum(1) / w2.sum(1); lo, hi = np.percentile(f, [4, 85]); s[m] = ss(hi, lo, f)
low = np.where(name == 'Skirt', ss(.62, .06, pos[..., 2]), 0); soft = LIT * np.clip(s * (1 - LOW * (grp == 0)) + LOW * low, 0, 1)
wide = np.where(mail, l1, 0); wide = ndimage.gaussian_filter(wide, 10) / np.maximum(ndimage.gaussian_filter(mail.astype(float), 10), 1e-3); rw = np.load(A / 'rows.npz'); gap = ss(.35, .9, np.where(rw['on'], rw['gap'], 0).reshape(N, 2, N, 2).mean((1, 3)));          # by the grid, not by brightness: a single dark scale must not turn violet
sh = np.where(mail, np.maximum(soft, soft + (GAP - soft) * gap), 0); B = np.where(INNER, 0, sh * cover); edge = ~OUTER & ~INNER          # rims of coif, sleeves and hem: the mail's own colour
R = np.where(INNER, old[..., 0], cover); G = np.where(INNER, old[..., 1], 0); out = np.stack([R, G, B, np.zeros_like(R)], -1); Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype('u1'), 'RGBA').save(P / 'work/maps/m270_region_mask.png')
ro = json.loads((A / 'maps/ramps.json').read_text()); lo, hi = ro['ramps']['m270_a'][0]['range']; x = np.linspace(lo, hi, 16)
def look(r, l): p = np.clip((l - r['range'][0]) / (r['range'][1] - r['range'][0]), 0, 1) * 15; c = np.array(r['colors']); return np.stack([np.interp(p, np.arange(16), c[:, a]) for a in range(3)], -1)
def ramp(rgb, gam, gain): rel = np.maximum(x / med, 1e-3) ** gam * gain; o = lin(np.array(rgb) / 255)[None] * rel[:, None]; top = np.clip((rel / gain - 1.8) / 6, 0, .3)[:, None]; o = o * (1 - top) + (o @ L)[:, None] * top; return dict(range=[lo, hi], colors=np.where(o > .8, .8 + (o - .8) * .3, o).clip(0, 1).round(6).tolist())
k = mail & (cover > .95); l = l1[k]; ra = {}
for t in ro['variants']:
    a, b = ro['ramps'][t]; w = old[k]; was = look(a, l); was = was * (1 - w[:, 1:2]) + look(b, l) * w[:, 1:2]; goal = (was @ L).mean() * LIFT.get(t, 1); y1, y2 = lin(np.array(BASE[t]) / 255) @ L, lin(np.array(SHADE[t]) / 255) @ L; gain = 1.
    for _ in range(12): r1, r3 = ramp(BASE[t], GAMMA[t], gain), ramp(SHADE[t], GAMMA[t], gain * DEEP * y1 / y2); now = look(r1, l) * (1 - B[k][:, None]) + look(r3, l) * B[k][:, None]; gain *= goal / (now @ L).mean()
    ra[t] = [r1, b, r3]; print(t, 'mean brightness', round(goal, 4), '->', round((now @ L).mean(), 4), 'gain', round(gain, 3))
(P / 'work/maps/ramps.json').write_text(json.dumps(dict(variants=ro['variants'], ramps=ra))); lit = k & (l1 > .7 * wide); print('shade on lit scales: mean', B[lit].mean().round(3), 'most', B[lit].max().round(3), '| before', old[lit][:, 1].mean().round(3), old[lit][:, 1].max().round(3))
