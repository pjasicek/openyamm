"""LOD0 reduction of the Meshy parts only (the hand-built parts are already at their budget): edit-mode collapse
decimation per part class (torso 0.50, pelvis 0.40, gun housings 0.45), then triangulation. Reads
work/clean_v2.blend, saves work/reduced_v1.blend; renders review/reduced_*.png."""
import bpy, os, sys, bmesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'clean_v2.blend'))
m = bpy.data.objects[C.MESH]
CLASSES = [(0.50, [0]), (0.40, [1]), (0.45, [2])]
t0 = len(m.data.polygons)
for o in bpy.data.objects: o.select_set(o == m)
bpy.context.view_layer.objects.active = m
for ratio, parts in CLASSES:
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(m.data)
    lay = bm.faces.layers.int.get('part')
    for f in bm.faces: f.select_set(False)
    for f in bm.faces:
        if f[lay] in parts: f.select_set(True)
    bm.select_flush_mode(); bmesh.update_edit_mesh(m.data)
    bpy.ops.mesh.decimate(ratio=ratio)
    bpy.ops.object.mode_set(mode='OBJECT')
tri = m.modifiers.new('tri', 'TRIANGULATE'); tri.quad_method = 'SHORTEST_DIAGONAL'; tri.ngon_method = 'BEAUTY'
bpy.ops.object.modifier_apply(modifier='tri')
per = {}
att = m.data.attributes['part']
for p in m.data.polygons:
    per[att.data[p.index].value] = per.get(att.data[p.index].value, 0) + 1
print('REDUCED', t0, '->', len(m.data.polygons), 'PER_PART', sorted(per.items()))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'reduced_v1.blend'))
