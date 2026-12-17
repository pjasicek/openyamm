"""Imp LOD0 reduction on the cleaned mesh (before rig and UVs): collapse decimation of Body to a triangle target, the
head (face, teeth, horns, frills) and the hands/feet claws protected by a vertex group (factor), wing boundary
(the scalloped trailing edge) kept by the symmetric collapse on open borders. Face attribute `part` is carried over.
Args: <in blend> <out blend> <target tris> <report json>"""
import bpy, sys, json
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
IN, OUT, TARGET, REP = a[0], a[1], int(a[2]), a[3]
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']
me = body.data
P = np.array([v.co[:] for v in me.vertices])
t0 = sum(len(p.vertices) - 2 for p in me.polygons)
# protection: head region, the hands and the feet (claws) keep more
prot = np.zeros(len(P))
head = (np.abs(P[:, 0]) < 0.28) & (P[:, 2] > 0.25) & (P[:, 1] < 0.35)
hands = (np.abs(P[:, 0]) > 0.5) & (P[:, 2] < -0.05) & (P[:, 2] > -0.5) & (P[:, 1] < 0.35)
feet = P[:, 2] < -0.62
prot[head] = 1.0; prot[hands] = 0.7; prot[feet] = 0.6
g = body.vertex_groups.new(name='protect')
for i in np.nonzero(prot)[0]:
    g.add([int(i)], float(prot[i]), 'REPLACE')
lo, hi = 0.3, 1.0
for it in range(14):
    r = (lo + hi) / 2
    d = body.copy(); d.data = me.copy(); bpy.context.scene.collection.objects.link(d)
    m = d.modifiers.new('dec', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = r
    m.vertex_group = 'protect'; m.invert_vertex_group = True; m.vertex_group_factor = 4.0
    m.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = d
    for o in bpy.data.objects: o.select_set(o is d)
    bpy.ops.object.modifier_apply(modifier='dec')
    t = len(d.data.polygons)
    if abs(t - TARGET) < TARGET * 0.01 or it == 13:
        break
    bpy.data.objects.remove(d, do_unlink=True)
    if t > TARGET: hi = r
    else: lo = r
old = me
body.data = d.data
bpy.data.objects.remove(d, do_unlink=True)
body.vertex_groups.remove(body.vertex_groups['protect'])
rep = {'tris_before': t0, 'tris_after': len(body.data.polygons), 'ratio': r,
       'verts_after': len(body.data.vertices), 'has_part': 'part' in body.data.attributes}
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('REDUCE', rep)
