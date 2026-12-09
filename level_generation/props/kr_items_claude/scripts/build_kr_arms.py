"""Long items as a turned haft and flat heads (designs.json `builder: arms`): work/procedural/<icon>.glb.

Reads scripts/arm_masks.py's split of the master: the haft becomes a lathe (12 sides) along the master's axis with
each row's radius (rows kept where the radius changes or every 20 px), the head mask becomes a relief (items_claude's
build_icon_relief.relief(), imported: bevelled to a thin edge, a low ridge on wide blades, nearly round where narrow)
whose mid-plane passes through the haft's axis, so blades sink into the haft. Lying flat, its length along +X (the
master's top at +X), Z up. Paint is the GI route's (guides, Codex paint and mask, bake).
Usage: blender --background --factory-startup --python build_kr_arms.py -- [icon ...]"""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, '..', 'items_claude', 'scripts'))
import build_icon_relief as bir  # noqa: E402

DESIGNS = json.load(open(os.path.join(HERE, 'designs.json')))
MASKS = os.path.join(HERE, 'work', 'procedural', 'masks')
OUT = os.path.join(HERE, 'work', 'procedural')
PX = bir.PX
TEMPLATE = {'round': 4.0, 'slope': 0.08, 'simplify': 1.0, 'spacing': 9.0}
SIDES = 12


def load_alpha(path):
    image = bpy.data.images.load(path, check_existing=False)
    w, h = image.size
    pixels = np.array(image.pixels[:], np.float32).reshape(h, w, 4)[::-1]
    # A greyscale PNG loads into R, G and B; its alpha channel is 1.
    return pixels[:, :, 0]


def lathe(bm, profile, cx, cy, mid):
    rows = profile['rows']
    kept = [rows[0]]
    for y, r in rows[1:-1]:
        if abs(r - kept[-1][1]) > 0.5 or y - kept[-1][0] >= 20:
            kept.append([y, r])
    kept.append(rows[-1])
    axis = profile['axis']
    rings = []
    for y, r in kept:
        ring = []
        for k in range(SIDES):
            t = 2 * math.pi * k / SIDES
            ring.append(bm.verts.new(((axis - cx + r * math.cos(t)) * PX, -(y - cy) * PX, mid + r * PX * math.sin(t))))
        rings.append((y, r, ring))
    for (_, _, a), (_, _, b) in zip(rings, rings[1:]):
        for k in range(SIDES):
            bm.faces.new((a[k], a[(k + 1) % SIDES], b[(k + 1) % SIDES], b[k]))
    for index, sign in ((0, -1), (-1, 1)):
        y, r, ring = rings[index]
        tip = bm.verts.new(((axis - cx) * PX, -(y - cy + sign * max(1.0, r * 0.3)) * PX, mid))
        for k in range(SIDES):
            bm.faces.new((ring[k], ring[(k + 1) % SIDES], tip))
    return len(kept)


def build(icon):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    profile = json.load(open(os.path.join(MASKS, f'{icon}_haft.json')))
    alpha = load_alpha(os.path.join(MASKS, f'{icon}_head.png'))
    w, h = profile['size']
    entry = {'opaque_box': [0, 0, w, h], 'canvas': [w, h]}
    bir.prop = lambda bm, *args, **kwargs: None   # keep the relief's frame (cx, cy at the canvas middle)
    heads = bir.relief(alpha, entry, TEMPLATE)
    # relief() raised the mid-plane by its deepest bevel (front and back mirror it): the middle of its z extent.
    zs = sorted(v.co.z for v in heads.verts)
    mid = (zs[0] + zs[-1]) / 2 if zs else 0.0
    me = bpy.data.meshes.new(icon + '_heads')
    heads.to_mesh(me)
    heads.free()
    bm = bmesh.new()
    bm.from_mesh(me)
    cx, cy = w / 2, h / 2
    rings = lathe(bm, profile, cx, cy, mid)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.transform(bm, matrix=Matrix.Rotation(-math.pi / 2, 4, 'Z'), verts=bm.verts)
    out = bpy.data.meshes.new(icon)
    bm.to_mesh(out)
    bm.free()
    obj = bpy.data.objects.new(icon, out)
    bpy.context.scene.collection.objects.link(obj)
    tris = sum(len(p.vertices) - 2 for p in out.polygons)
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, icon + '.glb'), export_format='GLB', use_selection=False,
                              export_yup=True, export_materials='NONE', export_animations=False)
    lo = [min(v.co[i] for v in out.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in out.vertices) for i in range(3)]
    print(f'BUILT {icon}: triangles {tris}, haft rings {rings}, size {hi[0] - lo[0]:.2f} x {hi[1] - lo[1]:.2f} x '
          f'{hi[2] - lo[2]:.2f}')


def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    icons = args or [d for d, e in DESIGNS.items() if e.get('builder') == 'arms']
    for icon in icons:
        build(icon)


main()
