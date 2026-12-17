"""Crossbowman (L6b): orthographic look-dev renders of prop GLBs in their own space (LOD0 only), views along +x, -y,
+z (Blender axes) and a three-quarter, grey sky and a sun, materials as stored.
Usage: run_creature_blender.sh --token T rob_crossbowman_claude/scripts/xb_render_glb.py -- <out prefix> <size> <glb>..."""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
out, size, glbs = args[0], int(args[1]), args[2:]
for k, glb in enumerate(glbs):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and 'LOD' not in o.name and 'Shadow' not in o.name
              and 'LOD' not in o.data.name and 'Shadow' not in o.data.name]
    for o in bpy.data.objects:
        if o.type == 'MESH' and o not in meshes:
            o.hide_render = True
    co = np.concatenate([np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]) for o in meshes])
    lo, hi = co.min(0), co.max(0)
    c = Vector((lo + hi) / 2)
    ext = float((hi - lo).max())
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [
        e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
    sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.45, 0.47, 0.52, 1)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(40), 0, math.radians(200))
    sc.render.resolution_x = sc.render.resolution_y = size
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = ext * 1.1
    print('EXTENT', glb, np.round(hi - lo, 3), 'min', np.round(lo, 3), 'max', np.round(hi, 3))
    for name, d in (('x', Vector((-1, 0, 0))), ('y', Vector((0, 1, 0))), ('z', Vector((0, 0, -1))),
                    ('q', Vector((-1, 1, -0.6)))):
        d.normalize()
        cam.location = c - d * ext * 4
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = f'{out}_{k}_{name}.png'
        bpy.ops.render.render(write_still=True)
print('RENDERED', out)
