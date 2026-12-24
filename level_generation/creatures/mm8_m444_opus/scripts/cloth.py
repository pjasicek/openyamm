"""Step 1b: jumper (loose knit, V neck, full sleeves, bloused over the belt) and baggy trousers (gathered below the knee, hanging over the
boots). Cut from the suit, pushed out to the garment's cut and simulated with extra length, so folds come from gravity and from the gathered ends.
Writes work/cloth_<name>.blend.  Args: jumper | trousers"""
import bpy, bmesh, json, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; which = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/suit.blend')); body = bpy.data.objects['Body']; sc = bpy.context.scene
J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def axis(p, a, b): d = b - a; t = (p - a) @ d / (d @ d); return t, np.linalg.norm(p - (a + np.outer(np.clip(t, 0, 1), d)), axis=1)
o = bpy.data.objects['Suit']; o.name = which; me = o.data; KN = J['lowerleg01.L'][0][2]; neck = Vector(J['neck01'][0]); WAIST = 1.062; END = .405
bm = bmesh.new(); bm.from_mesh(me)
def cut(point, normal, where=lambda c: True):
    n = Vector(normal).normalized(); point = Vector(point); fs = [f for f in bm.faces if where(f.calc_center_median())]; g = set(fs)
    for f in fs: g.update(f.verts); g.update(f.edges)
    bmesh.ops.bisect_plane(bm, geom=list(g), dist=1e-5, plane_co=point, plane_no=n)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if where(f.calc_center_median()) and (f.calc_center_median() - point).dot(n) > 0], context='FACES')
def vee(z0, top, front):
    """The open V in front, from its tip at height z0 up to top."""
    tip = Vector((0, 0, z0)); d = Vector(top) - tip
    for k in (1, -1):
        n = Vector((d.z * k, 0, -d.x)).normalized(); g = [f for f in bm.faces if front(f.calc_center_median())]; gs = set(g)
        for f in g: gs.update(f.verts); gs.update(f.edges)
        bmesh.ops.bisect_plane(bm, geom=list(gs), dist=1e-5, plane_co=tip, plane_no=n)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if front(f.calc_center_median()) and all(n.dot(f.calc_center_median() - tip) < 0 for n in (Vector((d.z, 0, -d.x)), Vector((-d.z, 0, -d.x))))], context='FACES')
if which == 'jumper':
    cut((0, 0, WAIST - .03), (0, 0, -1), lambda c: abs(c.x) < .27)
    for s, k in (('.L', 1), ('.R', -1)): e, w = Vector(J['lowerarm01' + s][0]), Vector(J['wrist' + s][0]); cut(e.lerp(w, .93), w - e, lambda c, k=k: c.x * k > .25)
    cut((0, neck.y, neck.z + .002), (0, -.45, 1), lambda c: abs(c.x) < .17 and c.z > neck.z - .10); vee(neck.z - .185, (.096, 0, neck.z + .02), lambda c: c.y < -.03 and c.z > neck.z - .22)
else: cut((0, 0, WAIST + .005), (0, 0, 1)); cut((0, 0, END - .02), (0, 0, -1))
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.003)
seen = set(); isl = []
for f in bm.faces:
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
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.normal_update(); bm.to_mesh(me); bm.free()
bpy.context.view_layer.objects.active = o
for x in bpy.data.objects: x.select_set(x is o)
m = o.modifiers.new('s', 'SUBSURF'); m.levels = 1; bpy.ops.object.modifier_apply(modifier='s'); me = o.data
co = np.array([v.co[:] for v in me.vertices]); no = np.array([v.normal[:] for v in me.vertices]); x, y, z = co.T
def border(me):
    ec = {}
    for p in me.polygons:
        for e in p.edge_keys: ec[e] = ec.get(e, 0) + 1
    b = np.zeros(len(me.vertices), bool)
    for e, c in ec.items():
        if c == 1: b[list(e)] = True
    return b
bnd = border(me); pin = np.zeros(len(co)); out = np.zeros(len(co)); size = np.ones(len(co))
if which == 'jumper':
    out[:] = .015 + .010 * ss(1.36, 1.18, z); out = np.where(z < WAIST + .03, np.interp(z, [WAIST - .03, WAIST, WAIST + .03], [.014, .016, .024]), out); pin[:] = ss(WAIST + .012, WAIST - .012, z); size[:] = .55
    for s, k in (('.L', 1), ('.R', -1)):                    # full sleeves, widest above the cuff
        a, e, b = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]; t1, r1 = axis(co, a, e); t2, r2 = axis(co, e, b); L1, L2 = np.linalg.norm(e - a), np.linalg.norm(b - e)
        arm = (x * k > a[0] * k - .005) & ((r1 < .14) | (r2 < .14)); q = np.where(t2 > 0, L1 + np.clip(t2, 0, 1.2) * L2, np.clip(t1, -.1, 1) * L1) / (L1 + L2); o_ = np.interp(q, [0, .10, .3, .55, .75, .88, 1], [.016, .020, .024, .030, .036, .034, .022]); w = ss(-.02, .08, q)
        out[arm] = (out * (1 - w) + o_ * w)[arm]; pin[arm] = np.maximum(pin, ss(.905, .935, q))[arm]; size[arm] = np.maximum(size, .5 + .5 * ss(.05, .3, q))[arm]
    top = z > neck.z - .20; pin[bnd & top & (np.abs(x) < .16)] = 1; pin = np.maximum(pin, .9 * ss(.10, .075, np.abs(x)) * ss(neck.z - .06, neck.z - .02, z)); grow = -.11
else:
    out[:] = .012 + .012 * ss(1.0, .86, z) + .012 * ss(KN + .32, KN + .06, z) + .006 * ss(KN + .05, KN - .06, z); pin[:] = np.maximum(ss(WAIST - .06, WAIST - .02, z), ss(END + .012, END - .002, z)); size[:] = np.clip(.35 + 1.0 * (.90 - z) / .35, .35, 1); grow = -.10
c2 = co + no * out[:, None]
if which == 'trousers':
    for s, k in (('.L', 1), ('.R', -1)):                    # gathered end round the boot; above it the leg is a wide straight bag that falls over the gather
        a, b = J['lowerleg01' + s][0], J['foot' + s][0]; m = (c2[:, 0] * k > 0) & (c2[:, 2] < KN + .10); c = a + np.outer((c2[:, 2] - a[2]) / (b[2] - a[2]), b - a); c[:, 1] += .010; d = (c2 - c)[:, :2]; r = np.linalg.norm(d, axis=1); an = np.arctan2(d[:, 1], d[:, 0])
        want = np.interp(c2[:, 2], [END - .02, END, END + .02, END + .055, KN - .02, KN + .10], [.063, .065, .074, .098, .100, .092]) * (1 + .035 * np.sin(13 * an + 2 * np.sin(3 * an)) * ss(END + .07, END + .015, c2[:, 2])); w = ss(KN + .10, KN - .02, c2[:, 2]); f = (r * (1 - w) + want * w) / r; c2[m, :2] = (c[:, :2] + d * f[:, None])[m]
else:
    for s, k in (('.L', 1), ('.R', -1)):                    # the sleeve's end goes into the cuff with soft gathers
        e, b = J['lowerarm01' + s][0], J['wrist' + s][0]; L2 = np.linalg.norm(b - e); d = (b - e) / L2; q = (co - e) @ d - L2; m = (x * k > .26) & (q > -.16); c = e + np.outer(q + L2, d); v = c2 - c; r = np.linalg.norm(v, axis=1); X = np.cross(d, (0, -1, 0)); X /= np.linalg.norm(X); Y = np.cross(d, X); an = np.arctan2(v @ Y, v @ X)
        lim = np.interp(q, [-.16, -.10, -.055, -.03, 0], [.20, .080, .060, .054, .052]) * (1 + .04 * np.sin(11 * an + 2 * np.sin(3 * an)) * ss(-.10, -.05, q)); f = np.minimum(1, lim / r); c2[m] = (c + v * f[:, None])[m]
rng = np.random.default_rng(3); c2 += no * rng.normal(0, .0005, len(co))[:, None]; me.vertices.foreach_set('co', c2.ravel()); me.update()
g = o.vertex_groups.new(name='pin'); [g.add([i], float(q), 'REPLACE') for i, q in enumerate(pin) if q > 0]
gs = o.vertex_groups.new(name='grow'); [gs.add([i], float(q), 'REPLACE') for i, q in enumerate(size)]
body.modifiers.new('col', 'COLLISION'); body.collision.thickness_outer = .005; body.collision.cloth_friction = 10
cl = o.modifiers.new('cloth', 'CLOTH'); st = cl.settings; st.quality = 6; st.mass = .30; st.tension_stiffness = st.compression_stiffness = 22; st.shear_stiffness = 13; st.bending_stiffness = {'jumper': 2.4, 'trousers': 1.3}[which]
st.tension_damping = st.compression_damping = 12; st.shear_damping = 9; st.bending_damping = 1.0; st.air_damping = 2; st.vertex_group_mass = 'pin'; st.pin_stiffness = 1; st.shrink_min = 0; st.shrink_max = grow; st.vertex_group_shrink = 'grow'
cs = cl.collision_settings; cs.use_collision = True; cs.distance_min = .004; cs.collision_quality = 3; cs.use_self_collision = True; cs.self_distance_min = .0015; cs.self_friction = 5
N = 75; sc.frame_start = 1; sc.frame_end = N; cl.point_cache.frame_start = 1; cl.point_cache.frame_end = N
for f in range(1, N + 1): sc.frame_set(f); bpy.context.view_layer.update()
new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = new; body.modifiers.clear()
v = np.array([q.co[:] for q in new.vertices]); print(which, len(v), 'moved mean/max mm', (np.linalg.norm(v - c2, axis=1).mean() * 1000).round(1), (np.linalg.norm(v - c2, axis=1).max() * 1000).round(1))
ek = np.array(new.edge_keys); n = np.bincount(ek.ravel(), minlength=len(v))[:, None]; edge = border(new)
for i in range({'jumper': 4, 'trousers': 5}[which]):       # ripples go, folds stay
    for lam in (.5, -.12): a = np.zeros_like(v); np.add.at(a, ek[:, 0], v[ek[:, 1]]); np.add.at(a, ek[:, 1], v[ek[:, 0]]); v[~edge] += (lam * (a / n - v))[~edge]
new.vertices.foreach_set('co', v.ravel()); new.update()
for p in new.polygons: p.use_smooth = True
bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/cloth_{which}.blend'))
