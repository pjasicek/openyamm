"""Shared by the modelling scripts: opens the body and holds the loft helpers."""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/body.blend')); body = bpy.data.objects['Body']; sc = bpy.context.scene
J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}
BV = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
COL = {'coat': (.030, .095, .36), 'coatin': (.012, .03, .11), 'cape': (.21, .022, .028), 'capein': (.085, .010, .013), 'gold': (.62, .36, .085), 'golddark': (.20, .10, .02), 'leather': (.022, .020, .021), 'sole': (.010, .009, .009),
       'shirt': (.66, .64, .60), 'hair': (.050, .050, .053), 'skin': (.60, .50, .44), 'lip': (.36, .17, .16), 'nail': (.10, .08, .075), 'eye': (.74, .72, .66), 'iris': (.40, .40, .34), 'pupil': (.008, .006, .006), 'tooth': (.70, .64, .50), 'mouth': (.045, .008, .009), 'cloth': (.02, .02, .02)}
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

def take(f, names=None, skip=('Body',)):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if (names is None and n not in skip) or (names and n in names)]
    for o in b.objects: sc.collection.objects.link(o)
    return {o.name: o for o in b.objects}
def coords(o): v = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', v); return v.reshape(-1, 3).astype(float)
def setco(o, v): o.data.vertices.foreach_set('co', np.asarray(v, 'f4').ravel()); o.data.update()
def apply(o, kind, **k):
    bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    m = o.modifiers.new('m', kind)
    for a, b in k.items(): setattr(m, a, b)
    bpy.ops.object.modifier_apply(modifier='m')
def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); objs[0].name = name; return objs[0]
def save(name, keep): 
    for o in list(bpy.data.objects):
        if o.name not in keep: bpy.data.objects.remove(o)
    bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/{name}.blend')); dump(name)
def dump(name, names=None):
    """The same meshes as plain arrays (work/<name>.npz), for fast.py pictures and the rig without Blender."""
    D = {}
    for o in bpy.data.objects:
        if o.type != 'MESH' or (names is not None and o.name not in names): continue
        me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); f = np.empty(n * 3, 'i4'); me.loop_triangles.foreach_get('vertices', f); m = np.empty(n, 'i4'); me.loop_triangles.foreach_get('material_index', m); c = np.array([x.diffuse_color[:3] if x else (.5, .5, .5) for x in me.materials] or [(.5, .5, .5)]); D[o.name + '|v'] = coords(o); D[o.name + '|f'] = f.reshape(-1, 3); D[o.name + '|c'] = c[np.clip(m, 0, len(c) - 1)]
    np.savez(P / f'work/{name}.npz', **D)
