"""Step 1a: the man under the clothes. MPFB (MakeHuman, CC0) base body with this old necromancer's build and face. Rest pose near the stand: upper arms out, forearms bent forward, so that the
trumpet sleeves hang plumb in the rest shape already; hands open, long fingers spread. Writes work/body.blend ('Body') and body_joints.json."""
import bpy, json, math, sys, os
from pathlib import Path
import numpy as np
import addon_utils
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
T = json.loads((P / 'scripts/shape.json').read_text())
h = HumanService.create_human(macro_detail_dict=T['macro'])
data = Path(os.environ['BLENDER_USER_EXTENSIONS']) / 'blender_org/mpfb/data/targets'
for name, value in T['targets'].items():
    for n in ([f'l-{name[3:]}', f'r-{name[3:]}'] if name.startswith('lr-') else [name]):
        hits = list(data.glob(f'**/{n}.target*')); assert hits, n
        TargetService.load_target(h, str(hits[0]), weight=value, name=n)
rig = HumanService.add_builtin_rig(h, "default"); bpy.context.view_layer.update()
def head(b, tail=False):
    pb = rig.pose.bones[b]; return rig.matrix_world @ (pb.tail if tail else pb.head)
def bend(bone, deg, axis):
    pb = rig.pose.bones[bone]; a = head(bone); m = Matrix.Translation(a) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-a) @ rig.matrix_world @ pb.matrix; pb.matrix = rig.matrix_world.inverted() @ m; bpy.context.view_layer.update()
def aim(bone, child, direction):
    a = head(bone); d = (head(*child) - a).normalized(); q = d.rotation_difference(Vector(direction).normalized()); ax, ang = q.to_axis_angle(); bend(bone, math.degrees(ang), ax)
sn, cs = lambda d: math.sin(math.radians(d)), lambda d: math.cos(math.radians(d)); lg = T['pose']['leg']
UP, LOW = (.50, .10, -.86), (.36, -.80, -.30)             # directions of upper arm and forearm (his left)
for s, k in (('.L', 1), ('.R', -1)):
    aim('upperarm01' + s, ('lowerarm01' + s,), (k * UP[0], UP[1], UP[2])); aim('lowerarm01' + s, ('wrist' + s,), (k * LOW[0], LOW[1], LOW[2]))
    aim('upperleg01' + s, ('lowerleg01' + s,), (k * sn(lg), -0.01, -cs(lg))); aim('lowerleg01' + s, ('foot' + s,), (k * sn(lg * .8), 0.03, -cs(lg * .8)))
def hand(s):
    w = np.array(head('wrist' + s)); K = {f: np.array(head(f'finger{f}-1' + s)) for f in range(2, 6)}; along = np.mean(list(K.values()), axis=0) - w; along /= np.linalg.norm(along)
    ax = K[2] - K[5]; ax -= along * (ax @ along); ax /= np.linalg.norm(ax); pn = np.cross(along, ax); th = np.array(head('finger1-3' + s, True)); pn *= np.sign(pn @ (th - w)) or 1
    return w, K, along, ax, pn, 1 if np.dot(np.cross(ax, along), pn) > 0 else -1
for s in ('.L', '.R'):                                     # thumb side up, slightly rolled palm up; fingers long, spread, a little curled like claws
    w, K, along, ax, pn, sg = hand(s); fd = np.array(LOW) * [1 if s == '.L' else -1, 1, 1]; fd /= np.linalg.norm(fd); up = np.array([0, 0, 1.]) - fd * fd[2]; up /= np.linalg.norm(up)
    q = Vector(along).rotation_difference(Vector(fd)); ax2 = np.array(q @ Vector(ax)); a0 = math.degrees(math.atan2(np.cross(ax2, up) @ fd, ax2 @ up)); print('roll to thumb up', s, round(a0)); x_, an = q.to_axis_angle()
    bend('lowerarm02' + s, a0 * .5, fd); bend('wrist' + s, a0 * .5, fd); w, K, along, ax, pn, sg = hand(s); q = Vector(along).rotation_difference(Vector(fd)); x_, an = q.to_axis_angle(); bend('wrist' + s, math.degrees(an), x_)
    w, K, along, ax, pn, sg = hand(s)
    for f, cu, sp in ((2, (4, 16, 10), 8), (3, (6, 18, 12), 1), (4, (8, 20, 13), -6), (5, (8, 22, 14), -14)):
        b = f'finger{f}-1' + s; d = np.array(head(f'finger{f}-3' + s, True)) - np.array(head(b)); now = math.degrees(math.atan2(d @ ax, d @ along)); bend(b, (now - sp) * -np.sign(np.cross(along, ax) @ pn), pn)
        for j, a in zip((1, 2, 3), cu): bend(f'finger{f}-{j}' + s, a * sg, ax)
next(m for m in h.modifiers if m.type == 'MASK').show_viewport = True
J = {pb.name: [list(head(pb.name)), list(head(pb.name, True))] for pb in rig.pose.bones}
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
o = bpy.data.objects.new('Body', me); bpy.context.scene.collection.objects.link(o); me.transform(h.matrix_world)
for g in h.vertex_groups:
    if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
co = np.array([v.co[:] for v in me.vertices]); lo = co[:, 2].min(); co[:, 2] -= lo - .012      # stands on 12 mm of sole
J = {k: [[a[0], a[1], a[2] - lo + .012], [b[0], b[1], b[2] - lo + .012]] for k, (a, b) in J.items()}
me.vertices.foreach_set('co', co.ravel()); me.update()
def wid(z, lim=1.): q = co[(np.abs(co[:, 2] - z) < .012) & (np.abs(co[:, 0]) < lim)]; return (round(float(np.ptp(q[:, 0])), 3), round(float(np.ptp(q[:, 1])), 3))
(P / 'work/body_joints.json').write_text(json.dumps(J)); print('BODY', len(me.vertices), len(me.polygons), co.min(0).round(3), co.max(0).round(3), 'waist', wid(1.06, .19), 'chest', wid(1.22, .19))
for k in ('head', 'neck01', 'clavicle.L', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05', 'spine03', 'eye.L'): print(k, np.round(J[k][0], 3))
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/body.blend'))
