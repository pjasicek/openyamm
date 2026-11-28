"""Textured close-ups of several GLBs from one camera (Eevee, the lighting of hh_kreegan_lords_claude views.py), one
cell per GLB side by side, for before/after spot checks.
Usage: blender -b --factory-startup --python closeup.py -- <out.png> <cell px> <cx,cy,cz glTF> <radius> <az> <el>
       <a.glb> [<b.glb> ...]"""
import math
import os
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
out, cell = args[0], int(args[1])
cx, cy, cz = (float(v) for v in args[2].split(','))
radius, az, el = float(args[3]), float(args[4]), float(args[5])
glbs = args[6:]
centre = Vector((cx, -cz, cy))
paths = []
for k, glb in enumerate(glbs):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    scene = bpy.context.scene
    scene.render.resolution_x = scene.render.resolution_y = cell
    world = bpy.data.worlds.new('W')
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (0.35, 0.33, 0.34, 1)
    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engines else 'BLENDER_EEVEE'
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = radius * 2
    cam.data.clip_start = 0.001
    a, e = math.radians(az), math.radians(el)
    direction = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = centre + direction * max(radius * 8, 2.0)
    cam.rotation_euler = (-direction).to_track_quat('-Z', 'Y').to_euler()
    path = f'{out}.{k}.png'
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    paths.append(path)
strip = bpy.data.images.new('strip', cell * len(paths), cell)
pixels = [0.0] * (cell * len(paths) * cell * 4)
for k, path in enumerate(paths):
    image = bpy.data.images.load(path)
    src = list(image.pixels)
    for y in range(cell):
        start = (y * cell * len(paths) + k * cell) * 4
        pixels[start:start + cell * 4] = src[y * cell * 4:(y + 1) * cell * 4]
strip.pixels = pixels
strip.filepath_raw = out
strip.file_format = 'PNG'
strip.save()
for path in paths:
    os.remove(path)
print('CLOSEUP', out)
