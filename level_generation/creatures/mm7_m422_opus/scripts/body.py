"""Step 1a: the man under the clothes. MPFB (MakeHuman, CC0) base body with this vampire's build and face, the mouth parted in a restrained snarl,
arms hanging out a little, both hands open claws. body.py [shape.json] [--probe name]. Writes work/body.blend ('Body'), body_joints.json, hands.json."""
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
T = json.loads(Path(next((a for a in sys.argv if a.endswith('.json')), P / 'scripts/shape.json')).read_text())
h = HumanService.create_human(macro_detail_dict=T['macro']); data = Path(os.environ['BLENDER_USER_EXTENSIONS']) / 'blender_org/mpfb/data/targets'
def load(name, value, sub='**'):
    hits = list(data.glob(f'{sub}/{name}.target*')); assert hits, name; TargetService.load_target(h, str(hits[0]), weight=value, name=name)
for name, value in T['targets'].items(): [load(n, value) for n in ([f'l-{name[3:]}', f'r-{name[3:]}'] if name.startswith('lr-') else [name])]
for name, value in T['expression'].items():
    if value: load(name, value, 'expression/units/caucasian')
rig = HumanService.add_builtin_rig(h, "default"); bpy.context.view_layer.update()
def head(b, tail=False): pb = rig.pose.bones[b]; return rig.matrix_world @ (pb.tail if tail else pb.head)
def bend(bone, deg, axis):
    pb = rig.pose.bones[bone]; a = head(bone); m = Matrix.Translation(a) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-a) @ rig.matrix_world @ pb.matrix; pb.matrix = rig.matrix_world.inverted() @ m; bpy.context.view_layer.update()
def aim(bone, child, direction):
    a = head(bone); d = (head(*child) - a).normalized(); q = d.rotation_difference(Vector(direction).normalized()); ax, ang = q.to_axis_angle(); bend(bone, math.degrees(ang), ax)
A = T['pose']; sn, cs = lambda d: math.sin(math.radians(d)), lambda d: math.cos(math.radians(d))
for s in ('.L', '.R'): rig.pose.bones['wrist' + s].scale = (T['hand_scale'],) * 3
rig.pose.bones['head'].scale = (T['head_scale'],) * 3; bpy.context.view_layer.update()
for s, k in (('.L', 1), ('.R', -1)):
    aim('upperarm01' + s, ('lowerarm01' + s,), (k * sn(A['upper']), 0.02, -cs(A['upper']))); aim('lowerarm01' + s, ('wrist' + s,), (k * sn(A['lower']), -0.14, -cs(A['lower'])))
    aim('upperleg01' + s, ('lowerleg01' + s,), (k * sn(A['leg']), -0.01, -cs(A['leg']))); aim('lowerleg01' + s, ('foot' + s,), (k * sn(A['leg'] * .8), 0.03, -cs(A['leg'] * .8)))
    # the claw: fingers spread a little and hooked in their last two joints, the thumb stands off
    w = np.array(head('wrist' + s)); K = {f: np.array(head(f'finger{f}-1' + s)) for f in range(2, 6)}; along = np.mean(list(K.values()), axis=0) - w; along /= np.linalg.norm(along)
    ax = K[2] - K[5]; ax -= along * (ax @ along); ax /= np.linalg.norm(ax); pn = np.cross(along, ax); th = np.array(head('finger1-3' + s, True)); pn *= np.sign(pn @ (th - w)) or 1; sg = 1 if np.dot(np.cross(ax, along), pn) > 0 else -1
    for f, (a1, a2, a3), sp in ((2, (4, 20, 16), 3), (3, (7, 23, 18), 0), (4, (11, 25, 19), -3), (5, (14, 25, 18), -8)):
        b = f'finger{f}-1' + s; d = np.array(head(f'finger{f}-3' + s, True)) - np.array(head(b)); bend(b, (math.degrees(math.atan2(d @ ax, d @ along)) - sp) * -np.sign(np.cross(along, ax) @ pn), pn)
        for j, a in ((1, a1), (2, a2), (3, a3)): bend(f'finger{f}-{j}' + s, a * sg, ax)
    for j, a in ((2, 9), (3, 12)): t = np.array(head(f'finger1-{j}' + s, True)) - np.array(head(f'finger1-{j}' + s)); hx = np.cross(t, along); hx /= np.linalg.norm(hx); bend(f'finger1-{j}' + s, a, hx)
next(m for m in h.modifiers if m.type == 'MASK').show_viewport = True
J = {pb.name: [list(head(pb.name)), list(head(pb.name, True))] for pb in rig.pose.bones}; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
o = bpy.data.objects.new('Body', me); bpy.context.scene.collection.objects.link(o); me.transform(h.matrix_world)
for g in h.vertex_groups:
    if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
co = np.array([v.co[:] for v in me.vertices]); lo = co[:, 2].min(); co[:, 2] -= lo; J = {k: [[a[0], a[1], a[2] - lo], [b[0], b[1], b[2] - lo]] for k, (a, b) in J.items()}; me.vertices.foreach_set('co', co.ravel()); me.update()
def wid(z, lim=1.): q = co[(np.abs(co[:, 2] - z) < .012) & (np.abs(co[:, 0]) < lim)]; return (round(float(np.ptp(q[:, 0])), 3), round(float(np.ptp(q[:, 1])), 3))
H = co[:, 2].max(); print('BODY', len(me.vertices), 'height', H.round(3), 'shoulder joints', round(2 * J['upperarm01.L'][0][0], 3), 'z', round(J['upperarm01.L'][0][2], 3), 'waist', wid(1.02, .2), 'hips', wid(.88, .24), 'neck', wid(J['neck01'][0][2] + .035, .1), 'head', wid(J['eye.L'][0][2] + .03, .1))
for k in ('head', 'neck01', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'finger3-3.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05', 'spine03', 'eye.L', 'jaw'): print(k, np.round(J[k][0], 3))
name = sys.argv[sys.argv.index('--probe') + 1] if '--probe' in sys.argv else 'body'; (P / f'work/{name}_joints.json').write_text(json.dumps(J)); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/{name}.blend'))
