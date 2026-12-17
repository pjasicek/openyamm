"""Dump a blend's Body and its Sword* objects (world positions, triangles, face part -> vertex lab) and its rig's joint heads. Args: <blend> <out npz> <out joints json>"""
import bpy, sys, json, bmesh
import numpy as np
IN, OUT, OJ = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = bpy.data.objects.get('MM9_Rig') or body.parent
if rig and rig.animation_data: rig.animation_data.action = None
if rig:
    for pb in rig.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
cos, tris, labs, base = [], [], [], 0
for ob in [body] + sorted([o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Sword')], key=lambda o: o.name):
    ev = ob.evaluated_get(dg); me = ev.to_mesh()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    P = np.array([tuple(ob.matrix_world @ v.co) for v in me.vertices]); T = np.array([p.vertices[:] for p in me.polygons])
    lab = np.zeros(len(P), int)
    if 'part' in me.attributes:
        fp = np.zeros(len(T), int); me.attributes['part'].data.foreach_get('value', fp)
        for k in range(3): lab[T[:, k]] = fp
    cos.append(P); tris.append(T + base); labs.append(lab); base += len(P)
P, T, lab = np.vstack(cos), np.vstack(tris), np.concatenate(labs)
np.savez(OUT, co=P, tri=T, lab=lab)
J = {b.name: list(rig.matrix_world @ b.head_local) for b in rig.data.bones} if rig else {}
json.dump(J, open(OJ, 'w'))
print('DUMP', len(P), len(T), len(J))
