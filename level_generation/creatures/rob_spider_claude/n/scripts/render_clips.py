"""Clay strips of a skinned GLB's clips, framed on the posed mesh over the whole clip: per clip one row per view
(front, quarter, side) of 6 frames. Facing is measured from the bind pose (the toes' side is the front). Writes
<out>_<clip>_<view>_<k>.png. Args: <glb> <out prefix> <clip,clip,...> [front axis: +x|-x|+y|-y]"""
import bpy, sys
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, CLIPS = a[0], a[1], a[2].split(',')
FRONT = a[3] if len(a) > 3 else '-y'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
sc = bpy.context.scene
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature() is not None]
for o in bpy.data.objects:
    if o.type == 'MESH' and o not in meshes: o.hide_render = True
dg = bpy.context.evaluated_depsgraph_get()


def posed_points():
    dg.update()
    pts = []
    for o in meshes:
        e = o.evaluated_get(dg)
        m = e.to_mesh()
        pts.append(np.array([e.matrix_world @ v.co for v in m.vertices]))
        e.to_mesh_clear()
    return np.concatenate(pts)


ax = {'+x': Vector((1, 0, 0)), '-x': Vector((-1, 0, 0)), '+y': Vector((0, 1, 0)), '-y': Vector((0, -1, 0))}[FRONT]
side = Vector((ax.y, -ax.x, 0)) if FRONT in ('+y', '-y') else Vector((0, ax.x, 0))
quarter = (ax + side).normalized()
VIEWS = (('front', ax), ('quarter', quarter), ('side', side))
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (.72, .72, .72)
sc.render.resolution_x = 400; sc.render.resolution_y = 400
sc.world = bpy.data.worlds.new('W'); sc.world.color = (0.25, 0.25, 0.28)
cd = bpy.data.cameras.new('C'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('C', cd); sc.collection.objects.link(cam)
sc.camera = cam
arm.animation_data_create()
for name in CLIPS:
    act = bpy.data.actions.get(name)
    if act is None:
        print('MISSING', name); continue
    arm.animation_data.action = act
    f0, f1 = [int(x) for x in act.frame_range]
    frames = np.linspace(f0, f1, 6).astype(int)
    allp = []
    for f in frames:
        sc.frame_set(int(f)); allp.append(posed_points())
    P = np.concatenate(allp)
    c = Vector(((P.min(0) + P.max(0)) / 2).tolist()); ext = float(np.ptp(P, axis=0).max())
    cd.ortho_scale = ext * 1.1
    print('CLIP', name, 'frames', f1 - f0 + 1, 'box', P.min(0).round(2).tolist(), P.max(0).round(2).tolist())
    for k, f in enumerate(frames):
        sc.frame_set(int(f))
        for vn, d in VIEWS:
            cam.location = c + d * ext * 3; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
            cd.clip_end = ext * 10
            sc.render.filepath = f'{OUT}_{name}_{vn}_{k}.png'; bpy.ops.render.render(write_still=True)
print('DONE')
