"""Gate blend for a candidate: the creature project's gated master (work/rig_v6.blend: Rig, Body with its 'garment',
'piece' and weight data, the clips the export was made from) with the Body faces replaced by the candidate GLB's LOD0
triangles, so the project's own gate scripts measure the candidate exactly as they measured the installed model. Every
candidate corner is an installed vertex, so each maps to one Body vertex (rest position, Blender axes; the export
re-bases the mesh by a constant offset, taken from the bounding boxes). The installed GLB run through the same script
gives the 'before' blend (identical triangles, same triangulation).
Usage: blender -b -P gate_blend.py -- <master.blend> <candidate.glb> <node> <out.blend>"""
import bpy, bmesh, sys, os
import numpy as np
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]
master, glb, node, outp = a[:4]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bglbio
doc, b = bglbio.read(glb)
nd = next(n for n in doc['nodes'] if n.get('name') == node and 'mesh' in n)
pr = bglbio.prims(doc, b, nd['mesh'])[0]
P = pr['POSITION'].astype(np.float64); T = pr['T']
PB = np.c_[P[:, 0], -P[:, 2], P[:, 1]]
bpy.ops.wm.open_mainfile(filepath=master)
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']
rig.animation_data_create(); rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
mw = body.matrix_world
W = np.array([tuple(mw @ v.co) for v in body.data.vertices])
off = W.min(0) - PB.min(0)
kd = KDTree(len(W))
for i, w in enumerate(W):
    kd.insert(w, i)
kd.balance()
vid = np.zeros(len(PB), np.int64); dmax = 0.0
for i, p in enumerate(PB + off):
    co, j, d = kd.find(p); vid[i] = j; dmax = max(dmax, d)
print('MAP offset', off.round(5), 'max distance', round(dmax * 1000, 4), 'mm')
assert dmax < 2e-4, dmax
want = {tuple(sorted(t)) for t in vid[T].tolist()}
assert len(want) == len(T), 'two GLB faces map to one Body triangle'
bm = bmesh.new(); bm.from_mesh(body.data)
bmesh.ops.triangulate(bm, faces=bm.faces[:])
bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
have = {}
for f in bm.faces:
    have[tuple(sorted(v.index for v in f.verts))] = f
drop = [f for k, f in have.items() if k not in want]
add = [k for k in want if k not in have]
bmesh.ops.delete(bm, geom=drop, context='FACES_ONLY')
# new faces wound as the GLB faces
tri_of = {tuple(sorted(t)): t for t in vid[T].tolist()}
made = 0
for k in add:
    t = tri_of[k]
    try:
        bm.faces.new([bm.verts[i] for i in t]); made += 1
    except ValueError:
        pass
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context='VERTS')
bm.to_mesh(body.data); bm.free(); body.data.update()
n = len(body.data.polygons)
print('GATE BLEND', os.path.basename(glb), 'faces', n, 'of GLB', len(T), 'dropped', len(drop), 'added', made, 'loose verts removed', len(loose))
assert n == len(T)
bpy.ops.wm.save_as_mainfile(filepath=outp)
