"""Step 1 cleanup of the Evil Archer Smart Topology return v2b (work/st_v2_parts.blend: Smart Topology from the FRONT
master 01_front.png, loose parts P00..P31, 1.80 m, soles z=0, faces -Y).
v1 (from the 3/4 master) was dropped: its hands had a thumb and three fingers and its head was turned 40 deg against the
body (README "Model").
Parts: P00 torso shell (jerkin with the bare arms), P01 head and neck, P02 legs (breeches and bare shins), P03 hair,
P04/P05 hands (left +X / right), P06 capelet with collar, P07/P08 boots with cuffs (left / right), P09 quiver, P10 the
diagonal strap, P11/P12 eyes, P13 belt buckle, P14-P20 and P22-P30 arrows in the quiver, P21 the strap's end on the
back, P31 a stray triangle (dropped).
Joins the parts into 'Body' with 'piece' and 'orig_co' (positions as uploaded to the Meshy auto-rig) point attributes.
Args: -- <in blend> <out blend>"""
import bpy, sys, os
import numpy as np
src, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
P = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
bpy.data.objects.remove(P.pop('P31'), do_unlink=True)
for o in bpy.data.objects:
    o.select_set(False)
for n, o in P.items():
    o.data.attributes.new('piece', 'INT', 'POINT').data.foreach_set('value', [int(n[1:])] * len(o.data.vertices))
    o.data.materials.clear()
    o.select_set(True)
bpy.context.view_layer.objects.active = P['P00']
bpy.ops.object.join()
body = bpy.context.view_layer.objects.active
body.name = body.data.name = 'Body'
me = body.data
co = np.array([tuple(v.co) for v in me.vertices])
me.attributes.new('orig_co', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co.ravel())
for p in me.polygons:
    p.use_smooth = True
print('CLEAN parts', len(P), 'tris', sum(len(p.vertices) - 2 for p in me.polygons), 'verts', len(co),
      'height', round(float(co[:, 2].max()), 3))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
