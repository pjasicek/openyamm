"""Witch copy of rob_archpriest_claude/scripts/head_uv_ap.py (2026-12-11): the jaw plane in the head masters' camera space
(the rest lifted onto the floor as export_wi.py; chin underside z 1.655 at y 0.04, so Z0 1.649), else unchanged.
HeadUV again with the whole face (2026-12-10, head set from the gated head masters). uv_ap.py marked as head only the
faces whose every vertex is over half on Bip01 Head: on EBORA's weights that stops at the nose (centroid z 0.90), so
the lips, chin and jaw were not in the head set. Here the head is the skin above a plane under the jaw (front: 6 mm
below the chin underside, z 0.834 at y 0.03; rising 0.6 per metre towards the nape, which the hair covers) plus the
eye shells; the grafted hands never. Only HeadUV and the `head` attribute change: UVMap (the body paint) is untouched.
The head alone is unwrapped by claude_shared/uv_atlas.py (isolate/transfer as uv_ap.py).
Also the hair-part faces that are forehead (work/forehead_faces.json, forehead_faces.py) when that file exists.
Args: <in blend> <out blend> <report json> [key=value uv_atlas options]"""
import bpy, sys, os, json
import numpy as np
import bmesh
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'claude_shared'))
import uv_atlas
argv = sys.argv[sys.argv.index('--') + 1:]
IN, OUT, REPORT = argv[:3]
options = {k: (float(v) if '.' in v else int(v) if v.isdigit() else v) for k, v in (a.split('=', 1) for a in argv[3:])}
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
me = body.data
n = len(me.polygons)
part = np.zeros(n, np.int32); me.attributes['part'].data.foreach_get('value', part)
hand = np.zeros(n, np.int32)
if 'hand' in me.attributes: me.attributes['hand'].data.foreach_get('value', hand)
old = np.zeros(n, np.int32); me.attributes['head'].data.foreach_get('value', old)
M = np.array(body.matrix_world)
cen = np.array([tuple(p.center) for p in me.polygons]) @ M[:3, :3].T + M[:3, 3]
_co = np.array([tuple(v.co) for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]
cen[:, 2] -= _co[:, 2].min()   # export_wi.py's lift
Z0, Y0, SLOPE = 1.649, 0.04, 0.6
above = cen[:, 2] > Z0 + np.clip(cen[:, 1] - Y0, 0, None) * SLOPE
HEAD = ((part == 1) & (hand == 0) & above & (np.abs(cen[:, 0]) < 0.14)) | (part == 3) | ((old > 0) & (hand == 0))
fh = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'forehead_faces_wi.json')
if os.path.exists(fh):
    HEAD[json.load(open(fh))] = True
me.attributes['head'].data.foreach_set('value', HEAD.astype(int).tolist())
print('HEADFACES', int(old.sum()), '->', int(HEAD.sum()))


def isolate(src_mesh, mask, name):
    d = bpy.data.objects.new(name, src_mesh.copy()); bpy.context.scene.collection.objects.link(d)
    b = bmesh.new(); b.from_mesh(d.data); b.faces.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[f for f in b.faces if not mask[f.index]], context='FACES')
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
    b.to_mesh(d.data); b.free(); d.data.update()
    return d


dh = isolate(me, HEAD, 'HeadOnly')
for uvn in [u.name for u in dh.data.uv_layers if u.name != 'UVMap']: dh.data.uv_layers.remove(dh.data.uv_layers[uvn])
for o in bpy.data.objects: o.select_set(o == dh)
bpy.context.view_layer.objects.active = dh
report = {'head_faces': int(HEAD.sum()), 'head': uv_atlas.unwrap(dh, **options)}
hu = me.uv_layers.get('HeadUV') or me.uv_layers.new(name='HeadUV')
idx = np.nonzero(HEAD)[0]; assert len(idx) == len(dh.data.polygons)
for k, p in enumerate(dh.data.polygons):
    q = me.polygons[int(idx[k])]
    pos = {tuple(np.round(dh.data.vertices[dh.data.loops[l].vertex_index].co, 5)): tuple(dh.data.uv_layers['UVMap'].data[l].uv) for l in p.loop_indices}
    for l in q.loop_indices: hu.data[l].uv = pos[tuple(np.round(me.vertices[me.loops[l].vertex_index].co, 5))]
bpy.data.objects.remove(dh)
json.dump(report, open(REPORT, 'w'), indent=1, default=str)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('HEADUV', OUT, json.dumps(report['head'], default=str)[:300])
