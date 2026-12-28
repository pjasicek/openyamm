"""Mesh helpers in numpy for every step: polygons with parts, subdivision, tubes and sheets, nearest point and rays (bvh.c), smoothing, saving."""
import ctypes, json, math, subprocess
from pathlib import Path
import numpy as np
from rast import tri, vnorm, view, sheet, VIEW, ptr
D = Path(__file__).resolve().parent; P = D.parent; SO = P / 'work/bvh.so'
if not SO.exists() or SO.stat().st_mtime < (D / 'bvh.c').stat().st_mtime: subprocess.run(['gcc', '-O3', '-fopenmp', '-shared', '-fPIC', '-o', str(SO), str(D / 'bvh.c'), '-lm'], check=True)
_b = ctypes.CDLL(str(SO)); _b.bvh_new.restype = ctypes.c_void_p; _b.bvh_near.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_float] + [ctypes.c_void_p] * 4; _b.bvh_ray.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_float] + [ctypes.c_void_p] * 3; _b.bvh_free.argtypes = [ctypes.c_void_p]
def c4(a): return np.ascontiguousarray(np.asarray(a), 'f4')
class Tree:
    def __init__(s, v, f): s.v = np.asarray(v, float); s.f = np.ascontiguousarray(tri(f), 'i4'); vv = c4(s.v); s.h = _b.bvh_new(ptr(vv), len(vv), ptr(s.f), len(s.f)); s.fn = np.cross(s.v[s.f[:, 1]] - s.v[s.f[:, 0]], s.v[s.f[:, 2]] - s.v[s.f[:, 0]]); s.fn /= np.linalg.norm(s.fn, axis=1)[:, None] + 1e-20; s.vn = vnorm(s.v, s.f)
    def __del__(s): _b.bvh_free(s.h)
    def near(s, p, lim=9.):
        """distance, triangle, point, barycentrics (n,3), smooth normal there"""
        p = c4(p); n = len(p); d = np.empty(n, 'f4'); i = np.empty(n, 'i4'); q = np.zeros((n, 3), 'f4'); uv = np.zeros((n, 2), 'f4'); _b.bvh_near(s.h, ptr(p), n, lim, ptr(d), ptr(i), ptr(q), ptr(uv)); w = np.c_[1 - uv.sum(1), uv]; return d, i, q.astype(float), w, (s.vn[s.f[i]] * w[..., None]).sum(1)
    def signed(s, p, lim=9.):
        """distance, positive outside, by the normal at the nearest point"""
        d, i, q, w, n = s.near(p, lim); return np.where(((np.asarray(p) - q) * n).sum(1) < 0, -d, d)
    def ray(s, o, d, lim=9.):
        d = np.asarray(d, float); d = np.broadcast_to(d, np.shape(o)); o, r = c4(o), c4(d); n = len(o); t = np.empty(n, 'f4'); i = np.empty(n, 'i4'); h = np.empty(n, 'i4'); _b.bvh_ray(s.h, ptr(o), ptr(r), n, lim, ptr(t), ptr(i), ptr(h)); return np.where(i >= 0, t, np.nan), i, h
    def inside(s, p):
        """parity of three rays (closed meshes)"""
        k = sum((s.ray(p, x)[2] % 2).astype(int) for x in ((.31, .52, .79), (-.71, .22, .35), (.12, -.83, .41))); return k >= 2
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
un = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-20)
def compact(v, f, *at):
    """drops unused vertices"""
    f = [list(p) for p in f]; u = np.unique(np.concatenate([np.array(p) for p in f])) if f else np.array([], int); m = np.full(len(v), -1); m[u] = np.arange(len(u)); return (v[u], [[int(m[i]) for i in p] for p in f], *[a[u] for a in at])
def ccq(v, F, at=None):
    """one Catmull-Clark step for quads only, vectorised; open borders"""
    F = np.asarray(F); nv, nf = len(v), len(F); a = F.ravel(); b = np.roll(F, -1, 1).ravel(); lo, hi = np.minimum(a, b), np.maximum(a, b); _, i0, inv = np.unique(lo.astype('i8') * nv + hi, return_index=True, return_inverse=True); inv = inv.ravel(); ev = np.c_[lo[i0], hi[i0]]; ne = len(ev); fc = np.repeat(np.arange(nf), 4); fp = v[F].mean(1); cn = np.bincount(inv, minlength=ne)
    S = lambda i, w, n: np.stack([np.bincount(i, w[:, k], n) for k in range(w.shape[1])], 1)
    m = (v[ev[:, 0]] + v[ev[:, 1]]) / 2; ep = m.copy(); two = cn == 2; ep[two] = (m[two] + S(inv, fp[fc], ne)[two] / 2) / 2
    cf = np.bincount(a, minlength=nv)[:, None]; ce = np.bincount(ev.ravel(), minlength=nv)[:, None]; Q = S(a, fp[fc], nv) / np.maximum(cf, 1); R = (S(ev[:, 0], m, nv) + S(ev[:, 1], m, nv)) / np.maximum(ce, 1); n_ = np.maximum(cf, 1); o = (Q + 2 * R + (n_ - 3) * v) / n_
    be = ev[~two]; bd = np.zeros(nv, bool); bd[be.ravel()] = 1; B = S(be[:, 0], m[~two], nv) + S(be[:, 1], m[~two], nv); cb = np.maximum(np.bincount(be.ravel(), minlength=nv), 1)[:, None]; o = np.where(bd[:, None], (v + B / cb) / 2, o); o = np.where(cf == 0, v, o)
    e = nv + inv.reshape(nf, 4); g = np.stack([F, e, np.repeat(nv + ne + np.arange(nf), 4).reshape(nf, 4), np.roll(e, 1, 1)], 2).reshape(-1, 4); V = np.vstack([o, ep, fp])
    return (V, g) if at is None else (V, g, np.vstack([at, (at[ev[:, 0]] + at[ev[:, 1]]) / 2, at[F].mean(1)]))
def cc(v, f, n=1, at=None):
    """Catmull-Clark with open borders; at: vertex attributes, interpolated linearly."""
    v = np.asarray(v, float); at = None if at is None else np.asarray(at, float)
    for _ in range(n):
        if (isinstance(f, np.ndarray) and f.shape[1] == 4) or all(len(p) == 4 and len(set(p)) == 4 for p in f):
            r = ccq(v, f, at); v, f = r[:2]; at = None if at is None else r[2]; continue
        f = [list(dict.fromkeys(p)) for p in f]; nv = len(v); fp = np.array([v[p].mean(0) for p in f]); E = {}; ef = []
        for k, p in enumerate(f):
            for a, b in zip(p, p[1:] + p[:1]):
                e = (min(a, b), max(a, b))
                if e not in E: E[e] = len(E); ef.append([])
                ef[E[e]].append(k)
        ev = np.array(list(E)); m = (v[ev[:, 0]] + v[ev[:, 1]]) / 2; two = np.array([len(x) == 2 for x in ef]); ep = m.copy(); q = np.array([x if len(x) == 2 else (x[0], x[0]) for x in ef]); ep[two] = (v[ev[two, 0]] + v[ev[two, 1]] + fp[q[two, 0]] + fp[q[two, 1]]) / 4
        F, cf, R, ce = np.zeros_like(v), np.zeros(nv), np.zeros_like(v), np.zeros(nv); fl = np.concatenate([np.array(p) for p in f]); fi = np.repeat(np.arange(len(f)), [len(p) for p in f]); np.add.at(F, fl, fp[fi]); np.add.at(cf, fl, 1)
        for k in (0, 1): np.add.at(R, ev[:, k], m); np.add.at(ce, ev[:, k], 1)
        cf_, ce_ = np.maximum(cf, 1)[:, None], np.maximum(ce, 1)[:, None]; nv_ = (F / cf_ + 2 * R / ce_ + (cf_ - 3) * v) / cf_
        bd = np.zeros(nv, bool); bd[ev[~two].ravel()] = 1; B, cb = np.zeros_like(v), np.zeros(nv)
        for k in (0, 1): np.add.at(B, ev[~two, k], m[~two]); np.add.at(cb, ev[~two, k], 1)
        nv_[bd] = (v[bd] + B[bd] / np.maximum(cb[bd], 1)[:, None]) / 2; nv_[cf == 0] = v[cf == 0]
        if at is not None: at = np.vstack([at, (at[ev[:, 0]] + at[ev[:, 1]]) / 2, [at[p].mean(0) for p in f]])
        v = np.vstack([nv_, ep, fp]); o = len(ev); g = []
        for k, p in enumerate(f):
            n_ = len(p)
            for i, a in enumerate(p): b, c = p[(i + 1) % n_], p[i - 1]; g.append([a, nv + E[(min(a, b), max(a, b))], nv + o + k, nv + E[(min(a, c), max(a, c))]])
        f = g
    return (v, f) if at is None else (v, f, at)
def edges(f):
    if isinstance(f, np.ndarray): e = np.stack([f, np.roll(f, -1, 1)], 2).reshape(-1, 2); return np.unique(np.sort(e, 1), axis=0)
    t = [(min(a, b), max(a, b)) for p in f for a, b in zip(list(p), list(p[1:]) + [p[0]])]; return np.unique(np.array(t), axis=0)
def smooth(v, ed, it=5, k=.5, mask=None):
    v = np.asarray(v, float); n = np.bincount(ed.ravel(), minlength=len(v)); n = np.maximum(n, 1)[:, None]
    for _ in range(it):
        a = np.zeros_like(v); np.add.at(a, ed[:, 0], v[ed[:, 1]]); np.add.at(a, ed[:, 1], v[ed[:, 0]]); d = (a / n - v) * k; v = v + (d if mask is None else d * mask[:, None])
    return v
def grid(rows, close_u=True, close_v=False, cap0=False, cap1=False):
    rows = np.asarray(rows, float); R, S = rows.shape[:2]; v = rows.reshape(-1, 3); f = [[r * S + s, r * S + (s + 1) % S, (r + 1) % R * S + (s + 1) % S, (r + 1) % R * S + s] for r in range(R if close_v else R - 1) for s in range(S if close_u else S - 1)]
    for on, r, sg in ((cap0, 0, 1), (cap1, R - 1, -1)):
        if on: c = len(v); v = np.vstack([v, rows[r].mean(0)]); f += [[c, r * S + (s + 1) % S, r * S + s][::sg] for s in range(S)]
    return v, f
def outward(v, f):
    """turns a closed part so that its volume is positive"""
    t = tri(f); q = v - v.mean(0); return f if np.einsum('ij,ij->i', q[t[:, 0]], np.cross(q[t[:, 1]], q[t[:, 2]])).sum() > 0 else [list(p)[::-1] for p in f]
def spline(pts, n, u=None):
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[1:-1], axis=0), axis=1))]; out = []
    for x in (np.linspace(0, d[-1], n) if u is None else np.asarray(u) * d[-1]):
        i = min(max(np.searchsorted(d, x, 'right') - 1, 0), len(d) - 2); t = (x - d[i]) / (d[i + 1] - d[i]); a, b, c, e = p[i:i + 4]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return np.array(out)
def frames(c, up, closed=False):
    t = np.roll(c, -1, 0) - np.roll(c, 1, 0) if closed else np.gradient(c, axis=0); t = un(t); n = np.empty_like(t); u = np.asarray(up, float)
    for i in range(len(c)): u = un(u - t[i] * (u @ t[i])); n[i] = u
    return t, n, np.cross(t, n)
def tube(c, rad, S=12, up=(0, 0, 1), closed=False, sq=1., caps=True):
    c = np.asarray(c, float); t, n, b = frames(c, up, closed); a = np.linspace(0, 2 * math.pi, S, endpoint=False); rad = np.broadcast_to(rad, len(c)); rows = c[:, None] + rad[:, None, None] * (np.cos(a)[None, :, None] * n[:, None] + sq * np.sin(a)[None, :, None] * b[:, None]); v, f = grid(rows, close_v=closed, cap0=caps and not closed, cap1=caps and not closed); return v, outward(v, f)
def nets(F, lo, h):
    """surface nets: the zero surface of a field on a grid (inside < 0) as quads split into triangles, seen from outside"""
    s = F < 0; n = np.array(F.shape); c = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; cell = [np.s_[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k] for i, j, k in c]
    tot = sum(s[q].astype(int) for q in cell); on = (tot > 0) & (tot < 8); idx = -np.ones(on.shape, int); idx[on] = np.arange(on.sum()); P_ = np.zeros((on.sum(), 3)); W = np.zeros(on.sum()); val = [F[q][on] for q in cell]
    for a in range(8):
        for b in range(a + 1, 8):
            if sum(abs(x - y) for x, y in zip(c[a], c[b])) != 1: continue
            m = (val[a] < 0) != (val[b] < 0); t = np.where(m, val[a] / np.where(m, val[a] - val[b], 1), 0); p = np.array(c[a]) + t[:, None] * (np.array(c[b]) - np.array(c[a])); P_ += p * m[:, None]; W += m
    v = lo + h * (np.argwhere(on) + P_ / W[:, None]); f = []
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3; q0 = [slice(None)] * 3; q1 = [slice(None)] * 3; q0[ax] = slice(0, -1); q1[ax] = slice(1, None); e = np.argwhere(s[tuple(q0)] != s[tuple(q1)]); e = e[(e[:, u] > 0) & (e[:, w] > 0) & (e[:, u] < n[u] - 1) & (e[:, w] < n[w] - 1)]; U, W_ = np.eye(3, dtype=int)[[u, w]]
        g = np.stack([idx[tuple((e - d).T)] for d in (0 * U, U, U + W_, W_)], 1); up = s[tuple(e.T)]; g[~up] = g[~up][:, ::-1]; f.append(g)
    f = np.vstack(f); return v, np.vstack([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
class Mesh:
    """Parts by name: {name: (v, polygons, colour)}."""
    def __init__(s): s.p = {}
    def add(s, name, v, f, col=(.6, .6, .6)): s.p[name] = (np.asarray(v, float), f if isinstance(f, np.ndarray) else [list(map(int, q)) for q in f], tuple(col))
    def tris(s, names=None):
        V, F, C_, o = [], [], [], 0
        for n, (v, f, c) in s.p.items():
            if names and n not in names: continue
            t = tri(f); V.append(v); F.append(t + o); q = np.tile(c, (len(t), 1)).astype(float); o += len(v)
            C_.append(q)
        return np.vstack(V), np.vstack(F), np.vstack(C_)
    def view(s, *a, names=None, **k): v, f, c = s.tris(names); return view(v, f, c, *a, **k)
    def save(s, path):
        o = {'names': np.array(list(s.p))}
        for n, (v, f, c) in s.p.items(): k = max(map(len, f)); o |= {n + '|v': v, n + '|f': f.astype('i4') if isinstance(f, np.ndarray) else np.array([list(q) + [-1] * (k - len(q)) for q in f], 'i4'), n + '|c': np.array(c)}
        np.savez(path, **o)
    @staticmethod
    def load(path, names=None):
        d = np.load(path); m = Mesh()
        for n in map(str, d['names']):
            if names is None or n in names: m.add(n, d[n + '|v'], d[n + '|f'] if d[n + '|f'].min() >= 0 else [[i for i in q if i >= 0] for q in d[n + '|f'].tolist()], d[n + '|c'])
        return m

