"""Step 1a: the man under the clothes. MPFB (MakeHuman, CC0) base body with the archer's build and face (shape.json), posed like the masters,
hands open and relaxed. The figure is 1.70 m from the soles to the tip of the helmet spike, as in the installed model, so the crown lies at 'crown'.
Writes work/body.blend ('Body', posed, no modifiers) and work/body_joints.json."""
import bpy, json, math, os, sys
from pathlib import Path
import numpy as np
import addon_utils
from mathutils import Vector, Matrix

P = Path(__file__).resolve().parents[1]
T = json.loads((P / 'scripts/shape.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService

h = HumanService.create_human(macro_detail_dict=T['macro'])
data = Path(os.environ['BLENDER_USER_EXTENSIONS']) / 'blender_org/mpfb/data/targets'
FT = json.loads((P / 'scripts/face_targets.json').read_text())      # the face, from facefit.py
for name, value in {**T['targets'], **FT['targets']}.items():
    for n in ([f'l-{name[3:]}', f'r-{name[3:]}'] if name.startswith('lr-') else [name]):
        hits = list(data.glob(f'**/{n}.target*')); assert hits, n
        TargetService.load_target(h, str(hits[0]), weight=value, name=n)
rig = HumanService.add_builtin_rig(h, "default"); bpy.context.view_layer.update()

def head(b, tail=False):
    pb = rig.pose.bones[b]; return rig.matrix_world @ (pb.tail if tail else pb.head)
def turn(bone, q):
    pb = rig.pose.bones[bone]; a = head(bone)
    m = Matrix.Translation(a) @ q.to_4x4() @ Matrix.Translation(-a) @ rig.matrix_world @ pb.matrix
    pb.matrix = rig.matrix_world.inverted() @ m; bpy.context.view_layer.update()
def aim(bone, child, direction):
    d = (head(child) - head(bone)).normalized(); turn(bone, d.rotation_difference(Vector(direction).normalized()).to_matrix())

for s, k in (('.L', 1), ('.R', -1)):
    ua, fa, lg = (math.radians(T['pose'][x]) for x in ('upper', 'lower', 'leg'))
    aim('upperarm01' + s, 'lowerarm01' + s, (k * math.sin(ua), .02, -math.cos(ua)))
    aim('lowerarm01' + s, 'wrist' + s, (k * math.sin(fa), -.16, -math.cos(fa)))
    aim('upperleg01' + s, 'lowerleg01' + s, (k * math.sin(lg), -.02, -math.cos(lg)))
    aim('lowerleg01' + s, 'foot' + s, (k * math.sin(lg * .8), .045, -math.cos(lg * .8)))
    aim('wrist' + s, 'finger3-1' + s, (k * math.sin(fa * .9), -.14, -math.cos(fa * .9)))
    w = np.array(head('wrist' + s)); K = {f: np.array(head(f'finger{f}-1' + s)) for f in range(2, 6)}
    along = np.mean(list(K.values()), axis=0) - w; along /= np.linalg.norm(along)
    ax = K[2] - K[5]; ax -= along * (ax @ along); ax /= np.linalg.norm(ax); pn = np.cross(along, ax)
    th = np.array(head('finger1-3' + s, True)); pn *= np.sign(pn @ (th - w)) or 1; sg = 1 if np.cross(ax, along) @ pn > 0 else -1
    for f, c in {2: (10, 12, 8), 3: (14, 14, 9), 4: (18, 16, 10), 5: (20, 18, 10)}.items():      # relaxed, more bend towards the little finger
        for j, d in zip((1, 2, 3), c): turn(f'finger{f}-{j}' + s, Matrix.Rotation(math.radians(d * sg), 3, Vector(ax)))
next(m for m in h.modifiers if m.type == 'MASK').show_viewport = True
J = {pb.name: [list(head(pb.name)), list(head(pb.name, True))] for pb in rig.pose.bones}
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
o = bpy.data.objects.new('Body', me); bpy.context.scene.collection.objects.link(o); me.transform(h.matrix_world)
for g in h.vertex_groups:
    if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
co = np.array([v.co[:] for v in me.vertices]); lo = co[:, 2].min(); K = (T['crown'] - T['sole']) / (co[:, 2].max() - lo)
f = lambda a: [a[0] * K, a[1] * K, (a[2] - lo) * K + T['sole']]
me.vertices.foreach_set('co', np.array([f(a) for a in co], 'f4').ravel()); J = {n: [f(a), f(b)] for n, (a, b) in J.items()}
def head_(q):                                              # the whole head: scale about the root of the neck and shift, fading out over the neck
    q = np.asarray(q, float).reshape(-1, 3); H = FT['head']; c = np.array(H['centre']); t = np.clip((q[:, 2] - 1.335) / .055, 0, 1) * (np.abs(q[:, 0]) < .13); t = (t * t * (3 - 2 * t))[:, None]
    return q + t * ((H['scale'] - 1) * (q - c) + [0, 0, H['shift']])
me.vertices.foreach_set('co', head_([v.co[:] for v in me.vertices]).astype('f4').ravel()); J = {n: head_(x).tolist() for n, x in J.items()}
(P / 'work/body_joints.json').write_text(json.dumps(J))
co = np.array([v.co[:] for v in me.vertices]); print('BODY', len(me.vertices), 'scale', round(K, 3), co.min(0).round(3), co.max(0).round(3))
for n in ('head', 'neck01', 'eye.L', 'clavicle.L', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'finger3-1.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'toe2-1.L', 'spine05', 'spine04', 'spine02'): print(n, np.round(J[n][0], 3))
for z in (1.40, 1.30, 1.2, 1.1, 1.0, .95, .85, .7, .5, .35, .1):
    s = co[np.abs(co[:, 2] - z) < .006]; s = s[np.abs(s[:, 0]) < .23]; print(f'width at {z}:', round(float(np.ptp(s[:, 0])), 3), 'depth', round(float(np.ptp(s[np.abs(s[:, 0]) < .06][:, 1])), 3) if (np.abs(s[:, 0]) < .06).any() else '')
for p in me.polygons: p.use_smooth = True
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/body.blend'))
