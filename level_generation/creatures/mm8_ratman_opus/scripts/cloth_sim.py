"""Blender: lets one garment fall over the body. blender -b --python cloth_sim.py -- vest|pants <out.npz> [key=value]"""
import bpy, sys, numpy as np; from pathlib import Path
W = Path(__file__).resolve().parents[1] / 'work'; a = sys.argv[sys.argv.index('--') + 1:]; kv = dict(x.split('=') for x in a[2:]); g = lambda k, d: float(kv.get(k, d)); D = np.load(W / 'cloth_in.npz'); which = a[0]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6
def mesh(n, v, f): m = bpy.data.meshes.new(n); m.from_pydata(v.tolist(), [], [[i for i in q if i >= 0] for q in f.tolist()]); m.update(); o = bpy.data.objects.new(n, m); sc.collection.objects.link(o); return o
for n in ('b', 't'):
    o = mesh(n, D[n + 'v'], D[n + 'f']); o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = .004; o.collision.thickness_inner = .02; o.collision.cloth_friction = g('fric', 12)
if which == 'pants' or 'over' in kv: pass
if which == 'vest' and 'over' in kv:
    q = np.load(W / kv['over']); o = mesh('p', q['v'], q['f']); o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = .003; o.collision.thickness_inner = .004; o.collision.cloth_friction = 5
v, f = (D['vv'], D['vf']) if which == 'vest' else (D['pv'], D['pf']); o = mesh('cloth', v, f); z = v[:, 2]; ring = ((z > 1.335) & (np.abs(v[:, 0]) < .165) & (np.abs(v[:, 0]) > .06)) if which == 'vest' else (z > .965)
vg = o.vertex_groups.new(name='pin')
for i in np.nonzero(ring)[0]: vg.add([int(i)], 1., 'REPLACE')
# the pinned ring is drawn in to the belt over the first frames (shape key)
k0 = o.shape_key_add(name='Basis'); k = o.shape_key_add(name='In'); c = np.array([0, .122, 0]); ang = np.arctan2(v[:, 0], -(v[:, 1] - .122)); sh = np.where(ring & (which == 'pants'), (1 - g('waist', .90)), 0.); t = v.copy(); t[:, :2] = c[:2] + (v[:, :2] - c[:2]) * (1 - sh[:, None])
k.data.foreach_set('co', t.astype('f4').ravel()); k.value = 0; k.keyframe_insert('value', frame=1); k.value = 1; k.keyframe_insert('value', frame=25)
m = o.modifiers.new('cloth', 'CLOTH'); s = m.settings; s.quality = 10; s.mass = g('mass', .25); s.tension_stiffness = s.compression_stiffness = g('stiff', 18); s.shear_stiffness = g('shear', 4); s.bending_stiffness = g('bend', .06); s.tension_damping = s.compression_damping = 5; s.bending_damping = .3; s.air_damping = 1.5; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1; s.shrink_min = -g('loose', .10); s.shrink_max = -g('loose', .10)
c_ = m.collision_settings; c_.collision_quality = 5; c_.distance_min = .003; c_.use_self_collision = True; c_.self_distance_min = .003; c_.self_friction = 5
n = int(g('frames', 90)); m.point_cache.frame_end = n; sc.frame_end = n
for i in range(1, n + 1): sc.frame_set(i)
e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); x = np.empty(len(e.vertices) * 3, 'f4'); e.vertices.foreach_get('co', x); x = x.reshape(-1, 3); np.savez(a[1], v=x, f=f, v0=v); print('CLOTH', which, 'moved', np.linalg.norm(x - v, axis=1).mean().round(4), np.linalg.norm(x - v, axis=1).max().round(4))
