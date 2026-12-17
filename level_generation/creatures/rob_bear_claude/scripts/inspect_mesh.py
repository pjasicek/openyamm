"""Inspect a GLB mesh: objects, vertex/triangle counts, connected components (with sizes), extent; clay renders from
front, right side, top, back and three-quarter with a 10 cm grid. Forward is assumed -Y after import (Meshy GLBs
face +Z in glTF = -Y in Blender).

    inspect_mesh.py <in.glb> <out prefix (png)>
"""
import bmesh
import bpy
import math
import sys

from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:]
src, out = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
print('OBJECTS', [(o.name, len(o.data.vertices), len(o.data.polygons)) for o in meshes])
lo = Vector((1e9, 1e9, 1e9))
hi = -lo
for o in meshes:
    for v in o.data.vertices:
        p = o.matrix_world @ v.co
        lo = Vector(map(min, lo, p))
        hi = Vector(map(max, hi, p))
print('EXTENT min', tuple(round(c, 4) for c in lo), 'max', tuple(round(c, 4) for c in hi),
      'size', tuple(round(c, 4) for c in hi - lo))
for o in meshes:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    seen = set()
    comps = []
    for v in bm.verts:
        if v.index in seen:
            continue
        stack = [v]
        seen.add(v.index)
        ids = []
        while stack:
            c = stack.pop()
            ids.append(c.index)
            for e in c.link_edges:
                w = e.other_vert(c)
                if w.index not in seen:
                    seen.add(w.index)
                    stack.append(w)
        pts = [o.matrix_world @ bm.verts[i].co for i in ids]
        clo = Vector(map(min, *pts)) if len(pts) > 1 else pts[0]
        chi = Vector(map(max, *pts)) if len(pts) > 1 else pts[0]
        comps.append((len(ids), tuple(round(c, 3) for c in (clo + chi) / 2), tuple(round(c, 3) for c in chi - clo)))
    comps.sort(reverse=True)
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    nonmanifold = sum(1 for e in bm.edges if not e.is_manifold)
    print('MESH', o.name, 'verts', len(bm.verts), 'tris', tris, 'components', len(comps), 'nonmanifold_edges',
          nonmanifold)
    for c in comps[:25]:
        print('COMP verts', c[0], 'centre', c[1], 'size', c[2])
    bm.free()

sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'
sh.show_cavity = True
sh.color_type = 'SINGLE'
sh.single_color = (0.78, 0.72, 0.64)
sh.background_type = 'VIEWPORT'
sh.background_color = (0.82, 0.82, 0.8)
sc.render.resolution_x, sc.render.resolution_y = 900, 600
centre = (lo + hi) / 2
size = max(hi - lo)
# 10 cm floor grid lines as thin boxes.
bm = bmesh.new()
step = 0.1
x = math.floor(lo.x / step) * step
while x <= hi.x + step:
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((x, centre.y, lo.z)) @ Matrix.Diagonal(
        (0.002, (hi.y - lo.y) + 0.2, 0.002, 1)))
    x += step
y = math.floor(lo.y / step) * step
while y <= hi.y + step:
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((centre.x, y, lo.z)) @ Matrix.Diagonal(
        ((hi.x - lo.x) + 0.2, 0.002, 0.002, 1)))
    y += step
me = bpy.data.meshes.new('grid')
bm.to_mesh(me)
sc.collection.objects.link(bpy.data.objects.new('grid', me))
views = {
    'front': (Vector((0, -1, 0)), 0),
    'right': (Vector((-1, 0, 0)), 0),
    'back': (Vector((0, 1, 0)), 0),
    'top': (Vector((0, 0, 1)), 0),
    'q': (Vector((-0.7, -0.7, 0.25)), 0),
}
for name, (d, _) in views.items():
    cd = bpy.data.cameras.new(name)
    cd.type = 'ORTHO'
    cd.ortho_scale = size * 1.25
    cam = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(cam)
    loc = centre + d.normalized() * size * 3
    up = 'Y' if name != 'top' else 'Y'
    cam.matrix_world = Matrix.Translation(loc) @ (centre - loc).normalized().to_track_quat('-Z', up).to_matrix(
    ).to_4x4()
    sc.camera = cam
    sc.render.filepath = f'{out}_{name}.png'
    bpy.ops.render.render(write_still=True)
print('RENDERED', out)
