"""LOD0 reduction of the Witch master before export (batch page §4: 15k is a ceiling; v1-v3 had 17,988 with the wand).
UVs and paint are frozen, so the cut keeps every chart border: Blender's collapse decimation (Decimate modifier,
COLLAPSE) with a vertex group that is 1 where collapse is free and 0 where it is protected (the collapse adds
2 x edge length x factor to an edge's cost for weight 0: bmesh_decimate_collapse). Protected: every vertex on a UV
chart border or an open mesh border (hems, the back gap, cuts), the head faces (the head set comes later), the hands
and fingers (grafted MPFB, gated), the eyes, the wand. Loop UVs and weights are interpolated inside a chart.
Usage: reduce_wi.py <in blend> <out blend> <target LOD0 triangles>"""
import bpy, bmesh, sys
from collections import Counter
IN, OUT, TARGET = sys.argv[sys.argv.index('--') + 1:]
TARGET = int(TARGET)
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; me = body.data


def counts():
    bm = bmesh.new(); bm.from_mesh(me)
    lp = bm.faces.layers.int.get('part'); lh = bm.faces.layers.int.get('hand'); lhd = bm.faces.layers.int.get('head')
    c = Counter()
    for f in bm.faces:
        k = 'hand' if f[lh] else 'head' if f[lhd] else 'p%d' % f[lp]
        c[k] += len(f.verts) - 2
    bm.free(); return dict(sorted(c.items()))


before = counts()
bm = bmesh.new(); bm.from_mesh(me)
lp = bm.faces.layers.int.get('part'); lh = bm.faces.layers.int.get('hand'); lhd = bm.faces.layers.int.get('head')
uv = bm.loops.layers.uv.active
prot = set()
for f in bm.faces:
    if f[lh] or f[lhd] or f[lp] in (3, 10):
        prot.update(v.index for v in f.verts)
for e in bm.edges:
    if len(e.link_faces) != 2:
        prot.update(v.index for v in e.verts); continue
    f0, f1 = e.link_faces
    for v in e.verts:
        u0 = next(l[uv].uv for l in f0.loops if l.vert is v); u1 = next(l[uv].uv for l in f1.loops if l.vert is v)
        if (u0 - u1).length > 1e-6:
            prot.update(x.index for x in e.verts); break
nv = len(bm.verts); bm.free()
g = body.vertex_groups.new(name='decim_free')
g.add([i for i in range(nv) if i not in prot], 1.0, 'REPLACE')
g.add(sorted(prot), 0.0, 'REPLACE')
tris = sum(len(p.vertices) - 2 for p in me.polygons)
m = body.modifiers.new('Reduce', 'DECIMATE')
m.decimate_type = 'COLLAPSE'; m.ratio = TARGET / tris; m.vertex_group = 'decim_free'; m.vertex_group_factor = 1.0
m.use_collapse_triangulate = True
with bpy.context.temp_override(object=body, active_object=body):
    bpy.ops.object.modifier_move_to_index(modifier='Reduce', index=0)
    bpy.ops.object.modifier_apply(modifier='Reduce')
body.vertex_groups.remove(body.vertex_groups['decim_free'])
after = counts()
print('REDUCE protected verts %d of %d, ratio %.3f' % (len(prot), nv, TARGET / tris))
print('REDUCE before', before, 'total', sum(before.values()))
print('REDUCE after ', after, 'total', sum(after.values()))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
