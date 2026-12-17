"""Render installed weapon props side by side (orthographic, longest axis vertical) for the spear/glaive choice.
Blender: tools/run_creature_blender.sh level_generation/creatures/rob_soldier_claude/scripts/render_props.py -- <out.png> <glb>...
Each prop is turned so its longest extent is world Z and its widest flat side faces the camera (-Y), rendered alone at
one common scale (2.4 m tall frame), then pasted into one sheet."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index('--') + 1:]
out, glbs = args[0], args[1:]
W, H, FRAME = 300, 900, 2.4
tiles = []
for path in glbs:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and 'LOD' not in o.name and 'Shadow' not in o.name]
    for o in bpy.data.objects:
        if o.type == 'MESH' and o not in meshes:
            o.hide_render = True
    co = np.concatenate([np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]) for o in meshes])
    ext = co.max(0) - co.min(0)
    long_ax = int(np.argmax(ext))
    others = [i for i in range(3) if i != long_ax]
    wide_ax = others[int(np.argmax(ext[others]))]
    thin_ax = [i for i in others if i != wide_ax][0]
    # rows of R: new X = wide, new Y = thin, new Z = long
    R = np.zeros((3, 3))
    R[0, wide_ax] = 1
    R[1, thin_ax] = 1
    R[2, long_ax] = 1
    if np.linalg.det(R) < 0:
        R[0] *= -1
    root = bpy.data.objects.new('root', None)
    bpy.context.scene.collection.objects.link(root)
    for o in bpy.data.objects:
        if o.parent is None and o is not root:
            o.parent = root
    root.matrix_world = Matrix(R.tolist()).to_4x4()
    bpy.context.view_layer.update()
    co = np.concatenate([np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]) for o in meshes])
    lo, hi = co.min(0), co.max(0)
    centre = (lo + hi) / 2
    scene = bpy.context.scene
    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    scene.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in engines else 'BLENDER_EEVEE_NEXT'
    scene.render.resolution_x, scene.render.resolution_y = W, H
    world = bpy.data.worlds.new('w')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.5, 0.5, 1)
    scene.world = world
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy = 3
    sun.rotation_euler = (math.radians(60), 0, math.radians(20))
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = FRAME
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = (centre[0], centre[1] - 5, centre[2])
    cam.rotation_euler = (math.radians(90), 0, 0)
    tile = os.path.splitext(out)[0] + f'_{len(tiles)}.png'
    scene.render.filepath = tile
    bpy.ops.render.render(write_still=True)
    tiles.append(tile)
    print('PROP', os.path.basename(path), 'long', round(float(ext[long_ax]), 3), 'wide', round(float(ext[wide_ax]), 3),
          'thin', round(float(ext[thin_ax]), 3))

px = np.zeros((H, W * len(tiles), 4), np.float32)
for k, tile in enumerate(tiles):
    im = bpy.data.images.load(tile)
    px[:, W * k:W * (k + 1)] = np.array(im.pixels[:], np.float32).reshape(H, W, 4)
img = bpy.data.images.new('sheet', W * len(tiles), H)
img.pixels = px.ravel()
img.filepath_raw = out
img.file_format = 'PNG'
img.save()
