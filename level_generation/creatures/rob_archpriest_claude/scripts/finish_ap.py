"""After the paint (UVs frozen), on the rigged master: the gown below the hips gets an inner lining (memory "Meshy cloth lining";
mm6_cle): Meshy's gown is one-sided and open at the hem, so a view into the hem (the Death fall, the corpse) showed only the
pleat edges as white spikes. The skirt faces are copied, flipped, moved 4 mm inward along the vertex normals, with the same
weights and the same UVs (the inside shows the gown's own cloth), face part 8.
Args: <in blend> <out blend> [z top, rig frame, default 0.17 = the hip]"""
import bpy, bmesh, sys
a = sys.argv[sys.argv.index('--') + 1:]
IN, OUT = a[:2]; ZTOP = float(a[2]) if len(a) > 2 else 0.17
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis.identity()
me = body.data
bm = bmesh.new(); bm.from_mesh(me)
pl = bm.faces.layers.int['part']; hl = bm.faces.layers.int.get('hand')
bm.normal_update()
sel = [f for f in bm.faces if f[pl] == 1 and (hl is None or f[hl] == 0) and f.calc_center_median().z < ZTOP]
nrm = {v: v.normal.copy() for f in sel for v in f.verts}
res = bmesh.ops.duplicate(bm, geom=sel)
vmap = res['vert_map']
new_faces = [g for g in res['geom'] if isinstance(g, bmesh.types.BMFace)]
for old, new in vmap.items():
    if isinstance(old, bmesh.types.BMVert) and old in nrm:
        new.co = old.co - nrm[old] * 0.004
bmesh.ops.reverse_faces(bm, faces=new_faces, flip_multires=False)
for f in new_faces: f[pl] = 8
bm.to_mesh(me); bm.free(); me.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('LINING', len(sel), 'faces copied, total', len(me.polygons))
