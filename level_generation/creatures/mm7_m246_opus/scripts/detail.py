"""Step 5c: relief too fine for the model, laid out on the body itself so that it runs through every seam and every picture: hanging leather scales on
vest, trousers and sleeve, engraved double line with punched dots along the edges of the gold plates, ribs on the helmet's dome.
-> work/detail_Body.npz: h (metres), tone (per scale, -1..1), tip (worn edge 0..1), pit (dark groove 0..1)"""
from tex import *
q = geo('Body'); face, pos, nor = raster('Body'); N = SIZE['Body']; n = names('Body'); own = face >= 0; pn = np.where(own, n[face], ''); h = np.zeros((N, N), 'f4'); tone, tip, pit = h.copy(), h.copy(), h.copy()
def around(X, c, count):
    """u = position round the section in scales: arc length of the mean outline, so that flat fronts and narrow sides get equal scales"""
    d = X[:, :2] - c; a = np.arctan2(d[:, 0], -d[:, 1]); r = np.linalg.norm(d, axis=1); B = 180; k = ((a + np.pi) / (2 * np.pi) * B).astype(int) % B; m = np.array([np.median(r[k == i]) if (k == i).any() else np.nan for i in range(B)]); ok = np.isfinite(m); m = np.interp(np.arange(B), np.flatnonzero(ok), m[ok], period=B); m = np.convolve(np.r_[m[-6:], m, m[:6]], np.ones(13) / 13, 'valid'); s = np.r_[0, np.cumsum(m)]; s /= s[-1]; return np.interp((a + np.pi) / (2 * np.pi) * B, np.arange(B + 1), s) * count
def scales(u, v, seed, L=1.75, deep=.0011):
    """u round, v downwards, both in scale units (width 1, rows 1 apart); every row hangs over the next. Returns height, tone, tip, groove"""
    best = np.full(len(u), -9.); t_ = np.zeros(len(u)); tp = np.zeros(len(u)); ed = np.ones(len(u))
    for dj in range(0, 3):                                 # the scale whose row starts dj rows above
        jr = np.floor(v) - dj; y = (v - jr) / L; x0 = u - .5 * (jr % 2); i = np.round(x0); x = np.abs(x0 - i) / .56; lim = np.sqrt(np.clip(1 - x ** 2.4, 0, 1)) * .55 + .45 * np.clip(1 - x, 0, 1) ** .8; ins = (y >= 0) & (y <= lim) & (x < 1)
        z = y * 1.0 - .22 * x ** 2 - dj * 0 ; top = ins & (best < -5)      # upper rows lie on top: the first row that still covers the point is the lowest dj ... from the outside in
        rnd = np.sin((i * 12.9898 + jr * 78.233 + seed) * 1.0) * 43758.5453; rnd = (rnd - np.floor(rnd)) * 2 - 1; e = (lim - y) * L
        best = np.where(ins, z, best); t_ = np.where(ins, rnd, t_); ed = np.where(ins, e, ed); tp = np.where(ins, y, tp)      # later dj = higher row = on top
    return deep * np.clip(best, 0, 1), t_, ss(.45, .95, tp) * (1 - ss(.10, .34, ed)), 1 - ss(.0, .11, ed)
def lay(m, u, v, seed, deep): a, b, c, d = scales(u, v, seed, deep=deep); h[m] += a; tone[m] = b; tip[m] = c; pit[m] = d
m = pn == 'Vest'; X = pos[m]; lay(m, around(X, np.array([0, X[:, 1].mean()]), 30), (1.60 - X[:, 2]) / .0215, 1, .0012)
hip, kn, an = (j(x)[0] if j(x).ndim > 1 else j(x) for x in ('upperleg01.L', 'lowerleg01.L', 'foot.L'))
m = pn == 'Trousers'; X = pos[m] * [1, 1, 1]; X[:, 0] = np.abs(X[:, 0]); ax = np.stack([np.interp(X[:, 2], [an[2], kn[2], hip[2]], [an[i], kn[i], hip[i]]) for i in (0, 1)], 1); u = around(np.c_[X[:, :2] - ax, X[:, 2]], np.zeros(2), 20); lay(m, u, (1.06 - X[:, 2]) / .0200, 2, .0011)
sh, el, wr = (j(x)[0] if j(x).ndim > 1 else j(x) for x in ('upperarm01.L', 'lowerarm01.L', 'wrist.L'))
m = pn == 'Sleeve'; X = pos[m]; L1, L2 = np.linalg.norm(el - sh), np.linalg.norm(wr - el); d1, d2 = (el - sh) / L1, (wr - el) / L2; t = np.where((X - el) @ (d1 + d2) < 0, (X - sh) @ d1, L1 + (X - el) @ d2); low = t > L1; c = np.where(low[:, None], el + np.outer(t - L1, d2), sh + np.outer(t, d1)); dr = np.where(low[:, None], d2, d1); f = np.cross(dr, [0, 1, 0]); f /= np.linalg.norm(f, axis=1)[:, None]; g_ = np.cross(dr, f); r = X - c; lay(m, around(np.c_[(r * f).sum(1), (r * g_).sum(1)], np.zeros(2), 15), t / .0200, 3, .0011)
# ---- engraving: distance to the plate's own rim and position along it
for x in sorted({x for x in n if x.split('.')[0] in ('Pauldron', 'Lame1', 'Lame2', 'Lame3', 'Vambrace', 'Greave')}):
    F = q['f'][n == x]; _, w = np.unique(np.round(q['v'] * 2e4).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); E = {}; sd = '.' + x[-1] if x.startswith('Greave') else '.L'; a0, a1 = (np.array(j(z)[0] if j(z).ndim > 1 else j(z)) for z in (('lowerleg01' + sd, 'foot' + sd) if x.startswith('Greave') else ('lowerarm01.L', 'wrist.L') if x == 'Vambrace' else ('upperarm01.L', 'lowerarm01.L')))
    ce = q['v'][F].mean(1); nf = np.cross(q['v'][F[:, 1]] - q['v'][F[:, 0]], q['v'][F[:, 2]] - q['v'][F[:, 0]]); k = np.clip((ce - a0) @ (a1 - a0) / ((a1 - a0) @ (a1 - a0)), 0, 1); out = (nf * (ce - a0 - k[:, None] * (a1 - a0))).sum(1) > 0      # outer side of the plate
    for t, o_ in zip(F, out): [E.setdefault(tuple(sorted((w[t[a]], w[t[a - 1]]))), []).append((t[a], t[a - 1], o_)) for a in range(3)]
    rim = [v[0][:2] for v in E.values() if any(e[2] for e in v) and (len(v) == 1 or not all(e[2] for e in v))]
    if not rim: print('no rim', x); continue
    nb = {}; [nb.setdefault(w[a], []).append((w[b], a, b)) for a, b in rim]; [nb.setdefault(w[b], []).append((w[a], b, a)) for a, b in rim]; left = {tuple(sorted((w[a], w[b]))) for a, b in rim}; seg = []; s = 0
    while left:                                            # walk the rim so that the dots keep one spacing
        a = min(left)[0]; go = True; n0, s0_ = len(seg), s
        while go:
            go = False
            for (b, p0, p1) in nb[a]:
                e = tuple(sorted((a, b)))
                if e in left: left.discard(e); A, B = q['v'][p0], q['v'][p1]; l = np.linalg.norm(B - A); seg.append((A, B, s, l)); s += l; a = b; go = True; break
        if s - s0_ < .30: del seg[n0:]; s = s0_      # a stray corner, not a rim
    A, B, S0, Ln = (np.array(v) for v in zip(*seg)); of = np.zeros(len(n), bool); of[np.flatnonzero(n == x)[out]] = 1; m = (pn == x) & of[np.maximum(face, 0)]; X = pos[m]; D = np.full(len(X), 9.); S = np.zeros(len(X))
    for a, b, s0, l in zip(A, B, S0, Ln): t = np.clip((X - a) @ (b - a) / l ** 2, 0, 1); d = np.linalg.norm(X - a - t[:, None] * (b - a), axis=1); k = d < D; D = np.where(k, d, D); S = np.where(k, s0 + t * l, S)
    w0 = .55 if x.startswith('Lame') else 1.0; line = lambda c, wd: np.exp(-((D - c * w0) / wd) ** 2); gr = np.maximum(line(.0135, .0012), .8 * line(.0265, .0011)); dot = np.exp(-((np.hypot(D - .020 * w0, (S / .0125 - np.round(S / .0125)) * .0125)) / .0022) ** 2); h[m] += -.0009 * gr + .0009 * dot; pit[m] = np.maximum(pit[m], np.maximum(gr, .55 * np.exp(-((D - .020 * w0) / .005) ** 2) * (1 - dot))); tip[m] = np.maximum(tip[m], dot); print(x, 'rim', round(s, 2), 'm')
m = pn == 'Helmet'; X = pos[m]; c = X.mean(0); a = np.arctan2(X[:, 0], -(X[:, 1] - c[1])); r = np.hypot(X[:, 0], X[:, 1] - c[1]); up = X[:, 2] - X[:, 2].min(); k = np.round((a / np.pi * 4) + .5) - .5; d = np.abs(a - k * np.pi / 4) * r; on = ss(.052, .062, up); gr = on * np.exp(-((np.minimum(d, 9) - .0045) / .0012) ** 2); h[m] += -.0008 * gr + .0006 * on * np.exp(-(d / .003) ** 2); pit[m] = gr; tip[m] = on * np.exp(-(d / .0028) ** 2)
np.savez(P / 'work/detail_Body.npz', h=h, tone=tone, tip=tip, pit=pit)
from PIL import Image
Image.fromarray((np.clip(.5 + h * 300, 0, 1) * 255).astype('u1')).save(P / 'work/detail_h.png'); print('DETAIL', {k: round(float(np.abs(v).max()), 4) for k, v in dict(h=h, tone=tone, tip=tip, pit=pit).items()})
