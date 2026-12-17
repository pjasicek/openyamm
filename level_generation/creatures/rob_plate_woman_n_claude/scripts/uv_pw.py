"""Plate woman UVs and Meshy uploads (after rob_witch_claude/scripts/uv_wi.py), one layout per tier: the tiers ship as
three GLBs (tier parts differ in geometry), so each tier's faces get their own claude_shared/uv_atlas.py layout
(UV_A, UV_B, UV_C; PartUV, seam pass, sparrow; head x1.6, hands x1.4) and their own head layout (HeadUV_AB for the
shared A/B head, HeadUV_C for C's helm and face).
First the three swords join the body on a new bone 'Sword' (child of Bip01 L Hand, her right hand), weight 1.
Tier face sets (face attribute `part`):
  A: 1 skin, 2 hair, 19 head, 3 eyes, 4 pauldrons, 5 shared accessories, 6 skirt, 7 front flap, 9 helmet, 18 A's own
     accessories, 20 hands, 10 sabre
  B: 1, 2, 19, 3, 5, 20, 14 pauldrons, 15 thigh tassets, 16 belt, 17 wavy sword
  C: 1, 5, 20, 21 helm and face, 22 pauldrons, 23 mail skirt, 24 straight sword
The uploads are posed like the masters (arm segments turned back to the fit estimates' directions), one per tier, with
that tier's faces and layout; the head uploads hold the head faces only (centred).
Never re-run after an upload went to Meshy (the paints belong to these layouts).
Args: <in blend> <out blend> <upload dir> <report json> <fit json> [key=value uv_atlas options]"""
import bpy, sys, os, json
import numpy as np
import bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'claude_shared'))
import uv_atlas
argv = sys.argv[sys.argv.index('--') + 1:]
IN, OUT, UPDIR, REPORT, FIT = argv[:5]
options = {k: (float(v) if '.' in v else int(v) if v.isdigit() else v) for k, v in (a.split('=', 1) for a in argv[5:])}
TIERS = {'A': [1, 2, 19, 3, 4, 5, 6, 7, 9, 18, 20, 10], 'B': [1, 2, 19, 3, 5, 20, 14, 15, 16, 17],
         'C': [1, 5, 20, 21, 22, 23, 24]}
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
report = {}


def activate(o):
    for x in bpy.data.objects: x.select_set(x is o)
    bpy.context.view_layer.objects.active = o


# ---- swords onto the bone 'Sword' under her right hand (MM9 raw space: Bip01 L)
activate(rig); bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones; hb = eb['Bip01 L Hand']
sb = eb.new('Sword'); sb.head = hb.head.copy(); sb.tail = hb.tail.copy(); sb.roll = hb.roll; sb.parent = hb
bpy.ops.object.mode_set(mode='OBJECT')
swords = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Sword')]
for so in swords:
    g = so.vertex_groups.new(name='Sword'); g.add(list(range(len(so.data.vertices))), 1.0, 'REPLACE')
    if 'hand' not in so.data.attributes: so.data.attributes.new('hand', 'INT', 'FACE')
activate(body)
for so in swords: so.select_set(True)
bpy.ops.object.join()
body = bpy.data.objects['Body']; me = body.data
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(me); bm.free()
# weld once here (uv_atlas's default), so the tier copies unwrap without changing the geometry
before = len(me.vertices)
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free()
report['weld'] = [before, len(me.vertices)]
n = len(me.polygons)
part = np.zeros(n, np.int32); me.attributes['part'].data.foreach_get('value', part)
hand = np.zeros(n, np.int32); me.attributes['hand'].data.foreach_get('value', hand)
HAND = (hand > 0) | (part == 20)
hg = body.vertex_groups['Bip01 Head'].index
wv = np.zeros(len(me.vertices))
for v in me.vertices:
    for g in v.groups:
        if g.group == hg: wv[v.index] = g.weight
fw = np.array([wv[list(p.vertices)].min() for p in me.polygons])
HEAD_AB = (np.isin(part, [1, 2, 19]) & (fw > 0.5) & ~HAND) | (part == 3)
HEAD_C = part == 21
me.attributes.new('head', 'INT', 'FACE').data.foreach_set('value', (HEAD_AB | HEAD_C).astype(int).tolist())
report['faces'] = n; report['head_ab'] = int(HEAD_AB.sum()); report['head_c'] = int(HEAD_C.sum())
report['parts'] = {int(k): int((part == k).sum()) for k in np.unique(part)}
print('FACES', json.dumps(report))


def isolate(src_mesh, mask, name):
    d = bpy.data.objects.new(name, src_mesh.copy()); bpy.context.scene.collection.objects.link(d)
    for vg in body.vertex_groups:
        d.vertex_groups.new(name=vg.name)
    b = bmesh.new(); b.from_mesh(d.data); b.faces.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[f for f in b.faces if not mask[f.index]], context='FACES')
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
    b.to_mesh(d.data); b.free(); d.data.update()
    return d


def copy_back(d, mask, layer):
    """the isolated copy keeps the face and loop order of the faces it kept"""
    idx = np.nonzero(mask)[0]; assert len(idx) == len(d.data.polygons)
    lay = me.uv_layers.get(layer) or me.uv_layers.new(name=layer)
    src = d.data.uv_layers['UVMap'].data
    for k, p in enumerate(d.data.polygons):
        q = me.polygons[int(idx[k])]
        for a_, b_ in zip(p.loop_indices, q.loop_indices):
            assert (d.data.vertices[d.data.loops[a_].vertex_index].co - me.vertices[me.loops[b_].vertex_index].co).length < 1e-6
            lay.data[b_].uv = src[a_].uv


def tag_groups(d, mask_head, mask_hand, sub):
    for nm, m in (('TP_head', mask_head), ('TP_hand', mask_hand)):
        g = d.vertex_groups.get(nm) or d.vertex_groups.new(name=nm)
        sel = np.nonzero(m[sub])[0]
        g.add(sorted({v for k in sel for v in d.data.polygons[int(k)].vertices}), 1.0, 'REPLACE')


opts = dict(options); opts['weld'] = 0
for t, parts in TIERS.items():
    mask = np.isin(part, parts)
    d = isolate(me, mask, f'Tier{t}')
    if 'UVMap' not in d.data.uv_layers: d.data.uv_layers.new(name='UVMap')
    tag_groups(d, HEAD_AB | HEAD_C, HAND, mask)
    report[f'uv_{t}'] = uv_atlas.unwrap(d, group_factors={'TP_head': 1.6, 'TP_hand': 1.4}, **opts)
    copy_back(d, mask, f'UV_{t}')
    bpy.data.objects.remove(d)
    print('UV tier', t, json.dumps(report[f'uv_{t}'])[:300])
for name, mask in (('HeadUV_AB', HEAD_AB), ('HeadUV_C', HEAD_C)):
    d = isolate(me, mask, name)
    if 'UVMap' not in d.data.uv_layers: d.data.uv_layers.new(name='UVMap')
    report[name] = uv_atlas.unwrap(d, **opts)
    copy_back(d, mask, name)
    bpy.data.objects.remove(d)


def export(d, path, uv):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    keep = d.data.uv_layers[uv]
    for uvn in [u.name for u in d.data.uv_layers if u.name != uv]: d.data.uv_layers.remove(d.data.uv_layers[uvn])
    d.data.uv_layers[0].name = 'UVMap'
    for o in bpy.data.objects: o.select_set(o == d)
    bpy.context.view_layer.objects.active = d
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_yup=True, export_skins=False,
                              export_animations=False, export_materials='NONE', export_attributes=False)


# heads (rest pose, centred)
for name, mask, uv in (('ab', HEAD_AB, 'HeadUV_AB'), ('c', HEAD_C, 'HeadUV_C')):
    dh = isolate(me, mask, 'Head' + name)
    q = np.array([tuple(v.co) for v in dh.data.vertices]); cen = (q.min(0) + q.max(0)) / 2
    for v in dh.data.vertices: v.co -= Vector(cen.tolist())
    report[f'head_centre_{name}'] = cen.tolist()
    export(dh, f'{UPDIR}/pw_head_{name}_upload.glb', uv); bpy.data.objects.remove(dh)
# upload pose: arm segments back to the masters' directions
E = json.load(open(FIT))['estimates']


def est(S, k):
    for key in (f'Bip01 {S} {k}', f'{S} {k}', f'{k}{S}', f'Bip01 L {k}', f'L {k}', f'{k}L'):
        if key in E:
            v = np.array(E[key], float)
            if S == 'R' and ('L' in key): v[0] = -v[0]
            return v
    raise KeyError(k)


pose = {}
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
        pose[f'{S} {a}'] = round(float(np.degrees(cur.angle(want))), 1)
bpy.context.view_layer.update()
report['upload_pose_deg'] = pose
dg = bpy.context.evaluated_depsgraph_get()
posed = bpy.data.meshes.new_from_object(body.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
for t, parts in TIERS.items():
    db = isolate(posed, np.isin(part, parts), f'Upload{t}')
    export(db, f'{UPDIR}/pw_body_{t.lower()}_upload.glb', f'UV_{t}'); bpy.data.objects.remove(db)
for b in rig.pose.bones: b.matrix_basis.identity()
me.uv_layers.active = me.uv_layers['UV_A']
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(report, open(REPORT, 'w'), indent=1)
print('UV', json.dumps({k: v for k, v in report.items() if not k.startswith(('uv_', 'Head'))})[:1500])
