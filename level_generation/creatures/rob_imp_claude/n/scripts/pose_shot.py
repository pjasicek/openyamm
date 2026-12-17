"""Large clay shots of a skinned GLB at clip times: one image per pose with front, quarter, side and back side by
side, framed on the posed mesh. Args: <glb> <out prefix> <clip:time,...> [px per view]"""
import bpy, sys
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, POSES = a[0], a[1], [x.split(':') for x in a[2].split(',')]
PX = int(a[3]) if len(a) > 3 else 600
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
sc = bpy.context.scene
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature() is not None]
for o in bpy.data.objects:
    if o.type == 'MESH' and o not in meshes: o.hide_render = True
dg = bpy.context.evaluated_depsgraph_get()
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (.72, .72, .72)
sh.show_cavity = True
sc.render.resolution_x = PX; sc.render.resolution_y = PX
sc.world = bpy.data.worlds.new('W'); sc.world.color = (0.25, 0.25, 0.28)
cd = bpy.data.cameras.new('C'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('C', cd); sc.collection.objects.link(cam)
sc.camera = cam
fl = bpy.data.objects.new('floor', bpy.data.meshes.new('floor'))
VIEWS = (('front', Vector((0, -1, 0))), ('quarter', Vector((0.7, -0.7, 0)).normalized()), ('side', Vector((1, 0, 0))),
         ('back', Vector((0, 1, 0))))
arm.animation_data_create()
fps = sc.render.fps
for clip, tt in POSES:
    if clip != '-':
        arm.animation_data.action = bpy.data.actions[clip]
        sc.frame_set(int(round(float(tt) * fps)) + 1)
    else:
        arm.animation_data.action = None
        for pb in arm.pose.bones: pb.matrix_basis.identity()
        sc.frame_set(1)
    dg.update()
    pts = []
    for o in meshes:
        e = o.evaluated_get(dg); m = e.to_mesh()
        pts.append(np.array([e.matrix_world @ v.co for v in m.vertices])); e.to_mesh_clear()
    P = np.concatenate(pts)
    c = Vector(((P.min(0) + P.max(0)) / 2).tolist()); ext = float(np.ptp(P, axis=0).max())
    cd.ortho_scale = ext * 1.05; cd.clip_end = ext * 10
    for vn, d in VIEWS:
        cam.location = c + d * ext * 3; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = f'{OUT}_{clip}_{tt}_{vn}.png'; bpy.ops.render.render(write_still=True)
    print('SHOT', clip, tt, 'low z %.3f' % P[:, 2].min(), 'ext %.2f' % ext)
