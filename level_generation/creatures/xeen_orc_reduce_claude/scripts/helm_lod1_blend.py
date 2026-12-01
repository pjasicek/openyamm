"""LOD1 of the rigid helm the way the creature project's LODs were made (tools/build_actor_lods.py level 1: weld UV
duplicates, Blender Decimate collapse to RATIO of LOD0, triangulated, UVs kept), on the reduced LOD0.
Writes an npz with glTF-ready arrays (positions, normals, UVs per unique corner, triangles) in glTF axes.
Usage: blender -b -P helm_lod1_blend.py -- <lod0 npz from helm_qem (positions/normals/uv/faces)> <out npz> [ratio 0.5]"""
import sys, bpy, bmesh
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
d = np.load(a[0]); ratio = float(a[2]) if len(a) > 2 else 0.5
P, N, UV, F = d['P'], d['N'], d['UV'], d['F']
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new('H'); me.from_pydata([tuple(p) for p in P.tolist()], [], [tuple(f) for f in F.tolist()]); me.update()
uvl = me.uv_layers.new(name='UVMap')
for poly in me.polygons:
    poly.use_smooth = True
    for li in poly.loop_indices:
        u, v = UV[me.loops[li].vertex_index]; uvl.data[li].uv = (u, 1 - v)
ob = bpy.data.objects.new('H', me); bpy.context.collection.objects.link(ob)
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(me); bm.free()
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
m = ob.modifiers.new('D', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier=m.name)
me = ob.data; me.calc_loop_triangles()
uvd = me.uv_layers.active.data
# normals: nearest source vertex normal (rigid prop; the source shades with its own glTF normals)
from mathutils.kdtree import KDTree
kd = KDTree(len(P))
for i, p in enumerate(P):
    kd.insert(p, i)
kd.balance()
verts, idx, faces = [], {}, []
for t in me.loop_triangles:
    row = []
    for li in t.loops:
        vi = me.loops[li].vertex_index; uv = tuple(round(c, 7) for c in uvd[li].uv)
        k = (vi, uv)
        if k not in idx:
            co = me.vertices[vi].co; j = kd.find(co)[1]
            idx[k] = len(verts); verts.append((tuple(co), tuple(N[j]), (uv[0], 1 - uv[1])))
        row.append(idx[k])
    faces.append(row)
np.savez(a[1], P=np.array([v[0] for v in verts], np.float32), N=np.array([v[1] for v in verts], np.float32),
         UV=np.array([v[2] for v in verts], np.float32), F=np.array(faces, np.int64))
print('LOD1 tris', len(faces), 'verts', len(verts))
