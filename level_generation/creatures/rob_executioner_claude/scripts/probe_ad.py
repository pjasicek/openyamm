"""Probe a blend: objects, attributes, uv layers, vertex groups, bones. Args: <blend>"""
import bpy, sys
IN = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath=IN)
for o in bpy.data.objects:
    print('OBJ', o.name, o.type, o.parent.name if o.parent else None, len(o.data.vertices) if o.type == 'MESH' else '', len(o.data.polygons) if o.type == 'MESH' else '')
    if o.type == 'MESH':
        me = o.data
        print('ATTR', [(a.name, a.domain, a.data_type) for a in me.attributes if not a.name.startswith('.')])
        print('UV', [u.name for u in me.uv_layers], 'MATS', [m.name for m in me.materials if m])
        print('VG', len(o.vertex_groups), [g.name for g in o.vertex_groups][:200])
    if o.type == 'ARMATURE':
        print('BONES', len(o.data.bones), [b.name for b in o.data.bones])
