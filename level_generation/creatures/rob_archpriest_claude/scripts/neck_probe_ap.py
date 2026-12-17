"""Neck-lengthening probe (2026-12-12): dumps the master's Body at rest in world space (positions, triangles, face
part, face head flag, per-vertex weights of the neck and head bones and their parents) and every bone's head, tail and
parent, for neck_measure_ap.py. Args: <blend> <out npz> <out bones json>"""
import bpy, sys, json, bmesh
import numpy as np
IN, OUT, OJ = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
me = body.data
M = np.array(body.matrix_world)
co = np.array([tuple(v.co) for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]
nf = len(me.polygons)
part = np.zeros(nf, np.int32); me.attributes['part'].data.foreach_get('value', part)
head = np.zeros(nf, np.int32)
if 'head' in me.attributes: me.attributes['head'].data.foreach_get('value', head)
hand = np.zeros(nf, np.int32)
if 'hand' in me.attributes: hand_attr = me.attributes['hand'].data.foreach_get('value', hand)
polys = [list(p.vertices) for p in me.polygons]
tri = []; tpart = []; thead = []
for f, p in enumerate(polys):
    for k in range(1, len(p) - 1):
        tri.append((p[0], p[k], p[k + 1])); tpart.append(part[f]); thead.append(head[f])
names = [g.name for g in body.vertex_groups]
W = np.zeros((len(co), len(names)), np.float32)
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
mods = [(m.type, m.name) for m in body.modifiers]
np.savez(OUT, co=co, tri=np.array(tri), tpart=np.array(tpart), thead=np.array(thead), W=W, names=np.array(names),
         fpart=part, fhead=head, fhand=hand)
RM = np.array(rig.matrix_world)
B = {}
for b in rig.data.bones:
    B[b.name] = {'head': (RM @ np.array([*b.head_local, 1]))[:3].tolist(), 'tail': (RM @ np.array([*b.tail_local, 1]))[:3].tolist(),
                 'parent': b.parent.name if b.parent else None}
json.dump({'bones': B, 'objects': [(o.name, o.type, o.parent.name if o.parent else None) for o in bpy.data.objects],
           'modifiers': mods, 'rig_matrix': RM.tolist(), 'body_matrix': M.tolist(),
           'shape_keys': [k.name for k in me.shape_keys.key_blocks] if me.shape_keys else [],
           'attrs': [a.name for a in me.attributes], 'uv': [u.name for u in me.uv_layers]}, open(OJ, 'w'), indent=1)
print('NECKPROBE', len(co), len(tri), len(names))
