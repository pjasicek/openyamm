"""Step 2a: the game mesh. Each part of high.blend is thinned (sheets by their own rows, the rest by quadric collapse), what
other parts always hide is removed. Writes work/low.blend: one object per part, material names kept, triangulated."""
import bpy, bmesh, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); sc = bpy.context.scene
bpy.data.objects.remove(bpy.data.objects['Skin']); bpy.data.objects['SkinPlain'].name = 'Skin'
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
def bvh(n):
    o = O[n]; return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
B = {n: bvh(n) for n in ('Shirt', 'Trousers', 'Scarf', 'Sash', 'Boot.L_cuff', 'Boot.R_cuff', 'Cuff.R', 'Collar')}
def cut(o, drop):
    bm = bmesh.new(); bm.from_mesh(o.data); f = [f for f in bm.faces if drop(f.calc_center_median(), f.normal)]; bmesh.ops.delete(bm, geom=f, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def under(names, c, n, lim):
    """Covered from outside: a ray along the normal meets one of the covers within lim."""
    return any(B[x].ray_cast(c + n * .0005, n, lim)[0] is not None for x in names)
def rim_dist(name):
    bm = bmesh.new(); bm.from_mesh(O[name].data); e = [e for e in bm.edges if e.is_boundary]; p = np.array([((a.co + b.co) / 2)[:] for a, b in (x.verts for x in e)]); bm.free(); return p
# --- hidden surface
sz = np.array([v.co.z for v in O['Sash'].data.vertices]); smid = (sz.min() + sz.max()) / 2
cut(O['Shirt'], lambda c, n: c.z < smid - .005 and abs(c.x) < .26); cut(O['Trousers'], lambda c, n: c.z > smid + .02)
rim = rim_dist('Shirt'); neck = rim[(rim[:, 2] > 1.25) & (np.abs(rim[:, 0]) < .2)]
scz = np.array([v.co[:] for v in O['Scarf'].data.vertices])
cut(O['Skin'], lambda c, n: (c.z > 1.60 and under(['Scarf'], c, n, .05) and min((scz[::7] - np.array(c))[:, 2] + 9 * (np.linalg.norm((scz[::7] - np.array(c))[:, :2], axis=1) > .03)) < -.012)
    or (c.z < 1.52 and under(['Shirt'], c, n, .06) and np.linalg.norm(neck - np.array(c), axis=1).min() > .035))
def unseen(name, rays=48):                                 # mouth cavity, nostrils, lid folds: no ray gets out
    o = O[name]; t = bvh(name); g = np.arange(rays) + .5; ph = np.arccos(1 - 2 * g / rays); th = math.pi * (1 + 5 ** .5) * g; D_ = [Vector(x) for x in np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]]
    def hid(c, n):
        k = 0
        for d in D_:
            if d.dot(n) > .1 and t.ray_cast(c + n * 2e-4, d, .25)[0] is None:
                k += 1
                if k > 1: return False
        return True
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); H = {f.index for f in bm.faces if hid(f.calc_center_median(), f.normal)}; drop = []
    while H:                                               # whole cavities only, single faces in a fold stay
        st = [H.pop()]; comp = []
        while st:
            i = st.pop(); comp.append(i)
            for e in bm.faces[i].edges:
                for q in e.link_faces:
                    if q.index in H: H.discard(q.index); st.append(q.index)
        if len(comp) > 150: drop += comp
    print('cavity faces', len(drop)); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
unseen('Skin')
w = np.array([v.co[:] for v in O['Cuff.R'].data.vertices]).mean(0)
hc = np.array([v.co[:] for v in O['Hand'].data.vertices]).mean(0); ax = (hc - w) / np.linalg.norm(hc - w); cut(O['Hand'], lambda c, n: (np.array(c) - w) @ ax < -.022)
for s in 'LR':
    z = np.array([v.co.z for v in O[f'Boot.{s}_cuff'].data.vertices]); cut(O[f'Boot.{s}'], lambda c, n, z=z: c.z > z.min() + .05)
k = 1
cut(O['Trousers'], lambda c, n: c.z < min(v.co.z for v in O['Boot.L_cuff'].data.vertices) + .035)
# --- thinning
def rows(name, R2, S2, power=None):
    o = O[name]; R, S, cu, cv, c0, c1 = o['grid']; v = np.array([x.co[:] for x in o.data.vertices])[:R * S].reshape(R, S, 3)
    ri = np.unique(np.linspace(0, R if cv else R - 1, R2 + (1 if cv else 0)).round().astype(int)); ri = ri[ri < R]
    # columns where the outline of the section bends most, so that pleats and hems keep their form
    if S2 >= S: si = np.arange(S)
    else:
        d = np.linalg.norm(np.roll(v, -1, 1) - v, axis=2).mean(0); t = np.roll(v, -1, 1) - v; t /= np.linalg.norm(t, axis=2)[..., None] + 1e-12; b = np.linalg.norm(t - np.roll(t, 1, 1), axis=2).mean(0)
        w_ = b / b.sum() * .6 + d / d.sum() * .4; cw = np.cumsum(w_) - w_[0]; si = np.unique([np.argmin(abs(cw - q)) for q in np.arange(S2) / S2 * cw[-1] * (1 if cu else S2 / (S2 - 1))])
    q = v[ri][:, si]; R, S = q.shape[:2]; vv = q.reshape(-1, 3).tolist(); f = []
    for r in range(R if cv else R - 1):
        for s in range(S if cu else S - 1): a, b_, c, e = r * S + s, r * S + (s + 1) % S, (r + 1) % R * S + (s + 1) % S, (r + 1) % R * S + s; f.append((a, b_, c, e))
    if c0: f.append(tuple(range(S))[::-1])
    if c1: f.append(tuple((R - 1) * S + s for s in range(S)))
    me = bpy.data.meshes.new(name + '_low'); me.from_pydata(vv, [], f); m = o.data.materials[0]; me.materials.append(m); o.data = me
FAC = float(dict(x.split('=') for x in sys.argv[sys.argv.index('--') + 1:] if '=' in x).get('fac', .0003))
def collapse(name, n, dens=None):
    o = O[name]; bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); have = len(bm.faces); bm.free()
    if have <= n: return
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True
    if dens:
        g = o.vertex_groups.new(name='dens')
        for v in o.data.vertices: g.add([v.index], float(np.clip(1 - dens(v.co), 0, 1)), 'REPLACE')
        m.vertex_group = 'dens'; m.vertex_group_factor = FAC; m.invert_vertex_group = False
    bpy.ops.object.modifier_apply(modifier='d')
    if dens: o.vertex_groups.clear()
eye = np.array([v.co[:] for v in O['Eye.L'].data.vertices]).mean(0)
def face_d(c):                                             # more triangles at the open eye, nose and mouth, few on the chest
    c = np.array(c); d = .25 + .6 * (c[2] > 1.53) * (c[1] < -.08) + .6 * math.exp(-(np.linalg.norm(c - eye) / .022) ** 2); return d if c[2] > 1.50 else .1
collapse('Skin', 2300, face_d); collapse('Hand', 680)
joint = lambda z0, w_: None
collapse('Shirt', 2050, lambda c: .35 + .5 * math.exp(-((abs(c.x) - .382) / .06) ** 2) + .35 * math.exp(-((abs(c.x) - .21) / .06) ** 2))
collapse('Trousers', 1200, lambda c: .3 + .55 * math.exp(-((c.z - .53) / .07) ** 2) + .3 * math.exp(-((c.z - .93) / .08) ** 2))
rows('Collar', 19, 11); collapse('Scarf', 520); collapse('Scarf_knot', 120); collapse('Knot', 140); collapse('Patch', 110)
for s in 'LR':
    collapse(f'Moustache.{s}', 110); rows(f'Earring.{s}', 12, 5); collapse(f'Boot.{s}', 470, lambda c: .3 + .5 * (c.z < .16)); collapse(f'Boot.{s}_cuff', 170); collapse(f'Boot.{s}_ball', 24); collapse(f'Boot.{s}_heel', 24); collapse(f'Boot.{s}_sole', 90)
    collapse(f'Cuff.{s}', 230); collapse(f'Scarf_tail.{s}', 130)
collapse('Tail_long', 260); collapse('Tail_short', 170); collapse('Sash', 340); collapse('Belt', 120); collapse('Buckle', 80); collapse('Buckle_pin', 12); collapse('Hook', 190); collapse('Hook_cup', 210)
collapse('Strap_up', 64); collapse('Strap_side', 90)
cut(O['Eye.L'], lambda c, n: n.y > -.25); collapse('Eye.L', 60)
def unfold(name):                                          # triangles that the thinning turned over in a cloth fold: relax them
    me = O[name].data; n_ = 0
    for it in range(12):
        bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bad = set()
        for f in bm.faces:
            m = Vector((0, 0, 0))
            for v in f.verts:
                for q in v.link_faces:
                    if q is not f: m += q.normal * q.calc_area()
            if m.length and f.normal.dot(m.normalized()) < .15: bad |= {v for v in f.verts if not v.is_boundary}
        if it == 0: n_ = len(bad)
        for v in bad: v.co = v.co * .4 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .6
        left = len(bad); bm.to_mesh(me); bm.free()
        if not left: break
    print('unfold', name, n_, '->', left)
for n in ('Shirt', 'Trousers', 'Scarf', 'Sash', 'Skin', 'Hand'): unfold(n)
tot = 0
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    tot += len(o.data.polygons)
print('LOW', tot, {n: len(o.data.polygons) for n, o in O.items()})
out = dict(x.split('=') for x in sys.argv[sys.argv.index('--') + 1:] if '=' in x).get('out', 'low'); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/{out}.blend'))
