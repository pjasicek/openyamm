"""Route BP: clay renders of a locked upload (or any GLB) in the five master views, for Codex to paint over.

00_three_quarter (35 degrees right, 25 up), 01_front, 02_back, 03_left (the object's left: Blender +X), 04_right, all
orthographic at one scale, transparent background, Workbench clay with cavity shading so the forms read.
Usage: blender -b --factory-startup --python clay_views.py -- <in.glb> <out_dir> [px 1024] [prefix clay_]"""
import math
import os
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
glb, out = args[0], args[1]
px = int(args[2]) if len(args) > 2 else 1024
prefix = args[3] if len(args) > 3 else 'clay_'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH' and '_LOD' not in o.name]
for o in bpy.context.scene.objects:
    if o.type == 'MESH' and o not in meshes:
        o.hide_render = True
lo = Vector((1e9,) * 3)
hi = Vector((-1e9,) * 3)
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        lo = Vector(map(min, lo, w))
        hi = Vector(map(max, hi, w))
centre = (lo + hi) / 2
radius = max((hi - lo).length / 2, 1e-3)
scene = bpy.context.scene
scene.render.resolution_x = scene.render.resolution_y = px
scene.render.film_transparent = True
scene.render.engine = 'BLENDER_WORKBENCH'
shading = scene.display.shading
shading.light = 'STUDIO'
shading.color_type = 'SINGLE'
shading.single_color = (0.72, 0.71, 0.69)
shading.show_cavity = True
shading.cavity_type = 'BOTH'
shading.show_object_outline = False
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = 'ORTHO'
cam.data.ortho_scale = radius * 2.1
cam.data.clip_start = radius * 0.01
cam.data.clip_end = radius * 10   # map-unit models: the default far plane cuts them
os.makedirs(out, exist_ok=True)
for name, az, el in [('00_three_quarter', 35, 25), ('01_front', 0, 0), ('02_back', 180, 0), ('03_left', 90, 0),
                     ('04_right', 270, 0)]:
    a, e = math.radians(az), math.radians(el)
    direction = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = centre + direction * radius * 4
    cam.rotation_euler = (-direction).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(out, prefix + name + '.png')
    bpy.ops.render.render(write_still=True)
print('CLAY', out, 'bounds', tuple(round(v, 3) for v in lo), tuple(round(v, 3) for v in hi))
