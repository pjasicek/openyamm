"""Step 1a: the woman under the clothes. MPFB (MakeHuman, CC0) base body with her build and face (pose.json, face_targets.json),
posed like the masters, open relaxed hands. Writes work/body.blend ('Body', posed, no modifiers) and work/body_joints.json."""
import bpy, json, math, os
from pathlib import Path
import numpy as np
import addon_utils
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[1]; CFG = json.loads((P / 'scripts/pose.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
h = HumanService.create_human(macro_detail_dict={**CFG['macro'], "race": {"asian": 0.0, "caucasian": 1.0, "african": 0.0}})
data = Path(os.environ['BLENDER_USER_EXTENSIONS']) / 'blender_org/mpfb/data/targets'
for name, value in json.loads((P / 'scripts/face_targets.json').read_text()).items():
    hits = list(data.glob(f'**/{name}.target*')); assert hits, name
    if value: TargetService.load_target(h, str(hits[0]), weight=value, name=name)
rig = HumanService.add_builtin_rig(h, "default"); bpy.context.view_layer.update()
def head(b, tail=False): pb = rig.pose.bones[b]; return rig.matrix_world @ (pb.tail if tail else pb.head)
def turn(bone, q):
    pb = rig.pose.bones[bone]; a = head(bone); m = Matrix.Translation(a) @ q.to_4x4() @ Matrix.Translation(-a) @ rig.matrix_world @ pb.matrix; pb.matrix = rig.matrix_world.inverted() @ m; bpy.context.view_layer.update()
def aim(bone, child_tail, direction):
    d = (head(*child_tail) - head(bone)).normalized(); turn(bone, d.rotation_difference(Vector(direction).normalized()).to_matrix())
for s, k in (('.L', 1), ('.R', -1)):
    ua, fa, lg = (math.radians(CFG[x]) for x in ('upper', 'lower', 'leg'))
    aim('upperarm01' + s, ('lowerarm01' + s,), (k * math.sin(ua), 0.02, -math.cos(ua))); aim('lowerarm01' + s, ('wrist' + s,), (k * math.sin(fa), -0.12, -math.cos(fa)))
    aim('upperleg01' + s, ('lowerleg01' + s,), (k * math.sin(lg), -0.015, -math.cos(lg))); aim('lowerleg01' + s, ('foot' + s,), (k * math.sin(lg * .7), 0.045, -math.cos(lg * .7)))
    w = np.array(head('wrist' + s)); K = {f: np.array(head(f'finger{f}-1' + s)) for f in range(2, 6)}; along = np.mean(list(K.values()), axis=0) - w; along /= np.linalg.norm(along)
    aim('wrist' + s, (f'finger3-1' + s,), Vector((k * math.sin(fa * .9), -0.10, -math.cos(fa * .9))))
    w = np.array(head('wrist' + s)); K = {f: np.array(head(f'finger{f}-1' + s)) for f in range(2, 6)}; along = np.mean(list(K.values()), axis=0) - w; along /= np.linalg.norm(along)
    ax = K[2] - K[5]; ax -= along * (ax @ along); ax /= np.linalg.norm(ax); pn = np.cross(along, ax); th = np.array(head('finger1-3' + s, True)); pn *= np.sign(pn @ (th - w)) or 1; sg = 1 if np.cross(ax, along) @ pn > 0 else -1
    for f, c in {2: (10, 12, 8), 3: (14, 14, 9), 4: (18, 16, 10), 5: (20, 18, 10)}.items():      # relaxed, a little more bend towards the little finger
        for j, d in zip((1, 2, 3), c): turn(f'finger{f}-{j}' + s, Matrix.Rotation(math.radians(d * sg), 3, Vector(ax)))
mask = next(m for m in h.modifiers if m.type == 'MASK'); mask.show_viewport = True
J = {pb.name: [list(head(pb.name)), list(head(pb.name, True))] for pb in rig.pose.bones}
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
o = bpy.data.objects.new('Body', me); bpy.context.scene.collection.objects.link(o); me.transform(h.matrix_world)
for g in h.vertex_groups:
    if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
co = np.array([v.co[:] for v in me.vertices]); lo = co[:, 2].min() - .022; k = CFG.get('size', 1.0)          # 22 mm sole and heel under the bare foot
me.transform(Matrix.Scale(k, 4) @ Matrix.Translation((0, 0, -lo))); J = {n: [[a[0] * k, a[1] * k, (a[2] - lo) * k], [b[0] * k, b[1] * k, (b[2] - lo) * k]] for n, (a, b) in J.items()}
import sys; sys.path.insert(0, str(P / 'scripts')); import sculpt                # her face after the master
co = np.array([v.co[:] for v in me.vertices]); co, lids = sculpt.face(co, [p.vertices[:] for p in me.polygons], {s: J['eye.' + s][0] for s in 'LR'}); me.vertices.foreach_set('co', co.astype('f4').ravel()); me.update()
(P / 'work/lids.json').write_text(json.dumps({s: {r: co[i].tolist() for r, i in x.items() if r in ('17', '18', '19', '20', '21')} for s, x in lids.items()}))
(P / 'work/body_joints.json').write_text(json.dumps(J)); co = np.array([v.co[:] for v in me.vertices]); print('BODY', len(me.vertices), len(me.polygons), co.min(0).round(3), co.max(0).round(3))
chin = co[(np.abs(co[:, 0]) < .01) & (co[:, 1] < co[(co[:, 2] > J['head'][0][2]) & (np.abs(co[:, 0]) < .01)][:, 1].min() + .05) & (co[:, 2] > J['neck01'][0][2] + .03)][:, 2].min()
print('head height', round(co[:, 2].max() - chin, 3), 'heads', round(co[:, 2].max() / (co[:, 2].max() - chin), 2), 'crotch share', round(co[(np.abs(co[:, 0]) < .012) & (co[:, 2] > .4)][:, 2].min() / co[:, 2].max(), 3))
for n in ('head', 'neck01', 'eye.L', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05'): print(n, np.round(J[n][0], 3))
for z in (.95, .90, .85, .8, .7, .6, .5, .35, .1): s = co[np.abs(co[:, 2] - z * co[:, 2].max()) < .006]; s = s[np.abs(s[:, 0]) < .23]; print('width at', z, round(float(np.ptp(s[:, 0])), 3), end='; ')
for p in me.polygons: p.use_smooth = True
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/body.blend'))
