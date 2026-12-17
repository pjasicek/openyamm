"""Meshy retexture uploads of the plate woman tiers from the frozen UV master (uv_pw.py wrote a first set; this one
also puts each sword back where its Smart Topology mesh had it, which is where the masters draw it).
The arm segments are turned back to the fit estimates' directions (as uv_pw.py); the swords ride the bone 'Sword'
under her right hand, and in that pose the hand's turn swung the blades out level (v1 uploads) while the masters hold
them raised. So the Sword bone is posed so that each sword lands on its own clean position (work/clean_v1.blend,
before the fit): the fit moved the swords rigidly, its transform is measured per sword (Kabsch on the same vertices in
clean_v1 and fit_v1), and the bone's world matrix becomes that transform's inverse applied to its rest. The three
swords share one bone, so each tier's upload is posed for its own sword.
Args: <uv blend> <clean blend> <fit blend> <upload dir> <fit json>"""
import bpy, sys, json
import numpy as np
import bmesh
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index('--') + 1:]
UVB, CLEAN, FITB, UPDIR, FIT = argv[:5]
TIERS = {'A': [1, 2, 19, 3, 4, 5, 6, 7, 9, 18, 20, 10], 'B': [1, 2, 19, 3, 5, 20, 14, 15, 16, 17],
         'C': [1, 5, 20, 21, 22, 23, 24]}
SWORD = {'A': 'SwordA', 'B': 'SwordB', 'C': 'SwordC'}


def sword_points(path):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith('Sword')]
    out = {}
    for o in dst.objects:
        out[o.name] = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
        bpy.data.objects.remove(o)
    return out


bpy.ops.wm.open_mainfile(filepath=UVB)
c0 = sword_points(CLEAN); f0 = sword_points(FITB)


def kabsch(A, B):
    """rigid M (4x4) with M A = B"""
    ca, cb = A.mean(0), B.mean(0)
    U, _, Vt = np.linalg.svd((A - ca).T @ (B - cb))
    dd = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1, 1, dd]) @ U.T
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = cb - R @ ca
    return M, float(np.abs((A @ R.T + M[:3, 3]) - B).max())


body = bpy.data.objects['Body']; rig = body.parent
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
me = body.data
part = np.zeros(len(me.polygons), np.int32); me.attributes['part'].data.foreach_get('value', part)
E = json.load(open(FIT))['estimates']


def est(S, k):
    for key in (f'Bip01 {S} {k}', f'{S} {k}', f'{k}{S}', f'Bip01 L {k}', f'L {k}', f'{k}L'):
        if key in E:
            v = np.array(E[key], float)
            if S == 'R' and ('L' in key): v[0] = -v[0]
            return v
    raise KeyError(k)


for S in ('L', 'R'):
    for a, b in [('UpperArm', 'Forearm'), ('Forearm', 'Hand'), ('Hand', 'Tip')]:
        pb = rig.pose.bones[f'Bip01 {S} {a}']
        bpy.context.view_layer.update()
        h = np.array(tuple(rig.matrix_world @ pb.head))
        nxt = f'Bip01 {S} {b}' if b != 'Tip' else f'Bip01 {S} Middle1'
        if nxt not in rig.pose.bones: nxt = f'Bip01 {S} Finger2'
        c = np.array(tuple(rig.matrix_world @ rig.pose.bones[nxt].head))
        tgt = est(S, b) - est(S, a)
        cur = Vector((c - h).tolist()).normalized(); want = Vector(tgt.tolist()).normalized()
        R = cur.rotation_difference(want).to_matrix().to_4x4()
        Mi = rig.matrix_world.inverted(); ha = Mi @ Vector(h.tolist())
        pb.matrix = Matrix.Translation(ha) @ R @ Matrix.Translation(-ha) @ pb.matrix
bpy.context.view_layer.update()
sb = rig.pose.bones['Sword']; rest_world = rig.matrix_world @ sb.bone.matrix_local
report = {}


def isolate(src_mesh, mask, name):
    d = bpy.data.objects.new(name, src_mesh.copy()); bpy.context.scene.collection.objects.link(d)
    b = bmesh.new(); b.from_mesh(d.data); b.faces.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[f for f in b.faces if not mask[f.index]], context='FACES')
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
    b.to_mesh(d.data); b.free(); d.data.update()
    return d


def export(d, path, uv):
    keep = d.data.uv_layers[uv]
    for uvn in [u.name for u in d.data.uv_layers if u.name != uv]: d.data.uv_layers.remove(d.data.uv_layers[uvn])
    d.data.uv_layers[0].name = 'UVMap'
    for o in bpy.data.objects: o.select_set(o == d)
    bpy.context.view_layer.objects.active = d
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_yup=True, export_skins=False,
                              export_animations=False, export_materials='NONE', export_attributes=False)


for t, parts in TIERS.items():
    M, err = kabsch(c0[SWORD[t]], f0[SWORD[t]])          # clean -> fit
    want = Matrix(np.linalg.inv(M).tolist()) @ rest_world  # the bone where the sword sits clean
    sb.matrix = rig.matrix_world.inverted() @ want
    bpy.context.view_layer.update()
    report[t] = {'fit_kabsch_err_m': round(err, 5), 'sword_turn_deg': round(float(np.degrees(np.arccos(np.clip((np.trace(M[:3, :3]) - 1) / 2, -1, 1)))), 1)}
    dg = bpy.context.evaluated_depsgraph_get()
    posed = bpy.data.meshes.new_from_object(body.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    db = isolate(posed, np.isin(part, parts), f'Upload{t}')
    export(db, f'{UPDIR}/pw_body_{t.lower()}_upload.glb', f'UV_{t}'); bpy.data.objects.remove(db)
print('UPLOAD', json.dumps(report))
