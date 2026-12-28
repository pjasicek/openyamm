"""The modelling kit without Blender: rays, subdivision, thinning, parts and clay pictures in numpy (rays.c does the ray casts).
A part is a cage: a light mesh whose vertices are the game mesh. The detailed surface is its subdivision with finer shapes pushed in; the subdivision keeps the cage's vertices first, so both always lie on each other.
Parts are stored in work/parts/<Name>.npz: v, f (quads or triangles, -1 padded), m (material per face), and the same for the game mesh as lv, lf, lm."""
import ctypes, json, math, os, subprocess, heapq, sys
from pathlib import Path
from collections import defaultdict
import numpy as np
P = Path(__file__).resolve().parents[1]; W = P / 'work'; TAU = 2 * math.pi
_so = W / 'rays.so'; _c = P / 'scripts/rays.c'
if not _so.exists() or _so.stat().st_mtime < _c.stat().st_mtime: subprocess.run(['gcc', '-O3', '-march=native', '-shared', '-fPIC', '-o', str(_so) + '.new', str(_c), '-lm', '-lpthread'], check=True); os.replace(str(_so) + '.new', _so)
_L = ctypes.CDLL(str(_so)); _L.tree_new.restype = ctypes.c_void_p; _L.tree_new.argtypes = [ctypes.c_void_p, ctypes.c_int]; _L.tree_free.argtypes = [ctypes.c_void_p]; _L.batch.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int] + [ctypes.c_void_p] * 3 + [ctypes.c_int] + [ctypes.c_void_p] * 3
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def tris(F):
    """Quads (or -1 padded, or mixed lists) to triangles; second result: the face each came from."""
    if not isinstance(F, np.ndarray): F = np.array([(list(f) + [-1])[:4] for f in F], int) if len(F) else np.zeros((0, 4), int)
    if F.shape[1] == 3: return F, np.arange(len(F))
    q = F[:, 3] >= 0; k = np.arange(len(F)); return np.vstack([F[:, :3], F[q][:, [0, 2, 3]]]), np.r_[k, k[q]]
class Tree:
    def __init__(s, V, F):
        s.V = np.asarray(V, float); s.T, s.src = tris(F); t = np.ascontiguousarray(s.V[s.T].reshape(-1, 9)); s.h = _L.tree_new(t.ctypes.data, len(t)); n = np.cross(t[:, 3:6] - t[:, :3], t[:, 6:] - t[:, :3]); s.N = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-30)
    def __del__(s): _L.tree_free(s.h)
    def _run(s, kind, o, d, far, any_):
        o = np.ascontiguousarray(np.reshape(o, (-1, 3)), float); n = len(o); d = np.ascontiguousarray(np.broadcast_to(np.reshape(d, (-1, 3)), (n, 3)), float) if d is not None else o; tm = np.ascontiguousarray(np.broadcast_to(np.asarray(far, float).ravel(), n)); t = np.empty(n); i = np.empty(n, 'i4'); uv = np.zeros((n, 3 if kind else 2)); _L.batch(s.h, kind, n, o.ctypes.data, d.ctypes.data, tm.ctypes.data, int(any_), t.ctypes.data, i.ctypes.data, uv.ctypes.data); return t, i, uv
    def rays(s, o, d, far=1e3, any_=False): return s._run(0, o, d, far, any_)          # distance, triangle (-1 none), barycentric u v
    def near(s, p, far=1e3): t, i, q = s._run(1, p, None, far, False); return q, i, t     # point, triangle, distance
    def cast(s, o, d, far=1e3):
        """One ray: (point, normal, triangle, distance) or None."""
        d = unit(d); t, i, _ = s.rays(np.asarray(o, float), d, far); return None if i[0] < 0 else (np.asarray(o) + d * t[0], s.N[i[0]], int(i[0]), float(t[0]))
    def nearest(s, p, far=1e3): q, i, t = s.near(np.asarray(p, float), far); return None if i[0] < 0 else (q[0], s.N[i[0]], int(i[0]), float(t[0]))
def last(t, o, d, far=.4, miss=None):
    """Last skin met going outwards from o along d."""
    d = unit(d); o = np.asarray(o, float); h = t.cast(o + d * far, -d, far); return h[0] if h else (o + d * miss if miss is not None else None)
def normals(V, F, weight=1.):
    T, _ = tris(F); V = np.asarray(V, float); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); o = np.zeros_like(V)
    if weight != 1.: n = n * np.linalg.norm(n, axis=1)[:, None] ** (weight - 1)
    for k in range(3): np.add.at(o, T[:, k], n)
    return unit(o)
def pad(F): return F if isinstance(F, np.ndarray) else np.array([(list(f) + [-1])[:4] for f in F], int).reshape(-1, 4)
def edges(F):
    F = pad(F); q = F[:, 3] >= 0 if F.shape[1] == 4 else np.zeros(len(F), bool); E = [F[:, [0, 1]], F[:, [1, 2]]]; E += [F[q][:, [2, 3]], F[q][:, [3, 0]], F[~q][:, [2, 0]]]; return np.unique(np.sort(np.vstack(E), 1), axis=0)
def subdiv(V, F, m, crease=None, levels=1):
    """Catmull-Clark with creases (0..1 = weight of the sharp rule, kept through the levels like Blender's: 1 stays sharp, less fades), borders as curves, corners with one face stay. V of any width. Old vertices stay first."""
    V = np.asarray(V, float); F = pad(F).astype(int); m = np.asarray(m); cr = {} if crease is None else dict(crease)
    ck = np.array(list(cr.keys()), int).reshape(-1, 2); cw = np.array([10. * w ** 2 if w < .999 else 1e3 for w in cr.values()])
    for _ in range(levels):
        n = len(V); q = F[:, 3] >= 0; k = np.where(q, 4, 3); fp = (V[F[:, 0]] + V[F[:, 1]] + V[F[:, 2]] + np.where(q[:, None], V[F[:, 3]], 0)) / k[:, None]
        nx = np.c_[F[:, 1], F[:, 2], np.where(q, F[:, 3], F[:, 0]), np.where(q, F[:, 0], -1)]; fi, ci = np.nonzero(np.where(q[:, None], True, np.arange(4) < 3)); a, b = F[fi, ci], nx[fi, ci]; lo, hi = np.minimum(a, b), np.maximum(a, b); key = lo.astype('i8') * n + hi; uk, inv, cnt = np.unique(key, return_inverse=True, return_counts=True); ea, eb = (uk // n).astype(int), (uk % n).astype(int); E = len(uk); mid = (V[ea] + V[eb]) / 2; fs = np.zeros((E, V.shape[1])); np.add.at(fs, inv, fp[fi])
        s = np.zeros(E)
        if len(ck): kk = np.minimum(ck[:, 0], ck[:, 1]).astype('i8') * n + np.maximum(ck[:, 0], ck[:, 1]); j = np.searchsorted(uk, kk); j = np.minimum(j, E - 1); ok = uk[j] == kk; s[j[ok]] = cw[ok]
        bd = cnt == 1; sh = np.where(bd, 1., np.clip(s, 0, 1)); ep = np.where((cnt == 2)[:, None], (V[ea] + V[eb] + fs) / 4, mid); ep = ep * (1 - sh[:, None]) + mid * sh[:, None]
        val = np.bincount(np.r_[ea, eb], minlength=n).astype(float); Q = np.zeros_like(V); nf = np.zeros(n); np.add.at(Q, a, fp[fi]); np.add.at(nf, a, 1); R = np.zeros_like(V); np.add.at(R, ea, mid); np.add.at(R, eb, mid); v_ = np.maximum(val, 1)[:, None]; sm = (Q / np.maximum(nf, 1)[:, None] + 2 * R / v_ + (v_ - 3) * V) / v_
        hard = sh > 0; ns = np.bincount(np.r_[ea[hard], eb[hard]], minlength=n); S = np.zeros_like(V); np.add.at(S, ea[hard], V[eb[hard]]); np.add.at(S, eb[hard], V[ea[hard]]); sw = np.zeros(n); np.add.at(sw, ea[hard], sh[hard]); np.add.at(sw, eb[hard], sh[hard]); sw = np.clip(sw / np.maximum(ns, 1), 0, 1)
        cv = np.where((ns == 2)[:, None], .75 * V + .125 * S, V); isb = np.zeros(n, bool); isb[ea[bd]] = isb[eb[bd]] = True; w = np.where(ns >= 2, sw, 0.); w[isb] = 1; cv[isb & (nf == 1)] = V[isb & (nf == 1)]; nv = sm * (1 - w[:, None]) + cv * w[:, None]; nv[val == 0] = V[val == 0]
        e_ = np.full((len(F), 4), -1); e_[fi, ci] = inv + n; c0 = n + E; prev = np.c_[np.where(q, e_[:, 3], e_[:, 2]), e_[:, 0], e_[:, 1], e_[:, 2]]; cen = c0 + np.arange(len(F))
        V = np.vstack([nv, ep, fp]); rows = np.nonzero(np.where(q[:, None], True, np.arange(4) < 3)); i, j = rows; F2 = np.c_[F[i, j], e_[i, j], cen[i], prev[i, j]]; m = m[i]
        if len(ck): live = s > 0; w2 = np.maximum(s[live] - 1, 0); g = w2 > 0; idx = np.nonzero(live)[0][g]; ck = np.vstack([np.c_[ea[idx], n + idx], np.c_[eb[idx], n + idx]]); cw = np.r_[w2[g], w2[g]]
        F = F2
    return V, F, m
def spline(pts, n):
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[1:-1], axis=0), axis=1))]; x = np.linspace(0, d[-1], n) if np.isscalar(n) else np.asarray(n) * d[-1]; i = np.clip(np.searchsorted(d, x, 'right') - 1, 0, len(d) - 2); t = ((x - d[i]) / (d[i + 1] - d[i]))[:, None]; a, b, c, e = p[i], p[i + 1], p[i + 2], p[i + 3]; return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3)
def quads(R, S, closed=True, base=0, flip=False):
    f = [(base + r * S + s, base + r * S + (s + 1) % S, base + (r + 1) * S + (s + 1) % S, base + (r + 1) * S + s) for r in range(R - 1) for s in range(S if closed else S - 1)]; return [q[::-1] for q in f] if flip else f
class Cage:
    """Collects vertices and faces with a material name each; edges can be creased (stay sharp in the subdivision)."""
    def __init__(s): s.v, s.f, s.m, s.cr = [], [], [], {}
    def add(s, pts): b = len(s.v); s.v += [np.asarray(p, float) for p in np.reshape(pts, (-1, 3))]; return b
    def face(s, fs, m): s.f += [tuple(int(i) for i in q) for q in fs]; s.m += [m] * len(fs)
    def grid(s, rows, m, closed=True, flip=False, mats=None):
        rows = np.asarray(rows, float); R, S = rows.shape[:2]; b = s.add(rows)
        for r in range(R - 1): s.face([[b + i for i in q] for q in quads(2, S, closed, r * S, flip)], mats[r] if mats else m)
        return b + np.arange(R * S).reshape(R, S)
    def strip(s, a, b, m, closed=True, flip=False):
        n = len(a); fs = [(a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]) for i in range(n if closed else n - 1)]; s.face([q[::-1] for q in fs] if flip else fs, m)
    def crease(s, loop, w=1., closed=True):
        n = len(loop)
        for i in range(n if closed else n - 1): a, b = int(loop[i]), int(loop[(i + 1) % n]); s.cr[min(a, b), max(a, b)] = w
    def cap(s, loop, m, flip=False, tip=None):
        c = s.add([np.mean([s.v[i] for i in loop], 0) if tip is None else tip]); n = len(loop); fs = [(loop[i], loop[(i + 1) % n], c) for i in range(n)]; s.face([q[::-1] for q in fs] if flip else fs, m); return c
class Part:
    """Detailed mesh v, f, m and game mesh lv, lf, lm."""
    def __init__(s, name, v, f, m, lv=None, lf=None, lm=None): s.name, s.v, s.f, s.m = name, np.asarray(v, float), pad(f), np.asarray(m, 'U12'); s.lv, s.lf, s.lm = (None,) * 3 if lv is None else (np.asarray(lv, float), pad(lf), np.asarray(lm, 'U12'))
    def save(s):
        (W / 'parts').mkdir(exist_ok=True); d = dict(v=s.v.astype('f4'), f=s.f.astype('i4'), m=s.m)
        if s.lv is not None: d |= dict(lv=s.lv, lf=s.lf, lm=s.lm)
        np.savez(W / f'parts/{s.name}.npz', **d); return s
    def tree(s): return Tree(s.v, s.f)
def load(name): d = np.load(W / f'parts/{name}.npz'); return Part(name, d['v'], d['f'], d['m'], *([d['lv'], d['lf'], d['lm']] if 'lv' in d else []))
def volume(V, F, ref=None):
    T, _ = tris(F); V = np.asarray(V); c = V[np.unique(T)].mean(0) if ref is None else np.asarray(ref, float); a, b, d = (V[T[:, k]] - c for k in range(3)); return np.einsum('ij,ij->', a, np.cross(b, d)) / 6
def flip(F): F = pad(F); q = F[:, 3] >= 0; o = F.copy(); o[q] = F[q][:, ::-1]; o[~q, :3] = F[~q][:, [2, 1, 0]]; return o
def part(name, c, levels=2, detail=None, ref=None, orient=True, save=True, micro=None):
    """Both meshes of a cage. detail(v, n): finer shape on the subdivided surface; the cage's own vertices follow it. micro(v, n, par): the finest relief (mail, pleats), for the detailed mesh alone; par: the cage's own coordinates (c.par, any width) carried through the subdivision. orient: faces look away from ref (or from the middle)."""
    F = pad(c.f); V = np.array(c.v)
    if orient and volume(V, F, ref) < 0: F = flip(F)
    q_ = getattr(c, 'par', None); v, f, m = subdiv(V if q_ is None else np.c_[V, q_], F, c.m, c.cr, levels); v, q_ = v[:, :3], v[:, 3:]
    if detail: v = detail(v, normals(v, f))
    lv = v[:len(V)].copy(); v = micro(v, normals(v, f), q_) if micro else v; p = Part(name, v, f, m, lv, F, c.m); print(name, 'game', int((F[:, 3] >= 0).sum() + len(F)), 'detail', len(f)); return p.save() if save else p
def round_par(rows):                                      # for a closed grid of rows: cosine and sine of the column's angle, and the way walked along the rows (metres)
    rows = np.asarray(rows, float); R, S_ = rows.shape[:2]; a = np.arange(S_) / S_ * TAU; w = np.vstack([np.zeros(S_), np.cumsum(np.linalg.norm(np.diff(rows, axis=0), axis=2), 0)]); return np.c_[np.tile(np.cos(a), R), np.tile(np.sin(a), R), w.ravel()]
def mail(u, w, pu=.0125, h=.0026):
    """Height of a mail of round rings: u across and w along the rows, metres. Every row hangs half a ring aside from its neighbours and leans the other way, so the rings go through each other."""
    pw = pu * .78; r = w / pw; o = np.zeros(len(u)); R_, a_ = pu * .53, pu * .155
    for k in (-1, 0, 1):
        row = np.round(r) + k; x = u / pu - .5 * (row % 2); i = np.round(x); x = (x - i) * pu; y = (r - row) * pw
        for dx in (0, np.sign(x) * -pu): xx = x + dx; d = np.hypot(xx, y); q = np.clip(1 - ((d - R_) / a_) ** 2, 0, 1) ** .5; o = np.maximum(o, q * (.72 + .28 * np.where(row % 2 > .5, 1, -1) * y / R_) * (d < R_ + a_))
    return h * o
def ringmail(n, pu=None, h=.0026, on=None):                # micro relief for a part with round_par: n rings round it
    def f(v, nn, q): a = np.arctan2(q[:, 1], q[:, 0]); p = pu or .0125; x = mail(a / TAU * n * p, q[:, 2], p, h); return v + nn * (x - h * .45)[:, None] * (1. if on is None else on(v)[:, None])
    return f
def split_at(p, fld, inside, m):
    """Cuts the detailed surface along fld(points) = 0 and gives the positive side a material: a clean border. The mesh becomes triangles there."""
    x = fld(p.v); T, src = tris(p.f); M = p.m[src]; s = x[T]; cut = ((s > 0).any(1) & (s < 0).any(1)); keep = T[~cut]; km = M[~cut]; V = [p.v]; n = len(p.v); E = {}; out, om, extra = [], [], []
    def pt(a, b):
        k = (min(a, b), max(a, b))
        if k not in E: t = np.clip(x[k[0]] / (x[k[0]] - x[k[1]]), .02, .98); E[k] = n + len(extra); extra.append(p.v[k[0]] * (1 - t) + p.v[k[1]] * t)
        return E[k]
    pos = []
    for t, mm in zip(T[cut], M[cut]):
        g = [x[i] > 0 for i in t]; i = next(i for i in range(3) if g[i] != g[(i + 1) % 3] and g[i] != g[(i + 2) % 3]); a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; q, r = pt(a, b), pt(a, c); out += [(a, q, r), (q, b, c), (q, c, r)]; om += [mm] * 3; pos += [g[i], not g[i], not g[i]]
    p.v = np.vstack([p.v] + ([np.array(extra)] if extra else [])); F = np.vstack([keep, np.array(out, int).reshape(-1, 3)]); g = np.r_[(x[keep] > 0).any(1) | (x[keep] >= 0).all(1), np.array(pos, bool)]; mm = np.r_[km, np.array(om, 'U12')]
    if inside is not None: g &= inside(p.v[F].mean(1))
    mm[g] = m; p.f, p.m = np.c_[F, np.full(len(F), -1)], mm; return p
def frame(t, up): t = unit(t); n = unit(np.asarray(up, float) - t * (np.asarray(up, float) @ t)); return t, n, np.cross(t, n)
def noise(x, y, seed, k=5, lo=1.0, hi=3.0):
    g = np.random.default_rng(seed); o = 0
    for _ in range(k): a, b, p, w = g.uniform(lo, hi), g.uniform(-hi, hi), g.uniform(0, 6.28), g.uniform(.5, 1); o = o + w * np.sin(a * x + b * y + p)
    return o / k
def lap(v, E, it, w=.5, k=None):
    """Plain smoothing over edges; k: share per vertex."""
    n = np.bincount(E.ravel(), minlength=len(v))[:, None]; k = 1. if k is None else np.reshape(k, (-1, 1)); v = np.array(v, float)
    if v.ndim == 1: v = v[:, None]
    for _ in range(it): a = np.zeros_like(v); np.add.at(a, E[:, 0], v[E[:, 1]]); np.add.at(a, E[:, 1], v[E[:, 0]]); v += w * k * (a / np.maximum(n, 1) - v)
    return v
def thin(V, F, target, dens=None, lock=(), M=None, more=()):
    """Half edge collapses by quadric error. dens(points) 0..1: how much detail stays. Returns kept vertex numbers, triangles, face source. Borders stay in place. more: the same points in other poses; a collapse has to be cheap and free of folds in every one of them."""
    more = [np.asarray(m, float) for m in more]; MC = [[tuple(x) for x in m.tolist()] for m in more]; MQ = [np.zeros((len(V), 4, 4)) for _ in more]
    T, src = tris(F); V = np.asarray(V, float); T = [tuple(t) for t in T.tolist()]; co = V; w_ = .15 + 2.2 * (np.zeros(len(V)) if dens is None else dens(V)) ** 2; vf = defaultdict(set); Q = np.zeros((len(V), 4, 4)); E = defaultdict(list); lock = set(int(i) for i in lock)
    def cr(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    C = [tuple(x) for x in V.tolist()]; sub = lambda a, b: (a[0] - b[0], a[1] - b[1], a[2] - b[2]); dot = lambda a, b: a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; nrm = lambda i, j, k: cr(sub(C[j], C[i]), sub(C[k], C[i]))
    for k, t in enumerate(T):
        n = np.array(nrm(*t)); A = np.linalg.norm(n) + 1e-15; pl = np.r_[n / A, -(n / A) @ V[t[0]]]
        for i in t: vf[i].add(k); Q[i] += np.outer(pl, pl) * A * .5
        for m, q_ in zip(more, MQ):
            n = np.cross(m[t[1]] - m[t[0]], m[t[2]] - m[t[0]]); A = np.linalg.norm(n) + 1e-15; pl = np.r_[n / A, -(n / A) @ m[t[0]]]
            for i in t: q_[i] += np.outer(pl, pl) * A * .5
        for a, b in zip(t, t[1:] + t[:1]): E[min(a, b), max(a, b)].append(k)
    border = set()
    for (a, b), ks in E.items():
        if len(ks) == 1 or (M is not None and M[ks[0]] != M[ks[1]]):
            border |= {a, b}; n = np.array(nrm(*T[ks[0]])); d = np.cross(V[b] - V[a], n); d /= np.linalg.norm(d) + 1e-15; pl = np.r_[d, -d @ V[a]]; w = np.sum((V[b] - V[a]) ** 2) * 4
            for i in (a, b): Q[i] += np.outer(pl, pl) * w
    alive = [True] * len(T); nb = lambda v: {i for k in vf[v] for i in T[k]} - {v}; bed = {k for k, ks in E.items() if len(ks) == 1 or (M is not None and M[ks[0]] != M[ks[1]])}
    def ok(u, v):
        if u in lock: return None
        if u in border and (v not in border or (min(u, v), max(u, v)) not in bed): return None
        s = vf[u] & vf[v]
        if len(nb(u) & nb(v)) != len(s): return None
        bad = 0.
        for k in vf[u] - s:
            t = T[k]; a = nrm(*t); q = [v if i == u else i for i in t]; b = nrm(*q); la, lb = math.sqrt(dot(a, a)), math.sqrt(dot(b, b))
            if lb < 1e-10 or dot(a, b) < .3 * la * lb: return None
            for c_ in MC:
                n_ = lambda i, j, l: cr(sub(c_[j], c_[i]), sub(c_[l], c_[i])); a_, b_ = n_(*t), n_(*q); x_, y_ = math.sqrt(dot(a_, a_)), math.sqrt(dot(b_, b_))
                if y_ < 1e-10 or dot(a_, b_) < .25 * x_ * y_: return None
            L = sum(dot(sub(C[q[i]], C[q[i - 1]]), sub(C[q[i]], C[q[i - 1]])) for i in range(3)); bad += max(0, .4 - 3.46 * lb / L) ** 2
        h = np.r_[co[v], 1]; d2 = dot(sub(C[u], C[v]), sub(C[u], C[v])); e = max(0., float(h @ (Q[u] + Q[v]) @ h))
        for m, q_ in zip(more, MQ): h = np.r_[m[v], 1]; e += max(0., float(h @ (q_[u] + q_[v]) @ h))
        return (e / (1 + len(more)) + 4.5e-10 * bad + 6e-9 * d2) * (w_[u] + w_[v])
    stamp = defaultdict(int); heap = []
    def push(u, both=True):
        for v in nb(u):
            for a, b in ((u, v), (v, u)):
                c = ok(a, b)
                if c is not None: heapq.heappush(heap, (c, a, b, stamp[a], stamp[b]))
    for (a, b) in E:
        for u, v in ((a, b), (b, a)):
            c = ok(u, v)
            if c is not None: heapq.heappush(heap, (c, u, v, 0, 0))
    n = len(T)
    while n > target and heap:
        c, u, v, a, b = heapq.heappop(heap)
        if u not in vf or v not in vf or stamp[u] != a or stamp[v] != b or v not in nb(u): continue
        c2 = ok(u, v)
        if c2 is None: continue
        if c2 > c * 1.02 + 1e-20: heapq.heappush(heap, (c2, u, v, a, b)); continue
        if u in border:
            for x in list(nb(u)):
                k = (min(u, x), max(u, x))
                if k in bed: bed.discard(k); (x != v) and bed.add((min(v, x), max(v, x)))
            border.discard(u)
        for k in list(vf[u]):
            if v in T[k]:
                alive[k] = False; n -= 1
                for i in T[k]: vf[i].discard(k)
            else: T[k] = tuple(v if i == u else i for i in T[k]); vf[v].add(k)
        Q[v] += Q[u]
        for q_ in MQ: q_[v] += q_[u]
        vf.pop(u, None); stamp[v] += 1; push(v)
    t = np.array([x for x, a in zip(T, alive) if a]); s = src[np.array(alive)]; us, i = np.unique(t, return_inverse=True); return us, i.reshape(-1, 3), s
def inpoly(p, poly):
    """Which 2D points lie inside a closed outline."""
    x, y = p[:, 0], p[:, 1]; o = np.zeros(len(p), bool); a = np.asarray(poly, float); b = np.roll(a, -1, 0)
    for (x0, y0), (x1, y1) in zip(a, b): o ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-12) + x0)
    return o
KZ = np.array([(-112, .985), (-88, .974), (-62, .962), (-36, .948), (-8, .932), (20, .916), (46, .902), (70, .893), (92, .890), (116, .900), (142, .918), (168, .940), (194, .960), (222, .975), (248, .985)])       # the thin strap: height by angle (armour.py lays it, tunic.py keeps the studs clear of it)
