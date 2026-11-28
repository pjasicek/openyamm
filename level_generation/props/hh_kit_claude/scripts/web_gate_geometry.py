"""The Ancient gate's Smart Topology return made walkable before prep_uv (lane PG; props.json `geometry_source`).

Meshy built the tiled chitin platform about 0.4 m thick and 10.3 m across; the party cannot step a 32-unit riser
(lanes/ST.md) and the old gate's footprint was 9.8 m. So, in the return's own frame scaled to the 9.5 m binding
height: heights under the platform top (PLATFORM_TOP) are squeezed to FLAT (everything above moves down with it),
and the platform's outer band beyond KEEP_R is pulled in so the footprint radius is FOOT_R. Then the turn (`yaw`
degrees about up) so the open front faces glTF +Z. Writes work/hh_web_gate/geometry.glb.
Usage: blender -b --factory-startup --python web_gate_geometry.py -- [yaw degrees]"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
SOURCE = os.path.join(PROJECT, 'meshy', 'meshy', 'hh_web_gate_st_v2', 'model_urls_glb.glb')
OUT = os.path.join(PROJECT, 'work', 'hh_web_gate', 'geometry.glb')
HEIGHT = 9.5
PLATFORM_TOP, FLAT = 0.40, 0.12
KEEP_R, FOOT_R = 4.0, 4.9

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
yaw = float(args[0]) if args else 0.0
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SOURCE)
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in bpy.context.scene.objects:
    o.select_set(o in meshes)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
obj = bpy.context.view_layer.objects.active
obj.parent = None
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o in list(bpy.context.scene.objects):
    if o != obj:
        bpy.data.objects.remove(o, do_unlink=True)
me = obj.data
co = np.array([v.co[:] for v in me.vertices])
scale = HEIGHT / np.ptp(co[:, 2])
co = co * scale
co[:, 2] -= co[:, 2].min()
co[:, 0] -= (co[:, 0].min() + co[:, 0].max()) / 2
co[:, 1] -= (co[:, 1].min() + co[:, 1].max()) / 2
z = co[:, 2]
co[:, 2] = np.where(z < PLATFORM_TOP, z * FLAT / PLATFORM_TOP, z - (PLATFORM_TOP - FLAT))
r = np.hypot(co[:, 0], co[:, 1])
r_max = r.max()
pulled = np.where(r > KEEP_R, KEEP_R + (r - KEEP_R) * (FOOT_R - KEEP_R) / (r_max - KEEP_R), r)
ratio = np.where(r > 1e-6, pulled / np.maximum(r, 1e-6), 1.0)
co[:, 0] *= ratio
co[:, 1] *= ratio
if yaw:
    a = math.radians(yaw)
    x, y = co[:, 0].copy(), co[:, 1].copy()
    co[:, 0], co[:, 1] = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
for v, c in zip(me.vertices, co):
    v.co = c
me.update()
os.makedirs(os.path.dirname(OUT), exist_ok=True)
obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=False, export_materials='NONE')
print(f'GEOMETRY {OUT} scale {scale:.4f} footprint {r_max:.2f} -> {FOOT_R} m, platform {PLATFORM_TOP} -> {FLAT} m, '
      f'height {co[:, 2].max():.2f} m')
