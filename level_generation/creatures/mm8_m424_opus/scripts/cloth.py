"""Step 1b: high-detail shirt (puffed sleeves), vest and breeches. The body surface is cut, pushed out to the cut of the garment and simulated as
cloth with some extra length, so the folds come from gravity and from the pinned seams. Writes work/cloth_<name>.blend.
Args: shirt | vest | trousers"""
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
WAIST = {'shirt': 1.16, 'vest': 1.115, 'trousers': 1.07}[which]
bm = bmesh.new(); bm.from_mesh(me)
def cut(point, normal, where=lambda v: True):
    """Remove what lies on the normal's side of a plane, among the faces that satisfy `where`. The cut edge is straight."""
    n = Vector(normal).normalized(); point = Vector(point)
    fs = [f for f in bm.faces if where(f.calc_center_median())]; g = set(fs)
    for f in fs: g.update(f.verts); g.update(f.edges)
    bmesh.ops.bisect_plane(bm, geom=list(g), dist=1e-5, plane_co=point, plane_no=n)
    kill = [f for f in bm.faces if where(f.calc_center_median()) and (f.calc_center_median() - point).dot(n) > 0]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
JV = lambda b, i=0: Vector(J[b][i]); KN = J['lowerleg01.L'][0][2]
for s, k in (('.L', 1), ('.R', -1)):
    e, w = JV('lowerarm01' + s), JV('wrist' + s); side = lambda c, k=k: c.x * k > .25
    if which == 'shirt': cut(e.lerp(w, .97), w - e, side)
neck = JV('neck01')
def vee(V0, top, front):
    """The open V in front: from its tip at height V0 up to top."""
    tip, top = Vector((0, 0, V0)), Vector(top); d = top - tip
    for k in (1, -1):
        n = Vector((d.z * k, 0, -d.x)).normalized(); g = [f for f in bm.faces if front(f.calc_center_median())]; gs = set(g)
        for f in g: gs.update(f.verts); gs.update(f.edges)
        bmesh.ops.bisect_plane(bm, geom=list(gs), dist=1e-5, plane_co=tip, plane_no=n)
    kill = [f for f in bm.faces if front(f.calc_center_median()) and all(n.dot(f.calc_center_median() - tip) < 0 for n in (Vector((d.z, 0, -d.x)), Vector((-d.z, 0, -d.x))))]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
if which == 'shirt':
    cut((0, 0, WAIST - .06), (0, 0, -1), lambda c: abs(c.x) < .26); cut((0, neck.y, neck.z + .004), (0, -.62, 1), lambda c: abs(c.x) < .15 and c.z > 1.42); vee(1.375, (.062, 0, 1.52), lambda c: c.y < -.045 and c.z > 1.35)
elif which == 'vest':
    cut((0, 0, WAIST - .035), (0, 0, -1)); cut((0, neck.y, neck.z - .012), (0, -.62, 1), lambda c: abs(c.x) < .17 and c.z > 1.42); vee(1.150, (.098, 0, 1.50), lambda c: c.y < -.03 and c.z > 1.13)
    for s, k in (('.L', 1), ('.R', -1)):                    # armholes: a plane through the shoulder, a little more on top
        a = JV('upperarm01' + s); cut((a.x - k * .012, a.y, a.z), (k, 0, -.10), lambda c, k=k: c.x * k > .10)
else:
    cut((0, 0, WAIST + .02), (0, 0, 1)); cut((0, 0, KN - .075), (0, 0, -1))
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
post = None
if which == 'shirt':
    out[:] = .006; pin[:] = np.maximum(sstep(WAIST + .01, WAIST - .03, co[:, 2]), 0)
    for s, k in (('.L', 1), ('.R', -1)):                    # puffed: narrow at the shoulder, widest above the cuff, gathered into it
        a, e, b = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]
        t1, r1 = axis(co, a, e); t2, r2 = axis(co, e, b); arm = (co[:, 0] * k > a[0] * k - .005) & ((r1 < .13) | (r2 < .13)); L2 = np.linalg.norm(b - e); L1 = np.linalg.norm(e - a)
        sL = np.where(t2 > 0, L1 + np.clip(t2, 0, 1.2) * L2, np.clip(t1, -.1, 1) * L1) / (L1 + L2)                    # 0 shoulder, 1 wrist
        o_ = np.interp(sL, [0, .08, .3, .55, .78, .88, 1], [.008, .018, .026, .038, .058, .058, .024]); w_ = sstep(-.02, .06, sL); out[arm] = (out * (1 - w_) + o_ * w_)[arm]
        pin[arm] = np.maximum(pin, sstep(.915, .945, sL))[arm]; pin[arm] = np.maximum(pin, sstep(.10, .03, sL))[arm]
    pin[(co[:, 2] > 1.45) & bnd] = 1; pin[bnd & (co[:, 1] < -.05) & (co[:, 2] > 1.33)] = 1; pin[np.abs(co[:, 0]) < .115] = 1
    grow = -.15
elif which == 'vest':
    out[:] = np.interp(co[:, 2], [1.08, 1.115, 1.17, 1.26, 1.5], [.012, .013, .019, .018, .016])
    pin[:] = np.maximum(pin, sstep(1.145, 1.115, co[:, 2])); pin[bnd] = 1; pin[:] = np.maximum(pin, sstep(1.36, 1.44, co[:, 2])); grow = -.05
else:
    out[:] = .010
    hip = sstep(.93, .75, co[:, 2]); knee = sstep(KN + .30, KN + .06, co[:, 2]); out += .006 * hip + .013 * knee
    pin[:] = np.maximum(sstep(WAIST - .10, WAIST - .03, co[:, 2]), sstep(KN - .028, KN - .045, co[:, 2]))
    grow = -.055
co2 = co + no * out[:, None]
if which == 'trousers':                                    # the ends are gathered into the boots: pull them in, they blouse above
    for s in ('.L', '.R'):
        a, b = J['lowerleg01' + s][0], J['foot' + s][0]; t, r = axis(co2, a, b); d = b - a; m = (co2[:, 0] * (1 if s == '.L' else -1) > 0) & (co2[:, 2] < KN)
        c = a + np.outer(t, d); c[:, 1] += .010; rr = np.linalg.norm((co2 - c)[:, :2], axis=1); lim = np.interp(co2[:, 2], [KN - .07, KN - .04, KN - .01], [.057, .061, .20]); f = np.minimum(1, lim / rr); co2[m] = (c + (co2 - c) * f[:, None])[m]
if which == 'shirt':                                       # the sleeve ends go into the cuffs with small regular gathers
    for s, k in (('.L', 1), ('.R', -1)):
        e, b = J['lowerarm01' + s][0], J['wrist' + s][0]; d = (b - e) / np.linalg.norm(b - e); L2 = np.linalg.norm(b - e); q = (co2 - e) @ d - L2; m = (co2[:, 0] * k > .26) & (q > -.12); c = e + np.outer(q + L2, d); v_ = co2 - c; rr = np.linalg.norm(v_, axis=1); x = np.cross(d, (0, -1, 0)); x /= np.linalg.norm(x); y = np.cross(d, x); an = np.arctan2(v_ @ y, v_ @ x)
        lim = np.interp(q, [-.12, -.075, -.052, -.04, 0], [.20, .080, .044, .034, .0335]) * (1 + .055 * np.sin(17 * an + 2 * np.sin(3 * an)) * sstep(-.075, -.05, q)); f = np.minimum(1, lim / rr) * (1 + .13 * np.sin(17 * an + 2 * np.sin(3 * an)) * sstep(-.17, -.075, q) * sstep(-.045, -.06, q)); co2[m] = (c + v_ * f[:, None])[m]
rng = np.random.default_rng(3)
co2 += no * rng.normal(0, .0004, len(co))[:, None]
me.vertices.foreach_set('co', co2.ravel()); me.update()
g = o.vertex_groups.new(name='pin')
for v, x in enumerate(pin):
    if x > 0: g.add([v], float(x), 'REPLACE')
c = body.modifiers.new('col', 'COLLISION'); body.collision.thickness_outer = .005; body.collision.cloth_friction = 12
cl = o.modifiers.new('cloth', 'CLOTH'); st = cl.settings
st.quality = 5; st.mass = .22; st.tension_stiffness = st.compression_stiffness = 22; st.shear_stiffness = 14; st.bending_stiffness = {'shirt': 1.6, 'vest': 6, 'trousers': 2}[which]
st.tension_damping = st.compression_damping = 12; st.shear_damping = 9; st.bending_damping = 1.0; st.air_damping = 2
st.vertex_group_mass = 'pin'; st.pin_stiffness = 1; st.shrink_min = 0; st.shrink_max = grow
gs = o.vertex_groups.new(name='grow')                      # how much extra length: sleeves full, trunk little
for v, x in enumerate(np.where(np.abs(co[:, 0]) > .17, 1.0, .3) if which == 'shirt' else np.ones(len(co)) if which == 'vest' else np.clip(.45 + 1.1 * (.80 - co[:, 2]), .45, 1)): gs.add([v], float(x), 'REPLACE')
st.vertex_group_shrink = 'grow'
cs = cl.collision_settings; cs.use_collision = True; cs.distance_min = .004; cs.collision_quality = 3; cs.use_self_collision = True; cs.self_distance_min = .004; cs.self_friction = 5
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
its = np.full(len(v3), {'trousers': 7, 'vest': 6, 'shirt': 3}[which])
for i in range(int(its.max())):
    for lam in (.55, -.57):
        m = np.zeros_like(v3); np.add.at(m, ia, v3[ib]); m /= ln[:, None]; go = (its > i) & ~edge; v3[go] += (.5 if lam > 0 else -.12) * (m - v3)[go]
if which == 'vest':                                        # straight, even seams at the armholes and the neckline
    el = {}
    for e, c in ec.items():
        if c == 1: el.setdefault(e[0], []).append(e[1]); el.setdefault(e[1], []).append(e[0])
    ei = np.array([i for i in el if len(el[i]) == 2]); en = np.array([el[i] for i in ei])
    for i in range(26): v3[ei] = v3[ei] * .5 + v3[en].mean(1) * .5
    for i in range(4): m = np.zeros_like(v3); np.add.at(m, ia, v3[ib]); m /= ln[:, None]; go = ~edge; v3[go] += .3 * (m - v3)[go]
new.vertices.foreach_set('co', v3.ravel()); new.update()
for p in new.polygons: p.use_smooth = True
bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/cloth_{which}.blend'))
