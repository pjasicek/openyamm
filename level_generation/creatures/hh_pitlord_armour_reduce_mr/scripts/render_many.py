"""Blender: render strips of several GLBs in one process (views.py's cameras and lights, framed on the FIRST model's
bounds so rows line up), each as <outdir>/<stem>.<mode>.png. Shots: front, quarter, side, back, top (views.py) or a
custom list via RENDER_SHOTS="az:el,az:el". RENDER_ZOOM=<centre x,y,z>:<radius> renders a close-up instead.
Usage: blender -b --factory-startup --python render_many.py -- <outdir> <tex|clay> <cell> <glb>..."""
import math
import os
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
outdir, mode, cell, glbs = args[0], args[1], int(args[2]), args[3:]
os.makedirs(outdir, exist_ok=True)
shots = [(0, 8), (35, 22), (90, 8), (180, 8), (215, 50)]
if os.environ.get('RENDER_SHOTS'):
    shots = [tuple(float(x) for x in s.split(':')) for s in os.environ['RENDER_SHOTS'].split(',')]
frame = None
for path in glbs:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    if os.environ.get('RENDER_VARIANT'):
        # KHR_materials_variants: the Blender importer keeps the variant list; switch every slot by name suffix
        suffix = '_' + os.environ['RENDER_VARIANT']
        for o in meshes:
            for slot in o.material_slots:
                if slot.material:
                    base = slot.material.name
                    cand = bpy.data.materials.get(base + suffix) or next(
                        (m for m in bpy.data.materials if m.name.startswith(base) and m.name.endswith(suffix)), None)
                    if cand:
                        slot.material = cand
    if frame is None:
        lo = Vector((1e9,) * 3)
        hi = Vector((-1e9,) * 3)
        for o in meshes:
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                lo = Vector(map(min, lo, w))
                hi = Vector(map(max, hi, w))
        centre = (lo + hi) / 2
        radius = max((hi - lo).length / 2, 1e-3)
        if os.environ.get('RENDER_ZOOM'):
            c, r = os.environ['RENDER_ZOOM'].split(':')
            x, y, z = (float(v) for v in c.split(','))
            centre, radius = Vector((x, -z, y)), float(r)      # glTF (x, y, z) -> Blender (x, -z, y)
        frame = (centre, radius)
    centre, radius = frame
    scene = bpy.context.scene
    scene.render.resolution_x = scene.render.resolution_y = cell
    world = bpy.data.worlds.new('W')
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (0.08, 0.07, 0.075, 1)
    if mode == 'clay':
        scene.render.engine = 'BLENDER_WORKBENCH'
        scene.display.shading.light = 'STUDIO'
        scene.display.shading.color_type = 'SINGLE'
        scene.display.shading.single_color = (0.6, 0.58, 0.55)
        scene.display.shading.show_cavity = True
    else:
        engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
        scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engines else 'BLENDER_EEVEE'
        bg.inputs[0].default_value = (0.35, 0.33, 0.34, 1)
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
        sun.data.energy = 3.0
        sun.rotation_euler = (math.radians(50), 0, math.radians(30))
        scene.collection.objects.link(sun)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = radius * 2.15
    cam.data.clip_end = radius * 20
    stem = os.path.splitext(os.path.basename(path))[0]
    paths = []
    for k, (az, el) in enumerate(shots):
        a, e = math.radians(az), math.radians(el)
        direction = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        cam.location = centre + direction * radius * 4
        cam.rotation_euler = (-direction).to_track_quat('-Z', 'Y').to_euler()
        p = os.path.join(outdir, f'{stem}.{mode}.{k}.png')
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    print('RENDERED', stem, len(paths))
