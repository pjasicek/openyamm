"""Clay strips of a rigged GLB's clips: per clip N frames from the front, the side and a three-quarter view, with a floor
line at z = 0. Args: <glb> <out prefix> <clip,clip,...> [frames=6]"""
import bpy, sys
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, CLIPS = a[0], a[1], a[2].split(',')
NF = int(a[3]) if len(a) > 3 else 6
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
sc = bpy.context.scene
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
for o in meshes:
    for p in o.data.polygons: p.use_smooth = True
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'
sh.single_color = (.72, .72, .72); sh.show_cavity = True
sc.render.resolution_x = 400; sc.render.resolution_y = 520
sc.world = bpy.data.worlds.new('W'); sc.world.color = (0.25, 0.25, 0.28)
cd = bpy.data.cameras.new('C'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('C', cd); sc.collection.objects.link(cam)
sc.camera = cam; cd.ortho_scale = 3.4
arm.animation_data_create()
fps = sc.render.fps
for name in CLIPS:
    act = bpy.data.actions.get(name)
    if act is None:
        print('MISSING', name); continue
    arm.animation_data.action = act
    f0, f1 = act.frame_range
    for k, f in enumerate(np.linspace(f0, f1, NF)):
        sc.frame_set(int(round(f)))
        for vn, d in (('front', (0, -1, 0.08)), ('side', (1, 0, 0.08)), ('q', (0.7, -0.7, 0.15))):
            d = Vector(d).normalized()
            cam.location = Vector((0, 0, 1.25)) + d * 10; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = f'{OUT}_{name}_{vn}_{k}.png'; bpy.ops.render.render(write_still=True)
print('STRIPS', OUT, len(CLIPS))
