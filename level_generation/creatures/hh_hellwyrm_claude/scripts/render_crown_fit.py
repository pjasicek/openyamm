"""Render the head with the placed crown (grey) from four views. Args: <dk glb> <crown glb> <out prefix>"""
import bpy, sys, os
from mathutils import Vector
dk, crown, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=dk)
for o in bpy.context.scene.objects:
    if o.type == 'ARMATURE' and o.animation_data:
        o.animation_data.action = None
        for pb in o.pose.bones: pb.matrix_basis.identity()
bpy.ops.import_scene.gltf(filepath=crown)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'
sc.render.resolution_x = sc.render.resolution_y = 768; sc.render.film_transparent = True
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 7; cd.clip_end = 400
cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
centre = Vector((0, -2.8, 16.3))
for name, d in (('q34', (-1, -1, .4)), ('right', (-1, 0, 0)), ('front', (0, -1, .1)), ('top', (0, 0.0001, 1))):
    cam.location = centre + Vector(d).normalized() * 60
    cam.rotation_euler = (centre - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}_{name}.png'; bpy.ops.render.render(write_still=True)
