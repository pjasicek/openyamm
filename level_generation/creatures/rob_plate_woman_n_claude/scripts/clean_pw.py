"""Blender step after assemble_pw.py and assemble_tier.py (after rob_witch_claude/scripts/clean_wi.py): the EBORA donor
rig (MM9_Rig, rest pose, its mesh removed) and every tier's parts as one 'Body' with face attribute `part`, plus one
object per sword (SwordA, SwordB, SwordC; not mirrored).
- torso centred on the donor's spine depth (section at Spine2, tier A's skin); the same shift for every tier part;
- mirroring per part (the side kept is the side the Smart Topology mesh drew best):
  A (1, 3, 4, 5, 6, 7, 8, 9, 18, 19): the figure's right half (x < 0, the near side of the three-quarter master);
  B pauldrons (14): her left (x > 0; the right plates are partly fused into B's body); B thigh tassets (15): her right;
  B belt and collar brooch (16): as drawn (a slung belt);
  C helm and face (21), C pauldrons (22), C mail skirt (23): her right half.
- face labels: the largest vertex label of each face (the neck cut ring belongs to the skin).
Labels: 1 skin, 3 eyes, 4 pauldrons A, 5 shared accessories, 6 skirt A, 7 front flap A, 8 old hands, 9 helmet A,
18 A's own accessories, 19 head above the neck cut (A, B), 14 pauldrons B, 15 thigh tassets B, 16 belt B,
21 helm and face C, 22 pauldrons C, 23 mail skirt C. Swords 10 / 17 / 24 are their own objects.
Args: <asm npz> <tier b npz> <tier c npz> <ebora glb> <out blend> <report json>"""
import bpy, bmesh, sys, json
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
NPZ, TB, TC, EB, OUT, REP = a[:6]
rep = {}
meshes = []
for p in (NPZ, TB, TC):
    D = np.load(p); meshes.append([D['co'].astype(float), D['tri'], D['lab']])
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
# torso depth onto the donor's spine (tier A's skin)
co, tri, lab = meshes[0]
zc = J['Bip01 Spine2'][2]
band = co[(lab == 1) & (np.abs(co[:, 2] - zc) < 0.02) & (np.abs(co[:, 0]) < 0.12)]
dy = J['Bip01 Spine2'][1] - (band[:, 1].min() + band[:, 1].max()) / 2
for m in meshes:
    m[0][:, 1] += dy
rep['torso_dy'] = float(dy)


def activate(o):
    for x in sc.objects: x.select_set(x is o)
    bpy.context.view_layer.objects.active = o


def make(name, co, tri, lab, labels):
    fl = lab[tri].max(1)
    t = tri[np.isin(fl, labels)]; fl = fl[np.isin(fl, labels)]
    used = np.unique(t); rm = -np.ones(len(co), int); rm[used] = np.arange(len(used))
    me = bpy.data.meshes.new(name); me.from_pydata(co[used].tolist(), [], rm[t].tolist()); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    pa = me.attributes.new('part', 'INT', 'FACE'); pa.data.foreach_set('value', fl.astype(int).tolist())
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(me); bm.free()
    return o


def mirror(o, keep):
    """keep 'R' (x < 0) or 'L' (x > 0): bisect at x = 0, drop the other half, mirror with merge."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=(0, 0, 0), plane_no=(1 if keep == 'R' else -1, 0, 0),
                           clear_outer=True)
    for vv in bm.verts:
        if abs(vv.co.x) < 1e-5: vv.co.x = 0
    bm.to_mesh(o.data); bm.free()
    activate(o)
    m = o.modifiers.new('mir', 'MIRROR'); m.use_axis[0] = True; m.use_mirror_merge = True; m.merge_threshold = 1e-4
    bpy.ops.object.modifier_apply(modifier='mir')
    return o


A = mirror(make('A', *meshes[0], [1, 3, 4, 5, 6, 7, 8, 9, 18, 19]), 'R')
parts = [A]
parts.append(mirror(make('B_paul', *meshes[1], [14]), 'L'))
parts.append(mirror(make('B_tass', *meshes[1], [15]), 'R'))
parts.append(make('B_belt', *meshes[1], [16]))
parts.append(mirror(make('C_parts', *meshes[2], [21, 22, 23]), 'R'))
swords = {'SwordA': make('SwordA', *meshes[0], [10]), 'SwordB': make('SwordB', *meshes[1], [17]),
          'SwordC': make('SwordC', *meshes[2], [24])}
activate(A)
for p in parts: p.select_set(True)
bpy.ops.object.join()
A.name = 'Body'; A.data.name = 'Body'
for o in [A] + list(swords.values()):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
cos, tris, labs, base = [], [], [], 0
for o in [A] + list(swords.values()):
    me = o.data
    P = np.array([tuple(v.co) for v in me.vertices]); T = np.array([p.vertices[:] for p in me.polygons])
    part = np.zeros(len(T), int); me.attributes['part'].data.foreach_get('value', part)
    vp = np.zeros(len(P), int); vp[T[:, 0]] = part; vp[T[:, 1]] = part; vp[T[:, 2]] = part
    cos.append(P); tris.append(T + base); labs.append(vp); base += len(P)
    rep['tris_' + o.name] = {int(k): int((part == k).sum()) for k in np.unique(part)}
np.savez(OUT.replace('.blend', '.npz'), co=np.vstack(cos), tri=np.vstack(tris), lab=np.concatenate(labs))
rep['bounds'] = [np.vstack(cos).min(0).round(3).tolist(), np.vstack(cos).max(0).round(3).tolist()]
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('CLEAN ' + json.dumps(rep))
