"""Blender (headless, tools/run_creature_blender.sh): the base body rendered with the base masters' fitted cameras
(scripts/nocloak_fit.py -> work/nocloak/cameras.json), bind pose, LOD0 colour meshes only (LOD and shadow meshes
hidden), the GLB's default materials (the base's paint), Workbench with the default studio light and the texture
colour, transparent film, 1024 x 1536 RGBA. Camera: orthographic, at azimuth phi and elevation el in glTF axes
(position direction (cos el sin phi, sin el, cos el cos phi)), looking at the fitted centre; ortho_scale = 1536 x pixel
size.
Args after --: <glb> <cameras.json> <out dir> [name suffix]"""
import json
import math
import sys

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
glb, cams, out = a[0], json.load(open(a[1]))['views'], a[2]
suffix = a[3] if len(a) > 3 else ''
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
for arm in (o for o in bpy.data.objects if o.type == 'ARMATURE'):
    if arm.animation_data:
        arm.animation_data.action = None
    for b in arm.pose.bones:
        b.matrix_basis.identity()
for o in bpy.data.objects:
    if o.type == 'MESH' and any(k in o.name or k in o.data.name for k in ('LOD', 'Shadow')):
        o.hide_render = True
bpy.context.view_layer.update()
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'
sh.color_type = 'TEXTURE'
sh.show_cavity = False
sh.show_shadows = False
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = 'ORTHO'
cam.data.clip_end = 100


def bl(v):
    """glTF (x, y, z) -> Blender (x, -z, y)"""
    return Vector((v[0], -v[2], v[1]))


for view, c in cams.items():
    W, H = c['canvas']
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = 100
    cam.data.sensor_fit = 'AUTO'
    cam.data.ortho_scale = max(W, H) * c['pixel_m']
    phi, el = math.radians(c['phi']), math.radians(c.get('elevation', 0))
    e = (math.cos(el) * math.sin(phi), math.sin(el), math.cos(el) * math.cos(phi))
    centre = bl(c['centre'])
    d = -bl(e)
    cam.location = centre + bl(e) * 10.0
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}/{view}{suffix}.png'
    bpy.ops.render.render(write_still=True)
    print('RENDERED', sc.render.filepath)
