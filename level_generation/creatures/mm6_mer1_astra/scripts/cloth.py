"""Claude round, cloth step 2 (Blender): the garments simulated as heavy wool. The fold-free cage (plain.py) is subdivided, gets more cloth than body, is pinned at its seams (neck, bands, belt, cuffs) and falls on the body.
blender -b -P cloth.py -- tunic|skirt [frames]. Writes work/cloth_<name>.npz: v (metres), f (quads), m (material index into mats), and the first len(cage) vertices are the cage's own, in its order."""
import bpy, sys, math, time
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; a_ = sys.argv[sys.argv.index('--') + 1:]; which = a_[0]; FR = int(a_[1]) if len(a_) > 1 else 45; d = np.load(P / 'work/plain.npz'); bpy.ops.wm.read_factory_settings(use_empty=True); LV = 2; sc = bpy.context.scene; t0 = time.time()
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def add(name, v, f, mats=None):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(), [], [[int(i) for i in q if i >= 0] for q in f]); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if mats is not None:
        for k in dict.fromkeys(mats): me.materials.append(bpy.data.materials.new(k))
        L = list(dict.fromkeys(mats)); me.polygons.foreach_set('material_index', [L.index(x) for x in mats]); o['mats'] = L
    return o
def orient(o):
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); c = sum((f.calc_center_median() - __import__('mathutils').Vector((0, -.03, f.calc_center_median().z))).dot(f.normal) * f.calc_area() for f in bm.faces if abs(f.calc_center_median().x) < .27)
    if c < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
def apply_sub(o, n): bpy.context.view_layer.objects.active = o; m = o.modifiers.new('s', 'SUBSURF'); m.levels = n; m.subdivision_type = 'CATMULL_CLARK'; m.boundary_smooth = 'PRESERVE_CORNERS'; bpy.ops.object.modifier_apply(modifier='s')
def arr(o): n = len(o.data.vertices); c = np.empty(n * 3); o.data.vertices.foreach_get('co', c); q = np.empty(n * 3); o.data.vertices.foreach_get('normal', q); return c.reshape(-1, 3), q.reshape(-1, 3)
def put(o, v): o.data.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); o.data.update()
def level(o, val):                                        # carries a per-vertex number of the cage to the subdivided mesh
    pass
rng = np.random.default_rng(5); KEY = {'tunic': 'Doublet', 'skirt': 'Robe'}[which]; V, F, M = d[KEY + '_v'].copy(), d[KEY + '_f'], d[KEY + '_m']
if which == 'skirt':
    k = (F // 36).max(1) <= 11; k &= F[:, 3] >= 0; F, M = F[k], M[k]; ring = np.arange(len(V)) // 36; th = np.arange(len(V)) % 36 * math.pi / 18; amp = np.interp(ring, [0, 1, 3, 11], [.0, .0090, .0190, .0260]); u = np.c_[np.sin(th), -np.cos(th), 0 * th]      # broad pleats laid in under the belt; they open towards the hem
    F0 = F; V += u * (amp * (np.sin(6 * th + .7 * np.sin(2 * th)) + .55 * np.sin(11 * th + 1.1) + .35 * np.sin(4 * th - .6)))[:, None]; V = V[:12 * 36]
g = add('cloth', V, F, M); orient(g)
gid = np.zeros(len(V)) if which == 'tunic' else np.arange(len(V)) // 36 * 1.
if which == 'tunic':
    body = np.arange(1024) < 1024 - 588; kk = np.zeros(1024, int); kk[~body] = (np.arange(588) % 294) // 14 + 1; gid = np.where(body, 0, kk)      # ring of the sleeve, 0 on the trunk
g.data.attributes.new('ringno', 'FLOAT', 'POINT').data.foreach_set('value', gid.astype(np.float32)); apply_sub(g, LV); co, no = arr(g); n = len(co); rn = np.empty(n, np.float32); g.data.attributes['ringno'].data.foreach_get('value', rn); mi = np.empty(len(g.data.polygons), int); g.data.polygons.foreach_get('material_index', mi); gold = np.zeros(n, bool); L = list(g['mats'])
for p, k in zip(g.data.polygons, mi):
    if L[k] == 'Gold': gold[list(p.vertices)] = True
print(which, 'vertices', n, 'faces', len(mi)); x, y, z = co.T; back = ss(-.02, .10, y)
# ---- the body under the cloth: the same shape, a little inside, closed; the belly keeps its round form
c = add('body', d[KEY + '_v'][:len(V)] if which == 'tunic' else d[KEY + '_v'][:12 * 36], F); orient(c); apply_sub(c, 2); q, nn = arr(c)
gap = .012 if which == 'tunic' else .016
if which == 'tunic':
    arm = np.abs(q[:, 0]) > .275; gap = np.where(arm, .015, .011) + .006 * (np.abs(q[:, 0]) < .2) * ss(1.24, 1.16, q[:, 2]) * ss(1.02, 1.08, q[:, 2]) * (q[:, 1] > .03)

if which == 'tunic': print('same topology', len(q) == len(co))
def fat(v, n):                                             # two rolls across the back, as on the sprite, and a shallow fold between chest and belly
    x_, y_, z_ = v.T; e = lambda c_, w_: np.exp(-((z_ - c_ - .010 * np.cos(x_ * 12)) / w_) ** 2); an_ = np.abs(np.arctan2(x_, -(y_ + .05))); bk = ss(.85, 1.45, an_) * (1 + .25 * np.exp(-((an_ - 1.6) / .5) ** 2)) * (rn < .5); ft = ss(-.05, -.12, y_) * (np.abs(x_) < .26); return v + n * (bk * (-.017 * e(1.130, .021) + .010 * e(1.082, .034) + .008 * e(1.185, .034) - .010 * e(1.012, .018)) - .0055 * ft * e(1.222, .024))[:, None]
if which == 'tunic': q = fat(q, nn); co = fat(co, no); x, y, z = co.T
put(c, q - nn * np.reshape(gap, (-1, 1))); c.modifiers.new('c', 'COLLISION'); c.collision.thickness_outer = .002; c.collision.cloth_friction = 12
if which == 'tunic':
    belt = ss(.925 + 0, .905, z - .116 * np.maximum(y, 0)); ec = {}
    for p_ in g.data.polygons:
        for k_ in p_.edge_keys: ec[k_] = ec.get(k_, 0) + 1
    top_ = np.array(sorted({i for k_, c_ in ec.items() if c_ == 1 for i in k_ if co[i, 2] > 1.33 and abs(co[i, 0]) < .2})); dn = np.min([np.linalg.norm(co - q_, axis=1) for q_ in co[top_]], 0); neck = ss(.062, .026, dn); print('neckline', len(top_), 'z', co[top_, 2].min().round(3), co[top_, 2].max().round(3))      # by distance to the neckline: a height missed the deep V in front, the cloth sagged off its binding
    arm = rn > .5; band = gold * 1.; inner = np.clip(ss(.5, 1.5, rn) * ss(7.2, 5.6, rn), 0, 1); cuff = ss(16.6, 17.6, rn); pin = np.clip(np.max([belt, neck, inner, cuff], 0), 0, 1)
    more = np.where(arm, 1., .85)                          # more spare cloth in the sleeves
else:
    pin = ss(.862, .885, z - .116 * np.maximum(y, 0)); more = np.ones(n)
w = no * rng.normal(0, .0006, n)[:, None]; put(g, co + w * (1 - pin)[:, None]); vg = g.vertex_groups.new(name='pin')
for lv in np.unique(np.round(pin, 2)):
    if lv > 0: vg.add(np.flatnonzero(np.round(pin, 2) == lv).tolist(), float(lv), 'REPLACE')
sh = g.vertex_groups.new(name='more')
for lv in np.unique(np.round(more, 2)): sh.add(np.flatnonzero(np.round(more, 2) == lv).tolist(), float(lv), 'REPLACE')
m = g.modifiers.new('cloth', 'CLOTH'); s = m.settings; s.quality = 7; s.mass = .35; s.tension_stiffness = s.compression_stiffness = 22; s.shear_stiffness = 9; s.bending_stiffness = 1.6 if which == 'tunic' else 2.6; s.tension_damping = s.compression_damping = 12; s.bending_damping = 1.; s.air_damping = 2.5; s.vertex_group_mass = 'pin'; s.pin_stiffness = 4
s.vertex_group_shrink = 'more'; s.shrink_min = 0; s.shrink_max = -.105 if which == 'tunic' else -.035; col = m.collision_settings; col.collision_quality = 3; col.distance_min = .002; col.use_self_collision = True; col.self_distance_min = .0025; col.self_friction = 8
sc.frame_start = 1; sc.frame_end = FR; m.point_cache.frame_start = 1; m.point_cache.frame_end = FR
for f in range(1, FR + 1):
    sc.frame_set(f)
    if f % 10 == 0: print('frame', f, flush=True) if f < 0 else print('frame', f, round(time.time() - t0), 's', flush=True)
m2 = g.modifiers.new('fine', 'SUBSURF'); m2.levels = 1; m2.boundary_smooth = 'PRESERVE_CORNERS'; bpy.context.view_layer.update()      # the folds are wider than 40 mm: simulated at about 14 mm, then one subdivision
co = co.copy(); e = g.evaluated_get(bpy.context.evaluated_depsgraph_get()); r = np.array([v.co[:] for v in e.data.vertices]); f_ = np.array([(list(p.vertices) + [-1])[:4] for p in e.data.polygons]); print('largest move mm', round(1000 * np.linalg.norm(r[:n] - co, axis=1).max(), 1), 'lowest', r[:, 2].min(), co[:, 2].min(), 'seconds', round(time.time() - t0)); at = e.data.attributes; rn2 = np.empty(len(r), np.float32); at['ringno'].data.foreach_get('value', rn2); mi2 = np.empty(len(f_), int); e.data.polygons.foreach_get('material_index', mi2)
np.savez(P / f'work/cloth_{which}.npz', v=r, f=f_, m=mi2, mats=np.array(L, 'U12'), ring=rn2, cage=len(V))
