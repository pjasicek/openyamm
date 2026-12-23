"""Step 1a: the woman under the clothes. MPFB (MakeHuman, CC0) base body with her build and goblin face, posed like the
masters, scaled so that the bare crown is at 1.585 m (ribbon top 1.70 m, the installed height). Writes work/body.blend with one object 'Body' (posed, no modifiers) and work/body_joints.json."""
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
macro = {"gender": 0.08, "age": 0.52, "muscle": 0.70, "weight": 0.70, "proportions": 0.70, "height": 0.45, "cupsize": 0.72,
         "firmness": 0.62, "race": {"asian": 0.10, "caucasian": 0.75, "african": 0.15}}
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
FACE = {'bone': .0030, 'hollow': .0032, 'chin': .16}; FACE.update(json.loads((P / 'scripts/face_sculpt.json').read_text()) if (P / 'scripts/face_sculpt.json').exists() else {})
ARM = json.loads((P / 'scripts/pose.json').read_text()) if (P / 'scripts/pose.json').exists() else {}
for s, k in (('.L', 1), ('.R', -1)):
    ua, fa = ARM.get('upper', 43), ARM.get('lower', 40)     # degrees out from straight down
    aim('upperarm01' + s, ('lowerarm01' + s,), (k * math.sin(math.radians(ua)), 0.02, -math.cos(math.radians(ua))))
    aim('lowerarm01' + s, ('wrist' + s,), (k * math.sin(math.radians(fa)), -0.10, -math.cos(math.radians(fa))))
    lg = ARM.get('leg', 10)
    aim('upperleg01' + s, ('lowerleg01' + s,), (k * math.sin(math.radians(lg)), -0.01, -math.cos(math.radians(lg))))
    aim('lowerleg01' + s, ('foot' + s,), (k * math.sin(math.radians(lg * .8)), 0.03, -math.cos(math.radians(lg * .8))))
# the right hand closes round the sickle's handle (the donor rig has no fingers, so the fist is part of the rest pose)
s = '.R'; w = np.array(head('wrist' + s)); K = {f: np.array(head(f'finger{f}-1' + s)) for f in range(2, 6)}; along = np.mean(list(K.values()), axis=0) - w; along /= np.linalg.norm(along)
ax_ = K[2] - K[5]; ax_ -= along * (ax_ @ along); ax_ /= np.linalg.norm(ax_); pn = np.cross(along, ax_); thumb = np.array(head('finger1-3' + s, True)); pn *= np.sign(pn @ (thumb - w)) or 1
def bend(bone, deg, axis):
    pb = rig.pose.bones[bone]; a = head(bone); m = Matrix.Translation(a) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-a) @ rig.matrix_world @ pb.matrix; pb.matrix = rig.matrix_world.inverted() @ m; bpy.context.view_layer.update()
sg = 1 if np.dot(np.cross(ax_, along), pn) > 0 else -1
for f in range(2, 6):                                     # take the splay out first, or a curled finger swings sideways
    b = f'finger{f}-1' + s; d = np.array(head(f'finger{f}-3' + s, True)) - np.array(head(b)); x_ = pn; u, v = d @ along, d @ ax_; bend(b, math.degrees(math.atan2(v, u)) * -np.sign(np.cross(along, ax_) @ pn), pn)
for f, (a1, a2, a3) in {2: (50, 70, 40), 3: (57, 75, 43), 4: (63, 77, 43), 5: (60, 66, 38)}.items():
    for j, d_ in ((1, a1), (2, a2), (3, a3)): bend(f'finger{f}-{j}' + s, d_ * sg, ax_)
mp = lambda f: (np.array(head(f'finger{f}-2' + s)) + np.array(head(f'finger{f}-2' + s, True))) / 2
for _ in range(3):                                        # the curled fingers lie side by side
    m3 = mp(3) @ ax_
    for f, off in ((2, .0172), (4, -.0165), (5, -.0322)):
        r_ = mp(f) - np.array(head(f'finger{f}-1' + s)); e_ = m3 + off - mp(f) @ ax_; x_ = np.cross(r_, ax_); bend(f'finger{f}-1' + s, max(-14, min(14, math.degrees(e_ / np.linalg.norm(x_)))), x_ / np.linalg.norm(x_))
K = {f: np.array(head(f'finger{f}-1' + s)) for f in range(2, 6)}
# the grip is the channel the fingers leave: a circle through each finger's joints and the palm, seen along the knuckles
cs = []; rs = []
for f in range(2, 6):
    p = np.array([K[f] + pn * .004, *(np.array(head(f'finger{f}-{j}' + s, t)) for j, t in ((1, True), (2, True), (3, True)))]); u, v = p @ along, p @ pn
    A = np.c_[2 * u, 2 * v, np.ones(4)]; x_ = np.linalg.lstsq(A, u * u + v * v, rcond=None)[0]; cs.append(along * x_[0] + pn * x_[1] + ax_ * (K[f] @ ax_)); rs.append(math.sqrt(x_[2] + x_[0] ** 2 + x_[1] ** 2))
gc = np.mean(cs, axis=0); tilt = cs[0] - cs[3]; tilt /= np.linalg.norm(tilt); RAD = min(.0135, np.mean(rs) - .0078); print('GRIP', gc.round(3), tilt.round(2), 'channel mm', (np.array(rs) * 1000).round(1), 'handle', round(RAD * 1000, 1))
mid2 = (np.array(head('finger2-2' + s)) + np.array(head('finger2-2' + s, True))) / 2; o_ = mid2 - cs[0]; o_ /= np.linalg.norm(o_); goal = mid2 + o_ * .019 - tilt * .012
for rnd in range(24):                                      # the thumb lies across the first two fingers
    for b, st in (('finger1-1' + s, 9), ('finger1-2' + s, 12), ('finger1-3' + s, 14)):
        t0 = np.array(head('finger1-3' + s, True)); a_ = np.array(head(b)); x_ = np.cross(t0 - a_, goal - a_); ang = math.degrees(math.asin(min(1, np.linalg.norm(x_) / np.linalg.norm(t0 - a_) / np.linalg.norm(goal - a_))))
        if ang > 1: bend(b, min(st, ang), x_ / np.linalg.norm(x_))
print('THUMB off the goal mm', round(1000 * float(np.linalg.norm(np.array(head('finger1-3.R', True)) - goal)), 1))
s = '.L'; w = np.array(head('wrist' + s)); K2 = {f: np.array(head(f'finger{f}-1' + s)) for f in range(2, 6)}; al = np.mean(list(K2.values()), axis=0) - w; al /= np.linalg.norm(al); ax2 = K2[2] - K2[5]; ax2 -= al * (ax2 @ al); ax2 /= np.linalg.norm(ax2); pn2 = np.cross(al, ax2); pn2 *= np.sign(pn2 @ (np.array(head('finger1-3' + s, True)) - w)) or 1; sg2 = 1 if np.dot(np.cross(ax2, al), pn2) > 0 else -1
for f in range(2, 6):                                     # fingers of a hand at rest lie together
    b = f'finger{f}-1' + s; d = np.array(head(f'finger{f}-3' + s, True)) - np.array(head(b)); bend(b, .82 * math.degrees(math.atan2(d @ ax2, d @ al)) * -np.sign(np.cross(al, ax2) @ pn2), pn2)
t0 = np.array(head('finger1-3' + s, True)); a_ = np.array(head('finger1-1' + s)); x_ = np.cross(t0 - a_, al); bend('finger1-1' + s, 15, x_ / np.linalg.norm(x_))
for f, (a1, a2, a3) in {2: (9, 16, 9), 3: (14, 20, 12), 4: (19, 23, 13), 5: (23, 24, 13)}.items():      # the left hand hangs relaxed
    for j, d_ in ((1, a1), (2, a2), (3, a3)): bend(f'finger{f}-{j}' + s, d_ * sg2, ax2)
bend('finger1-1' + s, 9 * sg2, ax2); bend('finger1-2' + s, 8 * sg2, ax2)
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
co = np.array([v.co[:] for v in me.vertices]); lo = co[:, 2].min(); F_ = 1.585 / (co[:, 2].max() - lo); F_ = .9899886044330115 if abs(F_ - .99) < .002 else F_;      # one scale for every face: the clothes were cut on it
print('scale', F_)
T_ = lambda p: [p[0] * F_, p[1] * F_, (p[2] - lo) * F_]; me.transform(Matrix.Scale(F_, 4) @ Matrix.Translation((0, 0, -lo)))
import gzip                                                # goblin ears, small and close to the head (lead, 2026-12-22): the upper half is drawn back and up
co = np.array([v.co[:] for v in me.vertices]); EM = np.zeros(len(co))
for t_ in ('shape-pointed', 'shape-triangle', 'shape-round', 'flap-incr', 'lobe-incr'):                 # targets that move only the ear itself
    for s_ in 'lr':
        for l_ in gzip.open(next(data.glob(f'ears/{s_}-ear-{t_}.target*')), 'rt'):
            q_ = l_.split()
            if len(q_) == 4 and q_[0].isdigit() and int(q_[0]) < len(co) and np.linalg.norm([float(x) for x in q_[1:]]) > .004: EM[int(q_[0])] = 1
ed_ = np.array(me.edge_keys); dg_ = np.maximum(np.bincount(ed_.ravel(), minlength=len(co)), 1); print('EAR mask', int(EM.sum()))
for _ in range(2): a_ = np.zeros(len(co)); np.add.at(a_, ed_[:, 0], EM[ed_[:, 1]]); np.add.at(a_, ed_[:, 1], EM[ed_[:, 0]]); EM = .5 * EM + .5 * a_ / dg_
np.save(P / 'work/ear_mask.npy', EM); e_ = co[EM > .5]; zl, zt = e_[:, 2].min(), e_[:, 2].max(); u_ = np.clip((co[:, 2] - zl) / (zt - zl), 0, 1); w_ = EM * u_ ** 1.7
from mathutils.kdtree import KDTree
r_ = np.nonzero(EM == 0)[0]; r_ = r_[co[r_, 2] > zl - .05]; kt = KDTree(len(r_)); [kt.insert(co[i], int(i)) for i in r_]; kt.balance(); d_ = np.array([kt.find(p)[2] if m > 0 else 0 for p, m in zip(co, EM)]); d_ = np.clip((d_ - .008) / .024, 0, 1); w_ *= d_ * d_ * (3 - 2 * d_)      # the root on the skull stays; print('EAR', len(e_), zl, zt)
co += (w_ * .019)[:, None] * np.c_[np.sign(co[:, 0]), 0 * w_, 0 * w_] + np.outer(w_ * .016, (0, 1, 0)) + np.outer(w_ * .023, (0, 0, 1)); 
yf, yb = np.percentile(co[EM > .5][:, 1], [2, 98]); s1 = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); co[:, 2] -= .012 * EM * s1(yf + .65 * (yb - yf), yf, co[:, 1]) * s1(.45, 1, u_); print('EAR y', yf, yb)      # the ear's upper edge rises from the root to the tip
# a woman's face (lead, 2026-12-23): clear cheekbones over a hollow, the jaw keeps its width and runs to a small chin
ez_ = (T_(J['eye.L'][0])[2]); X_, Y_, Z_ = np.abs(co[:, 0]), co[:, 1], co[:, 2] - ez_; hd_ = (co[:, 2] > ez_ - .13) * (EM < .02) * s1(-.030, -.055, Y_); fc_ = lambda x0, z0, sx, sz: hd_ * np.exp(-((X_ - x0) / sx) ** 2 - ((Z_ - z0) / sz) ** 2)
sg_ = np.sign(co[:, 0]); o_ = np.c_[sg_ * .75, 0 * sg_ - .66, 0 * sg_]; co += o_ * (FACE['bone'] * fc_(.053, -.021, .017, .0095) - FACE['hollow'] * fc_(.046, -.047, .013, .014))[:, None]
co[:, 0] *= 1 - FACE['chin'] * s1(-.052, -.092, Z_) * s1(-.082, -.112, Y_) * hd_; me.vertices.foreach_set('co', co.ravel())
J = {k: [T_(a), T_(b)] for k, (a, b) in J.items()}; GRIP['centre'] = T_(GRIP['centre']); GRIP['radius'] *= F_; (P / 'work/grip.json').write_text(json.dumps(GRIP)); (P / 'work/body_joints.json').write_text(json.dumps(J))
co = np.array([v.co[:] for v in me.vertices]); print('BODY', len(me.vertices), len(me.polygons), co.min(0).round(3), co.max(0).round(3))
for k in ('head', 'neck01', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05'): print(k, np.round(J[k][0], 3))
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/body.blend'))
