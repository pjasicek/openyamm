"""Blender step after assemble_np.py: the EBORA donor rig (MM9_Rig, rest pose, its mesh removed) and the assembled
Archpriest as one 'Body' with face attribute `part` (1 body, 2 hair, 3 eyes, 4 halo, 5 pendant, 6 wing).
- torso centred on the donor's spine depth (section at Spine2);
- the halo stood upright (its plane normal onto Y) and centred behind the hair (masters 03/04 show it edge-on, upright);
- body, hair, eyes, halo: the figure's right half (x < 0, the near side of the three-quarter master) mirrored, merged;
- the pendant kept as it is (one side, her right hip, as in the masters);
- the -x multiview wing moved in and forward until its root meets the back, reduced, mirrored to the other side.
Args: <asm npz> <ebora glb> <out blend> <report json> [wing_tris] [wing_dx] [wing_dy]"""
import bpy, bmesh, sys, json
import numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
NPZ, EB, OUT, REP = a[:4]
WING_TRIS = int(a[4]) if len(a) > 4 else 2600
WDX = float(a[5]) if len(a) > 5 else 0.05
WDY = float(a[6]) if len(a) > 6 else -0.03
rep = {}
D = np.load(NPZ); co = D['co'].astype(float); tri = D['tri']; lab = D['lab']; ws = D['wside']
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
# halo upright behind the hair
h = lab == 4
c = co[h].mean(0); U = np.linalg.svd(co[h] - c)[2]; nrm = U[2] * np.sign(U[2][1] or 1)
v = np.cross(nrm, [0, 1, 0]); s = np.linalg.norm(v); cth = nrm @ [0, 1, 0]
K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
R = np.eye(3) + K + K @ K * ((1 - cth) / max(s * s, 1e-12)) if s > 1e-9 else np.eye(3)
co[h] = (co[h] - c) @ R.T + c
rep['halo_tilt_deg'] = float(np.degrees(np.arccos(np.clip(cth, -1, 1))))
hair = co[(lab == 2) & (co[:, 2] > c[2] - 0.12) & (np.abs(co[:, 0]) < 0.1)]
newc = np.array([0.0, hair[:, 1].max() + 0.035, c[2]])
co[h] += newc - c
rep['halo_centre'] = newc.round(3).tolist()
# wing in and forward
wv = ws == -1
co[wv] += [WDX, WDY, 0]


def make(name, mask_t):
    t = tri[mask_t]; used = np.unique(t); rm = -np.ones(len(co), int); rm[used] = np.arange(len(used))
    me = bpy.data.meshes.new(name); me.from_pydata(co[used].tolist(), [], rm[t].tolist()); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    pa = me.attributes.new('part', 'INT', 'FACE'); pa.data.foreach_set('value', lab[t[:, 0]].astype(int).tolist())
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(me); bm.free()
    return o


fl = lab[tri[:, 0]]
A = make('A', np.isin(fl, [1, 2, 3, 4]))
Pd = make('Pendant', fl == 5)
Wg = make('Wing', (fl == 6) & wv[tri[:, 0]])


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
# wing: reduce, then mirror (no merge: the wing does not reach x = 0)
activate(Wg)
nf = len(Wg.data.polygons)
if nf > WING_TRIS:
    d = Wg.modifiers.new('dec', 'DECIMATE'); d.ratio = WING_TRIS / nf
    bpy.ops.object.modifier_apply(modifier='dec')
rep['wing_tris_one'] = len(Wg.data.polygons)
m = Wg.modifiers.new('mir', 'MIRROR'); m.use_axis[0] = True; m.use_mirror_merge = False
bpy.ops.object.modifier_apply(modifier='mir')
for o in (A, Pd, Wg): o.select_set(True)
bpy.context.view_layer.objects.active = A
bpy.ops.object.join()
A.name = 'Body'; A.data.name = 'Body'
bm = bmesh.new(); bm.from_mesh(A.data); bmesh.ops.triangulate(bm, faces=bm.faces[:])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(A.data); bm.free()
me = A.data
P = np.array([tuple(v.co) for v in me.vertices]); T = np.array([p.vertices[:] for p in me.polygons])
part = np.zeros(len(T), int); me.attributes['part'].data.foreach_get('value', part)
from mathutils.kdtree import KDTree
wingv = np.unique(T[part == 6]); bodyv = np.unique(T[np.isin(part, [1, 2])])
kd = KDTree(len(bodyv))
for i, v_ in enumerate(bodyv): kd.insert(P[v_], i)
kd.balance()
dd = np.array([kd.find(P[v_])[2] for v_ in wingv])
rep['wing_to_body_min_cm'] = round(float(dd.min()) * 100, 2)
rep['tris'] = {int(k): int((part == k).sum()) for k in range(1, 7)}; rep['total'] = int(len(T))
rep['bounds'] = [P.min(0).round(3).tolist(), P.max(0).round(3).tolist()]
vp = np.zeros(len(P), int); vp[T[:, 0]] = part; vp[T[:, 1]] = part; vp[T[:, 2]] = part
np.savez(OUT.replace('.blend', '.npz'), co=P, tri=T, lab=vp)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('CLEAN ' + json.dumps(rep))
