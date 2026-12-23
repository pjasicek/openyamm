"""Step 1b: high-detail shirt and trousers. The body surface is cut, pushed out to the cut of the garment and simulated as
cloth with some extra length, so the folds come from gravity and from the pinned seams. Writes work/cloth_<name>.blend.
Args: shirt | trousers"""
import bpy, bmesh, json, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; which = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/suit.blend')); body = bpy.data.objects['Body']
J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}
sc = bpy.context.scene
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def axis(p, a, b):
    """Position along a-b (0..1, unclamped) and distance from the line."""
    d = b - a; L = d @ d; t = (p - a) @ d / L; return t, np.linalg.norm(p - (a + np.outer(np.clip(t, 0, 1), d)), axis=1)
o = bpy.data.objects['Suit']; o.name = which; me = o.data
WAIST = 1.035
bm = bmesh.new(); bm.from_mesh(me)
def cut(point, normal, where=lambda v: True):
    """Remove what lies on the normal's side of a plane, among the faces that satisfy `where`. The cut edge is straight."""
    n = Vector(normal).normalized(); point = Vector(point)
    fs = [f for f in bm.faces if where(f.calc_center_median())]; g = set(fs)
    for f in fs: g.update(f.verts); g.update(f.edges)
    bmesh.ops.bisect_plane(bm, geom=list(g), dist=1e-5, plane_co=point, plane_no=n)
    kill = [f for f in bm.faces if where(f.calc_center_median()) and (f.calc_center_median() - point).dot(n) > 0]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
JV = lambda b, i=0: Vector(J[b][i])
for s, k in (('.L', 1), ('.R', -1)):
    e, w = JV('lowerarm01' + s), JV('wrist' + s); side = lambda c, k=k: c.x * k > .28
    if which == 'shirt': cut(e.lerp(w, .93), w - e, side)
if which == 'shirt':
    neck = JV('neck01'); cut((0, 0, WAIST - .075), (0, 0, -1))
    cut((0, neck.y, neck.z + .012), (0, -.62, 1), lambda c: abs(c.x) < .16 and c.z > 1.40)      # neckline, lower in front
    V0 = 1.30; front = lambda c: c.y < -.045 and c.z > V0 - .02
    tip, top = Vector((0, 0, V0)), Vector((.085, 0, 1.52)); d = top - tip                             # the open V
    for k in (1, -1):
        n = Vector((d.z * k, 0, -d.x)).normalized(); g = [f for f in bm.faces if front(f.calc_center_median())]; gs = set(g)
        for f in g: gs.update(f.verts); gs.update(f.edges)
        bmesh.ops.bisect_plane(bm, geom=list(gs), dist=1e-5, plane_co=tip, plane_no=n)
    kill = [f for f in bm.faces if front(f.calc_center_median()) and all(n.dot(f.calc_center_median() - tip) < 0 for n in (Vector((d.z, 0, -d.x)), Vector((-d.z, 0, -d.x))))]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
else:
    cut((0, 0, WAIST + .03), (0, 0, 1)); cut((0, 0, .40), (0, 0, -1))
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.003)
isl = []; seen = set()
for f in bm.faces:                                         # keep the big piece only
    if f in seen: continue
    st = [f]; seen.add(f); c = []
    while st:
        x = st.pop(); c.append(x)
        for e in x.edges:
            for y in e.link_faces:
                if y not in seen: seen.add(y); st.append(y)
    isl.append(c)
isl.sort(key=len); print('pieces', [len(c) for c in isl][-4:])
for c in isl[:-1]: bmesh.ops.delete(bm, geom=c, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.normal_update(); bm.to_mesh(me); bm.free()
bpy.context.view_layer.objects.active = o
for x in bpy.data.objects: x.select_set(x is o)
m = o.modifiers.new('s', 'SUBSURF'); m.levels = 1
bpy.ops.object.modifier_apply(modifier='s'); me = o.data
co = np.array([v.co[:] for v in me.vertices]); no = np.array([v.normal[:] for v in me.vertices])
out = np.zeros(len(co)); pin = np.zeros(len(co))
bnd = np.zeros(len(co), bool); ec = {}
for p in me.polygons:
    for e in p.edge_keys: ec[e] = ec.get(e, 0) + 1
for e, c in ec.items():
    if c == 1: bnd[list(e)] = True
if which == 'shirt':
    out[:] = .007 + .009 * sstep(WAIST + .01, WAIST + .07, co[:, 2])
    out += .024 * sstep(1.30, 1.12, co[:, 2]) * sstep(WAIST + .012, WAIST + .075, co[:, 2]) * (np.abs(co[:, 0]) < .3)       # loose over the waist, gathered by the sash
    for s, k in (('.L', 1), ('.R', -1)):
        a, e, b = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]
        t1, r1 = axis(co, a, e); t2, r2 = axis(co, e, b); arm = (co[:, 0] * k > .24) & (r1 < .12) | (co[:, 0] * k > .24) & (r2 < .12)
        full = .020 * sstep(.15, .7, t1) + .016 * sstep(0, .5, t2)
        out[arm] = (.016 + full)[arm]
        pin[arm] = np.maximum(pin, sstep(.72, .86, t2))[arm]
    pin[:] = np.maximum(pin, sstep(WAIST + .015, WAIST - .03, co[:, 2]))
    pin[(co[:, 2] > 1.45) & bnd] = 1; pin[bnd & (co[:, 1] < -.05) & (co[:, 2] > 1.27)] = 1
    grow = -.06
else:
    out[:] = .013
    hip = sstep(.93, .75, co[:, 2]); knee = sstep(.80, .55, co[:, 2]); out += .012 * hip + .024 * knee
    pin[:] = np.maximum(sstep(WAIST - .10, WAIST - .03, co[:, 2]), sstep(.485, .462, co[:, 2]))
    grow = -.075
co2 = co + no * out[:, None]
if which == 'trousers':                                    # the ends are tucked into the boots: pull them in, they blouse above
    for s in ('.L', '.R'):
        a, b = J['lowerleg01' + s][0], J['foot' + s][0]; t, r = axis(co2, a, b); d = b - a; m = (co2[:, 0] * (1 if s == '.L' else -1) > 0) & (co2[:, 2] < .50)
        c = a + np.outer(t, d); c[:, 1] += .010; rr = np.linalg.norm((co2 - c)[:, :2], axis=1); lim = np.interp(co2[:, 2], [.44, .47, .50], [.063, .067, .20]); f = np.minimum(1, lim / rr); co2[m] = (c + (co2 - c) * f[:, None])[m]
rng = np.random.default_rng(3)
co2 += no * rng.normal(0, .0004, len(co))[:, None]
me.vertices.foreach_set('co', co2.ravel()); me.update()
g = o.vertex_groups.new(name='pin')
for v, x in enumerate(pin):
    if x > 0: g.add([v], float(x), 'REPLACE')
c = body.modifiers.new('col', 'COLLISION'); body.collision.thickness_outer = .006; body.collision.cloth_friction = 12
cl = o.modifiers.new('cloth', 'CLOTH'); st = cl.settings
st.quality = 5; st.mass = .22; st.tension_stiffness = st.compression_stiffness = 22; st.shear_stiffness = 14; st.bending_stiffness = 3 if which == 'shirt' else 2
st.tension_damping = st.compression_damping = 12; st.shear_damping = 9; st.bending_damping = 1.0; st.air_damping = 2
st.vertex_group_mass = 'pin'; st.pin_stiffness = 1; st.shrink_min = 0; st.shrink_max = grow
gs = o.vertex_groups.new(name='grow')                      # how much extra length: sleeves full, trunk little
for v, x in enumerate(np.where(np.abs(co[:, 0]) > .24, 1.0, .55) if which == 'shirt' else np.clip(.45 + 1.1 * (.80 - co[:, 2]), .45, 1)): gs.add([v], float(x), 'REPLACE')
st.vertex_group_shrink = 'grow'
cs = cl.collision_settings; cs.use_collision = True; cs.distance_min = .005; cs.collision_quality = 3; cs.use_self_collision = True; cs.self_distance_min = .004; cs.self_friction = 5
N = 70; sc.frame_start = 1; sc.frame_end = N; cl.point_cache.frame_start = 1; cl.point_cache.frame_end = N
for f in range(1, N + 1): sc.frame_set(f); bpy.context.view_layer.update()
ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); new = bpy.data.meshes.new_from_object(ev)
o.modifiers.clear(); o.data = new; body.modifiers.clear()
v2 = np.array([v.co[:] for v in new.vertices]); print(which, len(new.vertices), 'moved mean/max mm', (np.linalg.norm(v2 - co2, axis=1).mean() * 1000).round(1), (np.linalg.norm(v2 - co2, axis=1).max() * 1000).round(1))
# broad folds stay, simulation ripples go (his left leg got finer ones)
nb = [[] for _ in new.vertices]
for x, y in new.edge_keys: nb[x].append(y); nb[y].append(x)
v3 = v2.copy(); ln = np.array([len(x) for x in nb]); ia = np.repeat(np.arange(len(nb)), ln); ib = np.concatenate(nb).astype(int)
edge = np.zeros(len(v3), bool); ec = {}
for p in new.polygons:
    for e in p.edge_keys: ec[e] = ec.get(e, 0) + 1
for e, c in ec.items():
    if c == 1: edge[list(e)] = True
its = np.where(v3[:, 0] > 0, 14, 5) if which == 'trousers' else np.full(len(v3), 3)
for i in range(int(its.max())):
    for lam in (.55, -.57):
        m = np.zeros_like(v3); np.add.at(m, ia, v3[ib]); m /= ln[:, None]; go = (its > i) & ~edge; v3[go] += (.5 if lam > 0 else -.12) * (m - v3)[go]
new.vertices.foreach_set('co', v3.ravel()); new.update()
for p in new.polygons: p.use_smooth = True
bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/cloth_{which}.blend'))
