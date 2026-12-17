"""Pointed ears on the Executioner's Body (coordinator, 2026-12-11; shape in ears_lib.py): a local vertex edit of the
head's ear flaps in the rest pose, the moved vertices weighted wholly to Xhead (the head bone). UVs, faces and every
other vertex stay. Writes the edited blend and the head-set Meshy upload (head faces only, HeadUV as the glTF UV,
as uv_ad.py wrote head_v1.glb). Args: <in blend> <out blend> <head upload glb> <report json>"""
import bpy, bmesh, sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ears_lib import pointed_ears
IN, OUT, UP_HEAD, REPORT = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent; me = body.data
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
M = np.array(body.matrix_world); Mi = np.linalg.inv(M)
L = np.array([v.co[:] for v in me.vertices])
P = L @ M[:3, :3].T + M[:3, 3]
head = np.zeros(len(me.polygons), int); me.attributes['head'].data.foreach_get('value', head)
T = []
for p in me.polygons:
    if head[p.index]:
        vs = list(p.vertices)
        for k in range(1, len(vs) - 1): T.append((vs[0], vs[k], vs[k + 1]))
T = np.array(T)
N, W, rep = pointed_ears(P, T)
moved = np.nonzero(W > 1e-4)[0]
NL = N @ Mi[:3, :3].T + Mi[:3, 3]
for v in moved:
    me.vertices[int(v)].co = NL[v].tolist()
# weights: wholly on the head bone
bones = {b.name for b in rig.data.bones}
hg = body.vertex_groups['Xhead']
for v in moved:
    for g in list(me.vertices[int(v)].groups):
        name = body.vertex_groups[g.group].name
        if name in bones and name != 'Xhead':
            body.vertex_groups[g.group].remove([int(v)])
    hg.add([int(v)], 1.0, 'REPLACE')
me.update()
rep['moved_vertices'] = int(len(moved)); rep['max_move_cm'] = round(float(np.linalg.norm(N - P, axis=1).max() * 100), 2)
# head-set upload
d = body.copy(); d.data = me.copy(); d.modifiers.clear(); d.parent = None; d.matrix_world = body.matrix_world
bpy.context.scene.collection.objects.link(d)
bm = bmesh.new(); bm.from_mesh(d.data); bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not head[f.index]], context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.to_mesh(d.data); bm.free(); d.data.update()
d.vertex_groups.clear()
for uvn in [u.name for u in d.data.uv_layers if u.name != 'HeadUV']:
    d.data.uv_layers.remove(d.data.uv_layers[uvn])
d.data.uv_layers['HeadUV'].name = 'UVMap'
os.makedirs(os.path.dirname(UP_HEAD), exist_ok=True)
for o in bpy.data.objects: o.select_set(o == d)
bpy.context.view_layer.objects.active = d
bpy.ops.export_scene.gltf(filepath=UP_HEAD, use_selection=True, export_format='GLB', export_yup=True, export_skins=False,
                          export_animations=False, export_materials='NONE', export_attributes=False)
rep['upload_faces'] = len(d.data.polygons)
bpy.data.objects.remove(d)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REPORT, 'w'), indent=1)
print('EARS ' + json.dumps(rep))
