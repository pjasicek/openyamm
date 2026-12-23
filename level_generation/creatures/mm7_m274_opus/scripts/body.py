"""Step 1a: the man under the clothes. MPFB (MakeHuman, CC0) base body with this sorcerer's build and face, posed like the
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
macro = {"gender": 1.0, "age": 0.68, "muscle": 0.62, "weight": 0.50, "proportions": 0.70, "height": 0.575, "cupsize": 0.5,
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
for s in ('.L', '.R'): rig.pose.bones['wrist' + s].scale = (1.09,) * 3
bpy.context.view_layer.update()
ARM = json.loads((P / 'scripts/pose.json').read_text()) if (P / 'scripts/pose.json').exists() else {}
for s, k in (('.L', 1), ('.R', -1)):
    ua, fa = ARM.get('upper', 43), ARM.get('lower', 40)     # degrees out from straight down
    aim('upperarm01' + s, ('lowerarm01' + s,), (k * math.sin(math.radians(ua)), 0.02, -math.cos(math.radians(ua))))
    aim('lowerarm01' + s, ('wrist' + s,), (k * math.sin(math.radians(fa)), -0.10, -math.cos(math.radians(fa))))
    lg = ARM.get('leg', 10)
    aim('upperleg01' + s, ('lowerleg01' + s,), (k * math.sin(math.radians(lg)), -0.01, -math.cos(math.radians(lg))))
    aim('lowerleg01' + s, ('foot' + s,), (k * math.sin(math.radians(lg * .8)), 0.03, -math.cos(math.radians(lg * .8))))
# the left hand closes round the staff (native and masters: staff in his left hand)
s = '.L'; w = np.array(head('wrist' + s)); K = {f: np.array(head(f'finger{f}-1' + s)) for f in range(2, 6)}; along = np.mean(list(K.values()), axis=0) - w; along /= np.linalg.norm(along)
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
gc = np.mean(cs, axis=0); tilt = cs[0] - cs[3]; tilt /= np.linalg.norm(tilt); RAD = min(.0145, np.mean(rs) - .0082); print('GRIP', gc.round(3), tilt.round(2), 'channel mm', (np.array(rs) * 1000).round(1), 'handle', round(RAD * 1000, 1))
mid2 = (np.array(head('finger2-2' + s)) + np.array(head('finger2-2' + s, True))) / 2; o_ = mid2 - cs[0]; o_ /= np.linalg.norm(o_); goal = mid2 + o_ * .019 - tilt * .012
T0 = [np.array(head('finger1-1' + s)), np.array(head('finger1-2' + s)), np.array(head('finger1-3' + s)), np.array(head('finger1-3' + s, True))]      # the thumb closes over the first two fingers
def rv(r):
    a = np.linalg.norm(r); return np.eye(3) if a < 1e-9 else np.array(Matrix.Rotation(a, 3, Vector(r / a)))
def thumbs(x):
    A = [rv(x[3 * i:3 * i + 3]) for i in range(3)]; q = [T0[0]]; M = np.eye(3); M = A[0]; q.append(q[0] + M @ (T0[1] - T0[0])); M = A[1] @ M; q.append(q[1] + M @ (T0[2] - T0[1])); M = A[2] @ M; q.append(q[2] + M @ (T0[3] - T0[2])); return q
def far(p): v = p - gc; v = v - tilt * (v @ tilt); return np.linalg.norm(v)
def res(x):
    q = thumbs(x); r = [*(60 * (q[3] - goal))]
    for a_, b_, u in ((1, 2, .5), (1, 2, 1), (2, 3, .4), (2, 3, .75)): r.append(90 * min(0, far(q[a_] * (1 - u) + q[b_] * u) - RAD - .0105))
    for f in (2, 3):                                      # not inside the fingers it lies on
        a_, b_ = np.array(head(f'finger{f}-2' + s)), np.array(head(f'finger{f}-2' + s, True))
        for u in (.3, .6, 1): p = q[2] * (1 - u) + q[3] * u; t = np.clip((p - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1); r.append(90 * min(0, np.linalg.norm(p - a_ - (b_ - a_) * t) - .0165))
    return np.r_[r, .10 * x[:3], .13 * x[3:]]
x = np.zeros(9)
for it in range(80):                                       # damped Gauss-Newton
    r0 = res(x); Jc = np.array([(res(x + np.eye(9)[k] * 1e-4) - r0) / 1e-4 for k in range(9)]).T; dx = np.linalg.solve(Jc.T @ Jc + .02 * np.eye(9), -Jc.T @ r0); x = x + dx * min(1, .25 / (np.abs(dx).max() + 1e-9))
print('THUMB rot deg', np.degrees(x).round(), 'tip to goal mm', (np.linalg.norm(thumbs(x)[3] - goal) * 1000).round(1))
for i, b in enumerate(('finger1-1', 'finger1-2', 'finger1-3')):
    a_ = np.linalg.norm(x[3 * i:3 * i + 3])
    if a_ > 1e-4: bend(b + s, math.degrees(a_), x[3 * i:3 * i + 3] / a_)
GRIP = {'centre': list(map(float, gc)), 'axis': list(map(float, tilt)), 'palm': list(map(float, pn)), 'along': list(map(float, along)), 'radius': float(RAD)}
# the free right hand hangs half open, fingers curled a little more towards the little finger (as in the sprite)
s = '.R'; w = np.array(head('wrist' + s)); K = {f: np.array(head(f'finger{f}-1' + s)) for f in range(2, 6)}; along = np.mean(list(K.values()), axis=0) - w; along /= np.linalg.norm(along)
ax_ = K[2] - K[5]; ax_ -= along * (ax_ @ along); ax_ /= np.linalg.norm(ax_); pn = np.cross(along, ax_); thumb = np.array(head('finger1-3' + s, True)); pn *= np.sign(pn @ (thumb - w)) or 1; sg = 1 if np.dot(np.cross(ax_, along), pn) > 0 else -1
for f, (a1, a2, a3) in {2: (8, 14, 8), 3: (13, 19, 11), 4: (17, 23, 13), 5: (20, 24, 14)}.items():
    for j, d_ in ((1, a1), (2, a2), (3, a3)): bend(f'finger{f}-{j}' + s, d_ * sg, ax_)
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
