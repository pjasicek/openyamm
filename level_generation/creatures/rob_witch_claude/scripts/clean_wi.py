"""Blender step after assemble_wi.py (after rob_archpriest_claude/scripts/clean_ap.py): the EBORA donor rig (MM9_Rig,
rest pose, its mesh removed) and the assembled witch as one 'Body' with face attribute `part` (1 body, 2 hair, 3 eyes,
4 pauldrons, 5 accessories, 6 skirt panels, 7 front flap).
- torso centred on the donor's spine depth (section at Spine2);
- every part: the figure's right half (x < 0, the near side of the three-quarter master) mirrored, merged;
- the skirt panels reopened at the back (the mirror merged them at x = 0; the masters show them apart).
Args: <asm npz> <ebora glb> <out blend> <report json>"""
import bpy, bmesh, sys, json
import numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
NPZ, EB, OUT, REP = a[:4]
rep = {}
D = np.load(NPZ); co = D['co'].astype(float); tri = D['tri']; lab = D['lab']
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=EB)
sc = bpy.context.scene
arm = next(o for o in sc.objects if o.type == 'ARMATURE'); arm.name = 'MM9_Rig'
if arm.animation_data: arm.animation_data.action = None
for pb in arm.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
for x in list(sc.objects):
    if x.type == 'MESH': bpy.data.objects.remove(x)
J = {b.name: np.array(tuple(arm.matrix_world @ b.head_local)) for b in arm.data.bones}
# torso depth onto the donor's spine
zc = J['Bip01 Spine2'][2]
band = co[(lab == 1) & (np.abs(co[:, 2] - zc) < 0.02) & (np.abs(co[:, 0]) < 0.12)]
dy = J['Bip01 Spine2'][1] - (band[:, 1].min() + band[:, 1].max()) / 2
co[:, 1] += dy; rep['torso_dy'] = float(dy)


def make(name, mask_t):
    t = tri[mask_t]; used = np.unique(t); rm = -np.ones(len(co), int); rm[used] = np.arange(len(used))
    me = bpy.data.meshes.new(name); me.from_pydata(co[used].tolist(), [], rm[t].tolist()); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    pa = me.attributes.new('part', 'INT', 'FACE'); pa.data.foreach_set('value', lab[t[:, 0]].astype(int).tolist())
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(me); bm.free()
    return o


fl = lab[tri[:, 0]]
A = make('A', fl > 0)


def activate(o):
    for x in sc.objects: x.select_set(x is o)
    bpy.context.view_layer.objects.active = o


# A: right half (x < 0) mirrored
bm = bmesh.new(); bm.from_mesh(A.data)
geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
for vv in bm.verts:
    if abs(vv.co.x) < 1e-5: vv.co.x = 0
bm.to_mesh(A.data); bm.free()
activate(A)
m = A.modifiers.new('mir', 'MIRROR'); m.use_axis[0] = True; m.use_mirror_merge = True; m.merge_threshold = 1e-4
bpy.ops.object.modifier_apply(modifier='mir')
A.name = 'Body'; A.data.name = 'Body'
# the skirt panels part at the back as in the masters (02_back: the legs show between them from the belt down; the
# Smart Topology mesh, guessed from the three-quarter view, closed them): the panel faces behind the body are cut along
# the gap's edge (one plane per side, so the edge is a clean line, not a face staircase), then those within the gap go.
# Gap half-width measured on tier B's 02_back (both tiers share the outline): 0.12 at the hip, 0.17 at the hem.
GAP_K = 0.05 / 0.9


def back_gap(z):
    return 0.12 + GAP_K * (0.1 - z)


bm = bmesh.new(); bm.from_mesh(A.data)
pl = bm.faces.layers.int.get('part')
for sx in (-1, 1):
    back = [f for f in bm.faces if f[pl] == 6 and f.calc_center_median().y > 0.05]
    geom = list({e for f in back for e in f.edges}) + back + list({v for f in back for v in f.verts})
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(sx * (0.12 + GAP_K * 0.1), 0, 0), plane_no=(sx, 0, GAP_K))
gone = []
for f in bm.faces:
    c = f.calc_center_median()
    if f[pl] == 6 and c.y > 0.1 and abs(c.x) < back_gap(c.z):
        gone.append(f)
bmesh.ops.delete(bm, geom=gone, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.to_mesh(A.data); bm.free()
rep['back_gap_faces'] = len(gone)
bm = bmesh.new(); bm.from_mesh(A.data); bmesh.ops.triangulate(bm, faces=bm.faces[:])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(A.data); bm.free()
me = A.data
P = np.array([tuple(v.co) for v in me.vertices]); T = np.array([p.vertices[:] for p in me.polygons])
part = np.zeros(len(T), int); me.attributes['part'].data.foreach_get('value', part)
rep['tris'] = {int(k): int((part == k).sum()) for k in range(1, 8)}; rep['total'] = int(len(T))
rep['bounds'] = [P.min(0).round(3).tolist(), P.max(0).round(3).tolist()]
vp = np.zeros(len(P), int); vp[T[:, 0]] = part; vp[T[:, 1]] = part; vp[T[:, 2]] = part
np.savez(OUT.replace('.blend', '.npz'), co=P, tri=T, lab=vp)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('CLEAN ' + json.dumps(rep))
