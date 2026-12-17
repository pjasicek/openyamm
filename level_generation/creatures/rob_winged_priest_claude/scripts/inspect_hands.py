"""Lists the loose pieces of Body in a blend with their size and dominant vertex group, the hand bones' bind heads and
tails (and the right one mirrored in x), and whether the mesh carries custom split normals. Args: <blend>"""
import bpy, bmesh, sys
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
body = bpy.data.objects['Body']; me = body.data
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
print('CUSTOM_NORMALS', getattr(me, 'has_custom_normals', None), 'matrix_world identity',
      np.allclose(np.array(body.matrix_world), np.eye(4)), 'rig identity', np.allclose(np.array(rig.matrix_world), np.eye(4)))
names = {g.index: g.name for g in body.vertex_groups}
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
seen = set()
for f in bm.faces:
    if f.index in seen:
        continue
    stack = [f]; part = []; seen.add(f.index)
    while stack:
        g = stack.pop(); part.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen:
                    seen.add(h.index); stack.append(h)
    verts = {v.index for g in part for v in g.verts}
    tot = {}
    for vi in verts:
        for gr in me.vertices[vi].groups:
            tot[names[gr.group]] = tot.get(names[gr.group], 0) + gr.weight
    top = sorted(tot.items(), key=lambda x: -x[1])[:3]
    if len(part) > 200 and len(part) < 2000 or any('Hand' in t[0] for t in top[:1]):
        print('PIECE faces', len(part), 'verts', len(verts), 'top', [(k, round(v, 1)) for k, v in top],
              'centroid', np.round(np.mean([tuple(me.vertices[i].co) for i in verts], 0), 3))
for b in ('LeftHand', 'RightHand', 'LeftForeArm', 'RightForeArm'):
    bone = rig.data.bones[b]
    print('BONE', b, 'head', np.round(tuple(bone.head_local), 4), 'tail', np.round(tuple(bone.tail_local), 4))
