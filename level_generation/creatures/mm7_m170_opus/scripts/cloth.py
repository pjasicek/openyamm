"""Step 1b: simulated cloth, high detail: tunic (with the wide sleeves) | skirt | bannerL | bannerR. Folds come from gravity, gathers and the
pinned seams. Vertex attribute 'trim' = 1 on the gold borders. Writes work/cloth_<name>.blend."""
import bpy, bmesh, json, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; which = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/suit.blend')); body = bpy.data.objects['Body']; suit = bpy.data.objects['Suit']; sc = bpy.context.scene
J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}; BELT = 1.020
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def axis(p, a, b): d = b - a; t = (p - a) @ d / (d @ d); return t, np.linalg.norm(p - (a + np.outer(np.clip(t, 0, 1), d)), axis=1)
def group(o, name, w):
    g = o.vertex_groups.new(name=name)
    for v, x in enumerate(w):
        if x > 0: g.add([v], float(x), 'REPLACE')
def boundary(me):
    ec = {}; b = np.zeros(len(me.vertices), bool)
    for p in me.polygons:
        for e in p.edge_keys: ec[e] = ec.get(e, 0) + 1
    for e, c in ec.items():
        if c == 1: b[list(e)] = True
    return b
def attr(me, name, x): a = me.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(x, 'f4'))
def simulate(o, pin, frames, shrink=None, grow=None, coll=True, self_d=.004, **kw):
    group(o, 'pin', pin)
    if coll: body.modifiers.new('col', 'COLLISION'); body.collision.thickness_outer = .006; body.collision.cloth_friction = 8
    cl = o.modifiers.new('cloth', 'CLOTH'); st = cl.settings; st.quality = kw.get('q', 6); st.mass = kw.get('mass', .25); st.tension_stiffness = st.compression_stiffness = kw.get('tens', 24); st.shear_stiffness = kw.get('shear', 12); st.bending_stiffness = kw.get('bend', 3)
    st.tension_damping = st.compression_damping = 12; st.shear_damping = 9; st.bending_damping = 1; st.air_damping = kw.get('air', 2); st.vertex_group_mass = 'pin'; st.pin_stiffness = 1
    if grow is not None: group(o, 'grow', shrink); st.vertex_group_shrink = 'grow'; st.shrink_min = 0; st.shrink_max = grow
    cs = cl.collision_settings; cs.use_collision = coll; cs.distance_min = .006; cs.collision_quality = 4; cs.use_self_collision = self_d > 0; cs.self_distance_min = max(self_d, .001); cs.self_friction = 5; cs.collision_quality = kw.get('cq', 4)
    sc.frame_start = 1; sc.frame_end = frames; cl.point_cache.frame_start = 1; cl.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f); bpy.context.view_layer.update()
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); new = bpy.data.meshes.new_from_object(ev); o.modifiers.clear(); body.modifiers.clear(); o.data = new; return new
def relax(me, it, keep):
    """Taubin smoothing: broad folds stay, simulation ripples go."""
    v = np.array([x.co[:] for x in me.vertices]); e = np.array(me.edge_keys); n = np.bincount(e.ravel(), minlength=len(v))[:, None]
    for _ in range(it):
        for lam in (.5, -.52):
            m = np.zeros_like(v); np.add.at(m, e[:, 0], v[e[:, 1]]); np.add.at(m, e[:, 1], v[e[:, 0]]); v = np.where(keep[:, None], v, v + lam * (m / n - v))
    me.vertices.foreach_set('co', v.ravel()); me.update(); return v
def gridmesh(name, X, closed):
    R, S = X.shape[:2]; f = [(r * S + s, r * S + (s + 1) % S, (r + 1) * S + (s + 1) % S, (r + 1) * S + s) for r in range(R - 1) for s in range(S if closed else S - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(X.reshape(-1, 3).tolist(), [], f); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o['grid'] = [R, S, int(closed), 0, 0, 0]; return o
if which == 'tunic':
    o = suit; me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    def cut(point, normal, where=lambda v: True):
        n = Vector(normal).normalized(); point = Vector(point); fs = [f for f in bm.faces if where(f.calc_center_median())]; g = set(fs)
        for f in fs: g.update(f.verts); g.update(f.edges)
        bmesh.ops.bisect_plane(bm, geom=list(g), dist=1e-5, plane_co=point, plane_no=n); bmesh.ops.delete(bm, geom=[f for f in bm.faces if where(f.calc_center_median()) and (f.calc_center_median() - point).dot(n) > 0], context='FACES')
    planes = {}
    for s, k in (('.L', 1), ('.R', -1)):                   # slanted opening: short over the thumb, long under the little finger (the back in this pose)
        e, w = Vector(J['lowerarm01' + s][0]), Vector(J['wrist' + s][0]); d = (w - e).normalized(); ul = Vector((0, 1, 0)); ul = (ul - d * ul.dot(d)).normalized(); n = (d - ul * .95 + Vector((k * .25, 0, 0))).normalized(); c = w - d * .012; cut(c, n, lambda q, k=k: q.x * k > .32); planes[s] = (np.array(c), np.array(n))
    neck = J['neck01'][0]; cut((0, 0, BELT - .035), (0, 0, -1)); cut((0, neck[1], neck[2] - .065), (0, -.45, 1), lambda c: abs(c.x) < .2 and c.z > 1.42)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.003); isl = []; seen = set()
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
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.normal_update(); bm.to_mesh(me); bm.free(); bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = 1; bpy.ops.object.modifier_apply(modifier='s'); me = o.data
    co = np.array([v.co[:] for v in me.vertices]); no = np.array([v.normal[:] for v in me.vertices]); bnd = boundary(me); trim = np.zeros(len(co)); grow = np.full(len(co), .55)
    out = .010 + .030 * ss(1.42, 1.20, co[:, 2]) * ss(BELT + .0, BELT + .07, co[:, 2]) * (np.abs(co[:, 0]) < .27)
    for s, k in (('.L', 1), ('.R', -1)):
        a, e, b = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]; t1, r1 = axis(co, a, e); t2, r2 = axis(co, e, b + (b - e) * .8); L = np.linalg.norm(b - e) * 1.8; arm = (co[:, 0] * k > .23) & ((r1 < .13) | (r2 < .13)); t2 = t2 * L / np.linalg.norm(b - e)
        out[arm] = (.010 + .022 * ss(.05, .7, t1) + .055 * ss(-.05, .95, t2))[arm]; grow[arm] = 1; c, n = planes[s]; dist = (c - co) @ n; trim[arm] = np.maximum(trim, ss(.0225, .0205, dist))[arm]
    v = co + no * out[:, None] + no * np.random.default_rng(3).normal(0, .0005, len(co))[:, None]; me.vertices.foreach_set('co', v.ravel()); me.update(); attr(me, 'trim', trim)
    pin = ss(BELT + .012, BELT - .012, co[:, 2]); pin = np.maximum(pin, ((co[:, 2] > 1.42) & (np.abs(co[:, 0]) < .2) & bnd).astype(float)); pin = np.maximum(pin, .35 * ss(1.485, 1.52, co[:, 2]) * (np.abs(co[:, 0]) < .24))
    new = simulate(o, pin, 80, grow, -.055, tens=22, bend=2.5); v = relax(new, 3, boundary(new)); o.name = 'Tunic'
elif which == 'skirt':
    S, R = 240, 100; u = np.linspace(0, 2 * math.pi, S, endpoint=False); rng = np.random.default_rng(11); z = BELT + .020 - (BELT + .020 - .012) * np.linspace(0, 1, R)
    rays = []; from mathutils.bvhtree import BVHTree; BV = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    for a in u: d = Vector((math.cos(a), math.sin(a), 0)); c = Vector((0, .0, BELT)); h = BV.ray_cast(c + d * .4, -d); rays.append(.4 - h[3])
    F = np.fft.rfft(rays); F[6:] = 0; r0 = np.fft.irfft(F, S) + .014
    env = lambda a, q: np.interp(q, [0, .10, .3, 1], [0, .30, .52, 1.0]); hemx, hemy, hemyb = .350, .285, .325       # half width, front and back depth at the hem
    e_ = np.where(np.sin(u) < 0, hemy, hemyb); rh = 1 / np.sqrt((np.cos(u) / hemx) ** 2 + (np.sin(u) / e_) ** 2); ph = np.cumsum(1 + .55 * np.sin(3 * u + 1.1) * .6 + .5 * np.sin(5 * u + 2.7) * .6); ph = ph / ph[-1] * 2 * math.pi
    X = np.zeros((R, S, 3))
    for i, q in enumerate(np.linspace(0, 1, R)):
        k = env(0, q); r = r0 * (1 - k) + rh * k; f = np.sin(17 * ph + .5 * math.sin(3 * q)) * (.0045 + .017 * ss(.02, .6, q)) + .010 * ss(.1, .9, q) * np.sin(7 * ph + 1); X[i] = np.c_[np.cos(u) * (r + f), np.sin(u) * (r + f) + .012 * q, np.full(S, z[i])]
    o = gridmesh('Skirt', X, True); q = np.repeat(np.linspace(0, 1, R), S); uu = np.tile(u, R)
    d = np.minimum(np.abs(uu - math.radians(270 - 58)), np.abs(uu - math.radians(270 + 58))) * np.interp(q, [0, 1], [.15, .34]); hem = (1 - q) * (BELT + .008); trim = np.maximum(ss(.0125, .0105, d), ss(.034, .0315, hem)); attr(o.data, 'trim', trim)
    pin = ss(.045, .012, q); new = simulate(o, pin, 70, np.ones(len(q)) * ss(.0, .25, q), -.05, tens=26, bend=5, air=3, self_d=0, q=5, cq=2); keep = np.zeros(len(q), bool); keep[:S] = True; v = relax(new, 4, keep)
    v = np.array([x.co[:] for x in new.vertices]); low = v[-S:, 2]; print('hem z', low.min().round(3), low.max().round(3)); g_ = q ** 2; v[:, 2] -= (low.min() - .008) * g_; new.vertices.foreach_set('co', v.ravel()); new.update()
else:
    k = 1 if which.endswith('L') else -1; seed = 5 if k > 0 else 23; rng = np.random.default_rng(seed); hang = json.loads((P / 'work/rods.json').read_text())['L' if k > 0 else 'R']; A = np.array(hang); nA = len(A)      # attachment points, inner to outer
    S, R = 109, 96; cols = np.linspace(0, nA - 1, S); full = 1.42; X = np.zeros((R, S, 3)); base = np.array([[np.interp(cols, np.arange(nA), A[:, c]) for c in range(3)]])[0].T
    span = np.r_[0, np.cumsum(np.hypot(np.diff(base[:, 0]), 0 * np.diff(base[:, 0])))]; f = cols % 1; f = np.where(np.isclose(cols, nA - 1), 0, f); arch = np.sin(np.pi * f); wd = abs(A[-1, 0] - A[0, 0]) / (nA - 1)
    bot = np.interp(cols / (nA - 1), [0, .2, .5, .8, 1], [.86, .83, .86, .91, .97]) + .018 * np.sin(cols * 5.1 + seed) + .012 * np.sin(cols * 11 + 2 * seed)
    # torn points: a long tooth under most pleats
    tooth = np.abs((cols * 1.5 + .2 * seed) % 1 - .5) * 2; bot = bot + .075 * tooth ** 1.6 * (0.6 + .4 * np.sin(cols * 2.3 + seed)) + rng.normal(0, .004, S)
    depth = wd * .52; sgn = np.where((np.floor(cols).astype(int) % 2) == 0, 1, -1)
    for i, q in enumerate(np.linspace(0, 1, R)):
        top = base[:, 2] - .050 * arch * (1 - 0); zz = top + (bot - top) * q; y = base[:, 1] + .004 + sgn * depth * arch * ss(0, .05, q) * (1 - .15 * q) + .010 * np.sin(cols * 9 + 3 * q + seed) * ss(.1, .6, q); X[i] = np.c_[base[:, 0], y, zz]
    o = gridmesh('Banner.' + which[-1], X, False); pin = np.zeros(R * S)
    for j in range(nA): pin[int(np.argmin(abs(cols - j)))] = 1
    # crescent and back keep the cloth behind them
    q = np.repeat(np.linspace(0, 1, R), S)
    pl = bpy.data.meshes.new('wall'); pl.from_pydata([(-.7, .186, .6), (.7, .186, .6), (.7, .186, 2.35), (-.7, .186, 2.35)], [], [(3, 2, 1, 0)]); w = bpy.data.objects.new('wall', pl); sc.collection.objects.link(w); w.modifiers.new('c', 'COLLISION'); w.collision.thickness_outer = .004
    new = simulate(o, pin, 70, np.ones(R * S), -.02, tens=20, bend=1.2, air=2.5, self_d=0, q=5, cq=2); bpy.data.objects.remove(w); keep = pin > 0; v = relax(new, 3, keep); attr(new, 'trim', np.zeros(R * S))
v = np.array([x.co[:] for x in o.data.vertices]); print(which, len(v), 'box', v.min(0).round(3), v.max(0).round(3))
for p in o.data.polygons: p.use_smooth = True
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x)
bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/cloth_{which}.blend'))
