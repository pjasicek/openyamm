"""Step 1a: the man under the clothes. MPFB (MakeHuman, CC0) base body with this pirate's build and face, posed like the
masters. Writes work/body.blend with one object 'Body' (posed, no modifiers) and work/body_joints.json."""
import bpy, json, math, sys
from pathlib import Path
import numpy as np
import addon_utils
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
macro = {"gender": 1.0, "age": 0.62, "muscle": 0.74, "weight": 0.55, "proportions": 0.72, "height": 0.56, "cupsize": 0.5,
         "firmness": 0.5, "race": {"asian": 0.0, "caucasian": 1.0, "african": 0.0}}
h = HumanService.create_human(macro_detail_dict=macro)
targets = P / 'scripts/face_targets.json'
import os
data = Path(os.environ['BLENDER_USER_EXTENSIONS']) / 'blender_org/mpfb/data/targets'
for name, value in (json.loads(targets.read_text()) if targets.exists() else {}).items():
    hits = list(data.glob(f'**/{name}.target*'))
    assert hits, name
    TargetService.load_target(h, str(hits[0]), weight=value, name=name)
rig = HumanService.add_builtin_rig(h, "default")
bpy.context.view_layer.update()
def head(b, tail=False):
    pb = rig.pose.bones[b]; return rig.matrix_world @ (pb.tail if tail else pb.head)
def aim(bone, child_tail, direction):
    """Swing a bone so that it points along a world direction."""
    pb = rig.pose.bones[bone]; a = head(bone); d = (head(*child_tail) - a).normalized()
    q = d.rotation_difference(Vector(direction).normalized())
    m = rig.matrix_world @ pb.matrix
    m = Matrix.Translation(a) @ q.to_matrix().to_4x4() @ Matrix.Translation(-a) @ m
    pb.matrix = rig.matrix_world.inverted() @ m; bpy.context.view_layer.update()
ARM = json.loads((P / 'scripts/pose.json').read_text()) if (P / 'scripts/pose.json').exists() else {}
for s, k in (('.L', 1), ('.R', -1)):
    ua, fa = ARM.get('upper', 43), ARM.get('lower', 40)     # degrees out from straight down
    aim('upperarm01' + s, ('lowerarm01' + s,), (k * math.sin(math.radians(ua)), 0.02, -math.cos(math.radians(ua))))
    aim('lowerarm01' + s, ('wrist' + s,), (k * math.sin(math.radians(fa)), -0.10, -math.cos(math.radians(fa))))
    lg = ARM.get('leg', 10)
    aim('upperleg01' + s, ('lowerleg01' + s,), (k * math.sin(math.radians(lg)), -0.01, -math.cos(math.radians(lg))))
    aim('lowerleg01' + s, ('foot' + s,), (k * math.sin(math.radians(lg * .8)), 0.03, -math.cos(math.radians(lg * .8))))
# the right hand closes round the cutlass grip (the donor rig has no fingers, so the fist is part of the rest pose)
s = '.R'; w = np.array(head('wrist' + s)); K = {f: np.array(head(f'finger{f}-1' + s)) for f in range(2, 6)}; along = np.mean(list(K.values()), axis=0) - w; along /= np.linalg.norm(along)
ax_ = K[2] - K[5]; ax_ -= along * (ax_ @ along); ax_ /= np.linalg.norm(ax_); pn = np.cross(along, ax_); thumb = np.array(head('finger1-3' + s, True)); pn *= np.sign(pn @ (thumb - w)) or 1
def bend(bone, deg, axis):
    pb = rig.pose.bones[bone]; a = head(bone); m = Matrix.Translation(a) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-a) @ rig.matrix_world @ pb.matrix; pb.matrix = rig.matrix_world.inverted() @ m; bpy.context.view_layer.update()
sg = 1 if np.dot(np.cross(ax_, along), pn) > 0 else -1
for f in range(2, 6):                                     # take the splay out first, or a curled finger swings sideways
    b = f'finger{f}-1' + s; d = np.array(head(f'finger{f}-3' + s, True)) - np.array(head(b)); x_ = pn; u, v = d @ along, d @ ax_; bend(b, math.degrees(math.atan2(v, u)) * -np.sign(np.cross(along, ax_) @ pn), pn)
for f, (a1, a2, a3) in {2: (56, 84, 46), 3: (64, 88, 50), 4: (70, 88, 50), 5: (74, 86, 48)}.items():
    for j, d_ in ((1, a1), (2, a2), (3, a3)): bend(f'finger{f}-{j}' + s, d_ * sg, ax_)
# the grip is the channel the fingers leave: a circle through each finger's joints and the palm, seen along the knuckles
cs = []; rs = []
for f in range(2, 6):
    p = np.array([K[f] + pn * .004, *(np.array(head(f'finger{f}-{j}' + s, t)) for j, t in ((1, True), (2, True), (3, True)))]); u, v = p @ along, p @ pn
    A = np.c_[2 * u, 2 * v, np.ones(4)]; x_ = np.linalg.lstsq(A, u * u + v * v, rcond=None)[0]; cs.append(along * x_[0] + pn * x_[1] + ax_ * (K[f] @ ax_)); rs.append(math.sqrt(x_[2] + x_[0] ** 2 + x_[1] ** 2))
gc = np.mean(cs, axis=0); tilt = cs[0] - cs[3]; tilt /= np.linalg.norm(tilt); RAD = min(.0155, np.mean(rs) - .0082); print('GRIP', gc.round(3), tilt.round(2), 'channel mm', (np.array(rs) * 1000).round(1), 'handle', round(RAD * 1000, 1))
mid2 = (np.array(head('finger2-2' + s)) + np.array(head('finger2-2' + s, True))) / 2; o_ = mid2 - cs[0]; o_ /= np.linalg.norm(o_); goal = mid2 + o_ * .019 - tilt * .012
for rnd in range(3):                                      # the thumb lies across the first two fingers
    for b, st in (('finger1-1' + s, 9), ('finger1-2' + s, 12), ('finger1-3' + s, 14)):
        t0 = np.array(head('finger1-3' + s, True)); a_ = np.array(head(b)); x_ = np.cross(t0 - a_, goal - a_); ang = math.degrees(math.asin(min(1, np.linalg.norm(x_) / np.linalg.norm(t0 - a_) / np.linalg.norm(goal - a_))))
        if ang > 1: bend(b, min(st, ang), x_ / np.linalg.norm(x_))
GRIP = {'centre': list(map(float, gc)), 'axis': list(map(float, tilt)), 'palm': list(map(float, pn)), 'along': list(map(float, along)), 'radius': float(RAD)}
mask = next(m for m in h.modifiers if m.type == 'MASK'); mask.show_viewport = True
J = {pb.name: [list(head(pb.name)), list(head(pb.name, True))] for pb in rig.pose.bones}
me = bpy.data.meshes.new_from_object(h.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True,
                                     depsgraph=bpy.context.evaluated_depsgraph_get())
o = bpy.data.objects.new('Body', me); bpy.context.scene.collection.objects.link(o); me.transform(h.matrix_world)
for g in h.vertex_groups:
    if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
co = np.array([v.co[:] for v in me.vertices]); lo = co[:, 2].min(); me.transform(Matrix.Translation((0, 0, -lo)))
J = {k: [[a[0], a[1], a[2] - lo], [b[0], b[1], b[2] - lo]] for k, (a, b) in J.items()}
GRIP['centre'][2] -= lo; (P / 'work/grip.json').write_text(json.dumps(GRIP)); (P / 'work/body_joints.json').write_text(json.dumps(J))
co = np.array([v.co[:] for v in me.vertices]); print('BODY', len(me.vertices), len(me.polygons), co.min(0).round(3), co.max(0).round(3))
for k in ('head', 'neck01', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05'): print(k, np.round(J[k][0], 3))
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/body.blend'))
