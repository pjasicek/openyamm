"""Clean the Smart Topology mesh (Blender Z up, facing -Y, file units):
- drop the small interior component inside the head (91 verts behind the left eye; the two eye components stay);
- delete the spike faces Meshy pulled across the gap under the right arm (a fan from one vertex to the ear and the
  waist: faces above the skirt (z > 0.0) with an edge longer than LONG), drop the loose vertices and fill the holes;
- merge by distance 1e-5, recalc normals outward.
Writes work/clean_v1.blend (object Body) and export/clean_v1.glb, and prints what it removed.
Usage: run_creature_blender.sh ... clean_st.py -- <st glb>"""
import bpy, bmesh, sys, os
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LONG = 0.05
args = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args[0])
ob = next(o for o in bpy.data.objects if o.type == 'MESH')
for o in list(bpy.data.objects):
    if o != ob:
        bpy.data.objects.remove(o)
ob.name = 'Body'; ob.parent = None
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bm = bmesh.new(); bm.from_mesh(ob.data)
bm.verts.ensure_lookup_table()
# components
label = -np.ones(len(bm.verts), int); k = 0
for v in bm.verts:
    if label[v.index] >= 0:
        continue
    stack = [v]; label[v.index] = k
    while stack:
        x = stack.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if label[y.index] < 0:
                label[y.index] = k; stack.append(y)
    k += 1
co = np.array([v.co[:] for v in bm.verts])
drop = []
for c in range(k):
    m = label == c
    lo, hi = co[m].min(0), co[m].max(0)
    if 60 < m.sum() < 200 and lo[2] > 0.2 and lo[0] > 0.01:
        drop += [bm.verts[i] for i in np.nonzero(m)[0]]
        print('drop component', int(m.sum()), lo.round(3), hi.round(3))
bmesh.ops.delete(bm, geom=drop, context='VERTS')
bad = [f for f in bm.faces if f.calc_center_median().z > 0.0 and max(e.calc_length() for e in f.edges) > LONG]
print('spike faces', len(bad), [tuple(round(x, 3) for x in f.calc_center_median()) for f in bad])
bmesh.ops.delete(bm, geom=bad, context='FACES_ONLY')
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context='VERTS')
loose_e = [e for e in bm.edges if not e.link_faces]
bmesh.ops.delete(bm, geom=loose_e, context='EDGES')
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
before = len(bm.faces)
res = bmesh.ops.holes_fill(bm, edges=bm.edges, sides=12)
bmesh.ops.triangulate(bm, faces=res['faces'])
print('filled', len(bm.faces) - before, 'faces')
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(ob.data); bm.free()
ob.data.materials.clear()
for p in ob.data.polygons:
    p.use_smooth = True
if ob.data.has_custom_normals:
    bpy.ops.mesh.customdata_custom_splitnormals_clear()
os.makedirs(os.path.join(HERE, 'work'), exist_ok=True)
os.makedirs(os.path.join(HERE, 'export'), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'clean_v1.blend'))
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, 'export', 'clean_v1.glb'), export_format='GLB',
                          use_selection=True, export_materials='NONE')
print('verts', len(ob.data.vertices), 'faces', len(ob.data.polygons))
