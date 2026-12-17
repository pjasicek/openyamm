"""Probe uv_v1.blend: objects, tail and socket bones, whip attribute, hand bones. Args: <blend>"""
import bpy, sys
import numpy as np
IN = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath=IN)
for o in bpy.data.objects:
    print('OBJ', o.name, o.type, o.parent.name if o.parent else None, len(o.data.vertices) if o.type == 'MESH' else '')
body = bpy.data.objects['Body']; rig = body.parent; me = body.data
print('ATTR', [(a.name, a.domain, a.data_type) for a in me.attributes])
print('UV', [u.name for u in me.uv_layers])
for b in rig.data.bones:
    if 'tail' in b.name or 'Socket' in b.name or 'Whip_Grip' in b.name or b.name.endswith('Hand') or 'Palm' in b.name:
        print('BONE', b.name, b.parent.name if b.parent else None, [round(x, 3) for x in b.head_local], [round(x, 3) for x in b.tail_local], b.use_deform)
if 'whip' in me.attributes:
    a = me.attributes['whip']; v = np.zeros(len(a.data)); a.data.foreach_get('value', v)
    print('WHIP', a.domain, int((v > 0).sum()), len(v))
vg = {g.index: g.name for g in body.vertex_groups}
tw = 0
for v in me.vertices:
    for g in v.groups:
        if 'tail' in vg[g.group] and g.weight > 0: tw += 1
print('TAILW', tw)
print('MATS', [m.name for m in me.materials], 'RIGLOC', tuple(rig.location), 'MW', [tuple(r) for r in body.matrix_world])
