"""What is laid straight on the frozen texels, in metres of cloth and cord and not in the picture, so no chart border cuts it: weave, folds and signs of the robe, ribs of the pale border, strands of the cord.
body(R, q, names, T) -> dict(col, relief height, sign mask, done) at the raster's size. Grids: the parts' own rows and columns (low.py keeps their order)."""
import math
from pathlib import Path
import numpy as np
from scipy import ndimage
import signs
P = Path(__file__).resolve().parents[1]; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def bary(p, a, b, c):
    u, v, w = b - a, c - a, p - a; uu, uv, vv, wu, wv = [(x * y).sum(-1) for x, y in ((u, u), (u, v), (v, v), (w, u), (w, v))]; D = np.maximum(uu * vv - uv * uv, 1e-18); s, t = (vv * wu - uv * wv) / D, (uu * wv - uv * wu) / D; return np.stack([1 - s - t, s, t], -1)
def field(seed, cu, cv, a, b, C, len_v=1.0):
    """noise on cells of cu x cv metres; a = share of the ring (wraps), b = metres along"""
    W = max(4, round(C / cu)); H = 1 + int(np.ceil(len_v / cv)) + 2; g = np.random.default_rng(seed).normal(size=(H, W)); return ndimage.map_coordinates(g, [np.clip(b / cv, 0, H - 1), (a % 1) * W], order=1, mode='grid-wrap')
def grid_of(n, V, count):
    if n == 'Skirt': return 13, count // 13, 13
    if n.startswith('Sleeve'): return 19, (count - 1) // 19, 15      # rows, columns, rows of the outer cloth
    raise KeyError(n)
BACK = 'pentagram'
def layout(n, X, A, B, C, S, rng):
    """places of the signs: list of (kind, a, b, size m, turn): the front of the skirt after the sprite, the rest by darts that keep their distance"""
    out = []; r_, c_ = X.shape[:2]; up = lambda a, b: turn(X, A, B, a, b)
    def ok(a, b, s, gap):
        for _, a1, b1, s1, _ in out:
            if math.hypot(((a - a1 + .5) % 1 - .5) * C(.5 * (b + b1)), b - b1) < .5 * (s + s1) + gap: return False
        return True
    U = np.cross(np.roll(X, -1, 1) - np.roll(X, 1, 1), np.gradient(X, axis=0)); U /= np.linalg.norm(U, axis=2)[..., None] + 1e-12
    def flat(a, b, s):
        """how far the cloth turns away under the sign (1 = flat): a sign over a deep fold loses its half from every side"""
        r = int(np.abs(B.mean(1) - b).argmin()); at = lambda x: U[r][int(np.abs((A[r] - x + .5) % 1 - .5).argmin())]; h = .5 * s / C(b); return min(at(a) @ at(a - h), at(a) @ at(a + h), at(a - h) @ at(a + h))
    if n == 'Skirt':
        th = np.arctan2(X[..., 0], -(X[..., 1] + .037)); L = B[-1].mean()
        FRONT = [('crescent', 285, 440, .050), ('mask', 325, 508, .092), ('arrow', 220, 500, .085), ('ring', 218, 568, .040), ('star', 336, 600, .030), ('infinity', 257, 645, .088), ('star', 331, 682, .032), ('dot', 249, 712, .016), ('planet', 334, 750, .118), ('star', 246, 780, .032), ('crescent', 300, 806, .046), ('pentagram', 356, 850, .092), ('arrow', 205, 872, .095), ('cross', 290, 857, .036), ('star', 295, 899, .034), ('infinity', 268, 934, .095), ('dot', 385, 906, .016), ('star', 388, 800, .026)]
        for k, x, y, s in FRONT:
            v = (y - 400) / 560; hw = 90 + 47 * v; t = math.asin(np.clip((x - 283) / hw, -.97, .97)); b = v * L; row = int(np.abs(B.mean(1) - b).argmin()); s = s * (1.42 if s > .04 else 1.25); a = A[row][np.abs((th[row] - t + math.pi) % (2 * math.pi) - math.pi).argmin()]; a = max((a + e for e in np.linspace(-.022, .022, 23)), key=lambda x: flat(x, b, s) - 6 * abs(x - a)) if s > .06 else a; out.append((k, float(a), float(b), s, up(a, b) + rng.normal(0, .06) + (.55 if k == 'infinity' else 0)))
        lim = (.04, L - .03); BIG = [('mask', .125), ('planet', .160), ('pentagram', .118), ('skull', .100), ('ankh', .125), ('infinity', .130), ('arrow', .120)]; MID = [('crescent', .066), ('hook', .068), ('ring', .052), ('crescent', .058), ('cross', .056)]; SM = [('star', .040), ('cross', .042), ('star', .036), ('dot', .020)]; plan = [(BIG, 13, .040), (MID, 20, .028), (SM, 46, .024)]
    else:                                                 # smaller and denser on the arm
        lim = (.055, B[13].mean() - .022); BIG = [('skull', .058), ('pentagram', .062), ('mask', .062), ('planet', .072), ('infinity', .062), ('ankh', .064)]; MID = [('crescent', .040), ('ring', .034), ('hook', .042), ('arrow', .056)]; SM = [('star', .026), ('cross', .030), ('star', .024), ('dot', .014)]; plan = [(BIG, 10, .030), (MID, 14, .020), (SM, 40, .018)]
    for kinds, want, gap in plan:
        k = int(rng.integers(len(kinds))); n0 = len(out); tries = 0
        while len(out) - n0 < want and tries < 4000:
            tries += 1; a, b = rng.random(), rng.uniform(*lim); kind, s = kinds[k % len(kinds)]; s = s * rng.uniform(.92, 1.08)
            if b - .55 * s < lim[0] - .02 or b + .55 * s > lim[1] + .012 or not ok(a, b, s, gap) or s > .05 and flat(a, b, s) < (.62 if n == 'Skirt' else .2): continue
            out.append((kind, a, b, s, up(a, b) + rng.normal(0, .10) + (rng.choice([-.5, .5]) if kind == 'infinity' else 0))); k += 1
    if n == 'Skirt':                                      # behind, two equal faces came to stand one under the other: the lower one is another sign, everything else keeps its place
        at = lambda a, b: float(th[int(np.abs(B.mean(1) - b).argmin())][int(np.abs((A[int(np.abs(B.mean(1) - b).argmin())] - a + .5) % 1 - .5).argmin())]); back = [(i, q[0], round(math.degrees(at(q[1], q[2]))), round(q[2], 2), round(q[3], 3)) for i, q in enumerate(out) if q[3] > .08 and abs(at(q[1], q[2])) > 1.9]; print('back signs (kind, degrees from the front, metres down, size)', back); i = max((q for q in back if q[1] == 'mask' and abs(q[2]) > 140), key=lambda q: q[3])[0]; out[i] = (BACK, *out[i][1:]); print('sign', i, 'now', BACK)
    return out
def turn(X, A, B, a, b):
    """angle that sets a sign upright: world up in the cloth's own plane (x round the ring, y against the rows)"""
    r = int(np.clip(np.abs(B.mean(1) - b).argmin(), 1, len(X) - 2)); c = int(np.abs((A[r] - a + .5) % 1 - .5).argmin()); n = X.shape[1]; e = X[r, (c + 1) % n] - X[r, c - 1]; e /= np.linalg.norm(e); f = X[r - 1, c] - X[r + 1, c]; f -= e * (f @ e); f /= np.linalg.norm(f); return -math.atan2(e[2], f[2]) if math.hypot(e[2], f[2]) > .15 else 0.
def body(R, q, V, names, T, mat, mats):
    N = R['part'].shape[0]; col = np.zeros((N, N, 3), 'f4'); hgt = np.zeros((N, N), 'f4'); sign = np.zeros((N, N), 'f4'); done = np.zeros((N, N), bool); art = signs.signs(); own = R['part'] >= 0; pn = np.array(names)[np.maximum(R['part'], 0)]; report = []
    part_v = np.load(P / 'work/frozen/rig.npz')['part']; clo = np.array(T['robe']['mid']) / 255.; lay = {}
    def texels(n, extra=None): m = own & (pn == n); return m if extra is None else m & extra
    def ab(n, m, a_v, b_v, wrap_b=0.0):
        """a, b at the texels of m from values at the part's vertices; a wraps at 1 (b at wrap_b)"""
        s = np.flatnonzero(part_v == names.index(n)); f = q['f'][R['face'][m]]; w = bary(R['pos'][m].astype(float), V[f[:, 0]], V[f[:, 1]], V[f[:, 2]]); w = np.clip(w, -.05, 1.05); w /= w.sum(1)[:, None]; a = a_v[f - s[0]]; a = np.where(a.max(1, keepdims=True) - a > .5, a + 1, a); b = b_v[f - s[0]]
        if wrap_b: b = np.where(b.max(1, keepdims=True) - b > wrap_b / 2, b + wrap_b, b)
        return (a * w).sum(1), (b * w).sum(1), f - s[0], w
    lin = mat == mats.index('lining'); bor = mat == mats.index('border'); W_ = T['weave']
    def cloth(m, a, b, C, crest, seed, base, L):
        """heavy black wool: slubs along the cloth, coarse weft, a twill, pale on the worn crests, black in the folds"""
        warp = field(seed, .0030, .055, a, b, C, L); weft = field(seed + 1, .030, .0032, a, b, C, L); grain = field(seed + 2, .0022, .0022, a, b, C, L); wide = field(seed + 3, .07, .16, a, b, C, L); tw = np.sin(2 * math.pi * (round(C / .0052) * a + b / .0052))
        g = np.exp(W_['warp'] * warp + W_['weft'] * weft + W_['grain'] * grain + W_['wide'] * wide + W_['twill'] * tw + W_['crest'] * crest); return base[None] * g[:, None], .5 * warp + .5 * weft + .5 * tw + .5 * grain
    for i, n in enumerate(('Skirt', 'Sleeve.L', 'Sleeve.R')):
        idx = np.flatnonzero(part_v == names.index(n)); Xv = V[idx]; r_, c_, ro = grid_of(n, V, len(idx)); G = Xv[:r_ * c_].reshape(r_, c_, 3); seg = np.linalg.norm(np.roll(G, -1, 1) - G, axis=2); per = seg.sum(1); A = np.c_[np.zeros(r_), np.cumsum(seg, 1)[:, :-1]] / per[:, None]; stp = np.linalg.norm(np.diff(G, axis=0), axis=2); B = np.r_[np.zeros((1, c_)), np.cumsum(np.repeat(stp.mean(1, keepdims=True), c_, 1), 0)]
        nb = .25 * (np.roll(G, 1, 1) + np.roll(G, -1, 1)) * 2; e1 = np.roll(G, -1, 1) - np.roll(G, 1, 1); e2 = np.gradient(G, axis=0); nn = np.cross(e1, e2); nn /= np.linalg.norm(nn, axis=2)[..., None] + 1e-12; cen = G.mean(1, keepdims=True); nn *= np.sign(((G - cen) * nn).sum(2).mean(1))[:, None, None]; crest = ((G - nb) * nn).sum(2); crest = crest - crest.mean(1, keepdims=True); crest = np.clip(crest / (1.6 * crest.std(1, keepdims=True) + 1e-6), -1, 1)
        full = lambda M: np.r_[M.ravel(), np.zeros(len(idx) - r_ * c_)]; m = texels(n, ~lin); a, b, vi, w = ab(n, m, full(A), full(B)); cr = (full(crest)[vi] * w).sum(1); Cb = np.interp(b, B[:ro, 0], per[:ro]); L = B[ro - 1, 0]; C0 = float(np.median(per[:ro])); rng = np.random.default_rng(40 + i); C_ = lambda x: float(np.interp(x, B[:ro, 0], per[:ro])); base = clo
        c, h = cloth(m, a, b, C0, cr, 100 + 10 * i, base, L + .1); pl = layout(n, G[:ro], A[:ro], B[:ro], C_, None, rng); M = np.zeros(len(a), 'f4'); lay[n] = pl
        texel = np.linalg.norm(np.cross(R['dx'][m], R['dy'][m]), axis=1) ** .5
        for kind, a0, b0, s, t in pl:
            x = ((a - a0 + .5) % 1 - .5) * C_(b0); y = -(b - b0); k = np.hypot(x, y) < .56 * s * 1.05 * 1.35
            if not k.any(): continue
            ct, st = math.cos(t), math.sin(t); u, v = x[k] * ct + y[k] * st, -x[k] * st + y[k] * ct; tx = float(np.median(texel[k])); im = ndimage.gaussian_filter(art[kind], .42 * tx / s * 512); M[k] = np.maximum(M[k], ndimage.map_coordinates(im, [(.5 - v / s) * 512 - .5, (u / s + .5) * 512 - .5], order=1, mode='constant'))
        M = M * (~bor[m]); thread = np.sin(2 * math.pi * (a * round(C0 / .0060) - b / .0060)); wear = field(200 + i, .0034, .0034, a, b, C0, L + .1); sc = np.array(T['sign']['a']) / 255; g = np.exp(.07 * thread + .10 * wear + .22 * cr + .05 * h); M2 = np.clip(M * (1 - .16 * ss(1.1, 2.2, wear)), 0, 1); c = c * (1 - M2[:, None]) + sc[None] * g[:, None] * M2[:, None]; h = h * (1 - M) + M * (1.6 + .5 * thread)
        k = bor[m]; rib = .5 + .5 * np.cos(2 * math.pi * a * round(C0 / T['border']['pitch'])); e = ss(B[13, 0], B[13, 0] + .003, b) if r_ > 13 else 1.; bc = np.array(T['border']['mid']) / 255; g = (T['border']['dark'] + (1 - T['border']['dark']) * ss(.02, .30, rib)) * (.62 + .38 * e); c[k] = (bc[None] * g[:, None] * np.exp(.06 * wear)[:, None])[k]; h[k] = (2.2 * rib)[k]
        col[m] = c; hgt[m] = h; sign[m] = M2; done |= m; report.append((n, len(pl), 'ring m', per[:ro].round(2).tolist()))
        m = texels(n, lin); done |= m; p = R['pos'][m]; g = np.exp(.18 * np.sin(p[:, 2] / .0021) * .4 + .12 * np.random.default_rng(3).normal(size=m.sum())); col[m] = (np.array(T['lining']) / 255)[None] * g[:, None]
    for n in ('SkirtIn', 'PlugArm.L', 'PlugArm.R', 'PlugWaist'): m = texels(n); col[m] = np.array(T['lining']) / 255 * (.7 if n != 'SkirtIn' else .85); done |= m
    m = texels('Collar'); p = R['pos'][m]; a = np.arctan2(p[:, 0], p[:, 1]) / (2 * math.pi) + .5; c, h = cloth(m, a, p[:, 2] - p[:, 2].min(), .45, np.zeros(m.sum()), 170, clo, .1); col[m] = c; hgt[m] = h; done |= m
    for n in ('Shoe.L', 'Shoe.R'): m = texels(n); p = R['pos'][m]; g = np.exp(.10 * np.sin(p[:, 1] / .004) + .12 * np.random.default_rng(5).normal(size=m.sum())); col[m] = (np.array(T['shoe']) / 255)[None] * g[:, None]; done |= m
    for n in ('CordRing', 'Knot0', 'Knot1', 'CordL', 'CordR'):      # three strands laid round each other, fine yarns in each
        idx = np.flatnonzero(part_v == names.index(n)); closed = n in ('CordRing', 'Knot0', 'Knot1'); r_ = len(idx) // 4; G = V[idx][:r_ * 4].reshape(r_, 4, 3); ax = G.mean(1); d = np.linalg.norm(np.roll(ax, -1, 0) - ax, axis=1); tot = d.sum() if closed else d[:-1].sum(); l = np.r_[0, np.cumsum(d)[:-1]]; lay_ = T['cord']['lay']; tot_ = max(1, round(tot / lay_)) * lay_
        full = np.zeros(len(idx)); av = full.copy(); lv = full.copy(); av[:r_ * 4] = np.tile(np.arange(4) / 4, r_); lv[:r_ * 4] = np.repeat(l, 4) * tot_ / tot
        if len(idx) > r_ * 4: lv[r_ * 4:] = [0, l[-1]][:len(idx) - r_ * 4]
        m = texels(n); a, b, _, _ = ab(n, m, av, lv, tot_ if closed else 0.); ph = 2 * math.pi * (2 * a - b / lay_); st = np.abs(np.cos(ph / 2 * 1.0)); st = ss(.02, .55, st); yarn = np.sin(2 * math.pi * (a * 10 + b / lay_ * 5)); g = (T['cord']['dark'] + (1 - T['cord']['dark']) * st) * np.exp(.07 * yarn * st); col[m] = (np.array(T['cord']['mid']) / 255)[None] * g[:, None]; hgt[m] = 3.2 * st + .5 * yarn; done |= m
    print('patterns', report); return dict(col=col, h=hgt, sign=sign, done=done, layout=lay)
