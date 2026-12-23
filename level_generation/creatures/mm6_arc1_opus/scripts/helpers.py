"""Shared by the modelling steps: opens the body and holds the loft, clip and offset helpers."""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/body.blend')); body = bpy.data.objects['Body']; sc = bpy.context.scene
J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}
BV = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
COL = {'leather': (.30, .13, .035), 'trim': (.12, .045, .015), 'boot': (.14, .030, .015), 'sole': (.03, .015, .01), 'sleeve': (.22, .36, .80), 'trousers': (.05, .10, .35), 'strap': (.13, .045, .02), 'brass': (.75, .5, .12),
       'choker': (.02, .05, .25), 'cord': (.05, .08, .28), 'skin': (.66, .40, .28), 'hair': (.38, .055, .015), 'eye': (.8, .8, .78), 'wood': (.30, .15, .06), 'feather': (.42, .34, .25), 'lip': (.55, .22, .18), 'iris': (.13, .17, .10), 'dark': (.02, .012, .01)}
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
def tail(name, start, path, width, tip, seed, thick=.0045, nrm=(0, -1, 0)):
    """A hanging strip with pleats running down from the knot, cut on the slant at the end."""
    c = spline(path, 64); t, n, b = frames(c, nrm); W = 28; x = np.linspace(-1, 1, W); rows = []
    for i, q in enumerate(np.linspace(0, 1, 64)):
        w = np.interp(q, *width); pl = np.interp(q, [0, .12, .5, 1], [.010, .011, .0085, .006]); z = pl * (np.sin(x * 5.2 + seed + 1.2 * q) + .45 * np.sin(x * 9.5 - seed + 2 * q)) * ss(0, .06, q)
        sl = tip * x * ss(.55, 1, q); p = c[i] + np.outer(x * w, b[i]) + np.outer(z, n[i]) + np.outer(sl, t[i]); e = np.sqrt(np.clip(1 - np.abs(x) ** 8, 0, 1)) * thick / 2 + .0004
        rows.append(np.vstack([p + np.outer(e, n[i]), (p - np.outer(e, n[i]))[::-1]]))
    v, f = grid(np.array(rows), cap0=True, cap1=True); return fix(obj(name, v, f, 'sash'))

# ---------------------------------------------------------------- garments cut from the even skin (suit.blend)
def suit(levels=1, name='suit'):
    with bpy.data.libraries.load(str(P / f'work/{name}.blend')) as (a, b): b.objects = ['Suit']
    o = b.objects[0]; sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    if levels: m = o.modifiers.new('s', 'SUBSURF'); m.levels = levels; bpy.ops.object.modifier_apply(modifier='s')
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); v = np.array([x.co[:] for x in bm.verts]); f = np.array([[x.index for x in q.verts] for q in bm.faces]); bm.free(); bpy.data.objects.remove(o); return v, f
def normals(v, f):
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); o = np.zeros_like(v)
    for i in range(3): np.add.at(o, f[:, i], n)
    return o / (np.linalg.norm(o, axis=1)[:, None] + 1e-12)
def clip(v, f, fld, *att):
    """Keeps the side where the field is positive; triangles are cut on the zero line. Attributes (per vertex) come along."""
    v = np.asarray(v); A = [np.asarray(x, float) for x in att]; pos = fld > 0; new = {}; V = list(v); T = [list(x) for x in A]; out = []
    fld = np.where(np.abs(fld) < 1e-6, -1e-6, fld)
    def cut(i, j):
        k = (min(i, j), max(i, j))
        if k not in new:
            t = fld[k[0]] / (fld[k[0]] - fld[k[1]]); t = min(max(t, .02), .98); new[k] = len(V); V.append(v[k[0]] * (1 - t) + v[k[1]] * t)
            for x, a in zip(T, A): x.append(a[k[0]] * (1 - t) + a[k[1]] * t)
        return new[k]
    for q in f:
        c = pos[q].sum()
        if c == 3: out.append(tuple(q))
        elif c:
            while not (pos[q[0]] and not pos[q[2]]): q = np.roll(q, 1)
            if c == 1: out.append((q[0], cut(q[0], q[1]), cut(q[0], q[2])))
            else: a, b = cut(q[1], q[2]), cut(q[0], q[2]); out += [(q[0], q[1], a), (q[0], a, b)]
    F = np.array(out); used = np.unique(F); m = np.full(len(V), -1); m[used] = np.arange(len(used)); return (np.array(V)[used], m[F], *[np.array(x)[used] for x in T])
def biggest(v, f, *att, seed=None):
    """The piece with most faces, or the one nearest to seed."""
    p = np.arange(len(v))
    def root(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for a, b, c in f:
        r = root(a)
        for x in (b, c): p[root(x)] = r
        r = root(a)
    lab = np.array([root(i) for i in range(len(v))]); l = np.bincount(lab[f[:, 0]]).argmax() if seed is None else lab[np.linalg.norm(v - np.asarray(seed), axis=1).argmin()]
    f = f[lab[f[:, 0]] == l]; u = np.unique(f); m = np.full(len(v), -1); m[u] = np.arange(len(u)); return (v[u], m[f], *[np.asarray(x)[u] for x in att])
def loops(f):
    """Boundary loops, walked with the surface on the left."""
    E = set()
    for a, b, c in f: E |= {(a, b), (b, c), (c, a)}
    nx = {a: b for a, b in E if (b, a) not in E}; out = []; left = set(nx)
    while left:
        l = [left.pop()]
        while nx[l[-1]] in left: l.append(nx[l[-1]]); left.discard(l[-1])
        out.append(l)
    return sorted(out, key=len, reverse=True)
def smooth(v, f, it, lam=.5, fix_=None):
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); n = np.bincount(e.ravel(), minlength=len(v)); v = v.copy(); free = np.ones(len(v), bool)
    if fix_ is not None: free[fix_] = False
    for _ in range(it):
        a = np.zeros_like(v); np.add.at(a, e[:, 0], v[e[:, 1]]); np.add.at(a, e[:, 1], v[e[:, 0]]); d = a / np.maximum(n, 1).reshape(-1, *[1] * (v.ndim - 1)) - v; v[free] += lam * d[free]
    return v
def edge_dist(v, f):
    """Distance to the cut edge."""
    from mathutils.kdtree import KDTree
    b = [i for l in loops(f) for i in l]; k = KDTree(len(b))
    for i, x in enumerate(b): k.insert(v[x], i)
    k.balance(); return np.array([k.find(x)[2] for x in v])
def hem(v, f, n, depth, back=.0045, bead=.0012, wide=.004):
    """Closes the space between a garment and the body along every cut edge: a rounded rim, then a strip that runs back under the garment into the body. depth: how far the outer surface lies above the body (per vertex or number)."""
    V = [v]; F = [f]; base = len(v); depth = np.broadcast_to(depth, len(v))
    for l in loops(f):
        l = np.array(l); p = v[l]; m = len(l); q = p.copy(); nn = n[l].copy()
        for _ in range(4): nn = (np.roll(nn, 1, 0) + 2 * nn + np.roll(nn, -1, 0)) / 4
        nn /= np.linalg.norm(nn, axis=1)[:, None]; t = np.roll(p, -2, 0) - np.roll(p, 2, 0); t /= np.linalg.norm(t, axis=1)[:, None]; o = np.cross(t, nn); o /= np.linalg.norm(o, axis=1)[:, None]; d = depth[l][:, None]
        rows = [p + o * bead * .8 - nn * .0012, p + o * bead - nn * np.minimum(.0030, d * .5), p - nn * np.minimum(.0050, d * .8), p - o * wide - nn * (d + back)]; pv = l
        for r in rows:
            V.append(r); c = base + np.arange(m); base += m; a, b = pv, np.roll(pv, -1); a2, b2 = c, np.roll(c, -1); F += [np.c_[a, a2, b], np.c_[b, a2, b2]]; pv = c
    return np.concatenate(V), np.concatenate(F)
def mesh(name, v, f, m, mats=None):
    LAST.pop('g', None); o = obj(name, v, f, m)
    return o
