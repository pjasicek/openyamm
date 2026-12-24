"""Own paint on the head, called by compose.py: skin nobody painted, the angry hollow between the brows, upper lash line, eyes, and the hair's hollows and ridges from the baked strands."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; gf = ndimage.gaussian_filter; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def lid():
    """the edge of the lid opening, |x| and height in mm: the open border loop of the head round the eyes"""
    g = np.load(P / 'work/final.npz'); F = g['f'][g['part'][g['f'][:, 0]] == [str(x) for x in g['parts']].index('Head')]; _, u = np.unique(np.round(g['v'] * 1e5).astype(int), axis=0, return_inverse=True); u = u.ravel(); E = {}
    for t in F:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): E.setdefault((min(u[a], u[b]), max(u[a], u[b])), []).append((a, b))
    i = np.unique([x for e in E.values() if len(e) == 1 for x in e[0]]); p = g['v'][i]; p = p[(p[:, 0] > .012) & (p[:, 0] < .046) & (p[:, 1] < -.07) & (p[:, 2] > 1.588) & (p[:, 2] < 1.601)] * 1000; return p[:, [0, 2]]
LID = lid(); _e = np.interp(LID[:, 0], [LID[:, 0].min(), LID[:, 0].max()], [LID[LID[:, 0].argmin(), 1], LID[LID[:, 0].argmax(), 1]]); UPPER = LID[LID[:, 1] >= _e - .05]; UPPER = UPPER[np.argsort(UPPER[:, 0])]
def xz(pos, m): return np.abs(pos[m][:, 0]) * 1000, pos[m][:, 2] * 1000
def clean(col, h, own, pn, pos, nor, see):
    """skin no picture saw well (under the chin, behind the ears, where grey background was caught): the tone of the skin around it in space, no torn picture edges"""
    lu, sat = col @ L, 1 - col.min(-1) / np.maximum(col.max(-1), .02); sk = (pn == 'Head') & own; grey = sk & (sat < .20) & ~((pos[..., 1] < -.08) & (np.abs(pos[..., 0]) < .06) & (pos[..., 2] > 1.52)); line = sk & (col[..., 2] > np.where((np.abs(pos[..., 0]) < .014) & (pos[..., 2] > 1.583) & (pos[..., 2] < 1.614), .62, .74) * col[..., 0]) & (lu > .30) & (pos[..., 1] < -.08) & (pos[..., 2] > 1.52) & (np.abs(pos[..., 0]) < .06);  grey = ndimage.binary_dilation(grey, iterations=5) & sk; face = (pos[..., 1] < -.08) & (np.abs(pos[..., 0]) < .06) & (pos[..., 2] > 1.52); bad = ((see < .45) | grey) & sk & ~face
    line = ndimage.binary_dilation(line, iterations=6) & sk
    if line.any(): ok = sk & ~ndimage.binary_dilation(line, iterations=4); d, i = cKDTree(pos[ok][::3]).query(pos[line], k=60); c = gf(col, (1, 1, 0))[ok][::3]; w = 1 / (d + .0006) ** 2; col[line] = (c[i] * w[..., None]).sum(1) / w.sum(1)[:, None]; h[line] = 0; print('background caught in the face', int(line.sum()))
    good = sk & (see > .75) & ~grey & ~face; c = gf(np.where(own[..., None], col, 0), (3, 3, 0)) / np.maximum(gf(own.astype('f4'), 3), 1e-3)[..., None]; src = pos[good][::13]; d, i = cKDTree(src).query(pos[bad], k=300); w = np.exp(-(d / np.maximum(d[:, :1] + .008, .008)) ** 2); base = (c[good][::13][i] * w[..., None]).sum(1) / w.sum(1)[:, None]; W = np.zeros(own.shape, 'f4'); W[bad] = 1; W = gf(W, 3); k = W > .02; k &= sk; F = np.zeros(col.shape, 'f4'); F[bad] = base; j = ndimage.distance_transform_edt(~bad, return_distances=False, return_indices=True); F = F[tuple(j)]; W = np.clip(W * 1.6, 0, 1)[..., None]; col[k] = col[k] * (1 - W[k]) + F[k] * W[k]; h[k] *= 1 - W[k][:, 0]; print('skin mended', int(bad.sum()), 'texels, grey', int(grey.sum()))
def calm(a, ao, own, pn, pos):
    """the fold between the brows and the hollow under them: less relief and shade, she does not scowl"""
    x, z = np.abs(pos[..., 0]) * 1000, pos[..., 2] * 1000; m = own & (pn == 'Head') & (pos[..., 1] < -.075); h = m * ss(40, 14, x) * ss(1599, 1603, z) * ss(1632, 1618, z); w = (.75 * h)[..., None]; a[:] = a * (1 - w) + np.array([0, 0, 1]) * w; ao[:] = ao + (1 - ao) * .5 * h; return h
def noise1(u, seed): r = np.random.default_rng(seed).normal(size=4096); return np.interp(np.mod(u, 4095), np.arange(4096), r)
def features(col, orm, detail, own, pn, pos, T):
    """upper lash line; brows and lips stay the painter's"""
    m = own & (pn == 'Head') & (pos[..., 1] < -.07) & (pos[..., 2] > 1.58) & (pos[..., 2] < 1.66); x, z = xz(pos, m); rim = np.vstack([UPPER, [UPPER[-1, 0] + 3.5, UPPER[-1, 1] + .8]]); d = np.full(len(x), 9.); wd = np.interp(x, [rim[0, 0], rim[0, 0] + 8, rim[-2, 0], rim[-1, 0]], [.35, .8, 1.05, .2])
    for a_, b_ in zip(rim[:-1], rim[1:]): e_ = b_ - a_; t = np.clip(((x - a_[0]) * e_[0] + (z - a_[1]) * e_[1]) / (e_ @ e_), 0, 1); d = np.minimum(d, np.hypot(x - a_[0] - t * e_[0], z - a_[1] - t * e_[1]))
    w = np.zeros(own.shape, 'f4'); w[m] = ss(1.5, .6, d / wd) * .85; col[:] = col * (1 - w[..., None]) + np.array([.16, .095, .075]) * w[..., None]
def eyes(col, orm, detail, part, pos, PT, T):
    """own paint on the eyeballs, centred on the iris of the detailed eye"""
    E = T['eye']; H = np.load(P / 'work/head.npz'); mix = lambda x, y, t: x * (1 - t)[:, None] + np.asarray(y) * t[:, None]
    for s in 'LR':
        m = PT[part] == f'Eye.{s}'; i = H[f'Iris.{s}|v']; cx, cz = (i[:, 0].min() + i[:, 0].max()) / 2, (i[:, 2].min() + i[:, 2].max()) / 2; R = np.linalg.norm(i[:, [0, 2]] - [cx, cz], axis=1).max() * E['iris']; X = pos[m]; dx, dz = X[:, 0] - cx, X[:, 2] - cz; r = np.hypot(dx, dz); a = np.arctan2(dz, dx)
        c = np.tile(E['white'], (m.sum(), 1)); c = mix(c, [.68, .42, .37], ss(.0085, .0135, np.abs(dx)) * .55); fib = .5 + .5 * np.sin(a * 23 + 3 * np.sin(a * 5)); ir = np.outer(.80 + .35 * fib, E['rgb']) * (1 + .4 * ss(-.2 * R, -R, dz))[:, None]; ir = mix(ir, np.array(E['rgb']) * [1.25, 1.05, .7], ss(.62 * R, .40 * R, r) * .5); ir = mix(ir, [.07, .09, .085], ss(.78 * R, R, r) * .9); c = mix(c, ir, 1 - ss(.94 * R, 1.06 * R, r)); c = mix(c, [.012, .012, .014], 1 - ss(.33 * R, .42 * R, r))
        hl = np.hypot(dx + .30 * R, dz - .06 * R); c = mix(c, [.92, .93, .93], 1 - ss(.08 * R, .17 * R, hl)); dp = np.interp(np.abs(X[:, 0]) * 1000, UPPER[:, 0], UPPER[:, 1]) - X[:, 2] * 1000; c = c * ((1 - E['lid'] * ss(3.0, .8, dp)) * (1 - .8 * ss(1.1, .4, dp)))[:, None]; col[m] = c; orm[m] = [.5, .24, 0]; detail[m] = 0
def hair(col, own, pn, name, pos, nor, cav_, h, see, a, T):
    """copper hair with dark hollows and light ridges exactly on the baked strands: near AO of the detailed hair (fine: between strands, wide: between locks) finds its place in a three-colour ramp. Side pieces keep the painter's strands, the inside is dark"""
    t = T['hair']; hr = pn == 'Hair'; big = hr & (name == 'Hair'); inner = big & ((nor[..., 0] * pos[..., 0] + nor[..., 1] * (pos[..., 1] + .02)) < .10 * np.hypot(pos[..., 0], pos[..., 1] + .02)); inner = gf((inner & own).astype('f4'), 2) / np.maximum(gf(own.astype('f4'), 2), 1e-3); k = big & own & (inner < .3); K = k.astype('f4'); bl = lambda x, s: gf(np.where(k, x, 0), s) / np.maximum(gf(K, s), 1e-3); rank = lambda x: np.interp(x, np.percentile(x[k], [4, 25, 50, 75, 96]), [0, .25, .5, .75, 1])
    nx, ny = bl(a[..., 0], 7), bl(a[..., 1], 7); lock = bl((np.gradient(nx, axis=1) - np.gradient(ny, axis=0)), 5); lock = lock * ss(4, 16, ndimage.distance_transform_edt(own)); u = np.clip(t['strand'] * rank(bl(cav_, .8)) + t['lock'] * (.5 * rank(bl(cav_, 9)) + .5 * rank(lock)) + t['fine'] * np.clip(h, -.3, .3), 0, 1)
    D, M, R = (np.array(t[x]) / 255 for x in ('deep', 'mid', 'ridge')); ramp = lambda u: np.where(u[..., None] < .5, D + (M - D) * ss(0, 1, 2 * u)[..., None] ** .9, M + (R - M) * ss(0, 1, 2 * u - 1)[..., None]); lum = col @ L; side = np.clip(.5 + (lum / np.median(lum[hr & own & ~big]) - 1) * .9, 0, 1); inn = np.clip(.16 + .5 * np.clip(h, -.3, .3), 0, .5); X = pos * 1000; q = X[..., 1] + 2.2 * np.sin(X[..., 2] / 11) + .25 * X[..., 2]; st = .6 * noise1(q / 2.0 + 700, 5) + .4 * noise1(q / 4.5 + 700 + X[..., 2] / 60, 6); side = np.clip(.42 + .45 * (side - .5) + .24 * st, 0, 1); u = np.where(big, u * (1 - inner) + inn * inner, side * .9); c = ramp(u) * (t['root'] + (1 - t['root']) * ss(1.612, 1.555, pos[..., 2]))[..., None]; col[hr] = c[hr]; x, y, z = np.abs(X[..., 0]), X[..., 1], X[..., 2]
    scalp = (pn == 'Head') & (y > -66) & (z > 1545) & (x < 73.5 - .0 * z); w = scalp * np.maximum(ss(1598, 1602, z + .10 * (y + 40)) * ss(72, 70.5, x), ss(-24, -17, y) * ss(1545, 1560, z) * ss(71, 68, x)) * ss(-66, -61, y); r = ramp(np.clip(.24 + .13 * st, 0, 1)); col[:] = col * (1 - w[..., None]) + r * w[..., None]      # skin over and behind the ear is hair root, not bare scalp
    brow = ((pn == 'Head') & (y < -60)) * (.30 * ss(1637, 1645, z)); col[:] = np.clip(col * (1 + brow[..., None] * [1, 1.15, 1.25]), 0, 1)      # the forehead under the band is no dark strip: a coarser band shows some of it
    print('scalp painted', int((w > .5).sum()));  print('hair: hollows under .25', round(float((u[k] < .25).mean()), 2), 'ridges over .75', round(float((u[k] > .75).mean()), 2), 'inside', round(float((inner[big & own] > .5).mean()), 2), 'colour', (255 * np.median(col[k], 0)).round())
