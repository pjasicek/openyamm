"""Render a prop GLB (or blend object) as one strip: front, three-quarter, right side, back, top three-quarter.
Front = looking at the model's glTF +Z face (Blender -Y). Eevee with the materials (tex) or Workbench clay (clay).
Several models (a body and its overlay or lid) are joined with commas. VIEWS_POSE=open shows the last frame of each
part's `open` clip; VIEWS_VARIANT=<name> shows that KHR_materials_variants colour.
Usage: blender -b --factory-startup --python views.py -- <in.glb[,more.glb]> <out.png> [clay|tex] [cell px] [dark]"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index('--') + 1:]
glb, out = args[0], args[1]
mode = args[2] if len(args) > 2 else 'tex'
cell = int(args[3]) if len(args) > 3 else 420
bpy.ops.wm.read_factory_settings(use_empty=True)
for path in glb.split(','):
    bpy.ops.import_scene.gltf(filepath=path)
if os.environ.get('VIEWS_POSE'):
    for o in bpy.context.scene.objects:
        clips = [a for a in bpy.data.actions if os.environ['VIEWS_POSE'] in a.name]
        if o.animation_data and clips:
            o.animation_data.action = clips[0]
            bpy.context.scene.frame_set(int(clips[0].frame_range[1]))
if os.environ.get('VIEWS_VARIANT'):
    # The ichor materials are named 'Ichor <kind> <colour>' (build_ichor.py): swap every slot to the asked colour.
    for o in bpy.context.scene.objects:
        for slot in getattr(o, 'material_slots', []):
            if slot.material and slot.material.name.startswith('Ichor '):
                kind = slot.material.name.split()[1]
                wanted = bpy.data.materials.get(f"Ichor {kind} {os.environ['VIEWS_VARIANT']}")
                if wanted:
                    slot.material = wanted
# The native renderer selects one flipbook frame per card. Show one in Eevee as well.
for mat in bpy.data.materials:
    flipbook = mat.get('openyamm_flipbook')
    if flipbook and mat.use_nodes:
        columns, rows, fps = flipbook
        frame = round(fps * 0.4) % (columns * rows)
        nodes = mat.node_tree.nodes
        uv = nodes.new('ShaderNodeTexCoord')
        tile = nodes.new('ShaderNodeVectorMath')
        tile.operation = 'MULTIPLY_ADD'
        tile.inputs[1].default_value = (1 / columns, 1 / rows, 1)
        tile.inputs[2].default_value = ((frame % columns) / columns, 1 - (frame // columns + 1) / rows, 0)
        mat.node_tree.links.new(uv.outputs['UV'], tile.inputs[0])
        for node in nodes:
            if node.type == 'TEX_IMAGE':
                mat.node_tree.links.new(tile.outputs[0], node.inputs['Vector'])
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH' and '_LOD' not in o.name]
for o in bpy.context.scene.objects:
    if o.type == 'MESH' and '_LOD' in o.name:
        o.hide_render = True
lo = Vector((1e9,) * 3)
hi = Vector((-1e9,) * 3)
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        lo = Vector(map(min, lo, w))
        hi = Vector(map(max, hi, w))
if os.environ.get('VIEWS_ZMAX'):
    # Wave 2 (the cable anchor, 2,528 tall): frame only the part below this height (map units; the model is in
    # metres of 80 units), the rest runs out of frame.
    hi.z = min(hi.z, float(os.environ['VIEWS_ZMAX']) / 80.0)
centre = (lo + hi) / 2
radius = max((hi - lo).length / 2, 1e-3)
scene = bpy.context.scene
scene.render.resolution_x = scene.render.resolution_y = cell
scene.render.film_transparent = False
world = bpy.data.worlds.new('W')
scene.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.08, 0.07, 0.075, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 1.0
if mode == 'clay':
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'SINGLE'
    scene.display.shading.single_color = (0.6, 0.58, 0.55)
elif os.environ.get('VIEWS_GAME'):
    # Game-like: a dark night, a dim warm key, no film curve (the engine does not desaturate bright emission).
    scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [
        e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
    scene.view_settings.view_transform = 'Standard'
    world.node_tree.nodes['Background'].inputs[0].default_value = (0.012, 0.008, 0.011, 1)
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sun.data.energy = 1.6
    sun.data.color = (1.0, 0.78, 0.7)
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    scene.collection.objects.link(sun)
else:
    scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [
        e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
    world.node_tree.nodes['Background'].inputs[0].default_value = (0.35, 0.33, 0.34, 1)
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    scene.collection.objects.link(sun)
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = 'ORTHO'
cam.data.ortho_scale = radius * 2.15
cam.data.clip_start = radius * 0.01
cam.data.clip_end = radius * 10   # map-unit models (the Cradle rows): the default far plane cuts them
shots = [('front', 0, 8), ('quarter', 35, 22), ('side', 90, 8), ('back', 180, 8), ('top', 215, 50)]
paths = []
billboards = [(o, o.matrix_world.copy()) for o in meshes if o.data.materials
              and all(m and m.get('openyamm_billboard') for m in o.data.materials)]
for name, az, el in shots:
    a, e = math.radians(az), math.radians(el)
    for card, original in billboards:
        facing = Matrix.Rotation(a, 4, 'Z') @ original
        facing.translation = original.translation
        card.matrix_world = facing
    direction = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = centre + direction * radius * 4
    cam.rotation_euler = (-direction).to_track_quat('-Z', 'Y').to_euler()
    path = f'{out}.{name}.png'
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    paths.append(path)
strip = bpy.data.images.new('strip', cell * len(paths), cell)
pixels = [0.0] * (cell * len(paths) * cell * 4)
for k, path in enumerate(paths):
    image = bpy.data.images.load(path)
    src = list(image.pixels)
    for y in range(cell):
        row = src[y * cell * 4:(y + 1) * cell * 4]
        start = (y * cell * len(paths) + k * cell) * 4
        pixels[start:start + cell * 4] = row
strip.pixels = pixels
strip.filepath_raw = out
strip.file_format = 'PNG'
strip.save()
import os
for path in paths:
    os.remove(path)
print('VIEWS', out, 'bounds', tuple(round(v, 3) for v in lo), tuple(round(v, 3) for v in hi))
