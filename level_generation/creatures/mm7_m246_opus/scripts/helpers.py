"""Shared by the modelling steps: opens the body and holds the loft helpers."""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/body.blend')); body = bpy.data.objects['Body']; sc = bpy.context.scene
J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}
BV = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
COL = {'skin': (.20, .34, .10), 'vest': (.05, .28, .32), 'navy': (.035, .05, .11), 'gold': (.62, .40, .08), 'golddark': (.24, .15, .04), 'leather': (.20, .08, .045), 'sole': (.05, .03, .02),
       'belt': (.13, .055, .025), 'cord': (.32, .12, .05), 'hair': (.22, .035, .02), 'beard': (.10, .03, .12), 'plume': (.55, .37, .13), 'eye': (.85, .62, .05), 'pupil': (.01, .01, .01), 'sclera': (.55, .47, .30), 'scab': (.055, .035, .02), 'tusk': (.75, .68, .50), 'steel': (.5, .5, .52)}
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

def surf(p, d, off=0.0, bv=None, reach=.5):
    """Point where the ray from p + d*reach back towards p meets the surface, pushed out by off, and the normal there."""
    p, d = np.asarray(p, float), np.asarray(d, float) / np.linalg.norm(d); h = (bv or BV).ray_cast(Vector(p + d * reach), Vector(-d), reach + .2)
    if h[0] is None: return p + d * .1, d
    n = np.array(h[1]); n = n if n @ d > 0 else -n; return np.array(h[0]) + n * off, n
def near(p, off=0.0, bv=None):
    h = (bv or BV).find_nearest(Vector(p)); n = np.array(h[1]); return np.array(h[0]) + n * off, n
def bvh_of(*os): 
    v, f = [], []
    for o in os: k = len(v); v += [x.co[:] for x in o.data.vertices]; f += [[k + i for i in q.vertices] for q in o.data.polygons]
    return BVHTree.FromPolygons(v, f)
def smooth_closed(c, keep):
    F = np.fft.rfft(np.asarray(c), axis=0); F[keep:] = 0; return np.fft.irfft(F, len(c), axis=0)
def evenly(c, n, closed=False):
    """n points at equal distances along a polyline."""
    c = np.asarray(c, float); q = np.vstack([c, c[:1]]) if closed else c; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    return np.stack([np.interp(np.linspace(0, s[-1], n, endpoint=not closed), s, q[:, i]) for i in range(3)], 1)
def band(name, c, nrm, m, w, th, closed=False, prof=None, sink=.0015):
    """A strap or trim along c lying on a surface with normals nrm: width w (scalar or per point), thickness th, rounded edges, open underneath."""
    c = np.asarray(c, float); nrm = np.asarray(nrm, float); t = (np.roll(c, -1, 0) - np.roll(c, 1, 0)) if closed else np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    n = nrm - t * (nrm * t).sum(1)[:, None]; n /= np.linalg.norm(n, axis=1)[:, None]; b = np.cross(t, n); w = np.broadcast_to(w, len(c)); prof = prof or [(-.5, 0), (-.5, .55), (-.44, .9), (-.36, 1), (-.12, 1), (.12, 1), (.36, 1), (.44, .9), (.5, .55), (.5, 0)]
    rows = np.array([[c[i] + b[i] * x * w[i] + n[i] * (y * th - (sink if y == 0 else 0)) for x, y in prof] for i in range(len(c))])
    v, f = grid(rows, close_u=False, close_v=closed); return fix_open(obj(name, v, f, m), nrm.mean(0) if not closed else None, c)
def fix_open(o, out=None, c=None):
    """Recalculated normals, then turned outwards: away from the given centre line's own surface side."""
    fix(o); me = o.data; me.update(); return o
SPIKES = []
def cone(name, base, d, r, L, m='gold', S=18, ring=True, bent=0.0, side=(0, 0, 1)):
    """A spike standing on base along d with a low collar at its foot."""
    d = np.asarray(d, float) / np.linalg.norm(d); x = np.cross(d, side); x /= np.linalg.norm(x); y = np.cross(d, x); a = np.linspace(0, 2 * math.pi, S, endpoint=False)
    pr = ([(-.004, 1.30), (.0025, 1.30), (.0045, 1.18), (.0045, 1.0)] if ring else [(-.004, 1.0)]) + [(L * .33, .70), (L * .68, .36), (L * .94, .09)]
    rows = np.array([np.asarray(base) + d * t + y * bent * (t / L) ** 2 * L + np.outer(np.cos(a) * r * k, x) + np.outer(np.sin(a) * r * k, y) for t, k in pr])
    v, f = grid(rows, cap0=True, cap1=True); v[-1] = np.asarray(base) + d * L + y * bent * L; SPIKES.append([*map(float, base), *map(float, d), float(r), float(L)]); return fix(obj(name, v, f, m))
def stud(name, p, n, r, h=.5, m='gold', S=12):
    n = np.asarray(n, float) / np.linalg.norm(n); x = np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(n, x); a = np.linspace(0, 2 * math.pi, S, endpoint=False)
    rows = np.array([np.asarray(p) + n * (r * h * math.sin(q) - (.002 if q == 0 else 0)) + np.outer(np.cos(a), x) * r * math.cos(q) + np.outer(np.sin(a), y) * r * math.cos(q) for q in (0, .35, .8, 1.25)]); v, f = grid(rows, cap0=True, cap1=True); return fix(obj(name, v, f, m))
def join(name, obs):
    """One object from several (keeps no grid)."""
    for x in bpy.data.objects: x.select_set(x in obs)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = obs[0]; o.name = name
    if 'grid' in o: del o['grid']
    if 'spikes' in name: o['spikes'] = [x for q in SPIKES for x in q]; SPIKES.clear()
    return o
def isocut(me, field, keep_positive=True):
    """Cut a mesh along field = 0 (one value per vertex) with a clean edge; the rest is removed. Returns the ordered boundary loops made by the cut."""
    bm = bmesh.new(); bm.from_mesh(me); lay = bm.verts.layers.float.new('fld'); bm.verts.ensure_lookup_table()
    for v in bm.verts: q = float(field[v.index]); v[lay] = q if abs(q) > 1e-6 else 1e-6
    new = set()
    for e in list(bm.edges):
        a, b = e.verts
        if a[lay] * b[lay] < 0:
            t = a[lay] / (a[lay] - b[lay]); t = min(max(t, .02), .98); _, v = bmesh.utils.edge_split(e, a, t); v[lay] = 0; new.add(v)
    for f in list(bm.faces):
        z = [v for v in f.verts if v in new]
        if len(z) == 2 and not any(e.verts[0] in new and e.verts[1] in new for e in f.edges): bmesh.utils.face_split(f, z[0], z[1])
    s = 1 if keep_positive else -1; bmesh.ops.delete(bm, geom=[f for f in bm.faces if sum(v[lay] for v in f.verts) * s < 0], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    loops = []; left = {e for e in bm.edges if e.is_boundary and e.verts[0] in new and e.verts[1] in new}
    while left:
        e = left.pop(); path = [e.verts[0], e.verts[1]]
        for end in (1, 0):
            while True:
                tip = path[-1] if end else path[0]; nx = next((x for x in tip.link_edges if x in left), None)
                if nx is None: break
                left.discard(nx); o_ = nx.other_vert(tip); path.append(o_) if end else path.insert(0, o_)
        loops.append(np.array([v.co[:] for v in path]))
    bm.verts.layers.float.remove(bm.verts.layers.float['fld']); bm.to_mesh(me); bm.free(); return sorted(loops, key=len, reverse=True)
def app(o, kind, **k):
    bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    m = o.modifiers.new('m', kind)
    for a, b in k.items(): setattr(m, a, b)
    bpy.ops.object.modifier_apply(modifier='m')
def arr(o): v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); return v.reshape(-1, 3)
def nrm(o): v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('normal', v); return v.reshape(-1, 3)
def setv(o, v): o.data.vertices.foreach_set('co', np.asarray(v, float).ravel()); o.data.update()
def relax(o, it, lam=.5, mask=None):
    v = arr(o); e = np.array(o.data.edge_keys); n = np.bincount(e.ravel(), minlength=len(v))[:, None]
    for _ in range(it):
        m = np.zeros_like(v); np.add.at(m, e[:, 0], v[e[:, 1]]); np.add.at(m, e[:, 1], v[e[:, 0]]); d = lam * (m / np.maximum(n, 1) - v); v += d if mask is None else d * mask[:, None]
    setv(o, v)
def axis(p, a, b): d = b - a; t = (p - a) @ d / (d @ d); return t, np.linalg.norm(p - (a + np.outer(t, d)), axis=1)
def save(name, *keep):
    """Keep only the named objects and write work/<name>.blend."""
    for x in list(bpy.data.objects):
        if x not in keep and keep: bpy.data.objects.remove(x, do_unlink=True)
    print(name.upper(), {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/{name}.blend'))

def gauss(a, sig):
    """Gaussian blur along each axis (numpy only: Blender has no scipy)."""
    a = np.asarray(a, float)
    for ax, s in enumerate(sig):
        if not s: continue
        r = int(4 * s + .5); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); b = np.pad(np.moveaxis(a, ax, 0), [(r, r)] + [(0, 0)] * (a.ndim - 1), mode='edge'); a = np.moveaxis(sum(k[i] * b[i:i + a.shape[ax]] for i in range(2 * r + 1)), 0, ax)
    return a
def hull2(q):
    """Convex hull of 2D points, counter-clockwise."""
    p = sorted(map(tuple, q)); out = []
    for seq in (p, p[::-1]):
        h = []
        for c in seq:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (c[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (c[0] - h[-2][0]) <= 0: h.pop()
            h.append(c)
        out += h[:-1]
    return np.array(out)
def dist_to(q, pts):
    q, pts = np.asarray(q), np.asarray(pts); return np.concatenate([np.sqrt(((q[i:i + 2000, None] - pts[None]) ** 2).sum(-1)).min(1) for i in range(0, len(q), 2000)])
def lock(name, c, wd, th, up, m, S=20, strands=0, seed=0, idx=None, grow=1.0):
    """A lock of hair: a flat tapered strand along c, width wd and thickness th per point, pointed at the end; idx: only these points (game mesh)."""
    c = np.asarray(c, float); t, n, b = frames(c, up); a = np.linspace(0, 2 * math.pi, S, endpoint=False) + (.3 if S > 8 else math.pi / S); g = np.random.default_rng(seed); p1, p2 = g.uniform(0, 6, 2); q = np.linspace(0, 1, len(c)); R = []
    for i in (range(len(c)) if idx is None else idx):
        r = 1 + (strands * ss(0, .12, q[i]) * (.62 * np.sin(7 * a + p1 + 1.6 * math.sin(q[i] * 5 + p2)) + .38 * np.sin(13 * a + p2 - 5 * q[i]))) if strands else 1.0; R.append(c[i] + np.outer(np.cos(a) * wd[i] * r * grow, b[i]) + np.outer(np.sin(a) * th[i] * r * grow, n[i]))
    v, f = grid(np.array(R), cap0=True, cap1=True); return fix(obj(name, v, f, m))
