"""LOD0 reduction of the plate woman master BEFORE the UVs (after rob_witch_claude/scripts/reduce_wi.py, which cut
after the paint and so had to keep chart borders): Blender's collapse decimation with a vertex group that is 1 where
collapse is free and 0 where it is protected. Protected: the grafted hands (MPFB, gated), the eyes (3), every border
between two parts (hair, head and skin meet on one shell; the tier exports cut along them) and every open mesh border.
Swords are separate objects here (joined in uv_pw.py) and are left alone.
Reports the triangles per tier (the tiers ship as three GLBs; 15k is the ceiling, the target about 10k each).
Usage: reduce_pw.py <in blend> <out blend> <target Body triangles>"""
import bpy, bmesh, sys
from collections import Counter
IN, OUT, TARGET = sys.argv[sys.argv.index('--') + 1:]
TARGET = int(TARGET)
TIERS = {'A': [1, 2, 19, 3, 4, 5, 6, 7, 9, 18, 20, 10], 'B': [1, 2, 19, 3, 5, 20, 14, 15, 16, 17],
         'C': [1, 5, 20, 21, 22, 23, 24]}
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; me = body.data
SW = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects
      if o.type == 'MESH' and o.name.startswith('Sword')}
SW_PART = {'SwordA': 10, 'SwordB': 17, 'SwordC': 24}


def counts():
    bm = bmesh.new(); bm.from_mesh(me)
    lp = bm.faces.layers.int.get('part'); lh = bm.faces.layers.int.get('hand')
    c = Counter()
    for f in bm.faces:
        c[20 if (lh and f[lh]) else f[lp]] += len(f.verts) - 2
    bm.free()
    for n, k in SW.items():
        c[SW_PART.get(n, 0)] += k
    return dict(sorted(c.items()))


def tiers(c):
    return {t: sum(c.get(k, 0) for k in p) for t, p in TIERS.items()}


before = counts()
bm = bmesh.new(); bm.from_mesh(me)
lp = bm.faces.layers.int.get('part'); lh = bm.faces.layers.int.get('hand')
prot = set()
for f in bm.faces:
    if (lh and f[lh]) or f[lp] in (3, 20):
        prot.update(v.index for v in f.verts)
for e in bm.edges:
    if len(e.link_faces) != 2 or e.link_faces[0][lp] != e.link_faces[1][lp]:
        prot.update(v.index for v in e.verts)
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
print('REDUCE before', before, 'tiers', tiers(before))
print('REDUCE after ', after, 'tiers', tiers(after))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
