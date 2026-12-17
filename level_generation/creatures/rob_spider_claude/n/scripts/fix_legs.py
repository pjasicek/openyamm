"""Meshy laid the spider's right legs out as front, front-diagonal, side and back, the left ones as front-diagonal,
side, back-diagonal and back: one right leg points straight ahead and the right back-diagonal is missing. Replace that
leg (its femur, knee ball, tibia and tarsus pieces) with a mirror (x -> -x) of the left back-diagonal leg's pieces.
Args: <in tag> <out tag> <remove pieces comma list> <mirror pieces comma list>  (labels of the in tag)
Reads n/work/clean_<in>.blend + labels_<in>.npy, writes n/work/reduced_<out>.glb (run comp_spider.py on it)."""
import bpy, bmesh, os, sys
import numpy as np

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if a != '--']
TIN, TOUT = argv[0], argv[1]
REMOVE = {int(x) for x in argv[2].split(',')}
MIRROR = {int(x) for x in argv[3].split(',')}
bpy.ops.wm.open_mainfile(filepath=os.path.join(N, 'work', f'clean_{TIN}.blend'))
mesh = bpy.data.objects['Spider']
if mesh.data.color_attributes.get('piece'):
    mesh.data.color_attributes.remove(mesh.data.color_attributes['piece'])
label = np.load(os.path.join(N, 'work', f'labels_{TIN}.npy'))
bm = bmesh.new(); bm.from_mesh(mesh.data); bm.verts.ensure_lookup_table()
mir_faces = [f for f in bm.faces if int(label[f.verts[0].index]) in MIRROR]
dup = bmesh.ops.duplicate(bm, geom=mir_faces + list({v for f in mir_faces for v in f.verts}) +
                          list({e for f in mir_faces for e in f.edges}))
new_verts = [g for g in dup['geom'] if isinstance(g, bmesh.types.BMVert)]
new_faces = [g for g in dup['geom'] if isinstance(g, bmesh.types.BMFace)]
for v in new_verts:
    v.co.x = -v.co.x
bmesh.ops.reverse_faces(bm, faces=new_faces)
bm.verts.ensure_lookup_table()
old = [bm.verts[i] for i in range(len(label)) if int(label[i]) in REMOVE]
bmesh.ops.delete(bm, geom=old, context='VERTS')
bm.to_mesh(mesh.data); bm.free()
mesh.data.update()
print('FIXED removed', len(old), 'verts, mirrored', len(new_verts), 'verts', len(new_faces), 'faces; tris',
      sum(len(p.vertices) - 2 for p in mesh.data.polygons))
for o in bpy.data.objects:
    o.select_set(o == mesh)
bpy.ops.export_scene.gltf(filepath=os.path.join(N, 'work', f'reduced_{TOUT}.glb'), export_format='GLB',
                          use_selection=True, export_materials='NONE', export_yup=True)
print('SAVED', f'reduced_{TOUT}.glb')
