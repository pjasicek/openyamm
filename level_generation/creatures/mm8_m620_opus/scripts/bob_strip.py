"""bob_strip.py <out folder> tag=glb=clip ...: eight moments of a gait, front (upper body) and side (whole), camera fixed per model, plain textured, front faces only.
Writes <tag>_<view>.png strips with transparent ground; bob_sheet.py puts them together."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; out = Path(a[0]).resolve(); out.mkdir(parents=True, exist_ok=True); SX, SY = 260, 400
for spec in a[1:]:
    tag, glb, clip = spec.split('='); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; bpy.ops.import_scene.gltf(filepath=glb)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); act = next(x for x in bpy.data.actions if x.name == clip or x.name.startswith(clip + '_')); arm.animation_data_create()
    for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
    arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]; f0, f1 = act.frame_range
    for o in bpy.data.objects:
        if o.type == 'MESH' and ('LOD' in o.name or 'hadow' in o.name or not o.find_armature()): o.hide_render = True
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_backface_culling = True; sc.display.render_aa = '8'; sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = SX, SY
    hd = next(b for b in arm.pose.bones if b.name == 'B_Head'); P_ = []
    for k in range(33): t = f0 + (f1 - f0) * k / 32; sc.frame_set(int(t), subframe=t % 1); P_.append(tuple(arm.matrix_world @ hd.head))
    H = np.mean([p[2] for p in P_]); m = np.mean(P_[:-1], 0); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    for view, az, size, z in (('front', 0, .62, .97), ('side', 90, 1.32, .55)):
        cam.data.ortho_scale = size * H; q = Vector((math.sin(math.radians(az)), -math.cos(math.radians(az)), 0)); at = Vector((m[0], m[1], z * H)); cam.location = at + q * 5; cam.rotation_euler = q.to_track_quat('Z', 'Y').to_euler(); rt = Vector((math.cos(math.radians(az)), math.sin(math.radians(az)), 0)); ppm = SY / cam.data.ortho_scale; xy = []
        for k in range(8):
            t = f0 + (f1 - f0) * k / 8; sc.frame_set(int(t), subframe=t % 1); w = arm.matrix_world @ hd.head; xy.append((SX / 2 + (w - at).dot(rt) * ppm, SY / 2 - (w - at).z * ppm)); sc.render.filepath = str(out / f'{tag}_{view}_{k}.png'); bpy.ops.render.render(write_still=True)
        np.savetxt(out / f'{tag}_{view}.txt', xy)
    print('STRIP', tag, clip, f0, f1, 'head height', round(H, 3))
