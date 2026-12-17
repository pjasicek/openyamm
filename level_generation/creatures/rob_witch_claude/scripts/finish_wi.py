"""(Witch copy of rob_archpriest_claude/scripts/finish_ap.py.) After the paint (UVs frozen), on the rigged master: the skirt
panels (part 6) and the front flap (part 7) get an inner lining (memory "Meshy cloth lining"; mm6_cle): Meshy's cloth is
one-sided, so a view from behind or into the hem shows its back faces culled. The faces are copied, flipped, moved 4 mm
inward along the vertex normals, with the same weights and the same UVs, face part 9.
Args: <in blend> <out blend>"""
import bpy, bmesh, sys
a = sys.argv[sys.argv.index('--') + 1:]
IN, OUT = a[:2]
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis.identity()
me = body.data
bm = bmesh.new(); bm.from_mesh(me)
pl = bm.faces.layers.int['part']; hl = bm.faces.layers.int.get('hand')
bm.normal_update()
sel = [f for f in bm.faces if f[pl] in (6, 7)]
nrm = {v: v.normal.copy() for f in sel for v in f.verts}
res = bmesh.ops.duplicate(bm, geom=sel)
vmap = res['vert_map']
new_faces = [g for g in res['geom'] if isinstance(g, bmesh.types.BMFace)]
for old, new in vmap.items():
    if isinstance(old, bmesh.types.BMVert) and old in nrm:
        new.co = old.co - nrm[old] * 0.004
bmesh.ops.reverse_faces(bm, faces=new_faces, flip_multires=False)
for f in new_faces: f[pl] = 9
bm.to_mesh(me); bm.free(); me.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('LINING', len(sel), 'faces copied, total', len(me.polygons))
