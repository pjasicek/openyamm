"""Bear UVs: claude_shared/uv_atlas.py defaults (PartUV charts, seam pass, sparrow) on the whole mesh, one 2K set, the
head (Head-weighted: skull, muzzle, ears, eyes, nose) at 2x texel density. Writes the Meshy upload (rest pose, no
skin), a check GLB with a placeholder texture for texture_quality.py, the UV'd blend and the report.
Never re-run after an upload went to Meshy (the packing differs per run).

    uv_bear.py -- <anim.blend> <tag>
"""
import bpy
import bmesh
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'claude_shared'))
import uv_atlas  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index('--') + 1:]
SRC, TAG = argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=SRC)
mesh = bpy.data.objects['Bear']
rig = bpy.data.objects['Bear_Rig']
if rig.animation_data:
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
me = mesh.data
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.to_mesh(me)
bm.free()
me.update()
n = len(me.polygons)
nv = len(me.vertices)
for ln in [u.name for u in me.uv_layers]:
    me.uv_layers.remove(me.uv_layers[ln])
me.uv_layers.new(name='UVMap')
report = {'faces': n, 'vertices_before': nv}
# weld first (unwrap's own weld is then a no-op), so vertex indices stay fixed while the part labels stand in
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.to_mesh(me)
bm.free()
me.update()
assert len(me.polygons) == n, ('face count changed by the weld', n, len(me.polygons))
nv2 = len(me.vertices)
# PartUV takes its part tree from the vertex groups: the smoothed head/neck blend put the face, neck and chest in one
# chart (head share 0.09), so the head factor never applied. Stand-in groups for the unwrap: one-hot dominant bone,
# the head cut at y -0.33 (in front of the ears; the separate pieces stay head).
names = [g.name for g in mesh.vertex_groups]
saved = [[(names[g.group], g.weight) for g in v.groups] for v in me.vertices]
dom = [max(s, key=lambda t: t[1])[0] for s in saved]
for i, v in enumerate(me.vertices):
    if dom[i] == 'Head' and v.co.y > -0.33 and not any(w > 0.99 for nm, w in saved[i] if nm == 'Head'):
        dom[i] = 'Neck1'
    elif dom[i] == 'Neck1' and v.co.y <= -0.33:
        dom[i] = 'Head'
mesh.vertex_groups.clear()
for nm in names:
    g = mesh.vertex_groups.new(name=nm)
    idx = [i for i, d in enumerate(dom) if d == nm]
    if idx:
        g.add(idx, 1.0, 'REPLACE')
report['head_label_vertices'] = sum(d == 'Head' for d in dom)
report['body'] = uv_atlas.unwrap(mesh, head_groups=('Head',), head_factor=2.0)
me = mesh.data
assert len(me.polygons) == n and len(me.vertices) == nv2, ('topology changed by the unwrap', n, len(me.polygons))
mesh.vertex_groups.clear()
for nm in names:
    mesh.vertex_groups.new(name=nm)
for i, s in enumerate(saved):
    for nm, w in s:
        mesh.vertex_groups[nm].add([i], w, 'REPLACE')
report['vertices_after'] = len(me.vertices)
me.uv_layers.active = me.uv_layers['UVMap']
me.uv_layers['UVMap'].active_render = True


def export_copy(path, image=None):
    d = mesh.copy()
    d.data = me.copy()
    d.modifiers.clear()
    d.parent = None
    d.matrix_world = mesh.matrix_world
    bpy.context.scene.collection.objects.link(d)
    d.vertex_groups.clear()
    d.data.materials.clear()
    if image is not None:
        mat = bpy.data.materials.new('check')
        mat.use_nodes = True
        tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image = image
        mat.node_tree.links.new(tex.outputs['Color'], mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
        d.data.materials.append(mat)
    for o in bpy.data.objects:
        o.select_set(o == d)
    bpy.context.view_layer.objects.active = d
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_yup=True,
                              export_skins=False, export_animations=False,
                              export_materials='EXPORT' if image is not None else 'NONE', export_attributes=False)
    bpy.data.objects.remove(d)


export_copy(os.path.join(HERE, 'texturing', f'upload_{TAG}.glb'))
img = bpy.data.images.new('check', 2048, 2048)
img.generated_type = 'UV_GRID'
img.file_format = 'PNG'
img.filepath_raw = os.path.join(HERE, 'work', 'uv_check_grid.png')
img.save()
export_copy(os.path.join(HERE, 'work', f'uv_check_{TAG}.glb'), img)
rig.animation_data.action = bpy.data.actions.get('Standing')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', f'uv_{TAG}.blend'))
json.dump(report, open(os.path.join(HERE, 'work', f'uv_{TAG}.json'), 'w'), indent=1, default=str)
r = report['body']
print('UVREP', json.dumps({k: r.get(k) for k in ('atlas', 'atlas_use', 'stretch_p90', 'fragments', 'charts_used',
                                                  'packer_used', 'fallbacks') if k in r}, default=str)[:800])
print('UV', report['faces'], report['vertices_before'], report['vertices_after'])
