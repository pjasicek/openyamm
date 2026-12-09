"""Quick look at lane P's GLBs: each in its own frame, three-quarter view (and one from below for the sky panel),
workbench render with a flat colour per material (named textures do not exist yet). Writes
output/kore/P/previews/<name>.png. Run through tools/build_structures.sh-style heavy slot:

    heavy_slot.sh 16 blender -b --factory-startup --python tools/preview.py -- <glb> [<glb> ...]
"""
import hashlib
import math
import os
import sys

import bpy
from mathutils import Vector

OUT = os.environ.get('PREVIEW_OUT', '/home/pjasicek/github/OpenYAMM/output/kore/P/previews')


def colour(name):
    known = {'kr_hullpn': (0.86, 0.86, 0.82), 'kr_hullms': (0.55, 0.66, 0.42), 'kr_hulltr': (0.7, 0.72, 0.7),
             'kr_hullrb': (0.8, 0.8, 0.76), 'kr_hedgewl': (0.25, 0.45, 0.2), 'kr_hedgetp': (0.3, 0.52, 0.24),
             'kr_hedgebr': (0.5, 0.38, 0.2), 'kr_skypn': (0.62, 0.74, 0.9), 'kr_skybrk': (0.12, 0.12, 0.16),
             'kr_railblk': (1.0, 0.2, 0.8)}
    for k, v in known.items():
        if name.startswith(k):
            return v
    h = hashlib.md5(name.encode()).digest()
    return (h[0] / 255, h[1] / 255, h[2] / 255)


def render(path, from_below=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    for o in obs:
        for slot in o.material_slots:
            if slot.material:
                mat = slot.material
                bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) \
                    if mat.use_nodes else None
                if bsdf is not None and not bsdf.inputs['Base Color'].is_linked and not mat.name.startswith('kr_h') \
                        and not mat.name.startswith('kr_sky') and not mat.name.startswith('kr_rail'):
                    base = bsdf.inputs['Base Color'].default_value
                    emit = bsdf.inputs['Emission Strength'].default_value
                    if emit > 0.5:
                        base = bsdf.inputs['Emission Color'].default_value
                    c = (base[0] ** 0.45, base[1] ** 0.45, base[2] ** 0.45)
                else:
                    c = colour(mat.name)
                mat.diffuse_color = (*c, 1.0)
    lo = Vector((min(v[i] for o in obs for v in (o.matrix_world @ Vector(c) for c in o.bound_box)) for i in range(3)))
    hi = Vector((max(v[i] for o in obs for v in (o.matrix_world @ Vector(c) for c in o.bound_box)) for i in range(3)))
    mid, size = (lo + hi) / 2, (hi - lo).length
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'MATERIAL'
    scene.display.shading.show_cavity = True
    scene.render.resolution_x, scene.render.resolution_y = 900, 700
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    # Blender after import: glTF +Z front = Blender -Y. Three-quarter from the front-left, a little above.
    if from_below:
        d = Vector((0.35, -0.5, -0.8)).normalized()
    else:
        d = Vector((-0.6, -0.75, 0.35)).normalized()
    cam.location = mid + d * size * 1.3
    cam.rotation_euler = (mid - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 40
    cam.data.clip_end = size * 10
    name = os.path.splitext(os.path.basename(path))[0] + ('_below' if from_below else '')
    os.makedirs(OUT, exist_ok=True)
    scene.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)
    print('PREVIEW', scene.render.filepath)


args = sys.argv[sys.argv.index('--') + 1:]
for p in args:
    render(p)
    if 'fall_panel' in p or 'crown' in p:
        render(p, from_below=True)
