"""Workbench clay renders of a tier_c mesh npz (vpos/tri/part, glTF axes) for geometry review: faces coloured by
'part', orthographic, views around a target. Optional extra npz meshes (parts) in other colours.
Args after --: <npz> <out png prefix> <cx> <cy> <cz> <ortho size> <views: comma list of az deg, e.g. 0,90,180,270>
[elev deg] [extra npz ...]"""
import math
import os
import sys

import bpy
import numpy as np

a = sys.argv[sys.argv.index('--') + 1:]
npz, out, cx, cy, cz, size, views = a[0], a[1], float(a[2]), float(a[3]), float(a[4]), float(a[5]), a[6]
elev = float(a[7]) if len(a) > 7 else 10.0
extras = a[8:]
COL = {0: (0.75, 0.72, 0.68), 1: (0.85, 0.75, 0.7), 2: (0.9, 0.9, 0.5), 3: (0.55, 0.75, 0.95), 4: (1.0, 0.3, 0.3),
       5: (1.0, 0.6, 0.2), 6: (0.6, 0.9, 0.6), 7: (0.7, 0.5, 0.9), 8: (0.4, 0.4, 0.45), 9: (0.55, 0.35, 0.2)}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def add(path, base_part=None):
    d = np.load(path)
    v = d['vpos']
    tri = d['tri']
    part = d['part'] if 'part' in d else np.zeros(len(tri), int)
    if base_part is not None:
        part = np.full(len(tri), base_part)
    bl = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
    me = bpy.data.meshes.new(os.path.basename(path))
    me.from_pydata(bl.tolist(), [], tri.tolist())
    me.update()
    mats = {}
    for p in sorted(set(part.tolist())):
        m = bpy.data.materials.new(f'p{p}')
        m.diffuse_color = (*COL.get(int(p) % 10, (0.5, 0.5, 0.5)), 1)
        me.materials.append(m)
        mats[p] = len(me.materials) - 1
    for poly in me.polygons:
        poly.material_index = mats[part[poly.index]]
    ob = bpy.data.objects.new(me.name, me)
    sc.collection.objects.link(ob)


add(npz)
for k, e in enumerate(extras):
    add(e, 6 + k)
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'MATERIAL'
sc.display.shading.show_backface_culling = False
sc.render.resolution_x = 700
sc.render.resolution_y = 700
sc.render.film_transparent = False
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
    # az 0: camera in front (+Z glTF = -Y Blender), 90: from the character's left (+X)
    d = np.array([math.sin(azr) * math.cos(el), -math.cos(azr) * math.cos(el), math.sin(el)])
    co.location = target + d * 5
    from mathutils import Vector
    co.rotation_euler = Vector(tuple(-d)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}_{az}.png'
    bpy.ops.render.render(write_still=True)
print('RENDERED', out, views)
