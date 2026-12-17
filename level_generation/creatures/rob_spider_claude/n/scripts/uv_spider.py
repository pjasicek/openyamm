"""Spider UVs: claude_shared/uv_atlas.py on the whole mesh (one 2K set; the cephalothorax, fangs, eyes and palps at
2x texel density, the abdomen 1.2x, the legs 1x). Writes the Meshy upload (rest pose, no skin) and the UV'd blend.
Never re-run after an upload went to Meshy.
Args: <anim tag> <uv tag> [key=value uv_atlas options]"""
import bpy, bmesh, sys, os, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'claude_shared'))
import uv_atlas

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if a != '--']
TIN, TOUT = argv[0], argv[1]
options = {k: (float(v) if '.' in v else int(v) if v.isdigit() else v) for k, v in (a.split('=', 1) for a in argv[2:])}
bpy.ops.wm.open_mainfile(filepath=os.path.join(N, 'work', f'anim_{TIN}.blend'))
mesh = bpy.data.objects['Spider']; rig = bpy.data.objects['Spider_Rig']
if rig.animation_data:
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
me = mesh.data
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.to_mesh(me); bm.free(); me.update()
n = len(me.polygons)
gi = {g.index: g.name for g in mesh.vertex_groups}
dom = [gi[max(v.groups, key=lambda g: g.weight).group] for v in me.vertices]
HEAD = np.array([all(dom[i] in ('Thorax', 'Fang_L', 'Fang_R') for i in p.vertices) for p in me.polygons])
ABD = np.array([all(dom[i] == 'Abdomen' for i in p.vertices) for p in me.polygons])
for ln in [u.name for u in me.uv_layers]:
    me.uv_layers.remove(me.uv_layers[ln])
me.uv_layers.new(name='UVMap')


def vgroup(name, mask):
    g = mesh.vertex_groups.new(name=name)
    g.add(sorted({v for p, m in zip(me.polygons, mask) if m for v in p.vertices}), 1.0, 'REPLACE')


vgroup('TP_head', HEAD); vgroup('TP_abd', ABD)
report = {'faces': n, 'head_faces': int(HEAD.sum()), 'abdomen_faces': int(ABD.sum())}
report['body'] = uv_atlas.unwrap(mesh, group_factors={'TP_head': 2.0, 'TP_abd': 1.2}, **options)
for g in ('TP_head', 'TP_abd'):
    mesh.vertex_groups.remove(mesh.vertex_groups[g])
me = mesh.data
assert len(me.polygons) == n, ('face count changed by the weld', n, len(me.polygons))

d = mesh.copy(); d.data = me.copy(); d.modifiers.clear(); d.parent = None; d.matrix_world = mesh.matrix_world
bpy.context.scene.collection.objects.link(d)
d.vertex_groups.clear()
for uvn in [u.name for u in d.data.uv_layers if u.name != 'UVMap']:
    d.data.uv_layers.remove(d.data.uv_layers[uvn])
up = os.path.join(N, 'texturing', f'upload_{TOUT}.glb')
os.makedirs(os.path.dirname(up), exist_ok=True)
for o in bpy.data.objects:
    o.select_set(o == d)
bpy.context.view_layer.objects.active = d
bpy.ops.export_scene.gltf(filepath=up, use_selection=True, export_format='GLB', export_yup=True, export_skins=False,
                          export_animations=False, export_materials='NONE', export_attributes=False)
bpy.data.objects.remove(d)
me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True
rig.animation_data.action = bpy.data.actions.get('Standing')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(N, 'work', f'uv_{TOUT}.blend'))
json.dump(report, open(os.path.join(N, 'work', f'uv_{TOUT}.json'), 'w'), indent=1)
r = report['body']
print('UVREP', json.dumps({k: r.get(k) for k in ('atlas', 'atlas_use', 'stretch_p90', 'fragments', 'charts_used',
                                                  'packer_used', 'fallbacks') if k in r})[:600])
print('UV', json.dumps({k: v for k, v in report.items() if k != 'body'}))
