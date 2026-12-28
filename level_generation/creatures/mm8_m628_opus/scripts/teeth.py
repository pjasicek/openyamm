"""Panel round 3, last point: two rows of sixteen single teeth instead of eleven tiles, on the same arch, at the same height. Uses the 63 points of each old row again (17 at the gum, 17 between the teeth, 12 on the crowns' middles, 17 behind);
the last two molars of each side have no point of their own. New places in the head's picture: 8 pieces of four teeth, packed into what the old pieces and gaps leave free. build() is called by panelfix.py, paint() and roots() by last.py."""
import math
from pathlib import Path
import numpy as np
from scipy import ndimage
P = Path(__file__).resolve().parents[1]; unit = lambda x: x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
WID = dict(U=[8.6, 6.7, 7.7, 7.0, 6.8, 10.2, 9.6, 8.6], L=[5.6, 6.2, 7.0, 7.1, 7.3, 11.0, 10.4, 9.6]); ARCH = dict(U=(.0338, -.1200, -.066), L=(.0322, -.1185, -.064)); D = dict(U=1, L=-1)
EDGE = dict(U=([0, 10, 18, 24, 30, 36], [1662.0, 1662.3, 1663.5, 1664.8, 1666.5, 1668.2]), L=([0, 10, 16, 22, 28, 34], [1657.2, 1657.8, 1658.6, 1659.6, 1660.9, 1662.4])); TOP, LEDGE = 13.0, 2.4
def row(k):
    """Teeth of a row from his right to his left: arc places of the boundaries, middles, tips (mm above the row's line, minus = longer) and the arch as a function of the arc (mm)."""
    w, y0, y1 = ARCH[k]; a = np.linspace(-math.pi / 2, math.pi / 2, 4001); C = np.c_[w * np.sin(a), y1 + (y0 - y1) * np.maximum(np.cos(a), 0) ** .85] * 1000; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; L -= L[2000]; half = np.interp(-67.5, C[:2001, 1][::-1], -L[:2001][::-1]); r = np.random.default_rng(628 if k == 'U' else 629)
    ws = [np.array(WID[k]) * r.uniform(.95, 1.05, 8) for _ in 'RL']; ws = [x * half / x.sum() for x in ws]; B = np.r_[-np.cumsum(ws[0])[::-1], 0, np.cumsum(ws[1])]; kind = np.r_[np.arange(8)[::-1], np.arange(8)]; tip = r.uniform(-.55, .40, 16) + np.where(kind == 2, -.75, 0) + np.where(kind == 1, .45, 0) + np.where(kind > 4, .2, 0)
    pt = lambda s: np.c_[np.interp(s, L, C[:, 0]), np.interp(s, L, C[:, 1])]; nr = lambda s: (lambda t: np.c_[t[:, 1], -t[:, 0]])(unit(pt(np.asarray(s) + .3) - pt(np.asarray(s) - .3))); return dict(B=B, M=(B[1:] + B[:-1]) / 2, W=np.diff(B) / 2, kind=kind, tip=tip, pt=pt, nr=nr, edge=lambda s: np.interp(np.abs(pt(s)[:, 0]), *EDGE[k]), tone=r.uniform(-1, 1, (16, 3)), seed=int(r.integers(1e6)))
def build(V, W, F, part, parts):
    """Moves the points, returns {row: (faces, local places (arc mm, height mm) of the corners, corner normals)}"""
    out = {}
    for k in 'UL':
        idx = np.unique(F[part == parts.index(f'Teeth.{k}')]); assert len(idx) == 63; q = row(k); d = D[k]; mid = np.nonzero(q['kind'] < 6)[0]; assert len(mid) == 12; s = np.r_[q['B'], q['B'], q['M'][mid], q['B']]; h = np.r_[np.full(17, TOP), np.full(17, .9), q['tip'][mid], np.full(17, -LEDGE)]; inn = np.r_[np.full(17, .9), np.full(17, .7), np.full(12, -1.7), np.full(17, 8.0)]; z = np.r_[np.full(17, TOP), np.full(17, .9), q['tip'][mid], np.full(17, 2.8)]
        xy = q['pt'](s) - q['nr'](s) * -inn[:, None] * -1; V[idx] = np.c_[xy, q['edge'](s) + d * z] / 1000; W[idx] = W[idx[0]]; G, T, I = idx[:17], idx[17:34], idx[46:]; m = {int(t): idx[34 + i] for i, t in enumerate(mid)}; loc = dict(zip(idx.tolist(), np.c_[s, h])); f = []
        for t in range(16):
            a, b = t, t + 1
            f += [(G[a], T[a], m[t]), (G[a], m[t], G[b]), (G[b], m[t], T[b]), (T[a], I[a], m[t]), (m[t], I[a], I[b]), (m[t], I[b], T[b])] if t in m else [(G[a], T[a], T[b]), (G[a], T[b], G[b]), (T[a], I[a], I[b]), (T[a], I[b], T[b])]
        f = np.array(f); L_ = np.array([[loc[int(x)] for x in t] for t in f]); led = (L_[:, :, 1] < -2).any(1); nr = np.concatenate([np.c_[q['nr'](t[:, 0]), np.zeros(3)] for t in L_]).reshape(-1, 3, 3); g = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); want = np.where(led[:, None], [[0, 0, -d]], nr.mean(1)); fl = (g * want).sum(1) < 0; f[fl] = f[fl][:, ::-1]; L_[fl] = L_[fl][:, ::-1]; nr[fl] = nr[fl][:, ::-1]; nr = unit(nr + [0, 0, -.12 * d]); nr[led] = unit(nr[led] * .5 + [0, 0, -d]); out[k] = (f, L_, nr)
    return out
def pack(uv, new, N=1024, margin=4):
    """uv: the other faces' places (origin at the lower left). Largest common scale at which the eight pieces fit; fixed order, so always the same answer."""
    from raster import tri_raster
    occ = np.zeros((N, N), bool)
    for _, r, c, _b in tri_raster((uv * [1, -1] + [0, 1]) * N, N, N): occ[r, c] = True
    occ = ndimage.binary_dilation(occ, iterations=margin); occ[:margin] = occ[-margin:] = True; occ[:, :margin] = occ[:, -margin:] = True; P_ = []
    for k in 'UL':
        q = row(k)
        for g in range(4): P_.append((k, g, q['B'][4 * g], q['B'][4 * g + 4]))
    P_.sort(key=lambda p: p[2] - p[3])
    for sc in np.arange(4.2, 1.2, -.1):
        o = occ.copy(); R = []; ok = True
        for k, g, a, b in P_:
            w, h = int(math.ceil((b - a) * sc)) + 1, int(math.ceil((TOP + LEDGE) * sc)) + 1; best = None
            for rot, (hh, ww) in ((0, (h, w)), (1, (w, h))):
                I = np.pad(o.astype(int).cumsum(0).cumsum(1), ((1, 0), (1, 0))); S = I[hh:, ww:] - I[:-hh, ww:] - I[hh:, :-ww] + I[:-hh, :-ww]; r, c = np.nonzero(S == 0)
                if len(r): i = np.argmin(r + c * 1e-4); best = (rot, r[i], c[i], hh, ww); break
            if best is None: ok = False; break
            rot, r, c, hh, ww = best; o[max(r - margin, 0):r + hh + margin, max(c - margin, 0):c + ww + margin] = True; R.append((k, g, a, b, rot, r, c, hh, ww))
        if ok: return float(sc), R
    raise SystemExit('teeth: no room')
def place(sc, rect, s, h, N=1024):                         # arc, height (mm) -> pixel column, row (row 0 on top)
    k, g, a, b, rot, r, c, hh, ww = rect; x = (s - a) * sc; y = (TOP - h if k == 'U' else h + LEDGE) * sc; return (c + x, r + y) if not rot else (c + y, r + hh - 1 - x)
def local(sc, rect, col, rw):
    k, g, a, b, rot, r, c, hh, ww = rect; x, y = (col - c, rw - r) if not rot else (r + hh - 1 - rw, col - c); return a + x / sc, (TOP - y / sc if k == 'U' else y / sc - LEDGE)
def profile(q, k, s, h):
    """tooth number, distance inside its outline (mm), height of the crown (mm), sideways place -1..1"""
    t = np.clip(np.searchsorted(q['B'], s) - 1, 0, 15); du = s - q['M'][t]; w = q['W'][t]; kd = q['kind'][t]; tip = q['tip'][t]; side = np.where(q['M'][t] > 0, 1, -1); hw = w * np.interp(h, [-1, 1.2, 3.2, 6.5, 9.0, 13], [.85, .94, .985, .92, .78, .64]); x = np.clip(np.abs(du) / np.maximum(hw, .1), 0, 1.6); far = du * side > 0
    rise = np.where(kd < 2, .35 * x ** 2 + np.where(far, 1.5, .7) * x ** 5, np.where(kd == 2, 1.9 * x ** 1.35, np.where(kd < 5, 1.5 * x ** 1.8, .45 - .45 * np.cos(np.clip(x, 0, 1) * 2 * np.pi) + .9 * x ** 6))); chip = ((t == 5) & (k == 'U')) | ((t == 9) & (k == 'L')); rise = rise + chip * np.where(k == 'U', 1.7, 1.1) * ss(-.1, .75, du / w * np.where(k == 'U', 1, -1))
    d = np.minimum((hw - np.abs(du)), (h - tip - rise) * .9); H = 2.0 * np.maximum(1 - np.clip(x, 0, 1) ** 2.4, 0) ** .55 * ss(-.1, 1.8, h - tip - rise) * np.interp(h, [0, 3, 9.5, 11.5], [.80, 1, .86, .55]); two = kd > 4; H = H - two * .35 * np.exp(-(du / (.16 * w)) ** 2) * ss(8, 3, h); return t, d, H, du / w
def paint(col, orm, h_, relief, bone, noise, N=2048):
    """Colour, answer to light and height of the crowns into the full pieces (gutters included)."""
    z = np.load(P / 'work/teeth_uv.npy', allow_pickle=True).item(); f = N // 1024; sc = z['sc']
    flat = noise; noise = lambda X, cell, seed: flat(X.reshape(-1, 3), cell, seed).reshape(X.shape[:-1])
    for rect in z['rects']:
        k, g, a, b, rot, r, c, hh, ww = rect; R, C = np.mgrid[max(r - 3, 0) * f:(r + hh + 3) * f, max(c - 3, 0) * f:(c + ww + 3) * f]; s, h = local(sc, rect, (C + .5) / f, (R + .5) / f); s = np.clip(s, a, b); q = row(k); t, d, H, u = profile(q, k, s, h); X = np.stack([s / 1000, h / 1000, np.full(s.shape, .3 * (k == 'U'))], -1); n1, n2 = noise(X, .0016, q['seed'] % 97), noise(X, .005, q['seed'] % 89); fine = noise(X * [1, .12, 1], .0005, 41); kd = q['kind'][t]; tn = q['tone'][t]
        crown = ss(-.05, .30, d); neck = ss(6.6, 9.8, h + .5 * n1); wear = ss(2.2, .2, h - q['tip'][t]); base = np.asarray(bone) * [1.13, 1.09, .99] * (1 + .085 * tn[..., :1]) * (1 + .05 * tn[..., 1:2] * np.array([1, 0, -1.6])); lum = (1 - .10 * neck) * (1 + .07 * wear) * (1 + .05 * n2 + .035 * fine) * (.42 + .58 * ss(0, 1.5, d)); c_ = base * lum[..., None]; c_ = c_ * (1 - neck[..., None] * np.array([.12, .21, .34])); st = ss(.35, 1.15, n2 + .55 * n1 + .35 * tn[..., 2] + .5 * neck); c_ = c_ * (1 - .42 * st[..., None] * np.array([.40, .58, .78]))
        crack = np.exp(-((u - .35 * tn[..., 0] - .10 * n1) / .035) ** 2) * (tn[..., 2] > .25) * ss(.3, 1.2, h) * ss(8, 4, h); c_ = c_ * (1 - .45 * crack[..., None]); dent = wear * ss(.9, .1, d) * (kd < 6); c_ = c_ * (1 - .25 * dent[..., None] * np.array([.6, .9, 1.2])); back = np.interp(np.abs(s), [20, 60], [1, .60])[..., None]; under = ss(10.0, 12.2, h) * .55; gap = np.array([36, 27, 20]) / 255.
        c_ = c_ * back * (1 - under[..., None]); m = crown[..., None]; col[R, C] = c_ * m + gap * (1 - m); orm[R, C] = np.stack([.20 * crown * ss(.2, 1.2, d), .52 + .30 * (1 - crown) + .15 * st, 0 * d], -1); h_[R, C] = H * sc * f * .55; relief[R, C] = 1.
    return z
def roots(X, k):
    """How the bone over the roots swells (-1 between two roots, 1 on one), and where."""
    q = row(k); x, y, zz = X[:, 0] * 1000, X[:, 1] * 1000, X[:, 2] * 1000; s = np.linspace(q['B'][0], q['B'][-1], 600); from_ = q['pt'](s); from scipy.spatial import cKDTree; j = cKDTree(from_).query(np.c_[x, y])[1]; s = s[j]; h = D[k] * (zz - q['edge'](s)); t = np.clip(np.searchsorted(q['B'], s) - 1, 0, 15); u = (s - q['M'][t]) / q['W'][t]; L = np.where(q['kind'][t] == 2, 27, 21); return np.cos(np.pi * u), ss(6, 9, h) * ss(L, L - 9, h) * (y < -72), h
