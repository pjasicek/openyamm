"""Textured workbench renders (flat studio light) of a static GLB, orthographic, around a target, for paint review.
Args after --: <glb> <out prefix> <cx> <cy> <cz> <ortho size> <az list> [elev] [res]"""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
src, out, cx, cy, cz, size, views = a[0], a[1], float(a[2]), float(a[3]), float(a[4]), float(a[5]), a[6]
elev = float(a[7]) if len(a) > 7 else 10.0
res = int(a[8]) if len(a) > 8 else 700
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'TEXTURE'
sc.display.shading.show_backface_culling = False
sc.render.resolution_x = res
sc.render.resolution_y = res
sc.world = bpy.data.worlds.new('w')
sc.world.color = (0.25, 0.25, 0.28)
cam = bpy.data.cameras.new('c')
cam.type = 'ORTHO'
cam.ortho_scale = size
co = bpy.data.objects.new('c', cam)
sc.collection.objects.link(co)
sc.camera = co
target = np.array([cx, -cz, cy])
for az in views.split(','):
    azr, el = math.radians(float(az)), math.radians(elev)
    d = np.array([math.sin(azr) * math.cos(el), -math.cos(azr) * math.cos(el), math.sin(el)])
    co.location = Vector(target + d * 5)
    co.rotation_euler = Vector(tuple(-d)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}_{az}.png'
    bpy.ops.render.render(write_still=True)
print('RENDERED', out, views)
