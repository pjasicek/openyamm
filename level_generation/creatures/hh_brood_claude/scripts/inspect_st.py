"""Import a Meshy return, list connected pieces and render clay views (front/side/top/3q).
Usage: blender -b --factory-startup --python inspect_st.py -- <glb> <out_prefix>"""
import sys, bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
glb, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
ms = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in bpy.context.scene.objects: o.select_set(o in ms)
bpy.context.view_layer.objects.active = ms[0]
if len(ms) > 1: bpy.ops.object.join()
obj = bpy.context.view_layer.objects.active
bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = obj.data
co = np.array([v.co for v in me.vertices])
print('TRIS', len(me.polygons), 'VERTS', len(co), 'BBOX', co.min(0).round(3), co.max(0).round(3))
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
seen = set(); parts = []
for v in bm.verts:
    if v.index in seen: continue
    stack = [v]; seen.add(v.index); idx = []
    while stack:
        x = stack.pop(); idx.append(x.index)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); stack.append(y)
    parts.append(idx)
parts.sort(key=len, reverse=True)
print('PIECES', len(parts))
for i, p in enumerate(parts[:40]):
    c = co[p]; print('PIECE', i, len(p), 'min', c.min(0).round(3), 'max', c.max(0).round(3))
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; sh.color_type = 'SINGLE'
sh.single_color = (0.78, 0.72, 0.64)
sc.render.resolution_x, sc.render.resolution_y = 700, 500
lo, hi = co.min(0), co.max(0); ctr = Vector(((lo + hi) / 2).tolist()); size = float((hi - lo).max())
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = size * 1.15
cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
for name, d in (('front', (0, -1, 0)), ('side', (1, 0, 0)), ('top', (0, 0, 1)), ('back', (0, 1, 0)), ('q', (0.7, -0.7, 0.35))):
    loc = ctr + Vector(d).normalized() * size * 3
    cam.matrix_world = Matrix.Translation(loc) @ (ctr - loc).normalized().to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    sc.render.filepath = f'{out}_{name}.png'; bpy.ops.render.render(write_still=True)
