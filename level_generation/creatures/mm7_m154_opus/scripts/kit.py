"""Shared by the modelling steps. Every part is a cage: a light mesh whose vertices are the game mesh. The detailed surface is its subdivision with finer shapes pushed in;
the subdivision keeps the cage's vertices first, so game mesh and detailed surface always lie on each other. part() makes both: '<Name>' and '<Name>.low'."""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1] if '__file__' in globals() else None
J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}
COL = {'tunic': (.02, .22, .10), 'hem': (.20, .16, .12), 'gold': (.60, .38, .10), 'dark': (.045, .045, .055), 'horn': (.72, .66, .52), 'mail': (.24, .25, .27), 'suede': (.22, .13, .02), 'sole': (.045, .024, .012), 'belt': (.20, .10, .035), 'fur': (.17, .055, .012),
       'linen': (.42, .42, .44), 'brow': (.022, .010, .006), 'lip': (.30, .085, .055), 'skin': (.24, .075, .032), 'eye': (.8, .8, .78), 'iris': (.05, .02, .01), 'pupil': (.004, .004, .004), 'fletch': (.75, .76, .85), 'nock': (.10, .22, .02), 'shaft': (.24, .12, .04), 'pearl': (.70, .68, .62), 'string': (.6, .57, .5), 'wood': (.14, .10, .06), 'riser': (.22, .035, .02)}
def mat(n):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color = (*COL[n], 1); return m
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def start():
    bpy.ops.wm.read_factory_settings(use_empty=True); [mat(n) for n in COL]
def load(f, names=None):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if names is None or n in names]
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
    for o in b.objects:                                    # one material per name
        for s in o.material_slots:
            if s.material and s.material.name[:-4] in COL and s.material.name[-4] == '.': s.material = mat(s.material.name[:-4])
    return {o.name: o for o in b.objects}
def save(f): bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/{f}.blend'))
def body_trees():
    """The skin without the arms, each arm, all of it."""
    o = load('body', ['Body'])['Body']; me = o.data; gn = {g.index: g.name for g in o.vertex_groups}; co = np.array([v.co[:] for v in me.vertices]); lab = []
    for v in me.vertices: q = max(((g.weight, gn[g.group]) for g in v.groups if gn[g.group] in J), default=(0, '')); lab.append(q[1])
    ARM = ('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'); a = np.array([l.startswith(ARM) for l in lab]); pol = [p.vertices[:] for p in me.polygons]; side = co[:, 0] > 0
    T = lambda f: BVHTree.FromPolygons(co.tolist(), [p for p in pol if f(p)])
    out = dict(all=T(lambda p: True), torso=T(lambda p: not a[list(p)].all()), L=T(lambda p: a[list(p)].any() and side[p[0]]), R=T(lambda p: a[list(p)].any() and not side[p[0]])); out['co'], out['pol'], out['lab'] = co, pol, lab; bpy.data.objects.remove(o); return out
def cast(t, o, d, far=.4, miss=None):
    """Last skin met going outwards from o along d."""
    d = Vector(d).normalized(); h = t.ray_cast(Vector(o) + d * far, -d, far); return np.array(h[0]) if h[0] else (np.array(o) + np.array(d) * miss if miss is not None else None)
def spline(pts, n):
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[1:-1], axis=0), axis=1))]; out = []
    for x in (np.linspace(0, d[-1], n) if np.isscalar(n) else np.asarray(n) * d[-1]):
        i = min(max(np.searchsorted(d, x, 'right') - 1, 0), len(d) - 2); t = (x - d[i]) / (d[i + 1] - d[i]); a, b, c, e = p[i:i + 4]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return np.array(out)
def quads(R, S, closed=True, base=0, flip=False):
    f = [(base + r * S + s, base + r * S + (s + 1) % S, base + (r + 1) * S + (s + 1) % S, base + (r + 1) * S + s) for r in range(R - 1) for s in range(S if closed else S - 1)]; return [q[::-1] for q in f] if flip else f
class Cage:
    """Collects vertices and faces with a material name each; edges can be creased (stay sharp in the subdivision)."""
    def __init__(s): s.v, s.f, s.m, s.cr = [], [], [], {}
    def add(s, pts): b = len(s.v); s.v += [np.asarray(p, float) for p in np.reshape(pts, (-1, 3))]; return b
    def face(s, fs, m): s.f += [tuple(int(i) for i in q) for q in fs]; s.m += [m] * len(fs)
    def grid(s, rows, m, closed=True, flip=False, mats=None):
        """rows (R, S, 3); mats: one material per row strip. Returns the index array."""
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
def mesh(name, v, f, ms, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, x)) for x in v], [], f); names = list(dict.fromkeys(ms)); [me.materials.append(mat(n)) for n in names]
    for p, m in zip(me.polygons, ms): p.material_index = names.index(m); p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def arr(o): a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def put(o, v): o.data.vertices.foreach_set('co', np.asarray(v, 'f4').ravel()); o.data.update()
def outward(o, ref=None):
    """Turns the faces so that the volume is positive (closed parts) or away from ref."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    if ref is None:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); vol = sum(f.calc_center_median().dot(f.normal) * f.calc_area() for f in bm.faces)
        c = sum((v.co for v in bm.verts), Vector()) / len(bm.verts); vol = sum((f.calc_center_median() - c).dot(f.normal) * f.calc_area() for f in bm.faces)
    else: vol = sum((f.calc_center_median() - Vector(ref)).dot(f.normal) * f.calc_area() for f in bm.faces)
    if vol < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
def part(name, c, levels=2, detail=None, settle=True):
    """Both meshes of a cage. detail(v, n, object): finer shape on the subdivided surface; the cage's own vertices follow it."""
    o = mesh(name, c.v, c.f, c.m); me = o.data; n0 = len(me.vertices)
    if c.cr:
        at = me.attributes.new('crease_edge', 'FLOAT', 'EDGE'); 
        for e in me.edges: at.data[e.index].value = c.cr.get((min(e.vertices), max(e.vertices)), 0.)
    if levels:
        bpy.context.view_layer.objects.active = o; m = o.modifiers.new('s', 'SUBSURF'); m.levels = levels; m.render_levels = levels; m.boundary_smooth = 'PRESERVE_CORNERS'; bpy.ops.object.modifier_apply(modifier='s')
    if detail:
        n = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('normal', n); put(o, detail(arr(o), n.reshape(-1, 3), o))
    l = mesh(name + '.low', arr(o)[:n0], c.f, c.m); print(name, 'game', sum(len(f) - 2 for f in c.f), 'detail', len(o.data.polygons)); return o, l
def split_at(o, fld, inside, m):
    """Cuts the detailed surface along fld(points) = 0 and gives the positive side a material: a clean border."""
    bm = bmesh.new(); bm.from_mesh(o.data); vs = list(bm.verts); F = dict(zip(vs, fld(np.array([v.co[:] for v in vs])))); 
    for e in list(bm.edges):
        a, b = e.verts
        if F[a] * F[b] < 0: t = F[a] / (F[a] - F[b]); _, v = bmesh.utils.edge_split(e, a, min(max(t, .01), .99)); F[v] = 0.
    bmesh.ops.connect_verts(bm, verts=[v for v in bm.verts if F[v] == 0.])
    names = [x.name for x in o.data.materials]; 
    if m not in names: o.data.materials.append(mat(m)); names.append(m)
    k = names.index(m); fs = list(bm.faces); w = fld(np.array([f.calc_center_median()[:] for f in fs])); ok = inside(np.array([f.calc_center_median()[:] for f in fs])) if inside else np.ones(len(fs), bool)
    for f, x, y in zip(fs, w, ok):
        if x > 0 and y: f.material_index = k
    bm.to_mesh(o.data); bm.free()
def frame(t, up): t = unit(t); n = unit(np.asarray(up, float) - t * (np.asarray(up, float) @ t)); return t, n, np.cross(t, n)
def noise(x, y, seed, k=5, lo=1.0, hi=3.0):
    g = np.random.default_rng(seed); o = 0
    for _ in range(k): a, b, p, w = g.uniform(lo, hi), g.uniform(-hi, hi), g.uniform(0, 6.28), g.uniform(.5, 1); o = o + w * np.sin(a * x + b * y + p)
    return o / k

# ---------------- the coif's shape, also the limit for the skin under it
COIF = np.array([(1.540, .0850, .0770), (1.505, .0865, .0785), (1.478, .0875, .0795), (1.452, .0885, .0800), (1.428, .0900, .0795), (1.407, .0915, .0780), (1.388, .0920, .0750), (1.370, .0905, .0710), (1.348, .0850, .0640)])      # height, half width at the ears, depth behind the ears' line
EY = [-.0600, -.0630, -.0665, -.0695, -.0700, -.0685, -.0660]; CY = -.015; ZE = [1.348, 1.370, 1.388, 1.407, 1.430, 1.480, 1.540]
def coif_edge(z): return np.array([np.interp(z, ZE, [.0520, .0500, .0500, .0540, .0585, .0660, .0635]), np.interp(z, ZE, EY)])      # its border beside the face: x, y
def coif_x(y, z):
    wx, wb = np.interp(z, COIF[::-1, 0], COIF[::-1, 1]), np.interp(z, COIF[::-1, 0], COIF[::-1, 2]); e = coif_edge(z); h = np.clip((CY - y) / (CY - e[1]), 0, 1); return np.where(y > CY, wx * np.sqrt(np.clip(1 - ((y - CY) / wb) ** 2, 0, 1)), wx + (e[0] - wx) * h ** 1.7), wb
def under_coif(v, gap=.0045):
    """Ears and skull stay inside the mail; in front of its border the limit fades."""
    v = v.copy(); z = np.clip(v[:, 2], 1.35, 1.56); lim, wb = coif_x(v[:, 1], z); r = np.hypot(v[:, 0] / np.interp(z, COIF[::-1, 0], COIF[::-1, 1]), np.maximum(v[:, 1] - CY, 0) / wb); back = v[:, 1] > CY; k = np.where(back & (r > .93), .93 / np.maximum(r, 1e-6), 1.); w = ss(1.350, 1.368, v[:, 2]) * ss(1.60, 1.55, v[:, 2])
    e = coif_edge(z); fw = ss(-.004, .010, v[:, 1] - e[1]); x2 = np.sign(v[:, 0]) * np.minimum(np.abs(v[:, 0]), lim - gap); nx = np.where(back, v[:, 0] * k, v[:, 0] + (x2 - v[:, 0]) * fw); ny = np.where(back, CY + (v[:, 1] - CY) * k, v[:, 1]); v[:, 0] += (nx - v[:, 0]) * w; v[:, 1] += (ny - v[:, 1]) * w; return v
FACE_W = np.array([(1.580, .0480), (1.555, .0560), (1.530, .0610), (1.510, .0630), (1.490, .0640), (1.470, .0650), (1.455, .0620), (1.440, .0575), (1.428, .0555), (1.418, .0545), (1.408, .0520), (1.398, .0460), (1.388, .0370)])      # half width of the face in front of the ears, from the masters: widest at the cheekbones, drawn in to a square jaw
def narrow_face(v):
    """The fitted base face is as broad at the cheeks as the skull (78 mm); the outer parts go in to FACE_W, eyes, nose and mouth stay."""
    v = v.copy(); z = v[:, 2]; ax = np.abs(v[:, 0]); f = (v[:, 1] < -.058) & (v[:, 1] > -.105) & (z > 1.385) & (z < 1.585); zz = np.arange(1.385, 1.590, .005); wc = np.array([max(ax[f & (np.abs(z - q) < .006)], default=0.) if (f & (np.abs(z - q) < .006)).any() else 0. for q in zz]); wc = (np.roll(wc, 1) + 2 * wc + np.roll(wc, -1)) / 4; wc[0], wc[-1] = wc[1], wc[-2]
    Wc = np.interp(z, zz, wc); Wt = np.interp(z, FACE_W[::-1, 0], FACE_W[::-1, 1]); d = np.maximum(Wc - Wt, 0) * ss(1.383, 1.398, z) * ss(1.60, 1.57, z) * ss(-.022, -.050, v[:, 1]); q = ax - d * ss(.024, np.maximum(Wc, .03), ax); print('face: outer parts in, mm', (1000 * (wc - np.interp(zz, FACE_W[::-1, 0], FACE_W[::-1, 1]))).round(0).tolist()); v[:, 0] = np.sign(v[:, 0]) * q; return v
