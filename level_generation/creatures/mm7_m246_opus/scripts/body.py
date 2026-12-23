"""Step 1a: the goblin under his armour. MPFB (MakeHuman, CC0) base body with his build and face, posed like the masters; the right
fist closed round the sword grip, the left hand half open. Writes work/body.blend ('Body', posed), body_joints.json, grip.json."""
import bpy, json, math, os
from pathlib import Path
import numpy as np
import addon_utils
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
macro = {"gender": 1.0, "age": 0.55, "muscle": 0.92, "weight": 0.72, "proportions": 0.62, "height": 0.55, "cupsize": 0.5,
         "firmness": 0.5, "race": {"asian": 0.0, "caucasian": 0.45, "african": 0.55}}
h = HumanService.create_human(macro_detail_dict=macro)
data = Path(os.environ['BLENDER_USER_EXTENSIONS']) / 'blender_org/mpfb/data/targets'
for name, value in json.loads((P / 'scripts/face_targets.json').read_text()).items():
    hits = list(data.glob(f'**/{name}.target*')); assert hits, name
    if value: TargetService.load_target(h, str(hits[0]), weight=value, name=name)
rig = HumanService.add_builtin_rig(h, "default"); bpy.context.view_layer.update()
def head(b, tail=False):
    pb = rig.pose.bones[b]; return rig.matrix_world @ (pb.tail if tail else pb.head)
A = lambda *a: np.array(head(*a))
def put(bone, q, a):
    pb = rig.pose.bones[bone]; m = Matrix.Translation(a) @ q @ Matrix.Translation(-a) @ rig.matrix_world @ pb.matrix
    pb.matrix = rig.matrix_world.inverted() @ m; bpy.context.view_layer.update()
def aim(bone, child_tail, direction):
    a = head(bone); d = (head(*child_tail) - a).normalized(); put(bone, d.rotation_difference(Vector(direction).normalized()).to_matrix().to_4x4(), a)
def bend(bone, deg, axis): put(bone, Matrix.Rotation(math.radians(deg), 4, Vector(axis)), head(bone))
AR = json.loads((P / 'scripts/pose.json').read_text())
for s, k in (('.L', 1), ('.R', -1)):
    ua, fa, lg = (math.radians(AR[x]) for x in ('upper', 'lower', 'leg'))
    aim('upperarm01' + s, ('lowerarm01' + s,), (k * math.sin(ua), .02, -math.cos(ua))); aim('lowerarm01' + s, ('wrist' + s,), (k * math.sin(fa), -.10, -math.cos(fa)))
    aim('upperleg01' + s, ('lowerleg01' + s,), (k * math.sin(lg), -.01, -math.cos(lg))); aim('lowerleg01' + s, ('foot' + s,), (k * math.sin(lg * .7), .03, -math.cos(lg * .7)))
def hand_axes(s):
    w = A('wrist' + s); K = {f: A(f'finger{f}-1' + s) for f in range(2, 6)}; al = np.mean(list(K.values()), axis=0) - w; al /= np.linalg.norm(al)
    ax = K[2] - K[5]; ax -= al * (ax @ al); ax /= np.linalg.norm(ax); pn = np.cross(al, ax); pn *= np.sign(pn @ (A('finger1-3' + s, True) - w)) or 1
    return w, K, al, ax, pn, (1 if np.dot(np.cross(ax, al), pn) > 0 else -1)
CURL = {'.R': {2: (56, 84, 46), 3: (64, 88, 50), 4: (70, 88, 50), 5: (74, 86, 48)}, '.L': {2: (16, 24, 14), 3: (24, 30, 18), 4: (31, 34, 20), 5: (36, 36, 22)}}
GRIP = {}
for s in ('.R', '.L'):
    w, K, al, ax, pn, sg = hand_axes(s)
    for f in range(2, 6):                                  # take most of the splay out first, or a curled finger swings sideways
        d = A(f'finger{f}-3' + s, True) - A(f'finger{f}-1' + s); a = math.degrees(math.atan2(d @ ax, d @ al)); keep = (3.5 - f) * 2.2 if s == '.L' else 0; bend(f'finger{f}-1' + s, (a - keep) * -np.sign(np.cross(al, ax) @ pn), pn)
    for f, an in CURL[s].items():
        for j, d_ in enumerate(an): bend(f'finger{f}-{j + 1}' + s, d_ * sg, ax)
    GRIP[s] = {'palm': pn.tolist(), 'along': al.tolist(), 'knuckles': ax.tolist(), 'sign': sg}
s = '.R'; w, K, along, ax_, pn, sg = hand_axes(s); G_ = GRIP[s]; along, ax_, pn = (np.array(G_[k]) for k in ('along', 'knuckles', 'palm'))
# the grip is the channel the fingers leave: a circle through each finger's joints and the palm, seen along the knuckles
cs, rs = [], []
for f in range(2, 6):
    p = np.array([K[f] + pn * .004, *(A(f'finger{f}-{j}' + s, t) for j, t in ((1, True), (2, True), (3, True)))]); u, v = p @ along, p @ pn
    x_ = np.linalg.lstsq(np.c_[2 * u, 2 * v, np.ones(4)], u * u + v * v, rcond=None)[0]; cs.append(along * x_[0] + pn * x_[1] + ax_ * (K[f] @ ax_)); rs.append(math.sqrt(x_[2] + x_[0] ** 2 + x_[1] ** 2))
gc = np.mean(cs, axis=0); tilt = cs[0] - cs[3]; tilt /= np.linalg.norm(tilt); RAD = min(.0175, np.mean(rs) - .0095); print('GRIP', gc.round(3), tilt.round(2), 'channel mm', (np.array(rs) * 1000).round(1), 'handle', round(RAD * 1000, 1))
mid2 = (A('finger2-2' + s) + A('finger2-2' + s, True)) / 2; o_ = mid2 - cs[0]; o_ /= np.linalg.norm(o_); goal = mid2 + o_ * .021 - tilt * .012
for rnd in range(3):                                       # the thumb lies across the first two fingers
    for b, st in (('finger1-1' + s, 9), ('finger1-2' + s, 12), ('finger1-3' + s, 14)):
        t0 = A('finger1-3' + s, True); a_ = A(b); x_ = np.cross(t0 - a_, goal - a_); ang = math.degrees(math.asin(min(1, np.linalg.norm(x_) / np.linalg.norm(t0 - a_) / np.linalg.norm(goal - a_))))
        if ang > 1: bend(b, min(st, ang), x_ / np.linalg.norm(x_))
G = {'centre': gc.tolist(), 'axis': tilt.tolist(), 'palm': pn.tolist(), 'along': along.tolist(), 'radius': float(RAD), 'left': GRIP['.L']}
next(m for m in h.modifiers if m.type == 'MASK').show_viewport = True
J = {pb.name: [list(head(pb.name)), list(head(pb.name, True))] for pb in rig.pose.bones}
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
o = bpy.data.objects.new('Body', me); bpy.context.scene.collection.objects.link(o); me.transform(h.matrix_world)
for g in h.vertex_groups:
    if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
co = np.array([v.co[:] for v in me.vertices]); lo = co[:, 2].min(); co[:, 2] -= lo; J = {k: [[a[0], a[1], a[2] - lo], [b[0], b[1], b[2] - lo]] for k, (a, b) in J.items()}; G['centre'][2] -= lo
# goblin ears: the ear itself is drawn out to a long point, up, back and outwards
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
eye = np.array(J['eye.L'][0]); idx = {g.name: g.index for g in o.vertex_groups}
for k in (1, -1):
    hd = (co[:, 2] > eye[2] - .10) & (co[:, 2] < eye[2] + .10); side = hd & (co[:, 0] * k > 0); skull = np.percentile(co[side & (np.abs(co[:, 1] - eye[1] - .10) < .05)][:, 0] * k, 60)
    ear = side & (co[:, 1] > eye[1] + .055) & (co[:, 1] < eye[1] + .17) & (co[:, 0] * k > skull - .012); q = co[ear]; z0, z1 = q[:, 2].min(), q[:, 2].max(); print('EAR', k, ear.sum(), 'skull', skull.round(3), 'z', z0.round(3), z1.round(3), 'x', (q[:, 0] * k).max().round(3))
    off = ss(.002, .014, q[:, 0] * k - skull); up = ss(.30, 1, (q[:, 2] - z0) / (z1 - z0)); m = off * up; c = q[m > .5][:, 1].mean()
    q[:, 2] += m * .048; q[:, 1] += m * .034 - m * (q[:, 1] - c) * .40; q[:, 0] += k * (m * .040 + off * .012); co[ear] = q
me.vertices.foreach_set('co', co.ravel()); me.update()
(P / 'work/grip.json').write_text(json.dumps(G)); (P / 'work/body_joints.json').write_text(json.dumps(J))
print('BODY', len(co), len(me.polygons), co.min(0).round(3), co.max(0).round(3))
for k in ('head', 'eye.L', 'neck01', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05'): print(k, np.round(J[k][0], 3))
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/body.blend'))
