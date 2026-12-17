"""Re-lay the head set only (HeadUV) on a blend from uv_wr.py, with other uv_atlas options, when the head atlas misses
the 65 % gate; the body UVMap is untouched. Writes a new head upload. Never re-run after the head upload went to Meshy.
Args: <in blend> <out blend> <head upload glb> <report json> [key=value uv_atlas options]"""
import json
import os
import sys

import bmesh
import bpy
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'claude_shared'))
import uv_atlas  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
IN, OUT, UP_HEAD, REPORT = argv[:4]
options = {k: (float(v) if '.' in v else int(v) if v.isdigit() else v) for k, v in (a.split('=', 1) for a in argv[4:])}
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']
rig = bpy.data.objects['MM9_Rig']
if rig.animation_data:
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
me = body.data
report = {}
n = len(me.polygons)
hd = np.zeros(n, np.int32)
me.attributes['head'].data.foreach_get('value', hd)
HEAD = hd > 0
def single(mask):
    d = body.copy()
    d.data = me.copy()
    d.modifiers.clear()
    d.parent = None
    d.matrix_world = body.matrix_world
    bpy.context.scene.collection.objects.link(d)
    b2 = bmesh.new()
    b2.from_mesh(d.data)
    b2.faces.ensure_lookup_table()
    bmesh.ops.delete(b2, geom=[f for f in b2.faces if not mask[f.index]], context='FACES')
    bmesh.ops.delete(b2, geom=[v for v in b2.verts if not v.link_faces], context='VERTS')
    b2.to_mesh(d.data)
    b2.free()
    d.data.update()
    d.vertex_groups.clear()
    return d


def export(d, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for o in bpy.data.objects:
        o.select_set(o == d)
    bpy.context.view_layer.objects.active = d
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_yup=True,
                              export_skins=False, export_animations=False, export_materials='NONE',
                              export_attributes=False)


dh = single(HEAD)
report['head'] = uv_atlas.unwrap(dh, **options)
hu = me.uv_layers.get('HeadUV') or me.uv_layers.new(name='HeadUV')
idx = np.nonzero(HEAD)[0]
assert len(idx) == len(dh.data.polygons)
for k, p in enumerate(dh.data.polygons):
    q = me.polygons[int(idx[k])]
    pos = {tuple(np.round(dh.data.vertices[dh.data.loops[lp].vertex_index].co, 5)):
           tuple(dh.data.uv_layers['UVMap'].data[lp].uv) for lp in p.loop_indices}
    for lp in q.loop_indices:
        hu.data[lp].uv = pos[tuple(np.round(me.vertices[me.loops[lp].vertex_index].co, 5))]
for uvn in [u.name for u in dh.data.uv_layers if u.name != 'UVMap']:
    dh.data.uv_layers.remove(dh.data.uv_layers[uvn])
export(dh, UP_HEAD)
bpy.data.objects.remove(dh)
me.uv_layers.active = me.uv_layers['UVMap']
me.uv_layers['UVMap'].active_render = True
if rig.animation_data:
    rig.animation_data.action = bpy.data.actions['Standing']
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(report, open(REPORT, 'w'), indent=1, default=str)
r = report['head']
print('UVREP head', json.dumps({kk: r.get(kk) for kk in ('use', 'charts', 'charts_used', 'packer_used', 'fallbacks')
                                if kk in r}, default=str))
