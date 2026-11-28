"""Lane KC (Blender): render posed actor GLBs from kc_pose.py under Kreegfall-like dark lava light.

    blender -b -P kc_render.py -- <glb dir> <png dir> [size] [names...]

One tile per GLB, three-quarter front at a slightly raised eye, framed to the actor's bounds. Light: dim red sky
ambient (Kreegfall's sky tints everything red), a warm low key, an orange lava bounce from below and a faint cool
rim so the silhouette separates. Same light for every actor and for before/after.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
source, target = args[0], args[1]
size = int(args[2]) if len(args) > 2 else 420
only = set(args[3:])
os.makedirs(target, exist_ok=True)
# Extra camera yaw (degrees) for bodies whose rest facing differs from the humanoids'.
YAW = {}


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.render.resolution_x = size
    scene.render.resolution_y = int(size * 1.25)
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    world = bpy.data.worlds.new('kreegfall')
    world.use_nodes = True
    background = world.node_tree.nodes['Background']
    background.inputs[0].default_value = (0.16, 0.05, 0.04, 1)
    background.inputs[1].default_value = 0.55
    scene.world = world
    return scene


def lamp(name, kind, energy, colour, rotation=None, location=None, size_=None):
    data = bpy.data.lights.new(name, kind)
    data.energy = energy
    data.color = colour
    if size_ is not None and kind == 'AREA':
        data.size = size_
    if kind == 'SUN':
        data.angle = math.radians(8)
    obj = bpy.data.objects.new(name, data)
    if rotation:
        obj.rotation_euler = [math.radians(a) for a in rotation]
    if location:
        obj.location = location
    bpy.context.scene.collection.objects.link(obj)
    return obj


def render(path, out):
    scene = setup()
    bpy.ops.import_scene.gltf(filepath=path)
    meshes = [o for o in scene.objects if o.type == 'MESH']
    low = Vector((1e9, 1e9, 1e9))
    high = -low
    for obj in meshes:
        for corner in obj.bound_box:
            world = obj.matrix_world @ Vector(corner)
            low = Vector(map(min, low, world))
            high = Vector(map(max, high, world))
    centre = (low + high) / 2
    extent = high - low
    height = max(extent.z, 0.05)
    radius = max(extent.x, extent.y, extent.z) / 2
    # Floor: dark basalt with a faint lava sheen.
    bpy.ops.mesh.primitive_plane_add(size=radius * 40, location=(centre.x, centre.y, low.z))
    floor = bpy.context.object
    material = bpy.data.materials.new('basalt')
    material.use_nodes = True
    shader = material.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = (0.03, 0.022, 0.02, 1)
    shader.inputs['Roughness'].default_value = 0.8
    floor.data.materials.append(material)
    # Key: warm, low, from front-left; lava bounce from below front; cool faint rim behind right.
    lamp('key', 'SUN', 2.6, (1.0, 0.62, 0.42), rotation=(58, 0, -40))
    lamp('rim', 'SUN', 1.1, (0.75, 0.7, 0.9), rotation=(-60, 0, 30))
    lava = lamp('lava', 'AREA', 60 * radius * radius, (1.0, 0.38, 0.1), location=(centre.x + radius * 0.6,
                centre.y - radius * 2.2, low.z + 0.02), size_=radius * 2)
    lava.rotation_euler = (math.radians(-70), 0, 0)
    camera_data = bpy.data.cameras.new('camera')
    camera_data.lens = 50
    camera = bpy.data.objects.new('camera', camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    yaw = math.radians(-30 + YAW.get(os.path.basename(out)[:-4], 0))
    direction = Vector((math.sin(yaw), -math.cos(yaw), 0.22)).normalized()
    # Portrait frame: the 36 mm sensor spans the height, 0.8 of it the width (50 mm lens).
    across = max(extent.x, extent.y)
    fit = max(height / 2 / 0.36, across / 2 / 0.288) * 1.1 + across * 0.3
    camera.location = centre + direction * fit
    camera.rotation_euler = (centre - camera.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = out
    bpy.ops.render.render(write_still=True)


for name in sorted(os.listdir(source)):
    if not name.endswith('.glb') or (only and name[:-4] not in only):
        continue
    out = os.path.join(target, name[:-4] + '.png')
    render(os.path.join(source, name), out)
    print('RENDERED', out, flush=True)
