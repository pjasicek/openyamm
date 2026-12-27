"""Finishing round after STOP B: small corrections of paint and bakes, called by compose.py before it sets the colours (before) and after (after). All in the old positions (geo.raster), so that every picture stays on its texels.
before(): thread curls on tunic and back, red scratches on the left hand, the belt's edge, the sole. after(): black texels of the beard, dark finger tips, the light patch on the sleeves."""
import numpy as np
from geo import P
from scipy import ndimage
from scipy.spatial import cKDTree
G = ndimage.gaussian_filter; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# thread curls painted on the tunic: texel x, y in the 2048 map, radius
CURLS = [(228, 712, 24), (334, 721, 24), (360, 808, 24), (191, 959, 26), (623, 1627, 32), (500, 1881, 26), (633, 1924, 28)]
def low(a, m, s): w = np.maximum(G(m.astype('f4'), s), 1e-4); return np.stack([G(a[..., c] * m, s) for c in range(3)], -1) / w[..., None] if a.ndim == 3 else G(a * m, s) / w
def clone(col, h, spots, ok):
    """each spot takes the fine structure of a clean place of the same chart near it, on the broad colour of its own surroundings"""
    H = 200; bad = np.zeros(ok.shape, bool)
    for x, y, r in spots: yy, xx = np.ogrid[:ok.shape[0], :ok.shape[1]]; bad |= (xx - x) ** 2 + (yy - y) ** 2 < (r * 1.15) ** 2
    for x, y, r in spots:
        y0, x0 = max(y - H, 0), max(x - H, 0); w = (slice(y0, y + H), slice(x0, x + H)); c, o, b = col[w], ok[w], bad[w]; base = low(c, o & ~b, 14); fine = c / np.maximum(low(c, o, 7), .01); yy, xx = np.mgrid[:c.shape[0], :c.shape[1]]; cy, cx = y - y0, x - x0; d = np.hypot(yy - cy, xx - cx); disc = np.argwhere(d < r * 1.3); best = None
        for a in np.arange(0, 2 * np.pi, .26):
            for q in (2.6, 3.2, 3.8, 4.6):
                dy, dx = int(q * r * np.sin(a)), int(q * r * np.cos(a)); s = disc + (dy, dx)
                if s.min() < 0 or (s >= c.shape[:2]).any() or not o[tuple(s.T)].all() or b[tuple(s.T)].any(): continue
                e = np.abs(np.log(np.maximum(base[tuple(s.T)] @ L, .01) / np.maximum(base[tuple(disc.T)] @ L, .01))).mean()
                if best is None or e < best[0]: best = (e, dy, dx)
        if best is None: print('NO clean place for spot', x, y); continue
        m = d < r * 1.3; k = (1 - ss(r * .85, r * 1.25, d[m]))[:, None]; i = np.argwhere(m) + best[1:]; c[m] = c[m] * (1 - k) + (base[m] * fine[tuple(i.T)]) * k; hh = h[w]; hh[m] = hh[m] * (1 - k[:, 0]) + hh[tuple(i.T)] * k[:, 0]
def before(which, q, R, own, near, col, h, ao, cav, nb, mat, lin, mn, pn, fam, pos):
    if which == 'Head':
        # the baked relief belongs to the corner normals of the freeze: flat where finish_mesh.py turned them round, and where the bake points away from the surface
        o, n = (np.load(P / x)['cn'][q['tri']].astype(float) for x in ('work/freeze/rig_stopB.npz', 'work/rig.npz')); turn = np.degrees(np.arccos(np.clip((o * n).sum(2) / np.linalg.norm(o, axis=2) / np.linalg.norm(n, axis=2), -1, 1))).max(1); m = np.char.startswith(pn, 'Beard') | np.char.startswith(pn, 'Moustache'); w = np.clip(np.maximum(ss(6, 25, turn)[R['face'][near]], ss(.55, .25, nb[..., 2]) * m), 0, 1); w = np.maximum(w, G(w, 1.2) * m); nb[:] = nb * (1 - w[..., None]) + np.array([0, 0, 1.]) * w[..., None]; print('beard: relief flattened on', round(float((w > .5).sum() / m.sum()), 3), 'of it'); return
    F = R['face'][near]; cloth = (mat == mn.index('cloth')) & (pn == 'Tunic') & own & ~lin; clone(col, h, CURLS, cloth)
    # scratches: thin and redder than the skin round them
    m = (pn == 'Hand.L') & own; red = np.log(np.maximum(col[..., 0], .02) / np.maximum(col[..., 1], .02)); d = np.where(m, red - low(red, m, 9), 0); s = G(d, .8) > .075; lab, n = ndimage.label(s, np.ones((3, 3))); k = np.zeros(s.shape, bool); got = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        a = lab[sl] == i; sy, sx = a.shape
        if np.hypot(sy, sx) > 22 and a.sum() < .45 * sy * sx + 60: k[sl] |= a; got.append((sl[1].start, sl[0].start, sx, sy))
    print('scratches on the left hand (x, y, w, h):', got); k = ndimage.binary_dilation(k, iterations=4) & m; w = np.clip(G(k.astype('f4'), 1.5) * 1.6, 0, 1)[..., None]; fill = low(col, m & ~k, 6); col[m] = (col * (1 - w) + fill * w)[m]; h[m] = (h * (1 - w[..., 0]))[m]
    # belt: the detailed belt is round, the game's belt has 20 flat facets, so its sewn edge came out as a scalloped line. The outer 17 % at both edges mirror the plain leather inside them, with one straight worn edge
    b = pn == 'Belt'; tv = q['v'][q['f']]; n = np.cross(tv[:, 1] - tv[:, 0], tv[:, 2] - tv[:, 0]); n = (n / np.linalg.norm(n, axis=1)[:, None])[F]; X = pos[b]; a = np.arctan2(X[:, 1] + .03, X[:, 0]); sag = -.005 * np.maximum(0, -np.sin(a)) ** 2; t = (X[:, 2] - sag - .6255) / (.7225 - .6255); u = a * .19
    outer = (np.abs(n[b][:, 2]) < .55); e = np.minimum(t, 1 - t); src = outer & (e > .19); E = .19; tt = np.where(t < .5, np.maximum(2 * E - t, E + .01), np.minimum(2 - 2 * E - t, 1 - E - .01)); do = (e < E) | ~outer; tr = cKDTree(np.c_[u, t * .097][src]); i = tr.query(np.c_[u, np.where(t < .5, np.clip(tt, E, 2 * E), np.clip(tt, 1 - 2 * E, 1 - E)) * .097][do])[1]; ib = np.flatnonzero(b.ravel()); sb, db = ib[src][i], ib[do]; k = (1 - ss(E * .86, E, e[do])) * outer[do] + ~outer[do]
    for A in (col, nb): f = A.reshape(-1, 3); f[db] = f[db] * (1 - k)[:, None] + f[sb] * k[:, None]
    for A in (h, ao, cav): f = A.reshape(-1); f[db] = f[db] * (1 - k) + f[sb] * k
    wear = 1 + .22 * np.exp(-((e - .012) / .016) ** 2) * outer - .22 * np.exp(-((e - .075) / .012) ** 2) * outer; col[b] *= wear[:, None]; nb[b] = nb[b] * [.35, .35, 1]; print('belt texels', int(b.sum()), 'edge', int(do.sum()))
    # sole: one stuff, no bake of the old shape
    m = mat == mn.index('sole'); md = np.median(col[m & own], 0); g = np.random.default_rng(5).normal(size=m.shape); g = G(g, 1.4) / .2 + G(g, 6) / .09; col[m] = md * (1 + .05 * np.clip(g[m], -3, 3))[:, None]; ao[m] = np.maximum(ao[m], .9); cav[m] = .8; nb[m] = [0, 0, 1]; h[m] = 0
    m = np.char.startswith(pn, 'Boot.') & (pos[..., 2] < .075); f = (1 - ss(.045, .075, pos[..., 2][m])); ao[m] = np.maximum(ao[m], .80 * f); cav[m] = np.maximum(cav[m], .72 * f)      # the slit over the old sole
def wide(c, k, pos, m, sig):
    """mean of c over the texels k round every texel of m, in space"""
    lo = pos[m].min(0) - .03; st = sig / 2.5; sh = np.ceil((pos[m].max(0) + .03 - lo) / st).astype(int); k = k & (pos >= lo).all(-1) & (pos < lo + st * sh).all(-1); i = np.ravel_multi_index(tuple(((pos[k] - lo) / st).astype(int).T), sh); bl = lambda w: G(np.bincount(i, w, minlength=sh.prod()).reshape(sh), 2.5); u = ((pos[m] - lo) / st - .5).T; s = lambda w: ndimage.map_coordinates(bl(w), u, order=1, mode='nearest'); return s(c[k]) / np.maximum(s(np.ones(k.sum())), 1e-6)
def after(which, q, own, col, pn, pos, lin, W, NM, face, ao):
    lum = col @ L
    if which == 'Head':
        m = np.char.startswith(pn, 'Beard') | np.char.startswith(pn, 'Moustache'); md = np.median(lum[m & own]); b = low(lum, m & own, 5); dark = m & (b < .66 * md); good = m & own & ~ndimage.binary_dilation(dark, iterations=3) & (b > .8 * md); T = cKDTree(pos[good][::2]); X = pos[dark]; d0, i0 = T.query(X * [-1, 1, 1]); d1, i1 = T.query(X); use = np.where(d0 < d1 + .004, i0, i1); C = col[good][::2][use]; t = (1 - ss(.42 * md, .66 * md, b[dark]))[:, None]; shade = (.85 + .15 * np.clip(ao[dark], 0, 1))[:, None]; col[dark] = col[dark] * (1 - t) + C * shade * t; l = col[m] @ L; col[m] *= (np.maximum(l, .50 * md) / np.maximum(l, 1e-4))[:, None].clip(1, 6); l = col[m] @ L; z = l < .45 * md; c = col[m]; c[z] = np.array([.062, .055, .052]); col[m] = c
        v0 = np.load(P / 'work/freeze/rig_stopB.npz')['v'][q['f']]; plug = ((np.abs(np.abs(v0[..., 0]) - .038) < 1e-4) & (v0[..., 2] > 1.07) & (v0[..., 2] < 1.12) & (v0[..., 1] < -.04)).all(1) & (q['part'] == 'Skin'); assert plug.sum() == 12, plug.sum(); k = plug[face]; g = np.random.default_rng(3).normal(size=k.shape); g = G(g, (6, .8)); g /= g.std(); col[k] = np.median(col[m & own], 0) * (.8 + .18 * np.clip(g[k], -2, 2))[:, None]      # the plug under the jaw
        print('beard: median luma', round(float(md), 3), 'dark texels painted anew', int(dark.sum()), 'of', int(m.sum()), 'left under a third of it', int(((col[m] @ L) < .3 * md).sum()))
    else:
        tips = [i for i, n in enumerate(NM) if 'Finger' in n and n.endswith('3')]; wt = W[q['f']][:, :, tips].sum(2).mean(1)[face]
        for s in 'LR':
            m = (pn == 'Hand.' + s) & ~lin; k = m & own; b = wide(lum, k, pos, m, .006); md = np.median(lum[k]); f = np.clip(.92 * md / np.maximum(b, .02), 1, 2.2); t = ss(.35, .75, wt[m]) * .9; col[m] = np.clip(col[m] * (1 + (f - 1) * t)[:, None], 0, 1); print('finger tips', s, 'share', round(float((t > .5).mean()), 2), 'lightened up to', round(float((1 + (f - 1) * t).max()), 2))
        m = (pn == 'Tunic') & ~lin & (np.abs(pos[..., 0]) > .20) & (pos[..., 2] > .86); k = m & own; a, b = wide(lum, k, pos, m, .010), wide(lum, k, pos, m, .040); f = np.clip(1.12 * b / np.maximum(a, .02), .5, 1); col[m] *= f[:, None]; print('sleeves: light patches down to', round(float(f.min()), 2))
