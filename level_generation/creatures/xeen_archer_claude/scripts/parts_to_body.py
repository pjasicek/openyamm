"""Join every mesh of a parts blend into 'Body' (with a 'piece' attribute) for quick views. Args: -- <in> <out>"""
import bpy, sys, os
src, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
P = [o for o in bpy.data.objects if o.type == 'MESH']
for o in bpy.data.objects:
    o.select_set(o in P)
for o in P:
    o.data.attributes.new('piece', 'INT', 'POINT').data.foreach_set('value', [int(o.name[1:])] * len(o.data.vertices))
bpy.context.view_layer.objects.active = P[0]
bpy.ops.object.join(); b = bpy.context.view_layer.objects.active; b.name = 'Body'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
