"""Face lab: the head alone from the body recipe with trial shapes, seen like the head master (same pupil distance and eye line).
facelab.py <out.png> [set=name:value,...] [views=front,tq,left] [raw=1]; writes master | model | overlay per view, prints proportions in pupil distances."""
import bpy, json, math, sys, gzip, os
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; kw = dict(x.split('=', 1) for x in a[1:])
import addon_utils
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
exec((P / 'scripts/face_sculpt.py').read_text())
T = json.loads((P / 'scripts/tune.json').read_text())['body']; F = json.loads((P / 'scripts/face_targets.json').read_text())
for x in filter(None, kw.get('set', '').split(',')): k, v = x.split(':'); F[k] = float(v)
macro = {"gender": 0.0, "age": T.get('age', .55), "muscle": 0.58, "weight": 0.46, "proportions": 0.80, "height": T['height'], "cupsize": T['cup'], "firmness": 0.85, "race": T.get('race', {"asian": 0.0, "caucasian": .85, "african": 0.15})}
h = HumanService.create_human(macro_detail_dict=macro); data = Path(os.environ['BLENDER_USER_EXTENSIONS']) / 'blender_org/mpfb/data/targets'
for n, v in F.items():
    if v: TargetService.load_target(h, str(next(data.glob(f'**/{n}.target*'))), weight=v, name=n)
marks(h, data); rig = HumanService.add_builtin_rig(h, "default"); bpy.context.view_layer.update(); sc = bpy.context.scene
eye = {s: np.array(rig.matrix_world @ rig.pose.bones['eye.' + s].head) for s in 'LR'}
next(m for m in h.modifiers if m.type == 'MASK').show_viewport = True
o = skin_mesh(h, eye); print('verts', len(o.data.vertices)); q_ = reshape(np.array([v.co[:] for v in o.data.vertices]), eye, T); o.data.vertices.foreach_set('co', q_.ravel()); o.data.update(); rep = sculpt(o, eye, T); E = eyeballs(o, eye, T); tint(o, E, eye, P / 'work/face_tint.png'); print('PROP', rep)
for x in list(bpy.data.objects):
    if x not in (o, *E.values()): bpy.data.objects.remove(x, do_unlink=True)
render_views(sc, eye, [v for v in kw.get('views', 'front,tq,left').split(',')], out, P, **({'size': .11, 'dz': -.002} if kw.get('eyes') else {}))
