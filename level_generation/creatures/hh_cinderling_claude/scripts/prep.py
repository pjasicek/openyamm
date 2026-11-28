"""Import the Smart Topology return, weld, measure, scale to the H-7 height (1.15 m to the head top, horns above),
centre on x/y, feet at z 0, facing -Y. Writes work/step1.blend (object 'Body') and clay renders review/prep_*.png.
Args: -- <glb> [head_top_z_fraction_override]"""
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(P, a[0]))
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
print('PREP objects', [(o.name, len(o.data.vertices), len(o.data.polygons)) for o in meshes])
bpy.ops.object.select_all(action='DESELECT')
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1: bpy.ops.object.join()
body = bpy.context.view_layer.objects.active; body.name = 'Body'
for o in list(bpy.data.objects):
    if o != body: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bm = bmesh.new(); bm.from_mesh(body.data)
nv0 = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bmesh.ops.triangulate(bm, faces=bm.faces)
bm.to_mesh(body.data); bm.free()
co = np.array([v.co[:] for v in body.data.vertices])
lo, hi = co.min(0), co.max(0)
print('PREP welded', nv0, '->', len(co), 'verts; tris', len(body.data.polygons), 'bbox', lo.round(3), hi.round(3))
# loose parts
bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
seen = np.zeros(len(bm.verts), bool); parts = []
for v in bm.verts:
    if seen[v.index]: continue
    st = [v]; seen[v.index] = True; comp = []
    while st:
        x = st.pop(); comp.append(x.index)
        for e in x.link_edges:
            y = e.other_vert(x)
            if not seen[y.index]: seen[y.index] = True; st.append(y)
    parts.append(comp)
parts.sort(key=len, reverse=True)
print('PREP parts', len(parts), [len(p) for p in parts[:12]])
for p in parts[:12]:
    c = co[p]; print('  part', len(p), 'centre', c.mean(0).round(3), 'size', (c.max(0) - c.min(0)).round(3))
nonman = sum(1 for e in bm.edges if not e.is_manifold); bnd = sum(1 for e in bm.edges if e.is_boundary)
print('PREP non-manifold edges', nonman, 'boundary', bnd)
bm.free()
