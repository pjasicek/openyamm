"""Orthographic front (x,z), right side (y,z) and top (x,y) renders of the Body with a metric grid drawn on (labels
every 0.1 m) for reading joint positions; optional marker points from a json {name: [x,y,z]} (Blender coords).
Args: <blend> <out stem> <centre x,y,z> <size m> [markers json]"""
import bpy, sys, json
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = a[0], a[1]
C = np.array([float(x) for x in a[2].split(',')]); S = float(a[3])
MK = json.load(open(a[4])) if len(a) > 4 else {}
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
body = bpy.data.objects['Body']
for o in bpy.data.objects:
    if o.type == 'MESH' and o is not body: o.hide_render = True
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'SINGLE'; sc.display.shading.single_color = (.7, .7, .7)
R = 1000
sc.render.resolution_x = R; sc.render.resolution_y = R
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = S; cam.data.clip_end = 100
views = {'front': (Vector((0, -1, 0)), (0, 2)), 'side': (Vector((1, 0, 0)), (1, 2)), 'top': (Vector((0, 0, 1)), (0, 1))}
meta = {}
for name, (d, axes) in views.items():
    cam.location = Vector(C.tolist()) + d * 20
    up = 'Y'
    cam.rotation_euler = (-d).to_track_quat('-Z', up).to_euler()
    sc.render.filepath = f'{OUT}_{name}.png'; bpy.ops.render.render(write_still=True)
    # camera right / up axes in world for the pixel mapping
    M = cam.matrix_world.to_3x3()
    meta[name] = {'right': list(M.col[0]), 'up': list(M.col[1])}
json.dump({'centre': C.tolist(), 'size': S, 'res': R, 'views': meta, 'markers': MK}, open(OUT + '_meta.json', 'w'))
print('GRID', OUT)
