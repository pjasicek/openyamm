"""Shared by parts.py and head.py: opens the body and holds the loft helpers."""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/body.blend')); body = bpy.data.objects['Body']; sc = bpy.context.scene
J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}
BV = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
COL = {'leather': (.19, .075, .035), 'sole': (.05, .025, .015), 'linen': (.66, .62, .50), 'purple': (.085, .03, .30), 'white': (.74, .71, .63), 'brass': (.75, .5, .12), 'steel': (.45, .47, .50),
       'wood': (.13, .045, .025), 'ribbon': (.55, .012, .012), 'hair': (.045, .045, .052), 'skin': (.17, .29, .045), 'eye': (.8, .8, .74), 'lace': (.07, .03, .015), 'iris': (.16, .08, .015)}
def mat(n):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color = (*COL[n], 1); return m
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def obj(name, v, f, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, x)) for x in v], [], [tuple(map(int, x)) for x in f]); me.validate()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat(m))
    if LAST.get('g'): o['grid'] = LAST.pop('g')                 # low.py thins the same grid
    for p in me.polygons: p.use_smooth = smooth
    return o
LAST = {}
def grid(rows, close_u=True, close_v=False, cap0=False, cap1=False):
    """rows: (R, S, 3). Quads between rings; returns verts, faces. Normals point out when u runs counter-clockwise seen from the row direction's tip."""
    R, S = rows.shape[:2]; v = rows.reshape(-1, 3).tolist(); f = []; LAST['g'] = [R, S, int(close_u), int(close_v), int(cap0), int(cap1)]
    for r in range(R if close_v else R - 1):
        r2 = (r + 1) % R
        for s in range(S if close_u else S - 1):
            t = (s + 1) % S; f.append((r * S + s, r * S + t, r2 * S + t, r2 * S + s))
    if cap0: v.append(rows[0].mean(0)); c = len(v) - 1; f += [(c, (s + 1) % S, s) for s in range(S)]
    if cap1: v.append(rows[-1].mean(0)); c = len(v) - 1; k = (R - 1) * S; f += [(c, k + s, k + (s + 1) % S) for s in range(S)]
    return np.array(v), f
def fix(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def spline(pts, n):
    """Catmull-Rom through points."""
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[1:-1], axis=0), axis=1))]
    out = []
    for x in np.linspace(0, d[-1], n):
        i = min(np.searchsorted(d, x, 'right') - 1, len(d) - 2); t = (x - d[i]) / (d[i + 1] - d[i]); a, b, c, e = p[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return np.array(out)
def frames(c, up):
    t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.empty_like(t); u = np.asarray(up, float)
    for i in range(len(c)): u = u - t[i] * (u @ t[i]); u /= np.linalg.norm(u); n[i] = u
    return t, n, np.cross(t, n)
def noise(x, y, seed, k=5, lo=1.0, hi=3.0):
    g = np.random.default_rng(seed); o = 0
    for _ in range(k): a, b, p, w = g.uniform(lo, hi), g.uniform(-hi, hi), g.uniform(0, 6.28), g.uniform(.5, 1); o = o + w * np.sin(a * x + b * y + p)
    return o / k

def tube(name, c, rad, m, up=(0, 0, 1), S=14, closed=False, sq=1.0):
    c = np.asarray(c); t, n, b = frames(c, up)
    if closed:
        t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.tile(np.asarray(up, float), (len(c), 1)); n -= t * (n * t).sum(1)[:, None]; n /= np.linalg.norm(n, axis=1)[:, None]; b = np.cross(t, n)
    a = np.linspace(0, 2 * math.pi, S, endpoint=False); rad = np.broadcast_to(rad, len(c)); rows = np.array([c[i] + np.outer(np.cos(a) * rad[i], n[i]) + np.outer(np.sin(a) * rad[i] * sq, b[i]) for i in range(len(c))])
    v, f = grid(rows, close_v=closed, cap0=not closed, cap1=not closed); return fix(obj(name, v, f, m))

# ---- surfaces cut from the suit
def dense(name='Suit', keep=None, levels=2):
    """Vertices, triangles and normals of the even skin round the body, subdivided."""
    with bpy.data.libraries.load(str(P / 'work/suit.blend')) as (a, b): b.objects = [name]
    o = b.objects[0]; sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    if keep:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = levels; bpy.ops.object.modifier_apply(modifier='s'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    me = o.data; v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); bpy.data.objects.remove(o); return v, f, normals(v, f)
def normals(v, f):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.zeros_like(v)
    for k in range(3): np.add.at(n, f[:, k], fn)
    return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
def clip(v, f, s, *at):
    """Keep s > 0; the cut runs exactly along s = 0. Extra per-vertex arrays are interpolated."""
    s = np.where(np.abs(s) < 1e-7, 1e-7, s); V = [v]; At = [[a] for a in at]; new = {}; F = []; n0 = len(v); cnt = 0; ex = []; eat = [[] for _ in at]
    def cutp(a, b):
        nonlocal cnt
        k = (min(a, b), max(a, b))
        if k not in new:
            t = s[a] / (s[a] - s[b]); new[k] = n0 + cnt; cnt += 1; ex.append(v[a] + (v[b] - v[a]) * t)
            for q, x in zip(eat, at): q.append(x[a] + (x[b] - x[a]) * t)
        return new[k]
    pos = s > 0; np_ = pos[f].sum(1); F += f[np_ == 3].tolist()
    for t in f[(np_ == 1) | (np_ == 2)]:
        i = [k for k in range(3) if pos[t[k]] == (pos[t].sum() == 1)][0]; a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; p, q = cutp(a, b), cutp(a, c)
        F += [(a, p, q)] if pos[a] else [(p, b, c), (p, c, q)]
    v2 = np.vstack([v, np.array(ex).reshape(-1, 3)]); at2 = [np.concatenate([x, np.array(q)]) if len(q) else x for x, q in zip(at, eat)]; F = np.array(F); u, inv = np.unique(F, return_inverse=True); return (v2[u], inv.reshape(-1, 3), *[x[u] for x in at2])
def largest(v, f, *at):
    par = np.arange(len(v))
    def find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for a, b, c in f:
        r = find(a); par[find(b)] = r; par[find(c)] = r
    r = np.array([find(x) for x in range(len(v))]); w = np.bincount(r[f[:, 0]]).argmax(); f = f[r[f[:, 0]] == w]; u, inv = np.unique(f, return_inverse=True); return (v[u], inv.reshape(-1, 3), *[x[u] for x in at])
def loops(f):
    """Boundary loops, in the direction of the faces."""
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); s = {(a, b) for a, b in e.tolist()}; nx = {a: b for a, b in s if (b, a) not in s}; out = []
    while nx:
        a = next(iter(nx)); l = []
        while a in nx: l.append(a); a = nx.pop(a)
        out.append(l)
    return sorted(out, key=len, reverse=True)
def even(p, n_, closed=True):
    q = np.vstack([p, p[:1]]) if closed else p; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.linspace(0, d[-1], n_, endpoint=not closed); return np.c_[[np.interp(t, d, q[:, i]) for i in range(3)]].T
def smooth_loops(v, f, it=8):
    """Boundary points slide along their own line until it is even (no saw teeth from the triangles)."""
    v = v.copy()
    for l in loops(f):
        for _ in range(it): p = v[l]; v[l] = .5 * p + .25 * (np.roll(p, 1, 0) + np.roll(p, -1, 0))
    return v
def lap(v, f, it, lam=.5, fix=None):
    e = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1), axis=0); d = np.bincount(e.ravel(), minlength=len(v)); d = d[:, None] if v.ndim > 1 else d
    for _ in range(it):
        a = np.zeros_like(v); np.add.at(a, e[:, 0], v[e[:, 1]]); np.add.at(a, e[:, 1], v[e[:, 0]]); w = v + lam * (a / np.maximum(d, 1) - v); v = w if fix is None else np.where(fix[:, None] if v.ndim > 1 else fix, v, w)
    return v
def rimmed(v, f, n, thick=.004, lip=.012, deep=None):
    """Turns every open edge inwards: a rounded edge and a strip of lining, so that no paper edge shows."""
    V = [v]; F = [f]; c = len(v); bp = v
    for l in loops(f):
        l = np.array(l); m = len(l); p = v[l]; nn = n[l]; t = sum(np.roll(p, -q_, 0) - np.roll(p, q_, 0) for q_ in range(1, 7)); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-12; nn = sum(np.roll(nn, q_, 0) for q_ in range(-3, 4)); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12; inn = np.cross(nn, t)      # into the cloth
        r1 = p - nn * thick * .5 - inn * thick * .25; r2 = p - nn * thick + inn * thick * .3; r3 = p - nn * (deep(p) if callable(deep) else deep or thick * 1.05) + inn * lip; V += [r1, r2, r3]; ids = [l, np.arange(c, c + m), np.arange(c + m, c + 2 * m), np.arange(c + 2 * m, c + 3 * m)]; c += 3 * m
        for a, b in zip(ids[:-1], ids[1:]): a2, b2 = np.roll(a, -1), np.roll(b, -1); F += [np.c_[a2, a, b], np.c_[a2, b, b2]]
    return np.vstack(V), np.vstack(F)
def strip(name, path, nrm, width, m, thick=.002, prof=None, taper=None):
    """A flat band along a path with rounded edges; nrm: outward normal per point."""
    c = np.asarray(path); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nn = nrm - t * (nrm * t).sum(1)[:, None]; nn /= np.linalg.norm(nn, axis=1)[:, None]; b = np.cross(t, nn); w = np.broadcast_to(width, len(c)) * (1 if taper is None else taper); pr = prof or [(-1, -.6), (-1, .55), (-.82, 1), (0, 1.1), (.82, 1), (1, .55), (1, -.6)]
    rows = np.array([[c[i] + b[i] * x * w[i] / 2 + nn[i] * y * thick for x, y in pr] for i in range(len(c))]); vv, ff = grid(rows, close_u=True, cap0=True, cap1=True); return fix(obj(name, vv, ff, m))
def save(name, keep=('Body',)):
    for o in list(bpy.data.objects):
        if o.name in keep: bpy.data.objects.remove(o)
    print(name, {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/{name}.blend'))
