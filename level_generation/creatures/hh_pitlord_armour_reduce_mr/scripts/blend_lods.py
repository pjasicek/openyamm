"""Blender: LOD1-3 of a reduced LOD0 by the project's static prop route (hh_kreegan_lords_claude/scripts/blend_stage.py
export step: Decimate collapse of LOD0 at 0.5 / 0.25 / 0.12, triangulated, UVs kept), dumped as welded arrays.
Usage: blender -b --factory-startup --python blend_lods.py -- <lod0.npz> <out.npz>"""
import sys

import bmesh
import bpy
import numpy as np

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
d = np.load(src)
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new('LOD0')
me.from_pydata([tuple(v) for v in d['verts'].tolist()], [], [tuple(f) for f in d['faces'].tolist()])
me.update()
uv = me.uv_layers.new(name='UVMap')
w = d['wuv'].reshape(-1, 2)
for p in me.polygons:
    for k, li in enumerate(p.loop_indices):
        uv.data[li].uv = (float(w[p.index * 3 + k][0]), float(w[p.index * 3 + k][1]))
obj = bpy.data.objects.new('LOD0', me)
bpy.context.scene.collection.objects.link(obj)
# Tips and extremes stay (LOD playbook: every LOD's height against LOD0; mm6_dwa1 keep-spike route, an inverted vertex
# group on the decimate): cone apexes (angle sum round the vertex below 200 degrees, 90 on an open rim) and vertices within 0.3 % of the
# extent from a bounding-box face.
V, F = d['verts'], d['faces']
angle = np.zeros(len(V))
for k in range(3):
    a = V[F[:, (k + 1) % 3]] - V[F[:, k]]
    b = V[F[:, (k + 2) % 3]] - V[F[:, k]]
    cos = np.einsum('ij,ij->i', a, b) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-15)
    np.add.at(angle, F[:, k], np.degrees(np.arccos(np.clip(cos, -1, 1))))
lo, hi = V.min(0), V.max(0)
tol = 0.003 * float((hi - lo).max())
e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
ue, cnt = np.unique(e, axis=0, return_counts=True)
border = np.zeros(len(V), bool)
border[ue[cnt == 1].ravel()] = True
apex = np.where(border, angle < 90, angle < 200)      # an open-rim vertex has about 180 degrees on its own
keep = np.where(apex | ((V - lo) < tol).any(1) | ((hi - V) < tol).any(1))[0]
group = obj.vertex_groups.new(name='LOD_Keep')
group.add([int(i) for i in keep], 1.0, 'REPLACE')
print('KEEP', len(keep), 'of', len(V))
res = {}
for level, ratio in enumerate([0.5, 0.25, 0.12], start=1):
    lod = obj.copy()
    lod.data = obj.data.copy()
    bpy.context.scene.collection.objects.link(lod)
    mod = lod.modifiers.new('dec', 'DECIMATE')
    mod.ratio = ratio
    mod.use_collapse_triangulate = True
    mod.vertex_group = 'LOD_Keep'
    mod.invert_vertex_group = True
    for o in bpy.context.scene.objects:
        o.select_set(o == lod)
    bpy.context.view_layer.objects.active = lod
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bm = bmesh.new()
    bm.from_mesh(lod.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    uvl = bm.loops.layers.uv.active
    bm.verts.index_update()
    res[f'verts{level}'] = np.array([v.co[:] for v in bm.verts])
    res[f'faces{level}'] = np.array([[v.index for v in f.verts] for f in bm.faces], np.int64)
    res[f'wuv{level}'] = np.array([[l[uvl].uv[:] for l in f.loops] for f in bm.faces])
    print('LOD', level, len(bm.faces))
    bm.free()
np.savez(out, **res)
