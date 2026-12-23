"""The head after STOP B (called by compose.py): old brows and the scratch beside the right eye painted out, new calm brows, less hollow under them, own hair colour with its dye weight."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; gf = ndimage.gaussian_filter; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def lid():
    """the edge of the lid opening, |x| and height in mm: the open border loop of the head round the eyes"""
    g = np.load(P / 'work/final.npz'); F = g['f'][g['part'][g['f'][:, 0]] == [str(x) for x in g['parts']].index('Head')]; V = np.round(g['v'] * 1e5).astype(int); _, u = np.unique(V, axis=0, return_inverse=True); u = u.ravel(); E = {}
    for t in F:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): E.setdefault((min(u[a], u[b]), max(u[a], u[b])), []).append(a); E[(min(u[a], u[b]), max(u[a], u[b]))][-1:] = [(a, b)]
    i = np.unique([x for e in E.values() if len(e) == 1 for x in e[0]]); p = g['v'][i]; p = p[(p[:, 0] > .010) & (p[:, 0] < .048) & (p[:, 1] < -.07) & (p[:, 2] > 1.530) & (p[:, 2] < 1.556)]; return np.c_[p[:, 0], p[:, 2]] * 1000
def noise1(u, seed): r = np.random.default_rng(seed).normal(size=4096); r /= r.std(); return np.interp(np.mod(u, 4095), np.arange(4096), r)
LID = lid()
UPPER = LID[LID[:, 1] > np.interp(LID[:, 0], [LID[:, 0].min(), LID[:, 0].max()], [LID[LID[:, 0].argmin(), 1], LID[LID[:, 0].argmax(), 1]]) - .05]; UPPER = UPPER[np.argsort(UPPER[:, 0])]
def under_lid(p):
    """how far below the upper lid (mm) a point of the eyeball lies, seen from the front"""
    return np.interp(np.abs(p[:, 0]) * 1000, UPPER[:, 0], UPPER[:, 1]) - p[:, 2] * 1000
def brow_line(x):
    """height of the middle of the brow and its half width (mm) at |x| mm"""
    return np.interp(x, [11, 16, 22, 30, 37, 43, 48, 53], [1563.9, 1565.1, 1566.8, 1569.3, 1571.0, 1571.5, 1569.7, 1565.2]), np.interp(x, [11, 16, 22, 30, 37, 43, 48, 53], [2.1, 2.7, 2.9, 2.7, 2.3, 1.85, 1.3, .5])
def cache(pos, m): return dict(x=np.abs(pos[m][:, 0]) * 1000, s=pos[m][:, 0] * 1000, z=pos[m][:, 2] * 1000)
def paint_out(col, rel, own, pn, pos):
    """skin where the painter's brows were and over the short dark line at the inner corner of each eye"""
    m = own & (pn == 'Head') & (pos[..., 1] < -.075) & (pos[..., 2] > 1.52) & (pos[..., 2] < 1.60) & (np.abs(pos[..., 0]) < .066); q = cache(pos, m); x, z = q['x'], q['z']; mid = np.interp(x, [10, 20, 38, 51, 56], [1563.5, 1564.3, 1567.2, 1561.5, 1559]); half = np.interp(x, [10, 20, 38, 51, 56], [5.2, 5.8, 5.4, 4.2, 3.0])
    w = ss(1.35, .95, np.abs(z - mid) / half) * ss(7, 10, x) * ss(59, 55, x)
    def line(a, b, r): a, b = np.array(a, float), np.array(b, float); e = b - a; t = np.clip(((x - a[0]) * e[0] + (z - a[1]) * e[1]) / (e @ e), 0, 1); return ss(1.6 * r, .8 * r, np.hypot(x - a[0] - t * e[0], z - a[1] - t * e[1]))
    lines = np.maximum(line((8.2, 1539.6), (14.6, 1532.), 1.7), line((55, 1540), (57.5, 1520), 2.4)); scar = line((10, 1533.5), (31, 1528.5), 2.6); total = np.zeros(own.shape, 'f4'); total[m] = np.maximum(w, lines)
    def fill(w, src, p):
        W = np.zeros(own.shape, 'f4'); W[m] = w; zone = W > .02; src = src & m & ~ndimage.binary_dilation(total > .02, iterations=3); k = zone & m; dd, i = cKDTree(pos[src][::5]).query(pos[k], k=220); g = 1 / (dd + .0012) ** p; c = gf(col, (2, 2, 0))[src][::5]; base = (c[i] * g[..., None]).sum(1) / g.sum(1)[:, None]
        grain = 1 + .075 * gf(np.random.default_rng(3).normal(size=own.shape), 1.1)[k]; t = W[k][:, None]; col[k] = col[k] * (1 - t) + base * grain[:, None] * t; rel[k] *= 1 - W[k]; print('painted out', int((W > .5).sum()), 'texels from', int(src.sum()))
    fill(w, pos[..., 2] > 1.5555, 2.5); fill(lines, own, 3.); W = np.zeros(own.shape, 'f4'); W[m] = np.maximum(np.maximum(w * .8, lines), scar); rel[m] *= 1 - scar; return W
def calm(a, ao, W, own, pn, pos):
    """the hollow between brow and lid: a little less shade and relief; none where something was painted out"""
    x, z = np.abs(pos[..., 0]) * 1000, pos[..., 2] * 1000; m = own & (pn == 'Head') & (pos[..., 1] < -.075); h = m * ss(7, 11, x) * ss(34, 22, x) * ss(1549, 1554, z) * ss(1568, 1563, z); w = np.maximum(.45 * h, .85 * gf(W, 2))[..., None]; a[:] = a * (1 - w) + np.array([0, 0, 1]) * w; ao[:] = ao + (1 - ao) * .5 * h; return h
def brows(col, orm, detail, h, own, pn, pos):
    """hollow lighter, then the new brows hair by hair; returns the dye weight of brows and lashes"""
    m = own & (pn == 'Head') & (pos[..., 1] < -.07) & (pos[..., 2] > 1.53) & (pos[..., 2] < 1.60); q = cache(pos, m); x, z = q['x'], q['z']; up = m & (pos[..., 2] > 1.574) & (pos[..., 2] < 1.582) & (np.abs(pos[..., 0]) < .035); skin = np.median(col[up], 0); col[:] = col + (skin * .96 - col) * (np.clip(h, 0, 1) * .38)[..., None]
    c, half = brow_line(x); v = (z - c) / half; lean = np.interp(x, [11, 22, 36, 52], [1.5, .75, .15, -.35]); u = x - lean * 0 - (z - c) * lean; tex = .6 * noise1(u / .62 + 40 * (q['s'] > 0), 5) + .4 * noise1(u / 1.3, 6); body = ss(1.45, .25, np.abs(v + .06 * tex)) * ss(8.5, 15.5, x) * ss(54, 47, x); w = np.clip(body * (.93 + .02 * tex), 0, .95); e = np.zeros(own.shape, 'f4'); e[m] = w
    col[:] = col * (1 - e[..., None]) + np.array([.130, .082, .068]) * e[..., None]; orm[..., 1] = orm[..., 1] * (1 - e) + .7 * e
    rim = LID[LID[:, 1] > np.interp(LID[:, 0], [LID[:, 0].min(), LID[:, 0].max()], [LID[LID[:, 0].argmin(), 1], LID[LID[:, 0].argmax(), 1]]) - .05]; rim = rim[np.argsort(rim[:, 0])]; rim = np.vstack([rim, [rim[-1, 0] + 5.0, rim[-1, 1] + 2.4]]); dl = np.full(len(x), 9.); wd = np.interp(x, [rim[0, 0], rim[0, 0] + 8, rim[-2, 0], rim[-1, 0]], [.45, .95, 1.25, .3])
    for a_, b_ in zip(rim[:-1], rim[1:]): e_ = b_ - a_; t = np.clip(((x - a_[0]) * e_[0] + (z - a_[1]) * e_[1]) / (e_ @ e_), 0, 1); dl = np.minimum(dl, np.hypot(x - a_[0] - t * e_[0], z - a_[1] - t * e_[1]))
    w = np.zeros(own.shape, 'f4'); w[m] = ss(1.5, .7, dl / wd) * .95; col[:] = col * (1 - w[..., None]) + np.array([.070, .048, .052]) * w[..., None]      # upper lash line, running out upwards beyond the corner
    lash = np.zeros(own.shape, 'f4'); lash[m] = ss(14, 17, x) * ss(46, 43, x) * ss(1535, 1537, z) * ss(1553, 1551, z) * ss(.21, .12, col[m] @ L); print('brow texels', int((e > .3).sum()), 'lash', int((lash > .3).sum())); return np.maximum(.42 * e, .05 * lash)
def hair(col, own, pn, pos, nor, T):
    """colour, height and dye weight of the hair"""
    F = np.load(P / 'work/repaint/hair_flow.npz'); k = F['mask']; i = tuple(ndimage.distance_transform_edt(~k, return_distances=False, return_indices=True)); m = pn == 'Hair'; get = lambda n: F[n][i][m]; wide, tone, mid, fine, edge, down = (get(n) for n in ('lock', 'tone', 'mid', 'fine', 'edge', 'down')); k_ = k.astype('f4'); edge = (gf(np.where(k, np.minimum(F['edge'], .02), 0), 5) / np.maximum(gf(k_, 5), 1e-3))[i][m]; N = nor[m]; lock = ss(-1.5, 1.1, .75 * wide + .6 * mid); strand = .9 * fine + .4 * mid
    t = T['hair']; f = (t['valley'] + (1 - t['valley']) * lock) * (1 + t['tone'] * np.clip(tone, -2, 2)) * (1 + t['strand'] * np.clip(strand, -2.2, 2.2)); light = t['light'] * lock ** 2 * ss(-.05, .75, N[:, 2]) * (1 + .5 * t['strand'] / .09 * np.clip(strand, -1.5, 1.5) * .3); f = (f + light) * (.80 + .20 * ss(.012, .035, down)) * (.88 + .12 * ss(.004, .018, edge)); c = np.outer(f, t['rgb']); c *= np.array([1, 1, 1]) + np.outer(np.clip(tone, -2, 2), [.03, 0, -.02])
    sk = own & (pn == 'Head') & (pos[..., 1] < -.09) & (pos[..., 2] > 1.578) & (pos[..., 2] < 1.60); skin = np.median(col[sk], 0) * .45; thin = ss(t['thin'], .0, edge * 1000); w = np.clip(ss(.30, 1.0, thin + .20 * np.clip(strand, -2, 2) * (thin > 0)) * .60, 0, .60); col[m] = c * (1 - w)[:, None] + skin * w[:, None]
    up = np.zeros(own.shape, 'f4'); up[m] = lock * t['height'][0] + strand * t['height'][1]; dye = np.zeros(own.shape, 'f4'); dye[m] = 1 - w; print('hair: thinned texels', int((w > .2).sum()), 'tone', c.mean(0).round(3)); return gf(up, .8), dye
