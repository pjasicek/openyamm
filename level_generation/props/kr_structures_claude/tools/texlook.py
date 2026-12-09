"""Textured look at lane P's structure GLBs (route S): every GLB named on the command line is imported into ONE scene
(the First Tree's trunk and crown together), each material given lane T's picture of its name
(`kore/art/textures/finished/<name>_x1.png`, or the hook's stand-in when lane T has not made it yet) at the UVs
the GLB carries, then rendered from four sides with workbench texture colours into one strip
output/kore/P/previews/texlook_<first name>.png.

    tools/p_heavy.sh 4 /snap/bin/blender -b --factory-startup --python tools/texlook.py -- <glb> [<glb> ...] [--below]
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import kore_structures as ks  # noqa: E402

FINISHED = '/home/pjasicek/github/OpenYAMM/level_generation/projects/web_world2/kore/art/textures/finished'
OUT = os.environ.get('PREVIEW_OUT', '/home/pjasicek/github/OpenYAMM/output/kore/P/previews')
VIEWS = [('front_l', -35, 10), ('front_r', 35, 10), ('side', 90, 6), ('back', 160, 14)]


def picture(name):
    base = name.split('.')[0]
    for n in (base, ks.TEXTURE_STANDINS.get(base, base)):
        for suffix in ('_x1.png', '.png'):
            p = os.path.join(FINISHED, n + suffix)
            if os.path.exists(p):
                return p
    return None


def texture_materials():
    for mat in bpy.data.materials:
        p = picture(mat.name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf is None:
            continue
        if p:
            img = bpy.data.images.load(p, check_existing=True)
            tex = nt.nodes.new('ShaderNodeTexImage')
            tex.image = img
            tex.interpolation = 'Closest'
            nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
            nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
            mat.blend_method = 'CLIP' if hasattr(mat, 'blend_method') else None
        else:
            bsdf.inputs['Base Color'].default_value = (1.0, 0.0, 1.0, 1.0)


def main():
    args = sys.argv[sys.argv.index('--') + 1:]
    below = '--below' in args
    paths = [a for a in args if a.endswith('.glb')]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light = 'STUDIO'
    sh.color_type = 'TEXTURE'
    sh.show_shadows = True
    sh.background_type = 'VIEWPORT'
    sh.background_color = (0.55, 0.68, 0.82)
    sc.render.resolution_x, sc.render.resolution_y = 720, 720
    sc.display.render_aa = '8'
    for p in paths:
        bpy.ops.import_scene.gltf(filepath=p)
    texture_materials()
    obs = [o for o in sc.objects if o.type == 'MESH']
    lo = Vector([min((o.matrix_world @ Vector(c))[i] for o in obs for c in o.bound_box) for i in range(3)])
    hi = Vector([max((o.matrix_world @ Vector(c))[i] for o in obs for c in o.bound_box) for i in range(3)])
    mid = (lo + hi) / 2
    size = max((hi - lo).length, 1.0)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = 50
    name = os.path.splitext(os.path.basename(paths[0]))[0]
    views = VIEWS + ([('below', -20, -35)] if below else [])
    for tag, az, el in views:
        a, e = math.radians(az - 90), math.radians(el)
        d = size * 1.25
        cam.location = mid + Vector((d * math.cos(e) * math.cos(a), d * math.cos(e) * math.sin(a), d * math.sin(e)))
        cam.rotation_euler = (mid - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.clip_end = size * 10
        sc.render.filepath = os.path.join(OUT, f'_tl_{name}_{tag}.png')
        bpy.ops.render.render(write_still=True)
    print('TEXLOOK', name, [t for t, _, _ in views])


main()
