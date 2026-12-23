"""Step 1a: the man under the clothes. MPFB (MakeHuman, CC0): lean, gaunt, long clawed hands, posed like the masters.
Writes work/body.blend ('Body') and work/body_joints.json."""
import bpy, json, math, os
from pathlib import Path
import numpy as np
import addon_utils
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
macro = {"gender": 1.0, "age": 0.66, "muscle": 0.52, "weight": 0.34, "proportions": 0.7, "height": 0.60, "cupsize": 0.5, "firmness": 0.5, "race": {"asian": 0.0, "caucasian": 1.0, "african": 0.0}}
h = HumanService.create_human(macro_detail_dict=macro); data = Path(os.environ['BLENDER_USER_EXTENSIONS']) / 'blender_org/mpfb/data/targets'
for name, value in json.loads((P / 'scripts/face_targets.json').read_text()).items():
    hits = list(data.glob(f'**/{name}.target*')); assert hits, name; TargetService.load_target(h, str(hits[0]), weight=value, name=name)
rig = HumanService.add_builtin_rig(h, "default"); up = bpy.context.view_layer.update; up()
def head(b, tail=False): pb = rig.pose.bones[b]; return rig.matrix_world @ (pb.tail if tail else pb.head)
def turn(bone, q):
    pb = rig.pose.bones[bone]; a = head(bone); m = Matrix.Translation(a) @ q @ Matrix.Translation(-a) @ rig.matrix_world @ pb.matrix; pb.matrix = rig.matrix_world.inverted() @ m; up()
def aim(bone, child, d): a = head(bone); turn(bone, (head(child) - a).normalized().rotation_difference(Vector(d).normalized()).to_matrix().to_4x4())
def bend(bone, deg, axis): turn(bone, Matrix.Rotation(math.radians(deg), 4, Vector(axis)))
S_, C_ = lambda d: math.sin(math.radians(d)), lambda d: math.cos(math.radians(d))
for s, k in (('.L', 1), ('.R', -1)):
    aim('upperarm01' + s, 'lowerarm01' + s, (k * S_(38), .02, -C_(38))); aim('lowerarm01' + s, 'wrist' + s, (k * .24, -.62, -.75))      # elbows out and bent: half way between his standing pose and a straight arm
    aim('upperleg01' + s, 'lowerleg01' + s, (k * S_(5), -.01, -C_(5))); aim('lowerleg01' + s, 'foot' + s, (k * S_(4), .03, -C_(4)))
    # hand: palm turned in and a little back, fingers in a loose claw
    w = np.array(head('wrist' + s)); K = {f: np.array(head(f'finger{f}-1' + s)) for f in range(2, 6)}; along = np.mean(list(K.values()), 0) - w; along /= np.linalg.norm(along)
    ax = K[2] - K[5]; ax -= along * (ax @ along); ax /= np.linalg.norm(ax); pn = np.cross(along, ax); th = np.array(head('finger1-3' + s, True)); pn *= np.sign(pn @ (th - w)) or 1; sg = 1 if np.cross(ax, along) @ pn > 0 else -1
    for f, (a1, a2, a3) in {2: (8, 34, 26), 3: (14, 38, 28), 4: (20, 40, 30), 5: (24, 40, 28)}.items():
        for j, d_ in ((1, a1), (2, a2), (3, a3)): bend(f'finger{f}-{j}' + s, d_ * sg, ax)
    for j, d_ in ((2, 16), (3, 24)):
        t = np.array(head('finger1-3' + s, True)) - np.array(head(f'finger1-{j}' + s)); x = np.cross(t, pn + along * .3); bend(f'finger1-{j}' + s, d_, x / np.linalg.norm(x))
    print('HAND' + s, 'along', along.round(2), 'thumb side', ax.round(2), 'palm', pn.round(2))
mask = next(m for m in h.modifiers if m.type == 'MASK'); mask.show_viewport = True; up()
J = {pb.name: [list(head(pb.name)), list(head(pb.name, True))] for pb in rig.pose.bones}
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
o = bpy.data.objects.new('Body', me); bpy.context.scene.collection.objects.link(o); me.transform(h.matrix_world)
for g in h.vertex_groups:
    if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
co = np.array([v.co[:] for v in me.vertices]); lo = co[:, 2].min(); me.transform(Matrix.Translation((0, 0, -lo))); J = {k: [[a[0], a[1], a[2] - lo], [b[0], b[1], b[2] - lo]] for k, (a, b) in J.items()}
(P / 'work/body_joints.json').write_text(json.dumps(J)); co[:, 2] -= lo; print('BODY', len(me.vertices), len(me.polygons), co.min(0).round(3), co.max(0).round(3))
for k in ('head', 'neck01', 'eye.L', 'clavicle.L', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'finger3-3.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05', 'spine03', 'spine01'): print(k, np.round(J[k][0], 3))
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/body.blend'))
