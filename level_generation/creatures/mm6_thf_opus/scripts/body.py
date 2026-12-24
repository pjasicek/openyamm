"""Step 1a: the man under the clothes. MPFB (MakeHuman, CC0) base body with the thief's build and face, arms hanging as in the native stand,
both hands relaxed (the clips close them round the daggers). Writes work/body.blend ('Body') and body_joints.json."""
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
A = T['pose']; sn, cs = lambda d: math.sin(math.radians(d)), lambda d: math.cos(math.radians(d))
for s, k in (('.L', 1), ('.R', -1)):
    aim('upperarm01' + s, ('lowerarm01' + s,), (k * sn(A['upper']), A['upper_y'], -cs(A['upper'])))
    aim('lowerarm01' + s, ('wrist' + s,), (k * sn(A['lower']), A['lower_y'], -cs(A['lower'])))
    aim('upperleg01' + s, ('lowerleg01' + s,), (k * sn(A['leg']), -0.01, -cs(A['leg'])))
    aim('lowerleg01' + s, ('foot' + s,), (k * sn(A['leg'] * .8), 0.03, -cs(A['leg'] * .8)))
def hand(s):
    w = np.array(head('wrist' + s)); K = {f: np.array(head(f'finger{f}-1' + s)) for f in range(2, 6)}; along = np.mean(list(K.values()), axis=0) - w; along /= np.linalg.norm(along)
    ax = K[2] - K[5]; ax -= along * (ax @ along); ax /= np.linalg.norm(ax); pn = np.cross(along, ax); th = np.array(head('finger1-3' + s, True)); pn *= np.sign(pn @ (th - w)) or 1
    return w, K, along, ax, pn, 1 if np.dot(np.cross(ax, along), pn) > 0 else -1
# the left hand: neutral roll, fingers curl more towards the little one, the thumb lies beside the first finger
for s in ('.L', '.R'):
    w, K, along, ax, pn, sg = hand(s)
    for f, (a1, a2, a3), sp in ((2, (14, 20, 12), 2), (3, (19, 25, 14), 0), (4, (23, 28, 16), -2), (5, (26, 30, 18), -5)):
        b = f'finger{f}-1' + s; d = np.array(head(f'finger{f}-3' + s, True)) - np.array(head(b)); bend(b, (math.degrees(math.atan2(d @ ax, d @ along)) * .62 - sp * .3) * -np.sign(np.cross(along, ax) @ pn), pn)      # less splay than the base mesh
        for j, a in ((1, a1), (2, a2), (3, a3)): bend(f'finger{f}-{j}' + s, a * sg, ax)
    gl = np.array(head('finger2-1' + s)) + along * .012 + pn * .022
    for b, st in (('finger1-1' + s, 10), ('finger1-2' + s, 12), ('finger1-3' + s, 8)):
        t0 = np.array(head('finger1-3' + s, True)); a_ = np.array(head(b)); x_ = np.cross(t0 - a_, gl - a_); n_ = np.linalg.norm(x_); ang = math.degrees(math.asin(min(1, n_ / np.linalg.norm(t0 - a_) / np.linalg.norm(gl - a_)))); bend(b, min(st, ang), x_ / n_)
next(m for m in h.modifiers if m.type == 'MASK').show_viewport = True
J = {pb.name: [list(head(pb.name)), list(head(pb.name, True))] for pb in rig.pose.bones}
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
o = bpy.data.objects.new('Body', me); bpy.context.scene.collection.objects.link(o); me.transform(h.matrix_world)
for g in h.vertex_groups:
    if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
co = np.array([v.co[:] for v in me.vertices]); lo = co[:, 2].min(); co[:, 2] -= lo
J = {k: [[a[0], a[1], a[2] - lo], [b[0], b[1], b[2] - lo]] for k, (a, b) in J.items()}
me.vertices.foreach_set('co', co.ravel()); me.update()
tri = np.array([p.vertices[:3] for p in me.polygons])
def wid(z, lim=1.):                                        # width and depth of the skin at a height: the build is tuned against the sprite's widths
    q = co[(np.abs(co[:, 2] - z) < .012) & (np.abs(co[:, 0]) < lim)]; return (round(float(np.ptp(q[:, 0])), 3), round(float(np.ptp(q[:, 1])), 3))
print('WIDTH shoulder joints', round(2 * J['upperarm01.L'][0][0], 3), 'armpit', wid(J['upperarm01.L'][0][2] - .10, J['upperarm01.L'][0][0] - .005), 'under chest', wid(1.25, .2), 'waist', wid(1.11, .2), 'hips', wid(.95, .24), 'neck', wid(J['neck01'][0][2] + .035, .1), 'head', wid(J['eye.L'][0][2] - .02, .085))
q = co[(np.abs(co[:, 2] - .80) < .01) & (co[:, 0] > .02) & (co[:, 0] < .3)]; print('THIGH', np.ptp(q[:, 0]).round(3), 'knee', np.ptp(co[(np.abs(co[:, 2] - J['lowerleg01.L'][0][2]) < .01) & (co[:, 0] > .02) & (co[:, 0] < .3)][:, 0]).round(3), 'height', co[:, 2].max().round(3), 'hip z', round(J['upperleg01.L'][0][2], 3))
if '--probe' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/tmp' / (Path(next(a for a in sys.argv if a.endswith('.json'))).stem + '.blend'))); sys.exit()
(P / 'work/body_joints.json').write_text(json.dumps(J))
print('BODY', len(me.vertices), len(me.polygons), co.min(0).round(3), co.max(0).round(3))
for k in ('head', 'neck01', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05', 'eye.L'): print(k, np.round(J[k][0], 3))
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/body.blend'))
