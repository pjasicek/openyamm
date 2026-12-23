"""Shared modelling helpers: colours, lofts, splines, scale relief. exec'd by the part scripts."""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P = Path(__file__).resolve().parents[1]; ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
COL = {'skin': (.055, .20, .25), 'throat': (.16, .33, .38), 'membrane': (.45, .33, .24), 'ivory': (.72, .62, .45), 'mouth': (.30, .07, .07), 'eye': (.75, .38, .05), 'pupil': (.01, .01, .01), 'cloth': (.06, .30, .10), 'trim': (.32, .14, .035), 'scarf': (.20, .085, .03), 'gold': (.62, .40, .10), 'feather': (.72, .70, .66), 'featherdark': (.10, .085, .11), 'apron': (.33, .07, .03)}
def mat(n):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color = (*COL[n], 1); return m
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def unit(x): x = np.asarray(x, float); return x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12)
def obj(name, v, f, m, smooth=True, fix=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, x)) for x in v], [], [tuple(map(int, x)) for x in f]); me.validate(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for q in (m if isinstance(m, (list, tuple)) else [m]): me.materials.append(mat(q))
    if fix: bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    return o
def grid(rows, close_u=True, close_v=False, cap0=False, cap1=False):
    rows = np.asarray(rows, float); R, S = rows.shape[:2]; v = rows.reshape(-1, 3).tolist(); f = []
    for r in range(R if close_v else R - 1):
        r2 = (r + 1) % R
        for s in range(S if close_u else S - 1): t = (s + 1) % S; f.append((r * S + s, r * S + t, r2 * S + t, r2 * S + s))
    for on, k in ((cap0, 0), (cap1, (R - 1) * S)):
        if on: v.append(np.mean(v[k:k + S], 0).tolist()); c = len(v) - 1; f += [(c, k + (s + 1) % S, k + s) for s in range(S if close_u else S - 1)]
    return np.array(v), f
def spline(pts, n, closed=False):
    """Catmull-Rom through points, n samples even in length."""
    p = np.asarray(pts, float); q = np.vstack([p[-1:], p, p[:2]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); m = len(p) if closed else len(p) - 1; out = []
    for i in range(m):
        a, b, c, e = q[i:i + 4]; t = np.linspace(0, 1, 24, endpoint=False)[:, None]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    out.append(q[1:2] if closed else p[-1:]); d = np.vstack(out); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]; x = np.linspace(0, L[-1], n, endpoint=not closed)
    return np.stack([np.interp(x, L, d[:, k]) for k in range(p.shape[1])], 1)
def ctl(tab, n, k=0):
    """Smooth interpolation of a control table over its rows (natural parameter = row index)."""
    a = np.asarray(tab, float); r = np.arange(len(a)); x = np.linspace(0, len(a) - 1, n); i = np.clip(np.floor(x).astype(int), 0, len(a) - 2); t = (x - i)[:, None]; m = np.gradient(a, axis=0); h = lambda c: c
    return (2 * t ** 3 - 3 * t ** 2 + 1) * a[i] + (t ** 3 - 2 * t ** 2 + t) * m[i] + (-2 * t ** 3 + 3 * t ** 2) * a[i + 1] + (t ** 3 - t ** 2) * m[i + 1]
def frames(c, up):
    t = unit(np.gradient(c, axis=0)); n = np.empty_like(t); u = np.asarray(up, float)
    for i in range(len(c)): u = unit(u - t[i] * (u @ t[i])); n[i] = u
    return t, n, np.cross(t, n)
def tube(name, c, rad, m, up=(0, 0, 1), S=14, closed=False, sq=1.0, caps=True, **k):
    """rad: radius per point; sq: width factor across `up`."""
    c = np.asarray(c, float); t, n, b = frames(c, up)
    if closed: t = unit(np.roll(c, -1, 0) - np.roll(c, 1, 0)); n = np.tile(np.asarray(up, float), (len(c), 1)); n = unit(n - t * (n * t).sum(1)[:, None]); b = np.cross(t, n)
    a = np.linspace(0, 2 * math.pi, S, endpoint=False); rad = np.broadcast_to(rad, len(c)); sq = np.broadcast_to(sq, len(c)); rows = np.array([c[i] + np.outer(np.cos(a) * rad[i], n[i]) + np.outer(np.sin(a) * rad[i] * sq[i], b[i]) for i in range(len(c))])
    v, f = grid(rows, close_v=closed, cap0=caps and not closed, cap1=caps and not closed); return obj(name, v, f, m, **k)
def claw(name, base, d, bend, L, r, S=10, N=9, m='ivory', flat=.8):
    """A curved horn from base along d, bending towards `bend`."""
    d, b = unit(d), np.asarray(bend, float); b = unit(b - d * (b @ d)); u = np.linspace(0, 1, N); c = base + np.outer(u * L, d) + np.outer(u ** 2 * L * .38, b); rad = r * np.maximum(1 - u, .02) ** .72; return tube(name, c, rad, m, up=b, S=S, sq=flat)
def verts(o): v = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', v); return v.reshape(-1, 3).astype(float)
def norms(o): v = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('normal', v); return v.reshape(-1, 3).astype(float)
def setv(o, v): o.data.vertices.foreach_set('co', np.asarray(v, 'f4').ravel()); o.data.update()
def neigh(o):
    e = np.empty(len(o.data.edges) * 2, 'i4'); o.data.edges.foreach_get('vertices', e); return e.reshape(-1, 2)
def lap(v, e, it, k=.5, w=1.0, taubin=False):
    n = np.bincount(e.ravel(), minlength=len(v))[:, None]; w = np.broadcast_to(np.asarray(w, float).reshape(-1, 1) if np.ndim(w) else w, (len(v), 1))
    for i in range(it):
        for s in ((k, -k * 1.04) if taubin else (k,)):
            m = np.zeros_like(v); np.add.at(m, e[:, 0], v[e[:, 1]]); np.add.at(m, e[:, 1], v[e[:, 0]]); v = v + s * w * (m / n - v)
    return v
def cells(v, seeds, size, tip=None, k=8):
    """Scale relief 0..1 at the points v from seed points: domes with grooves; tip (per seed): direction in which a scale overlaps the next."""
    t = KDTree(len(seeds))
    for i, s in enumerate(seeds): t.insert(s, i)
    t.balance(); out = np.zeros(len(v)); idx = np.zeros(len(v), int)
    for i, p in enumerate(v):
        q = t.find_n(p, 2); a, b = q[0], q[1]; s = size[a[1]]; g = min(1, (b[2] - a[2]) / (.62 * s)); h = math.sqrt(max(0, 1 - (1 - g) ** 2.4))
        if tip is not None: h *= .72 + .38 * float(np.clip(np.dot(p - seeds[a[1]], tip[a[1]]) / s, -.7, .7) + .3)
        out[i] = h; idx[i] = a[1]
    return out, idx
def save(n): bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/{n}.blend'), compress=False)
