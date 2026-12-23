"""Step 1a: the man himself. MPFB (MakeHuman, CC0) base body with this peasant's build and face in an A-pose with relaxed
hands. Writes work/body.blend ('Body': posed, helpers removed, MakeHuman groups kept) and work/body_joints.json."""
import bpy, json, math, os, sys
from pathlib import Path
import numpy as np
import addon_utils
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
T = json.loads((P / 'scripts/face_targets.json').read_text()); macro = T.pop('macro')
h = HumanService.create_human(macro_detail_dict=macro)
data = Path(os.environ['BLENDER_USER_EXTENSIONS']) / 'blender_org/mpfb/data/targets'
for name, value in T.items():
    hits = list(data.glob(f'**/{name}.target*')); assert hits, name
    TargetService.load_target(h, str(hits[0]), weight=value, name=name)
rig = HumanService.add_builtin_rig(h, "default"); bpy.context.view_layer.update()
def head(b, tail=False):
    pb = rig.pose.bones[b]; return rig.matrix_world @ (pb.tail if tail else pb.head)
def turn(bone, m):
    pb = rig.pose.bones[bone]; a = head(bone); m = Matrix.Translation(a) @ m.to_4x4() @ Matrix.Translation(-a) @ rig.matrix_world @ pb.matrix
    pb.matrix = rig.matrix_world.inverted() @ m; bpy.context.view_layer.update()
def aim(bone, child, d): turn(bone, (head(child) - head(bone)).normalized().rotation_difference(Vector(d).normalized()).to_matrix())
rad = math.radians
for s, k in (('.L', 1), ('.R', -1)):
    aim('upperarm01' + s, 'lowerarm01' + s, (k * math.sin(rad(40)), .03, -math.cos(rad(40))))
    aim('lowerarm01' + s, 'wrist' + s, (k * math.sin(rad(34)), -.16, -math.cos(rad(34))))
    aim('upperleg01' + s, 'lowerleg01' + s, (k * math.sin(rad(9)), -.02, -math.cos(rad(9))))
    aim('lowerleg01' + s, 'foot' + s, (k * math.sin(rad(6)), .04, -math.cos(rad(6))))
    # hand in line with the forearm, thumb forward, fingers a little bent (each finger about its own hinge)
    w = np.array(head('wrist' + s)); e = np.array(head('lowerarm01' + s)); f = (w - e) / np.linalg.norm(w - e)
    m3 = np.mean([np.array(head(f'finger{i}-1' + s)) for i in (3, 4)], axis=0); aim_d = Vector(f * .97 + np.array([-k * .08, -.05, 0]))
    turn('wrist' + s, Vector(m3 - w).normalized().rotation_difference(aim_d.normalized()).to_matrix())
    q = np.array(head('finger2-1' + s)) - np.array(head('finger5-1' + s)); q -= f * (q @ f); q /= np.linalg.norm(q); want = np.array([-k * .30, -1, -.12]); want -= f * (want @ f); want /= np.linalg.norm(want)
    ang = math.atan2(np.cross(q, want) @ f, q @ want); print('hand roll', s, round(math.degrees(ang)))
    for b, share in (('lowerarm02' + s, .45), ('wrist' + s, .55)): turn(b, Matrix.Rotation(ang * share, 3, Vector(f)))
    K = {i: np.array(head(f'finger{i}-1' + s)) for i in range(2, 6)}; w = np.array(head('wrist' + s)); along = np.mean(list(K.values()), axis=0) - w; along /= np.linalg.norm(along)
    ax = K[2] - K[5]; ax -= along * (ax @ along); ax /= np.linalg.norm(ax); pn = np.cross(along, ax); th = np.array(head('finger1-3' + s, True)); pn *= np.sign(pn @ (th - w)) or 1; sg = 1 if np.dot(np.cross(ax, along), pn) > 0 else -1
    for i, (a1, a2, a3) in {2: (10, 16, 8), 3: (13, 19, 10), 4: (15, 21, 11), 5: (16, 20, 11)}.items():
        d = np.array(head(f'finger{i}-3' + s, True)) - K[i]; sp = math.degrees(math.atan2(d @ ax, d @ along)); goal = {2: 4, 3: 1, 4: -2, 5: -6}[i]
        b = f'finger{i}-1' + s; turn(b, Matrix.Rotation(rad(goal - sp) * np.sign(np.cross(along, ax) @ pn), 3, Vector(pn)))
        for j, a in ((1, a1), (2, a2), (3, a3)): turn(f'finger{i}-{j}' + s, Matrix.Rotation(rad(a) * sg, 3, Vector(ax)))
mask = next(m for m in h.modifiers if m.type == 'MASK'); mask.show_viewport = True
J = {pb.name: [list(head(pb.name)), list(head(pb.name, True))] for pb in rig.pose.bones}; dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o = bpy.data.objects.new('Body', me); bpy.context.scene.collection.objects.link(o); me.transform(h.matrix_world)
for g in h.vertex_groups:
    if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
co = np.array([v.co[:] for v in me.vertices]); lo = co[:, 2].min() - .012; me.transform(Matrix.Translation((0, 0, -lo)))      # 12 mm for the boot sole
J = {k: [[a[0], a[1], a[2] - lo], [b[0], b[1], b[2] - lo]] for k, (a, b) in J.items()}; (P / 'work/body_joints.json').write_text(json.dumps(J))
co = np.array([v.co[:] for v in me.vertices]); print('BODY', len(me.vertices), len(me.polygons), co.min(0).round(3), co.max(0).round(3))
me.materials.clear(); m = bpy.data.materials.new('skin'); m.diffuse_color = (.60, .34, .22, 1); me.materials.append(m)
for p in me.polygons: p.use_smooth = True; p.material_index = 0
for k in ('head', 'neck01', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05', 'eye.L'): print(k, np.round(J[k][0], 3))
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/body.blend'))
