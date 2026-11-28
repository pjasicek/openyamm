"""Step 1: Meshy Smart Topology return -> one mesh in metres, ground at z 0, forward -Y, head crest 1.40 m,
abdomen shortened to the HD master's proportion (x0.72 behind y0, |x| < 0.13 normalised).
Writes work/step1.blend and work/step1_points.npz (vertices + piece id per vertex).
Usage: blender -b --factory-startup --python step1.py"""
import os, bpy, bmesh
import numpy as np
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(P, 'meshy/brood_st_v1/model_urls_glb.glb'))
ms = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in bpy.context.scene.objects: o.select_set(o in ms)
bpy.context.view_layer.objects.active = ms[0]
if len(ms) > 1: bpy.ops.object.join()
obj = bpy.context.view_layer.objects.active
bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
for o in list(bpy.context.scene.objects):
    if o != obj: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
obj.name = obj.data.name = 'Body'
obj.data.materials.clear()
while obj.data.uv_layers: obj.data.uv_layers.remove(obj.data.uv_layers[0])
me = obj.data
co = np.array([v.co for v in me.vertices])
Y0, K = 0.08, 0.72
m = (co[:, 1] > Y0) & (np.abs(co[:, 0]) < 0.13)
co[m, 1] = Y0 + (co[m, 1] - Y0) * K
lo, hi = co.min(0), co.max(0)
s = 1.40 / (hi[2] - lo[2])
co = (co - np.array([(lo[0] + hi[0]) / 2, 0, lo[2]])) * s
me.vertices.foreach_set('co', co.ravel()); me.update()
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bmesh.ops.triangulate(bm, faces=bm.faces)
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
co = np.array([v.co for v in me.vertices])
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
piece = -np.ones(len(co), int); k = 0
for v in bm.verts:
    if piece[v.index] >= 0: continue
    st = [v]; piece[v.index] = k
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if piece[y.index] < 0: piece[y.index] = k; st.append(y)
    k += 1
sizes = np.bincount(piece); order = np.argsort(-sizes); remap = np.empty_like(order); remap[order] = np.arange(len(order))
piece = remap[piece]
tri = np.array([p.vertices[:] for p in me.polygons])
np.savez(os.path.join(P, 'work/step1_points.npz'), co=co, piece=piece, tri=tri)
print('STEP1 scale', s, 'tris', len(tri), 'bbox', co.min(0).round(3), co.max(0).round(3), 'pieces', k)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P, 'work/step1.blend'))
