"""Shared helpers: exec'd by the modelling scripts after `import` of nothing. Opens the file named in OPEN (default work/body.blend)."""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work' / globals().get('OPEN', 'body.blend'))); sc = bpy.context.scene; body = bpy.data.objects.get('Body')
J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}
COL = {'skin': (.60, .34, .22), 'hair': (.075, .045, .03), 'vest': (.05, .22, .05), 'trousers': (.19, .17, .17), 'cord': (.20, .11, .05), 'leather': (.23, .16, .09), 'sole': (.05, .035, .025), 'eye': (.8, .8, .78)}
def mat(n):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color = (*COL[n], 1); return m
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def gau(x, s): return np.exp(-(np.asarray(x) / s) ** 2)
def only(o):
    bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
def app(o, kind, **k):
    only(o); m = o.modifiers.new('m', kind)
    for a, b in k.items(): setattr(m, a, b)
    bpy.ops.object.modifier_apply(modifier='m')
def obj(name, v, f, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, x)) for x in v], [], [tuple(map(int, x)) for x in f]); me.validate()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(mat(m))
    for p in me.polygons: p.use_smooth = smooth
    return o
def vco(me): a = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def vno(me): a = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('normal', a); return a.reshape(-1, 3)
def setco(me, v): me.vertices.foreach_set('co', np.asarray(v, 'f4').ravel()); me.update()
def tree(o): return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
def grid(rows, close_u=True, close_v=False, cap0=False, cap1=False):
    R, S = rows.shape[:2]; v = rows.reshape(-1, 3).tolist(); f = []
    for r in range(R if close_v else R - 1):
        r2 = (r + 1) % R
        for s in range(S if close_u else S - 1): t = (s + 1) % S; f.append((r * S + s, r * S + t, r2 * S + t, r2 * S + s))
    if cap0: v.append(rows[0].mean(0)); c = len(v) - 1; f += [(c, (s + 1) % S, s) for s in range(S)]
    if cap1: v.append(rows[-1].mean(0)); c = len(v) - 1; k = (R - 1) * S; f += [(c, k + s, k + (s + 1) % S) for s in range(S)]
    return np.array(v), f
def fix(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def spline(pts, n):
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[1:-1], axis=0), axis=1))]; out = []
    for x in np.linspace(0, d[-1], n):
        i = min(np.searchsorted(d, x, 'right') - 1, len(d) - 2); t = (x - d[i]) / (d[i + 1] - d[i]); a, b, c, e = p[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return np.array(out)
def frames(c, up):
    t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.empty_like(t); u = np.asarray(up, float)
    for i in range(len(c)): u = u - t[i] * (u @ t[i]); u /= np.linalg.norm(u); n[i] = u
    return t, n, np.cross(t, n)
def tube(name, c, rad, m, up=(0, 0, 1), S=14, closed=False, sq=1.0, twist=0.0, rib=0.0, ribs=3):
    """A round strip along c. rib/ribs/twist: strands of a cord winding round it."""
    c = np.asarray(c); n_ = len(c)
    if closed: t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.tile(np.asarray(up, float), (n_, 1)); n -= t * (n * t).sum(1)[:, None]; n /= np.linalg.norm(n, axis=1)[:, None]; b = np.cross(t, n)
    else: t, n, b = frames(c, up)
    a = np.linspace(0, 2 * math.pi, S, endpoint=False); rad = np.broadcast_to(rad, n_); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    rows = np.array([c[i] + np.outer(np.cos(a) * rad[i] * (1 + rib * np.abs(np.sin(ribs * a / 2 + twist * L[i]))), n[i]) + np.outer(np.sin(a) * rad[i] * sq * (1 + rib * np.abs(np.sin(ribs * a / 2 + twist * L[i]))), b[i]) for i in range(n_)])
    v, f = grid(rows, close_v=closed, cap0=not closed, cap1=not closed); return fix(obj(name, v, f, m))
def nbrs(me):
    e = np.array(me.edge_keys); n = len(me.vertices); return e, np.bincount(e.ravel(), minlength=n)[:, None]
def relax(v, e, cnt, it, lam=.5, keep=None):
    v = v.copy()
    for _ in range(it):
        a = np.zeros_like(v); np.add.at(a, e[:, 0], v[e[:, 1]]); np.add.at(a, e[:, 1], v[e[:, 0]]); d = lam * (a / np.maximum(cnt, 1) - v)
        if keep is not None: d[keep] = 0
        v += d
    return v
def boundary(me):
    c = {}; b = np.zeros(len(me.vertices), bool)
    for p in me.polygons:
        for e in p.edge_keys: c[e] = c.get(e, 0) + 1
    for e, k in c.items():
        if k == 1: b[list(e)] = True
    return b
def isocut(me, s):
    """Keep s > 0; edges that cross zero are split at the crossing, so the cut follows the function exactly. s: per vertex."""
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); lay = bm.verts.layers.float.new('s'); bm.verts.ensure_lookup_table()
    s = np.where(np.abs(s) < 2e-4, 2e-4, s)
    for v in bm.verts: v[lay] = float(s[v.index])
    for e in [e for e in bm.edges if e.verts[0][lay] * e.verts[1][lay] < 0]:
        a, b = e.verts; t = a[lay] / (a[lay] - b[lay]); _, v = bmesh.utils.edge_split(e, a, t); v[lay] = 0
    new = [v for v in bm.verts if v[lay] == 0]
    for f in list(bm.faces):
        z = [v for v in f.verts if v[lay] == 0]
        if len(z) == 2 and not any(z[1] in e.verts for e in z[0].link_edges if e in f.edges): bmesh.utils.face_split(f, z[0], z[1])
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if min(v[lay] for v in f.verts) < 0], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.layers.float.remove(lay); bm.to_mesh(me); bm.free(); me.update()
def zig(u, seed, step, amp, lo=.6):
    """Ragged edge: straight-sided irregular teeth along u (metres)."""
    g = np.random.default_rng(seed); k = [-.5]
    while k[-1] < 3: k.append(k[-1] + step * g.uniform(.6, 1.45))
    a = np.array([(1 if i % 2 else -1) * g.uniform(lo, 1) for i in range(len(k))]) * amp; return np.interp(u, k, a)
def fray(u, seed, small=.005, big=.016, bite=.6):
    """Torn edge along u (metres): nibbles, a few deep skewed teeth and straight runs, never a regular zigzag. + and - are bites and tongues."""
    g = np.random.default_rng(seed); x, y = [-.6], [0.]
    while x[-1] < 3:
        r = g.random(); s = 1 if g.random() < bite else -1
        if r < .42: w, d = g.uniform(.011, .019), small * g.uniform(.7, 1.4)
        elif r < .74: w, d = g.uniform(.020, .044), big * g.uniform(.5, 1.1)
        else: x.append(x[-1] + g.uniform(.018, .055)); y.append(g.uniform(-.5, .5) * small); continue
        x0 = x[-1]; x += [x0 + w * g.uniform(.2, .8), x0 + w]; y += [y[-1] + s * d, g.uniform(-.5, .5) * small]
    return np.interp(u, x, y)
def star(phi, seed, n, r0, r1):
    g = np.random.default_rng(seed); a = np.sort((np.arange(2 * n) + g.uniform(-.3, .3, 2 * n)) / (2 * n) * 2 * math.pi); r = np.where(np.arange(2 * n) % 2, r0, r1) * g.uniform(.8, 1.2, 2 * n)
    return np.interp(np.mod(phi, 2 * math.pi), np.r_[a - 2 * math.pi, a, a + 2 * math.pi], np.r_[r, r, r])
