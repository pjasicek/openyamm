"""Textured look at lane P's set-piece GLBs: each GLB imported alone and rendered from four sides (front three-quarter
left and right, side, back three-quarter) with workbench texture colours on a dark ground, into one strip
output/kore/P/previews/look_<name>.png (a sheet's model side). Emissive parts read as their base colour here.

    tools/p_heavy.sh 16 /snap/bin/blender -b --factory-startup --python tools/look.py -- <glb> [<glb> ...]
"""
import math
import os
import sys

import bpy
from mathutils import Vector

OUT = os.environ.get('PREVIEW_OUT', '/home/pjasicek/github/OpenYAMM/output/kore/P/previews')
VIEWS = [('front_l', -35, 12), ('front_r', 35, 12), ('side', 90, 8), ('back', 155, 18)]


def setup():
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light = 'STUDIO'
    sh.color_type = 'TEXTURE'
    sh.show_shadows = True
    sh.show_cavity = False
    sc.render.film_transparent = False
    sc.world = bpy.data.worlds.new('w') if not sc.world else sc.world
    sh.background_type = 'VIEWPORT'
    sh.background_color = (0.05, 0.06, 0.08)
    sc.render.resolution_x, sc.render.resolution_y = 640, 640
    sc.display.render_aa = '8'


def render(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup()
    bpy.ops.import_scene.gltf(filepath=path)
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    lo = Vector([min((o.matrix_world @ Vector(c))[i] for o in obs for c in o.bound_box) for i in range(3)])
    hi = Vector([max((o.matrix_world @ Vector(c))[i] for o in obs for c in o.bound_box) for i in range(3)])
    mid = (lo + hi) / 2
    size = max((hi - lo).length, 1.0)
    # a ground plane at z = 0
    bpy.ops.mesh.primitive_plane_add(size=size * 3, location=(mid.x, mid.y, 0))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam.data.lens = 50
    cam.data.clip_start = size * 0.01
    cam.data.clip_end = size * 20
    name = os.path.splitext(os.path.basename(path))[0]
    frames = []
    for tag, az, el in VIEWS:
        a, e = math.radians(az), math.radians(el)
        d = size * 1.25
        # front is -Y: azimuth 0 looks from -Y
        cam.location = mid + Vector((d * math.sin(a) * math.cos(e), -d * math.cos(a) * math.cos(e), d * math.sin(e)))
        cam.rotation_euler = (mid - cam.location).to_track_quat('-Z', 'Y').to_euler()
        out = os.path.join(OUT, f'_look_{name}_{tag}.png')
        bpy.context.scene.render.filepath = out
        bpy.ops.render.render(write_still=True)
        frames.append(out)
    # stitch with PIL if present, else leave the frames
    try:
        from PIL import Image
        ims = [Image.open(f) for f in frames]
        strip = Image.new('RGB', (sum(i.width for i in ims), ims[0].height))
        x = 0
        for im in ims:
            strip.paste(im, (x, 0))
            x += im.width
        strip.save(os.path.join(OUT, f'look_{name}.png'))
        for f in frames:
            os.remove(f)
    except ImportError:
        pass
    print('LOOK', name, f'{hi.x - lo.x:.0f} x {hi.y - lo.y:.0f} x {hi.z - lo.z:.0f}')


os.makedirs(OUT, exist_ok=True)
for p in sys.argv[sys.argv.index('--') + 1:]:
    render(p)
