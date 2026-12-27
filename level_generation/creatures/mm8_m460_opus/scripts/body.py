"""Step 1a: the man under the clothes. MPFB (MakeHuman, CC0) base body with this cleric's build and face. Rest pose near the sprite's stand: right arm stretched out and forward with the hand closed round
the staff, left arm hanging a little away from the body with a relaxed hand, bare feet on the floor. Writes work/body.blend ('Body'), work/body_joints.json, work/grip.json (staff in the right hand)."""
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
ARM = {'.L': ((.50, -.02, -.87), (.40, -.46, -.79)), '.R': ((-.50, -.52, -.69), (-.52, -.85, -.06))}      # directions of upper arm and forearm
for s, k in (('.L', 1), ('.R', -1)):
    aim('upperarm01' + s, ('lowerarm01' + s,), ARM[s][0]); aim('lowerarm01' + s, ('wrist' + s,), ARM[s][1])
    aim('upperleg01' + s, ('lowerleg01' + s,), (k * sn(lg), -0.01, -cs(lg))); aim('lowerleg01' + s, ('foot' + s,), (k * sn(lg * .8), 0.03, -cs(lg * .8)))
def hand(s):
    w = np.array(head('wrist' + s)); K = {f: np.array(head(f'finger{f}-1' + s)) for f in range(2, 6)}; along = np.mean(list(K.values()), axis=0) - w; along /= np.linalg.norm(along)
    ax = K[2] - K[5]; ax -= along * (ax @ along); ax /= np.linalg.norm(ax); pn = np.cross(along, ax); th = np.array(head('finger1-3' + s, True)); pn *= np.sign(pn @ (th - w)) or 1
    return w, K, along, ax, pn, 1 if np.dot(np.cross(ax, along), pn) > 0 else -1
UPS = {'.R': (-.10, -.12, 1.), '.L': (-.55, -.75, .35)}     # where the thumb side points: up along the staff; the free hand's palm looks at the thigh
for s in ('.L', '.R'):
    w, K, along, ax, pn, sg = hand(s); fd = np.array(ARM[s][1]); fd /= np.linalg.norm(fd); up = np.array(UPS[s]); up = up - fd * (up @ fd); up /= np.linalg.norm(up)
    q = Vector(along).rotation_difference(Vector(fd)); ax2 = np.array(q @ Vector(ax)); a0 = math.degrees(math.atan2(np.cross(ax2, up) @ fd, ax2 @ up)); print('roll of the forearm', s, round(a0))
    bend('lowerarm02' + s, a0 * .5, fd); bend('wrist' + s, a0 * .5, fd); w, K, along, ax, pn, sg = hand(s); q = Vector(along).rotation_difference(Vector(fd)); x_, an = q.to_axis_angle(); bend('wrist' + s, math.degrees(an), x_)
    if s == '.L': w, K, along, ax, pn, sg = hand(s); bend('wrist' + s, 8 * sg, ax)
s = '.L'; w, K, along, ax, pn, sg = hand(s)
for f, cu, sp in ((2, (10, 18, 10), 4), (3, (15, 22, 13), 0), (4, (19, 25, 15), -4), (5, (22, 27, 16), -9)):
    b = f'finger{f}-1' + s; d = np.array(head(f'finger{f}-3' + s, True)) - np.array(head(b)); now = math.degrees(math.atan2(d @ ax, d @ along)); bend(b, (now - sp) * -np.sign(np.cross(along, ax) @ pn), pn)
    for j, a in zip((1, 2, 3), cu): bend(f'finger{f}-{j}' + s, a * sg, ax)
# the right hand closes round the staff
s = '.R'; w, K, along, ax_, pn, sg = hand(s)
for f in range(2, 6):                                     # take the splay out first, or a curled finger swings sideways
    b = f'finger{f}-1' + s; d = np.array(head(f'finger{f}-3' + s, True)) - np.array(head(b)); u, v = d @ along, d @ ax_; bend(b, math.degrees(math.atan2(v, u)) * -np.sign(np.cross(along, ax_) @ pn), pn)
for f, (a1, a2, a3) in {2: (56, 84, 46), 3: (64, 88, 50), 4: (70, 88, 50), 5: (74, 86, 48)}.items():
    for j, d_ in ((1, a1), (2, a2), (3, a3)): bend(f'finger{f}-{j}' + s, d_ * sg, ax_)
cs_ = []; rs = []                                          # the grip is the channel the fingers leave: a circle through each finger's joints and the palm, seen along the knuckles
for f in range(2, 6):
    p = np.array([K[f] + pn * .004, *(np.array(head(f'finger{f}-{j}' + s, t)) for j, t in ((1, True), (2, True), (3, True)))]); u, v = p @ along, p @ pn
    A = np.c_[2 * u, 2 * v, np.ones(4)]; x_ = np.linalg.lstsq(A, u * u + v * v, rcond=None)[0]; cs_.append(along * x_[0] + pn * x_[1] + ax_ * (K[f] @ ax_)); rs.append(math.sqrt(x_[2] + x_[0] ** 2 + x_[1] ** 2))
gc = np.mean(cs_, axis=0); tilt = cs_[0] - cs_[3]; tilt /= np.linalg.norm(tilt); RAD = min(.0150, np.mean(rs) - .0082); print('GRIP', gc.round(3), tilt.round(2), 'channel mm', (np.array(rs) * 1000).round(1), 'handle', round(RAD * 1000, 1))
mid2 = (np.array(head('finger2-2' + s)) + np.array(head('finger2-2' + s, True))) / 2; o_ = mid2 - cs_[0]; o_ /= np.linalg.norm(o_); goal = np.array(head('finger2-2' + s)) * .95 + np.array(head('finger2-2' + s, True)) * .05; goal = goal + (lambda u: u / np.linalg.norm(u))(goal - cs_[0]) * .0165 - tilt * .019
T0 = [np.array(head('finger1-1' + s)), np.array(head('finger1-2' + s)), np.array(head('finger1-3' + s)), np.array(head('finger1-3' + s, True))]      # the thumb closes over the first two fingers
def rv(r):
    a = np.linalg.norm(r); return np.eye(3) if a < 1e-9 else np.array(Matrix.Rotation(a, 3, Vector(r / a)))
def thumbs(x):
    A = [rv(x[3 * i:3 * i + 3]) for i in range(3)]; q = [T0[0]]; M = A[0]; q.append(q[0] + M @ (T0[1] - T0[0])); M = A[1] @ M; q.append(q[1] + M @ (T0[2] - T0[1])); M = A[2] @ M; q.append(q[2] + M @ (T0[3] - T0[2])); return q
def far(p): v = p - gc; v = v - tilt * (v @ tilt); return np.linalg.norm(v)
def res(x):
    q = thumbs(x); r = [*(60 * (q[3] - goal))]
    for a_, b_, u in ((1, 2, .5), (1, 2, 1), (2, 3, .4), (2, 3, .75)): r.append(90 * min(0, far(q[a_] * (1 - u) + q[b_] * u) - RAD - .0105))
    for f in (2, 3):                                      # not inside the fingers it lies on
        a_, b_ = np.array(head(f'finger{f}-2' + s)), np.array(head(f'finger{f}-2' + s, True))
        for u in (.3, .6, 1): p = q[2] * (1 - u) + q[3] * u; t = np.clip((p - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1); r.append(90 * min(0, np.linalg.norm(p - a_ - (b_ - a_) * t) - .0138))
    return np.r_[r, .06 * x[:3], .05 * x[3:]]
x = np.zeros(9)
for it in range(80):                                       # damped Gauss-Newton
    r0 = res(x); Jc = np.array([(res(x + np.eye(9)[k] * 1e-4) - r0) / 1e-4 for k in range(9)]).T; dx = np.linalg.solve(Jc.T @ Jc + .02 * np.eye(9), -Jc.T @ r0); x = x + dx * min(1, .25 / (np.abs(dx).max() + 1e-9))
print('THUMB rot deg', np.degrees(x).round(), 'tip to goal mm', (np.linalg.norm(thumbs(x)[3] - goal) * 1000).round(1))
for i, b in enumerate(('finger1-1', 'finger1-2', 'finger1-3')):
    a_ = np.linalg.norm(x[3 * i:3 * i + 3])
    if a_ > 1e-4: bend(b + s, math.degrees(a_), x[3 * i:3 * i + 3] / a_)
next(m for m in h.modifiers if m.type == 'MASK').show_viewport = True
J = {pb.name: [list(head(pb.name)), list(head(pb.name, True))] for pb in rig.pose.bones}
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
o = bpy.data.objects.new('Body', me); bpy.context.scene.collection.objects.link(o); me.transform(h.matrix_world)
for g in h.vertex_groups:
    if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
co = np.array([v.co[:] for v in me.vertices]); lo = co[:, 2].min(); co[:, 2] -= lo
J = {k: [[a[0], a[1], a[2] - lo], [b[0], b[1], b[2] - lo]] for k, (a, b) in J.items()}; gc = gc - [0, 0, lo]
(P / 'work/grip.json').write_text(json.dumps({'centre': list(map(float, gc)), 'axis': list(map(float, tilt)), 'palm': list(map(float, pn)), 'along': list(map(float, along)), 'radius': float(RAD)}))
me.vertices.foreach_set('co', co.ravel()); me.update()
def wid(z, lim=1.): q = co[(np.abs(co[:, 2] - z) < .012) & (np.abs(co[:, 0]) < lim)]; return (round(float(np.ptp(q[:, 0])), 3), round(float(np.ptp(q[:, 1])), 3))
(P / 'work/body_joints.json').write_text(json.dumps(J)); print('BODY', len(me.vertices), len(me.polygons), co.min(0).round(3), co.max(0).round(3), 'waist', wid(1.10, .19), 'chest', wid(1.30, .19), 'hips', wid(.95, .2))
for k in ('head', 'neck01', 'clavicle.L', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'upperarm01.R', 'lowerarm01.R', 'wrist.R', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05', 'spine03', 'eye.L'): print(k, np.round(J[k][0], 3))
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/body.blend'))
