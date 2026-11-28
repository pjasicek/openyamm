"""Lane V-L2: a quick textured preview of landmark GLBs (Blender Workbench, the root's face textures), for judging
shapes before a map build. Not the game's look (no bake, no fog); the shape and the texture scale are what it shows.

  blender --background --factory-startup --python tools/preview.py -- <out.png> <cam x,y,z> <look x,y,z> \
      [--lens 24] [--size 1280x720] <a.glb[@x,y,z,turn]> ...

Coordinates are the models' own (x east, y north, z up; Blender's axes after the glTF import). A GLB may be placed
with @x,y,z,turn (turn degrees clockwise from above, as Studio turns).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

ROOT = '/home/pjasicek/github/OpenYAMM/output/hesper_hive/root/worlds/hesper/textures_x2'

argv = sys.argv[sys.argv.index('--') + 1:]
out = argv.pop(0)
cam = Vector([float(v) for v in argv.pop(0).split(',')])
look = Vector([float(v) for v in argv.pop(0).split(',')])
lens, size = 24.0, (1280, 720)
glbs = []
while argv:
    a = argv.pop(0)
    if a == '--lens':
        lens = float(argv.pop(0))
    elif a == '--size':
        w, h = argv.pop(0).split('x')
        size = (int(w), int(h))
    else:
        glbs.append(a)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
images = {}
for spec in glbs:
    path, _, place = spec.partition('@')
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    if place:
        x, y, z, turn = [float(v) for v in place.split(',')]
        for o in new:
            if o.parent is None:
                o.rotation_euler.rotate_axis('Z', -math.radians(turn))
                o.location = (o.location.x + x, o.location.y + y, o.location.z + z)
for mat in bpy.data.materials:
    key = mat.name.split('.')[0]
    png = os.path.join(ROOT, key + '.png')
    if not os.path.exists(png):
        continue
    if key not in images:
        images[key] = bpy.data.images.load(png)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf is None:
        continue
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = images[key]
    tex.interpolation = 'Closest'
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
# Ground plane for scale.
bpy.ops.mesh.primitive_plane_add(size=40000, location=(0, 0, -2))
cam_data = bpy.data.cameras.new('cam')
cam_data.lens = lens
cam_data.clip_end = 100000
cam_obj = bpy.data.objects.new('cam', cam_data)
scene.collection.objects.link(cam_obj)
cam_obj.location = cam
cam_obj.rotation_euler = (look - cam).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam_obj
try:
    scene.render.engine = 'BLENDER_WORKBENCH'
except TypeError:
    pass
shading = scene.display.shading
shading.light = 'STUDIO'
shading.color_type = 'TEXTURE'
shading.show_cavity = True
shading.cavity_type = 'BOTH'
shading.show_shadows = True
scene.display.shadow_focus = 0.5
scene.render.resolution_x, scene.render.resolution_y = size
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print('preview', out)
