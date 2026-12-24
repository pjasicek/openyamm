"""Own paint for the parts no picture covers: hair, front strands, cape, shoulder piece, nails, headband, jewel, eyes, linings. The generators of the detailed model give every texel its place on
its own lock or strip (across, along, distance to the edge), so strands and yarns run with the shape. own_paint.py <Body|Head> -> work/repaint/own_<set>.npz (col, up = relief, mask, spec, rough, metal)."""
import os, sys
from hair import *
from PIL import Image
from scipy.spatial import cKDTree
W1 = np.linspace(-1, 1, 41); LU = np.array([.2126, .7152, .0722])
def slopes(p, v):
    """p (R, n, 3), v (R, n, k): change of place and value per step of the sheet's grid"""
    return [np.gradient(x, axis=a).reshape(-1, x.shape[-1]) for x in (p, v) for a in (0, 1)]
def between(X, i, p, v, S):
    """value at X from the nearest grid point i and the slopes of the grid there: no beat between texels and samples"""
    pr, pc, vr, vc = (q[i] for q in S); e = X - p[i]; a, b, c = (pr * pr).sum(1) + 1e-12, (pr * pc).sum(1), (pc * pc).sum(1) + 1e-12; x, y = (e * pr).sum(1), (e * pc).sum(1); D = np.maximum(a * c - b * b, 1e-3 * a * c); return v[i] + np.clip((c * x - b * y) / D, -.75, .75)[:, None] * vr + np.clip((a * y - b * x) / D, -.75, .75)[:, None] * vc
class Bank:
    """sampled sheets: point, sheet id, across (m, fixed width of the sheet), along (m), distance to the free edge (m), side 0 out 1 in, height across -1..1"""
    def __init__(s): s.r, s.sh = [], []
    def add(s, A, i, side=0, edge=None, w=None, along0=0.):
        A = np.asarray(A, float); R, n = A.shape[:2]; w = np.linspace(-1, 1, n) if w is None else w; wd = np.linalg.norm(np.diff(A, axis=1), axis=2).sum(1); m = A[:, n // 2]; al = along0 + np.r_[0, np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))]; ref = np.percentile(wd, 85); s.sh.append((R, n)); e = (1 - np.abs(w))[None] * wd[:, None] / 2 if edge is None else edge
        s.r.append(np.stack([*np.moveaxis(A, -1, 0), np.full((R, n), i), np.tile(w * ref / 2, (R, 1)), np.tile(al[:, None], (1, n)), np.broadcast_to(e, (R, n)), np.full((R, n), side), np.tile(w, (R, 1))], -1).reshape(-1, 9)); return al
    def look(s, X, inn=None, k=5):
        """inn: which points belong to the inside; without it the nearest sheet decides (a coarse face can sink to the lining)"""
        if inn is not None and inn.any() and not inn.all() and any(r_[0, 7] > .5 for r_ in s.r):
            a, b = s.look(X[~inn], np.zeros((~inn).sum(), bool), k), s.look(X[inn], np.ones(inn.sum(), bool), k); o = {}
            for n in a: v = np.zeros(len(X), a[n].dtype); v[~inn], v[inn] = a[n], b[n]; o[n] = v
            return o
        q = np.vstack(s.r)
        if inn is not None: t = q[(q[:, 7] > .5) == bool(inn[0])]; q = t if len(t) else q
        if not hasattr(s, 'S'): s.S = [np.concatenate(x) for x in zip(*(slopes(r_[:, :3].reshape(*h, 3), r_[:, 4:].reshape(*h, 5)) for r_, h in zip(s.r, s.sh)))]
        S = s.S if inn is None or len(q) == len(s.S[0]) else [x[(np.vstack(s.r)[:, 7] > .5) == bool(inn[0])] for x in s.S]; d, i = cKDTree(q[:, :3]).query(X); b = q[i]; o = np.c_[b[:, :4], between(X, i, q[:, :3], q[:, 4:], S)]; o[:, 6] = np.maximum(o[:, 6], 0); o[:, 7] = b[:, 7]; o[:, 8] = np.clip(o[:, 8], -1, 1); d = d[:, None]; return dict(id=o[:, 3].astype(int), u=o[:, 4], s=o[:, 5], e=o[:, 6], inn=o[:, 7] > .5, w=o[:, 8], d=d[:, 0])
def noise1(u, seed): r = np.random.default_rng(seed).normal(size=8192); u = np.asarray(u) + 4000; i = np.floor(u).astype(int); t = u - i; t = t * t * (3 - 2 * t); return r[i % 8191] * (1 - t) + r[(i + 1) % 8191] * t
def noise2(u, v, seed): r = np.random.default_rng(seed).normal(size=(512, 512)); i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); g = lambda x, y: r[x % 512, y % 512]; return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b
def strands_of(q, seed=0):
    """fine, middle and broad strands: long lines that wander a little"""
    ph = q['id'] * 37.7; u = q['u'] + .0026 * noise1(q['u'] / .0085 + ph, 51) + .0011 * noise1(q['u'] / .0031 + ph, 52) + .0022 * np.sin(q['s'] * 21 + ph) + .0010 * np.sin(q['s'] * 55 + 2 * ph); a = noise2(u / .0018 + ph, q['s'] / .11 + ph, 1 + seed); b = noise2(u / .0036 + ph, q['s'] / .16 + ph, 2 + seed); c = noise2(u / .0070 + ph, q['s'] / .22 + ph, 3 + seed); return a, b, c
def hair_bank():
    B = Bank()
    for i in range(NL):
        e = np.linspace(PI / 2 - .02, 0, 60)[:-1]; z = np.linspace(1.622, HEND[i], 260); A = np.concatenate([lockcap(i, W1[None], e[:, None]), lock(i, W1[None], z[:, None])]); al = B.add(A, i); B.add(lock(i, W1[None], z[:, None], -HT_), i, 1, along0=al[59])
    return B
def locks_banks():
    """one bank per free lock, in the order of the game mesh"""
    out = []; z = lambda a, b: np.linspace(a, b, 200)[:, None]
    for k in (-1, 1): B = Bank(); A = forelock(-1, 0, W1[None], z(1.6215, FEND[0])) * [1 if k < 0 else -1, 1, 1]; B.add(A, 20 + k); B.add(A - un(A * [1, 1, 0] - [0, -.03, 0]) * .006, 20 + k, 1); out.append(B)
    st = []
    for k in (-1, 1): B = Bank(); A = strand(k, np.linspace(0, .999, 240), 40); B.add(A, 30 + k, edge=np.full(A.shape[:2], .006), w=np.linspace(-1, 1, 41)[:-1]); st.append(B)
    for n in range(len(OVER)): B = Bank(); z0, e = OVER[n][0][0], OVER[n][2]; A = over(n, W1[None], z(z0, e)); B.add(A, 40 + n); B.add(over(n, W1[None], z(z0, e), -.0065), 40 + n, 1); out.append(B)
    return out[:2], st, out[2:]
def inside(X, nor): v = X - [0, -.03, 0]; v[:, 2] *= .0; up = np.maximum(X[:, 2] - 1.62, 0) * 4; v = un(np.c_[v[:, :2] * 1., 0 * up]); v[:, 2] = up; return (nor * v).sum(1) < -.25
def above_band(X):
    """height over the middle of the headband"""
    return X[:, 2] - band(np.arctan2(X[:, 0], -(X[:, 1] - C[1])), 0., 0.)[:, 2]
CW = None
def crown_look(X):
    """the hair over the headband: fine strands of uneven width from the parting (brow to a whorl behind the top) sideways and down to the band; one field for each half, in directions from the middle of the skull"""
    global CW
    if CW is None:
        t, r = np.meshgrid(np.linspace(0, 1, 900), np.linspace(0, 1, 140)); al = np.radians(6 + 174 * t); el = np.radians(3 + 106 * np.clip(t / .66, 0, 1)); a = np.stack([0 * t, -np.cos(el), np.sin(el)], -1); b = np.stack([np.sin(al), -np.cos(al), 0 * t], -1); w = np.arccos(np.clip((a * b).sum(-1), -1, 1)); sw = np.maximum(np.sin(w), 1e-4); d = (a * np.sin((1 - r) * w)[..., None] + b * np.sin(r * w)[..., None]) / sw[..., None]; v_ = np.stack([t * .25, r * w * .095, r, t], -1); d = un(d); CW = cKDTree(d.reshape(-1, 3)), d.reshape(-1, 3), v_.reshape(-1, 4), slopes(d, v_)
    d = un(X - [0, C[1], 1.622]); d[:, 2] = np.maximum(d[:, 2], 0); sd = d[:, 0] < 0; d = un(np.abs(d) * [1, 0, 0] + d * [0, 1, 1]); i = CW[0].query(d)[1]; u, s, r, t = between(d, i, *CW[1:]).T; s = np.maximum(s, 0); ph = 53.1 * sd; h = above_band(X)
    u = u + .0030 * noise1(u / .0105 + ph, 61) + .0012 * noise1(u / .0037 + ph, 62) + .0016 * np.sin(s * 26 + u * 24 + ph); a = noise2(u / .0017 + ph, s / .13 + ph, 63); b = noise2(u / .0038 + ph, s / .17 + ph, 64); c = noise2(u / .0110 + ph, s / .20 + ph, 65); amp = np.clip(.75 + .45 * noise2(u / .012 + ph, s / .05, 66), .2, 1.6); gap = ss(1.15, 2.1, -(.75 * a + .75 * b))
    f = .735 + (.098 * a + .060 * b) * amp + .035 * c + .055 * np.exp(-((r - .42) / .22) ** 2); f *= 1 - .32 * gap; f *= 1 - .50 * np.exp(-(s / .0032) ** 1.2) * (t < .70) * ss(.004, .02, h); f *= 1 - .38 * np.exp(-np.maximum(h - .0078, 0) / .0055)
    return f, .45 * a + .30 * b - .6 * gap
def hair_colour(f): lo, hi = np.array([.225, .205, .245]), np.array([.905, .895, .915]); t = np.clip((np.clip(f, .05, .90) - .10) / .78, 0, 1)[:, None] ** 1.05; return lo * .45 * (1 - t) + hi * t
def hair_look(q, nor, X, root):
    """colour and relief: white hair, dark between the locks and in the depth, light on the ridges"""
    a, b, c = strands_of(q); tone = noise1(q['id'] * 1.0, 9) * .035; ridge = np.sqrt(np.clip(1 - q['w'] ** 2, 0, 1)); crown = ss(1.628, 1.645, X[:, 2]); deep = np.exp(-(q['e'] / .0042) ** 1.3) * (1 - .72 * crown); f = .745 + tone * (1 - .5 * crown) + .040 * c + (.068 * b + .108 * a) * np.clip(.80 + .5 * noise2(q['u'] / .011 + q['id'] * 9.1, q['s'] / .07, 53), .2, 1.6) + .08 * ridge * (1 - crown) - .40 * deep - .10 * root
    gap = ss(.80, 1.60, -(.70 * a + .65 * b)); f = f * (1 - (.42 - .12 * crown) * gap); f = np.where(q['inn'], .30 + .07 * b + .05 * a, f); return hair_colour(f), .30 * b + .60 * a + .12 * c - 1.0 * gap - 1.4 * deep
CL = None
def cloth(u, v):
    """the woven black cloth, .30 m to the repeat, seamless: luminance relative to its mean, and colour"""
    global CL
    if CL is None:
        im = np.asarray(Image.open(P / 'references_repaint/cloth_black.png').convert('RGB').resize((1024, 1024), Image.LANCZOS), 'f4') / 255; lum = im @ LU; im = im * (lum.mean() / np.maximum(gaussian_filter(lum, 60, mode='wrap'), .02))[..., None]; t = np.minimum(np.arange(1024), 1023 - np.arange(1024)) / 90.; w = ss(0, 1, t); W_ = np.minimum.outer(w, w)[..., None]; CL = (im * W_ + np.roll(im, (512, 512), (0, 1)) * (1 - W_)); CL = CL / (CL @ LU).mean()
    x, y = np.asarray(u) / .30 * 1024, np.asarray(v) / .30 * 1024; return np.stack([map_coordinates(CL[..., c], [y, x], order=1, mode='grid-wrap') for c in range(3)], -1)
def cape_bank():
    B = Bank()
    for i in range(CP.N):
        z = np.linspace(CP.TOPZ_, CP.ENDZ[i], 330); A = CP.strip(i, W1[None], z[:, None], .0022); wd = np.linalg.norm(np.diff(A, axis=1), axis=2).sum(1); side = lambda b, last: np.where(last, z < 1.02, np.zeros(len(z), bool)) if b is None else (z < CP.GAP[b]) | (CP.tear(b, z) > .0025); L, R = side(i - 1 if i else None, i == 0), side(i if i < CP.N - 1 else None, i == CP.N - 1); e = np.where(np.where(W1[None] < 0, L[:, None], R[:, None]), (1 - np.abs(W1))[None] * wd[:, None] / 2, .2); tipd = (z - CP.ENDZ[i])[:, None]; e = np.minimum(e, tipd * .8)
        if i in CP.FORK: e = np.minimum(e, np.abs(np.where((z < CP.FORK[i][0] + .06)[:, None], np.abs(W1[None]) * wd[:, None] / 2, .2)))
        B.add(A, i, 0, e); B.add(CP.strip(i, W1[None], z[:, None], -.0022), i, 1, e)
    return B
def capelet_bank():
    B = Bank(); a = np.linspace(-PI, PI, 361); t = np.linspace(0, 1, 90); O = CP.capelet(a, t); r = CP.reach(a); e = (1 - t)[:, None] * r[None]; w = a / PI
    for side, A in ((0, O), (1, CP.capelet(a, t, .0060))): B.add(A, 0, side, e, w)
    B.r = [np.c_[q[:, :4], q[:, 8] * PI * .175, (np.tile(t[:, None], (1, len(a))) * r[None]).ravel(), q[:, 6:]] for q in B.r]; return B
def rims(name):
    """points along the torn edges of the game mesh itself: where the outer sheet turns into the inner one"""
    g = np.load(P / 'work/final.npz'); f = g['f'][g['part'][g['f'][:, 0]] == [str(x) for x in g['parts']].index(name)]; v = g['v']; _, u = np.unique(np.round(v, 6), axis=0, return_inverse=True); u = u.ravel(); n = un(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); E = {}
    for i, t in enumerate(f):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): E.setdefault((min(u[a], u[b]), max(u[a], u[b])), []).append((i, a, b))
    seg = [(v[e[0][1]], v[e[0][2]]) for e in E.values() if len(e) == 1 or min(n[x[0]] @ n[y[0]] for x in e for y in e) < .2]; pts = np.vstack([a + (b - a) * np.linspace(0, 1, max(2, int(np.linalg.norm(b - a) / .0015)))[:, None] for a, b in seg]); pts = pts[pts[:, 2] < (1.02 if name == 'Cape' else 1.415)]; print(name, 'edges', len(seg)); return cKDTree(pts)
def torn(q, X, base, fold, weave=1.):
    """woven black cloth: folds, dust towards the ground, light frayed edges, the inside darker"""
    u, v = q['u'] + q['id'] * .113, q['s'] + q['id'] * .071; wu, wv = .0026 * noise2(u / .045, v / .045, 41) + .0010 * noise2(u / .013, v / .016, 43), .0026 * noise2(u / .045, v / .045, 42) + .0010 * noise2(u / .016, v / .013, 44); k = cloth(u + wu, v + wv); pull = noise2(u / .0045, v / .070, 45); n_ = noise2(u / .035, v / .05, 21); fine = noise2(u / .0060, v / .012, 22); worn = .5 + .5 * np.clip(noise2(u / .06, v / .09, 23), -1.6, 1.6) / 1.6
    f = base * fold * (1 + .13 * n_ + .07 * pull + .05 * fine); d = np.maximum(q['e'] + .0030 * fine + .0030 * noise2(u / .003, v / .003, 46), 0); rim = np.exp(-(d / .0085) ** 1.4) * (.75 + .5 * worn); thr = ss(.35, 1.2, noise1(np.where(np.abs(q['w']) > .5, q['s'], q['u']) / .0033 + q['id'] * 11, 24)) * np.exp(-d / .018); dust = ss(.62, .10, X[:, 2]) * (.10 + .22 * worn)
    f = f * (1 + dust); f = f * (1 - .38 * q['inn']); lum = f[:, None] * (1 - .42 * weave + .42 * weave * k) * np.array([1.0, .985, 1.02]); c = lum + (np.array([.385, .372, .385]) - lum) * np.clip(.70 * rim + .55 * thr, 0, .9)[:, None] * np.where(q['inn'], .55, 1.)[:, None]; return c, weave * (k @ LU - 1) + .8 * thr + .35 * pull
def four(m, pos, fn):
    """a texel is the weighted mean of nine points in and round it: thin lines across the texel grid stay lines"""
    P4 = [np.zeros(pos.shape, 'f4') for _ in range(2)]; ok = [np.roll(m, 1, a) & np.roll(m, -1, a) & m for a in (1, 0)]
    for a, d, k in zip((1, 0), P4, ok): t = (np.roll(pos, -1, a) - np.roll(pos, 1, a)) / 2; l = np.linalg.norm(t, axis=2); d[k & (l < .006)] = t[k & (l < .006)]
    out = [fn(pos[m].astype(float) + sx * P4[0][m] + sy * P4[1][m]) for sx, sy in [(i, j) for i in (-.6, 0, .6) for j in (-.6, 0, .6)]]; w = np.outer([.3, .4, .3], [.3, .4, .3]).ravel(); return sum(o[0] * k for o, k in zip(out, w)), sum(o[1] * k for o, k in zip(out, w))
def lids(g, PT, s, x):
    """lower and upper edge of the visible eye at the points x, as one sees it from the front"""
    k = np.isin(g['part'][g['f'][:, 0]], [PT.index(n) for n in ('Head', 'Eye.' + s)]); f = g['f'][k]; eye = g['part'][f[:, 0]] == PT.index('Eye.' + s); c = g['v'][g['part'] == PT.index('Eye.' + s)]; xs, zs = np.linspace(c[:, 0].min(), c[:, 0].max(), 121), np.linspace(c[:, 2].min(), c[:, 2].max(), 161); A, B = np.meshgrid(xs, zs, indexing='ij'); o = np.stack([A, 0 * A - .3, B], -1).reshape(-1, 3); t, i, _ = Tree(g['v'], f).ray(o, np.tile([0, 1., 0], (len(o), 1)), .6); see = (np.isfinite(t) & (i >= 0) & eye[np.maximum(i, 0)]).reshape(A.shape); ok = see.any(1); lo = np.where(ok, zs[see.argmax(1)], 0); hi = np.where(ok, zs[len(zs) - 1 - see[:, ::-1].argmax(1)], 0); lo, hi = (gaussian_filter(np.interp(xs, xs[ok], q[ok]), 2) for q in (lo, hi)); inside_ = ss(-.0002, .0004, x[:, 0] - xs[ok].min()) * ss(-.0002, .0004, xs[ok].max() - x[:, 0]); print('visible eye', s, xs[ok][[0, -1]].round(4), lo.min().round(4), hi.max().round(4)); return np.interp(x[:, 0], xs, lo) + .01 * (1 - inside_), np.interp(x[:, 0], xs, hi)
def main(which):
    z = np.load(P / f'work/repaint/paint_{which}.npz'); own, pos, nor = z['own'], z['pos'], z['nor']; PN = np.array([str(x) for x in z['names']])[z['part']]; g = np.load(P / 'work/final.npz'); PT = [str(x) for x in g['parts']]; N = own.shape[0]; O = {k: np.zeros((N, N) + ((3,) if k == 'col' else ()), 'f4') for k in ('col', 'up', 'mask', 'spec', 'rough', 'metal')}
    def put(m, col, up=0., spec=.1, rough=.8, metal=0.): O['col'][m] = col; O['up'][m] = up; O['mask'][m] = 1; O['spec'][m] = spec; O['rough'][m] = rough; O['metal'][m] = metal
    M = lambda *n: own & np.isin(PN, n); X = lambda m: pos[m].astype(float)
    if which == 'Body':
        m = M('Hair'); inn = inside(X(m), nor[m]); B = hair_bank()
        def f_(x): q = B.look(x, inn); q['inn'] = inn; c, h = hair_look(q, nor[m], x, ss(1.590, 1.622, x[:, 2]) * ss(1.632, 1.624, x[:, 2])); k = ss(-.004, .004, above_band(x)) * ~inn; f, h2 = crown_look(x); return c + (hair_colour(f) - c) * k[:, None], h + (h2 - h) * k
        c, h = four(m, pos, f_); put(m, c, h, .22, .52); print('hair', m.sum(), 'luma', (c @ LU).mean().round(3))
        m = M('Locks'); vi = np.flatnonzero(g['part'] == PT.index('Locks')); vo = vi[0]; s0, s1 = np.load(P / 'work/strand_ids.npy'); f = g['f'][g['part'][g['f'][:, 0]] == PT.index('Locks')] - vo; n = len(vi); each = (n - s1) // len(OVER); assert (n - s1) % len(OVER) == 0
        comp = np.where(np.arange(n) < s0, np.arange(n) // (s0 // 2), np.where(np.arange(n) < s1, 2, 4 + (np.arange(n) - s1) // each)); va = g['v'][vi]; comp[(comp == 2) & (va[:, 0] > 0)] = 3; geo = np.load(P / 'work/geo_Body.npz'); from project_paint import raster
        lk = np.flatnonzero(g['part'][geo['f'][:, 0]] == PT.index('Locks')); C_ = np.full((N, N), -1); IN = np.zeros((N, N), bool); first = np.array([(k if k < 2 else 0) * (s0 // 2) if k < 4 else s1 + (k - 4) * each for k in range(4 + len(OVER))])
        for i, r, c_, b in raster((geo['uv'][lk] * [1, -1] + [0, 1]) * N, N, N): f_ = geo['f'][lk[i]] - vo; k_ = comp[f_[0]]; C_[r, c_] = k_; IN[r, c_] = k_ not in (2, 3) and (f_ - first[k_] >= (16 if k_ < 2 else 22)).any()      # the back of a free lock has its own corners
        fb, sb, ob = locks_banks()
        for k, B in enumerate([*fb, *sb, *ob]):
            j = m & (C_ == k)
            if not j.any(): print('no texels', k); continue
            inn = IN[j]
            def f_(x): q = B.look(x, inn); q['inn'] = inn; return hair_look(q, nor[j], x, ss(.05, 0, q['s']))
            c, h = four(j, pos, f_); put(j, c, h, .22, .52)
        print('locks', m.sum(), 'left out', (m & (O['mask'] == 0)).sum())
        for n_, bank, base, spine in (('Cape', cape_bank(), .128, -.12), ('Capelet', capelet_bank(), .150, -.02)):
            m = M(n_); R = rims(n_); inn = (nor[m] * (un(X(m) * [1, 1, 0] - [0, spine, 0]) if n_ == 'Cape' else X(m) - [0, -.02, 1.25])).sum(1) < 0
            def f_(x):
                q = bank.look(x); q['inn'] = inn; q['e'] = R.query(x)[0]; fold = np.where(inn, .85 + .20 * np.abs(q['w']), .74 + .42 * np.cos(q['w'] * PI / 2) ** 1.2) if n_ == 'Cape' else 1 + .20 * CP.crest(q['w'] * PI) * ss(.03, .15, q['s']); return torn(q, x, base, fold, 1. if n_ == 'Cape' else .40)
            c, h = four(m, pos, f_); put(m, c, h, .05, .95); print(n_, m.sum(), 'luma', (c @ LU).mean().round(3))
        J = {str(n): p for n, p in zip(g['names'], g['pos'])}
        for s in 'LR':
            m = M('Nails.' + s); x = X(m); ends = np.array([J[max(n for n in J if n.startswith(f'B_{s}_Finger{i}'))] for i in range(1, 6)]); k = cKDTree(ends).query(x)[1]; d = np.linalg.norm(x - ends[k], axis=1); t = np.zeros(len(x))
            for i in range(5): j = k == i; t[j] = (d[j] - d[j].min()) / max(np.ptp(d[j]), 1e-6) if j.any() else 0
            put(m, np.outer(.75 + .65 * t, [.075, .028, .085]), 0, .32, .46)
        m = own & np.char.endswith(PN.astype('U24'), 'lining'); m |= M('Tunic.cufflining.L', 'Tunic.cufflining.R'); x = X(m); put(m, cloth(x[:, 0] + x[:, 1], x[:, 2]) * np.array([.055, .050, .058]), 0, .04, .95)
    else:
        for s in 'LR':
            m = M('Eye.' + s); x = X(m); c0 = g['v'][g['part'] == PT.index('Eye.' + s)]; cx, cz = (c0[:, 0].min() + c0[:, 0].max()) / 2, (c0[:, 2].min() + c0[:, 2].max()) / 2; r = np.hypot(x[:, 0] - cx, x[:, 2] - cz); t = ss(.004, .0125, r)[:, None]
            lo_, hi_ = lids(g, PT, s, x); white = ss(.0001, .0007, x[:, 2] - lo_); shade = 1 - .55 * ss(.0042, .0002, hi_ - x[:, 2]); ball = (np.array([.90, .89, .94]) * (1 - t) + np.array([.60, .53, .68]) * t) * shade[:, None]      # below the lower lid the ball shows from the side: it takes the lid's edge, then the skin
            sk = M('Head') & (np.abs(pos[..., 0] - cx) < .010) & (pos[..., 2] < cz - .0065) & (pos[..., 2] > cz - .011) & (nor[..., 1] < -.3) & (z['see'] > .5); skin = np.median(z['col'][sk], 0); edge = skin * np.array([.42, .34, .42]); under = edge + (skin * .80 - edge) * ss(-.0002, -.0016, x[:, 2] - lo_)[:, None]; print('eye', s, 'lid skin', skin.round(3), 'texels inside the lids', round(float((white > .5).mean()), 2)); put(m, under + (ball - under) * white[:, None], 0, .12 + .38 * white, .55 - .30 * white, white)
        m = M('Strap'); x = X(m); zc = band(np.arctan2(x[:, 0], -(x[:, 1] - C[1])), 0., 0.)[:, 2]; h = x[:, 2] - zc; a = np.arctan2(x[:, 0], -(x[:, 1] - C[1])) * .085; gr = noise2(a / .0040, h / .0030, 31); st = np.exp(-((np.abs(h) - .0052) / .0008) ** 2); rim = ss(.0064, .0074, np.abs(h)); f = .062 * (1 + .16 * gr + .10 * noise2(a / .02, h / .01, 32)) * (1 - .55 * st) + .085 * rim; put(m, np.outer(f, [1, .985, 1.03]), .5 * gr - 1.2 * st, .30, .48)
        m = M('Jewel.gold'); x = X(m) - JC; th = np.arctan2(x[:, 0], x[:, 2]); r = np.hypot(x[:, 0], x[:, 2]); n_ = noise2(x[:, 0] / .0022 + 9, x[:, 2] / .0022 + 9, 33); s8 = np.abs(((th / (PI / 4)) % 1) - .5) * 2; ray = ss(.25, .8, s8) * ss(.0112, .0125, r) * ss(.0166, .0155, r); ring = np.maximum(ss(.0160, .0172, r), ss(.0122, .0112, r)); f = np.clip(.40 + .42 * np.maximum(ring, ray) + .07 * n_, .15, 1); put(m, np.array([.30, .16, .045]) * (1 - f)[:, None] + np.array([1.0, .72, .30]) * f[:, None], 0, .85, .34)
        m = M('Jewel.stone'); x = X(m) - JC; r = np.hypot(x[:, 0], x[:, 2]); f = 1 - .30 * ss(.004, .010, r) - .10 * np.clip(-x[:, 2] / .009, -1, 1); put(m, np.outer(f, [.93, .92, .96]), 0, .8, .14)
    out = P / ('work/outfit' if os.environ.get('OUTFIT') == '1' else 'work/repaint')
    if which == 'Head' and os.environ.get('OUTFIT') == '1': import outfit; m = M('Jewel.gold', 'Jewel.stone'); c, h, sp, ro = outfit.pentagram(X(m), JC); put(m, c, h * 7., sp, ro)
    np.savez(out / f'own_{which}.npz', **O); i = np.where(O['mask'][..., None] > 0, O['col'], .5); Image.fromarray((np.clip(i, 0, 1) * 255).astype('u1')).save(out / f'own_{which}.png'); print('OWN', which)
if __name__ == '__main__': main(sys.argv[1])
