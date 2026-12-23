"""old_strip.py out.png: the installed archer's Attack (read only, clay colours by material) from front and left at even moments, bow and arrow on their nodes."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
P = Path(__file__).resolve().parents[1]; M = P.parents[2] / 'assets_dev/worlds/mm6/models'; out = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=str(M / 'mm6_arc1.glb')); arm = next(o for o in sc.objects if o.type == 'ARMATURE'); body = [o for o in sc.objects if o.type == 'MESH']; print('OLD', [(o.name, len(o.data.polygons)) for o in body])
top = max(len(o.data.polygons) for o in body); body = [o for o in body if 'LOD' not in o.name.upper() and 'SHADOW' not in o.name.upper() and not o.name.startswith('Icosphere')]
act = next(a for a in bpy.data.actions if a.name.split('_')[0] == 'Attack' or a.name == 'Attack'); arm.animation_data_create(); arm.animation_data.action = act
if hasattr(act, 'slots') and act.slots: arm.animation_data.action_slot = act.slots[0]
for t in arm.animation_data.nla_tracks: t.mute = True
att = []
for f, n in (('mm6_arc1_bow.glb', 'Bow'), ('mm6_arc1_arrow.glb', 'Arrow')):
    h = set(sc.objects); bpy.ops.import_scene.gltf(filepath=str(M / f)); new = [o for o in sc.objects if o not in h and o.type == 'MESH' and not o.name.startswith('Icosphere') and 'LOD' not in o.name.upper() and 'SHADOW' not in o.name.upper()]; att += [(o, n, o.matrix_world.copy()) for o in new]
fps = sc.render.fps; f0, f1 = act.frame_range; print('OLD frames', f0, f1, fps); N = 16; ob = []; dg = bpy.context.evaluated_depsgraph_get(); rest = {n: arm.data.bones[n].matrix_local.copy() for n in ('Bow', 'Arrow') if n in arm.data.bones}; yup = Matrix.Rotation(math.radians(90), 4, 'X')
for k in range(N):
    t = f0 + (f1 - f0) * k / (N - 1); sc.frame_set(int(t), subframe=t % 1); dg = bpy.context.evaluated_depsgraph_get(); ob_ = []
    for o in body: m = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); m.transform(o.matrix_world); ob_.append(m)
    for o, n, w in att:
        if n not in arm.pose.bones: continue
        b = arm.matrix_world @ arm.pose.bones[n].matrix; m = o.data.copy(); m.transform(b @ yup.inverted() @ w if False else b @ w if False else b @ yup.inverted() @ w); ob_.append(m)
    ob.append(ob_)
for o in list(sc.objects): bpy.data.objects.remove(o)
for r, a in enumerate((0, -90)):
    for k, l in enumerate(ob):
        for m in l: q = bpy.data.objects.new('x', m); sc.collection.objects.link(q); q.matrix_world = Matrix.Translation((k * 1.3, 0, -r * 1.95)) @ Matrix.Rotation(math.radians(a), 4, 'Z')
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (.62, .45, .32); sh.show_cavity = True; sc.display.render_aa = '8'; sc.world = bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1); sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; W, H = N * 1.3, 3.9; cam.data.ortho_scale = W; cam.location = ((N - 1) * .65, -20, .95 - 1.95 / 2); cam.rotation_euler = (math.pi / 2, 0, 0); sc.render.resolution_x, sc.render.resolution_y = 2600, round(2600 * H / W); sc.render.filepath = str(P / out); bpy.ops.render.render(write_still=True); print('OLD done')
