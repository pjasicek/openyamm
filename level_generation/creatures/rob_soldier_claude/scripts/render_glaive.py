"""Review sheet for a built polearm prop: per LOD a full side view, the head from the side, the head three-quarter and the
head edge-on, textured, EEVEE, on the masters' grey.
Blender: tools/run_creature_blender.sh --token <t> level_generation/creatures/rob_soldier_claude/scripts/render_glaive.py
    -- <out.png> <prop.glb> [head fraction along the shaft, default 0.62]"""
import math
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index('--') + 1:]
OUT, GLB = args[0], args[1]
HEAD_FROM = float(args[2]) if len(args) > 2 else 0.62
TW, TH = 640, 640

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
meshes = sorted([o for o in bpy.data.objects if o.type == 'MESH'], key=lambda o: o.name)
scene = bpy.context.scene
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
scene.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in engines else 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x, scene.render.resolution_y = TW, TH
scene.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new('w'); world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.216, 0.216, 0.216, 1)    # #808080 in sRGB
world.node_tree.nodes['Background'].inputs[1].default_value = 1.0
scene.world = world
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 2.5
scene.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.type = 'ORTHO'
scene.collection.objects.link(cam); scene.camera = cam


def frame_of(o):
    co = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
    c = co.mean(0)
    _, _, vt = np.linalg.svd(co - c, full_matrices=False)
    ax = vt[0]; t = (co - c) @ ax
    # head = the end with the wide part
    rad = np.linalg.norm((co - c) - np.outer(t, ax), axis=1)
    span = t.max() - t.min()
    if rad[t < t.min() + 0.3 * span].max() > rad[t > t.max() - 0.3 * span].max():
        ax = -ax; t = -t
    wide = (co - c) - np.outer(t, ax)
    _, _, vt2 = np.linalg.svd(wide[rad > np.percentile(rad, 90)], full_matrices=False)
    bl = vt2[0] - (vt2[0] @ ax) * ax; bl /= np.linalg.norm(bl)
    return c, ax, bl, np.cross(ax, bl), t.min(), t.max()


def shot(o, look, up, centre, scale, path):
    for m in meshes:
        m.hide_render = m is not o
    cam.data.ortho_scale = scale
    look = Vector(look).normalized(); up = Vector(up).normalized()
    cam.location = Vector(centre) - look * 5
    z = -look; x = up.cross(z).normalized(); y = z.cross(x)
    cam.matrix_world = Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Identity(4)
    cam.location = Vector(centre) - look * 5
    sun.rotation_euler = cam.rotation_euler.copy()                 # light from the camera side, tilted
    sun.rotation_euler.x -= math.radians(25); sun.rotation_euler.z += math.radians(20)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path)
    return np.array(im.pixels[:], np.float32).reshape(TH, TW, 4)


rows = []
for o in meshes:
    c, ax, bl, th, t0, t1 = frame_of(o)
    L = t1 - t0
    mid = c + ax * (t0 + t1) / 2
    hc = c + ax * (t0 + HEAD_FROM * L + t1) / 2
    hs = (t1 - (t0 + HEAD_FROM * L)) * 1.1
    tiles = [shot(o, th, -bl, mid, L * 1.05, OUT + '_t.png'),
             shot(o, th, ax, hc, hs, OUT + '_t.png'),
             shot(o, (th + bl * 0.6 - ax * 0.3), ax, hc, hs, OUT + '_t.png'),
             shot(o, bl, ax, hc, hs, OUT + '_t.png')]
    rows.append(np.concatenate(tiles, 1))
    print('PROP', o.name, 'length', round(float(L), 3), 'tris', sum(len(p.vertices) - 2 for p in o.data.polygons))
sheet = np.concatenate(rows[::-1], 0)
img = bpy.data.images.new('sheet', sheet.shape[1], sheet.shape[0])
img.pixels = sheet.ravel(); img.filepath_raw = OUT; img.file_format = 'PNG'; img.save()
