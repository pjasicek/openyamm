"""Review renders of several GLBs in one Blender run (one heavy slot for the batch): above, front three-quarter and
low views each, Eevee-free Cycles at low samples, on a neutral background.

blender --background --factory-startup --python batch_render.py -- <plain|textured> <out dir> <glb> [<glb> ...]
Writes <out dir>/<glb stem>_{above,three_quarter,low}.png. `plain` renders grey clay (a shape check)."""
import math
import os
import sys

import bpy
from mathutils import Vector

def render(glb, mode='textured', out_dir='.', stem=None):
    os.makedirs(out_dir, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    points = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector([min(p[i] for p in points) for i in range(3)])
    hi = Vector([max(p[i] for p in points) for i in range(3)])
    centre, size = (lo + hi) / 2, max(hi - lo)
    if mode == 'plain':
        clay = bpy.data.materials.new('clay')
        clay.use_nodes = True
        bsdf = next(n for n in clay.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        bsdf.inputs['Base Color'].default_value = (0.6, 0.6, 0.6, 1)
        bsdf.inputs['Roughness'].default_value = 0.6
        for o in meshes:
            o.data.materials.clear()
            o.data.materials.append(clay)
    for o in meshes:
        for m in o.data.materials:
            if m:
                m.use_backface_culling = True
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = 384
    scene.view_settings.view_transform = 'Standard'
    world = bpy.data.worlds.new('w')
    scene.world = world
    world.use_nodes = True
    background = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
    background.inputs['Color'].default_value = (0.16, 0.17, 0.2, 1)
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(40), 0, math.radians(30))
    scene.collection.objects.link(sun)
    camera = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = size * 1.35
    camera.data.clip_end = size * 10
    scene.collection.objects.link(camera)
    scene.camera = camera
    stem = stem or os.path.splitext(os.path.basename(glb))[0]
    if stem in ('model_urls_glb',):
        stem = os.path.basename(os.path.dirname(glb))
    for view, (yaw, pitch) in {'above': (0, 80), 'three_quarter': (35, 30), 'low': (-25, 12)}.items():
        y, p = math.radians(yaw), math.radians(pitch)
        direction = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p)))
        camera.location = centre + direction * size * 4
        camera.rotation_euler = (-direction).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(out_dir, f'{stem}_{view}.png')
        bpy.ops.render.render(write_still=True)
    print('REVIEW', stem)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]
    for path in args[2:]:
        render(path, args[0], args[1])
