"""Blender: render posed composites (pose_job.py jobs): grey body + textured add-ons, orthographic shots.
Env: RENDER_SHOTS="az:el,..." (default front, three-quarter, side, back), RENDER_ZOOM="x,y,z:r" (glTF world
coordinates), RENDER_TIER=<dir>: replace each add-on base colour image by <dir>/<material name>.png when present.
Usage: blender -b --factory-startup --python scene_render.py -- <outdir> <cell> <job.json>..."""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index('--') + 1:]
outdir, cell, jobs = args[0], int(args[1]), args[2:]
os.makedirs(outdir, exist_ok=True)
C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # glTF -> Blender axes
shots = [(0, 8), (35, 15), (90, 8), (180, 8)]
if os.environ.get('RENDER_SHOTS'):
    shots = [tuple(float(x) for x in s.split(':')) for s in os.environ['RENDER_SHOTS'].split(',')]
frame = None
for path in jobs:
    job = json.load(open(path))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=job['body'])
    for att in job['attachments']:
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=att['glb'])
        M = Matrix(att['matrix'])
        for o in set(bpy.context.scene.objects) - before:
            if o.type == 'MESH' and o.parent is None:
                o.matrix_world = C @ M @ C.inverted()
    tier = os.environ.get('RENDER_TIER')
    if tier:
        for mat in bpy.data.materials:
            png = os.path.join(tier, mat.name.split('.')[0] + '.png')   # right-side copies import as <name>.001
            if os.path.exists(png) and mat.node_tree:
                node = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                link = node and node.inputs['Base Color'].links
                if link:
                    link[0].from_node.image = bpy.data.images.load(png)
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    id_mode = os.environ.get('RENDER_ID') == '1'
    if frame is None:
        lo = Vector((1e9,) * 3)
        hi = Vector((-1e9,) * 3)
        for o in meshes:
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                lo = Vector(map(min, lo, w))
                hi = Vector(map(max, hi, w))
        centre, radius = (lo + hi) / 2, max((hi - lo).length / 2, 1e-3)
        if os.environ.get('RENDER_ZOOM'):
            c, r = os.environ['RENDER_ZOOM'].split(':')
            x, y, z = (float(v) for v in c.split(','))
            centre, radius = Vector((x, -z, y)), float(r)
        frame = (centre, radius)
    centre, radius = frame
    scene = bpy.context.scene
    scene.render.resolution_x = scene.render.resolution_y = cell
    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engines else 'BLENDER_EEVEE'
    if id_mode:
        # ID render: body red, add-ons green, flat, no anti-aliasing (poke-through comparison)
        scene.render.engine = 'BLENDER_WORKBENCH'
        scene.display.shading.light = 'FLAT'
        scene.display.shading.color_type = 'OBJECT'
        scene.display.render_aa = 'OFF'
        scene.display_settings.display_device = 'sRGB'
        scene.view_settings.view_transform = 'Standard'
        for o in meshes:
            o.color = (1, 0, 0, 1) if o.name.startswith('Body') else (0, 1, 0, 1)
    world = bpy.data.worlds.new('W')
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (0.35, 0.33, 0.34, 1)
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = radius * 2.1
    cam.data.clip_end = radius * 20
    stem = os.path.splitext(os.path.basename(path))[0]
    for k, (az, el) in enumerate(shots):
        a, e = math.radians(az), math.radians(el)
        direction = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        cam.location = centre + direction * radius * 4
        cam.rotation_euler = (-direction).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(outdir, f'{stem}.{"id" if id_mode else "tex"}.{k}.png')
        bpy.ops.render.render(write_still=True)
    print('RENDERED', stem)
