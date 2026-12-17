"""Archpriest UVs (after mm6_gua_rebuild_claude/scripts/uv_gua.py): claude_shared/uv_atlas.py on the whole body and on the head
alone (HeadUV, 0..1, for the 1K head set once the head turnaround masters exist). Head and hands denser, wings a little thinner.
The uploads are posed like the masters (arms lowered back to the source directions of fit_ap.json, palms up), so Meshy's
multiview projection meets the arms where the images show them; UVs are per loop, so the paint belongs to the bind mesh.
Never re-run after an upload went to Meshy.
Args: <in blend> <out blend> <body upload glb> <head upload glb> <report json> <fit json> [key=value uv_atlas options]"""
import bpy, sys, os, json
import numpy as np
import bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'claude_shared'))
import uv_atlas
argv = sys.argv[sys.argv.index('--') + 1:]
IN, OUT, UP_BODY, UP_HEAD, REPORT, FIT = argv[:6]
options = {k: (float(v) if '.' in v else int(v) if v.isdigit() else v) for k, v in (a.split('=', 1) for a in argv[6:])}
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
me = body.data
for o in bpy.data.objects: o.select_set(o == body)
bpy.context.view_layer.objects.active = body
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(me); bm.free()
n = len(me.polygons)
part = np.zeros(n, np.int32); me.attributes['part'].data.foreach_get('value', part)
hand = np.zeros(n, np.int32)
if 'hand' in me.attributes: me.attributes['hand'].data.foreach_get('value', hand)
HAND = hand > 0
# head: skin faces above the chin-nape plane = faces whose verts are mostly on Bip01 Head, plus the eyes
hg = body.vertex_groups['Bip01 Head'].index
wv = np.zeros(len(me.vertices))
for v in me.vertices:
    for g in v.groups:
        if g.group == hg: wv[v.index] = g.weight
fw = np.array([wv[list(p.vertices)].min() for p in me.polygons])
HEAD = ((part == 1) & (fw > 0.5) & ~HAND) | (part == 3)
WING = part == 6
me.attributes.new('head', 'INT', 'FACE').data.foreach_set('value', HEAD.astype(int).tolist())
print('FACES', n, 'head', int(HEAD.sum()), 'hand', int(HAND.sum()), 'wing', int(WING.sum()))


def vgroup(name, mask):
    g = body.vertex_groups.new(name=name)
    g.add(sorted({v for p, m in zip(me.polygons, mask) if m for v in p.vertices}), 1.0, 'REPLACE')


vgroup('TP_head', HEAD); vgroup('TP_hand', HAND); vgroup('TP_wing', WING)
report = {'faces': n, 'head_faces': int(HEAD.sum())}
report['body'] = uv_atlas.unwrap(body, group_factors={'TP_head': 1.6, 'TP_hand': 1.4, 'TP_wing': 0.8}, **options)
for g in ('TP_head', 'TP_hand', 'TP_wing'): body.vertex_groups.remove(body.vertex_groups[g])
me = body.data


def isolate(src_mesh, mask, name):
    d = bpy.data.objects.new(name, src_mesh.copy()); bpy.context.scene.collection.objects.link(d)
    b = bmesh.new(); b.from_mesh(d.data); b.faces.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[f for f in b.faces if not mask[f.index]], context='FACES')
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
    b.to_mesh(d.data); b.free(); d.data.update()
    return d


def export(d, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for uvn in [u.name for u in d.data.uv_layers if u.name != 'UVMap']: d.data.uv_layers.remove(d.data.uv_layers[uvn])
    for o in bpy.data.objects: o.select_set(o == d)
    bpy.context.view_layer.objects.active = d
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_yup=True, export_skins=False,
                              export_animations=False, export_materials='NONE', export_attributes=False)


# head alone -> HeadUV
dh = isolate(me, HEAD, 'HeadOnly')
report['head'] = uv_atlas.unwrap(dh, **options)
hu = me.uv_layers.get('HeadUV') or me.uv_layers.new(name='HeadUV')
idx = np.nonzero(HEAD)[0]; assert len(idx) == len(dh.data.polygons)
for k, p in enumerate(dh.data.polygons):
    q = me.polygons[int(idx[k])]
    pos = {tuple(np.round(dh.data.vertices[dh.data.loops[l].vertex_index].co, 5)): tuple(dh.data.uv_layers['UVMap'].data[l].uv) for l in p.loop_indices}
    for l in q.loop_indices: hu.data[l].uv = pos[tuple(np.round(me.vertices[me.loops[l].vertex_index].co, 5))]
q = np.array([tuple(v.co) for v in dh.data.vertices]); cen = (q.min(0) + q.max(0)) / 2
for v in dh.data.vertices: v.co -= Vector(cen.tolist())
report['head_centre'] = cen.tolist()
export(dh, UP_HEAD); bpy.data.objects.remove(dh)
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
    chain = [('UpperArm', 'Forearm'), ('Forearm', 'Hand'), ('Hand', 'Tip')]
    for a, b in chain:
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
db = isolate(posed, np.ones(len(posed.polygons), bool), 'BodyUpload')
export(db, UP_BODY); bpy.data.objects.remove(db)
for b in rig.pose.bones: b.matrix_basis.identity()
me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(report, open(REPORT, 'w'), indent=1)
print('UV', json.dumps(report)[:1200])
