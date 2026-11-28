"""Unwrap the acid crawler's one shared texture set (TEXTURE_QUALITY_PASS.md section 0): the body (29 rigid pieces),
B's egg pods and C's six acid sacs folded into one 2K atlas (head, mandibles and throat sac denser). The attachments are
joined into the skinned mesh for the layout (own materials and groups) and separated again afterwards, so the atlas and
the one Meshy paint cover them; scripts/attachment_maps.py later resamples their own-UV maps from the atlas.
Saves work/uv.blend, work/uv_report.json, work/<attachment>_atlas_uv.npz (per-triangle atlas UVs, GLB face order) and
the static Meshy upload texturing/crawler_upload.glb (rest pose, body + attachments). Refuses to overwrite an upload."""
import bpy, os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, '..', 'claude_shared'))
import uv_atlas
MESH, RIG, UPLOAD = 'Crawler', 'Crawler_Rig', 'crawler_upload.glb'
ATT = {'Pods': 'Pods', 'Sacs_F': 'Sacs_F', 'Sacs_M': 'Sacs_M', 'Sacs_R': 'Sacs_R'}   # object -> vertex group
HEAD = ('Head', 'Mandible_L', 'Mandible_R', 'Sac', 'Socket_Mouth')
HEAD_FACTOR = 1.5
if os.path.exists(os.path.join(HERE, 'texturing', UPLOAD)):
    raise SystemExit(f'texturing/{UPLOAD} exists: a paint may belong to this layout')
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'base.blend'))
mesh = bpy.data.objects[MESH]; rig = bpy.data.objects[RIG]
rig.data.pose_position = 'REST'
nbody = len(mesh.data.polygons)
att_counts = []
for name, group in ATT.items():
    o = bpy.data.objects[name]
    g = o.vertex_groups.new(name=group); g.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    att_counts.append((name, len(o.data.polygons), o.data.materials[0].name))
for o in bpy.data.objects: o.select_set(o.name == MESH or o.name in ATT)
bpy.context.view_layer.objects.active = mesh
bpy.ops.object.join()
print('JOINED tris', len(mesh.data.polygons), 'body', nbody, 'attachments', att_counts)
report = uv_atlas.unwrap(mesh, head_groups=HEAD, head_factor=HEAD_FACTOR)
json.dump(report, open(os.path.join(HERE, 'work', 'uv_report.json'), 'w'), indent=1, default=str)
print('UV_REPORT', {k: report.get(k) for k in ('charts_used', 'packer_used', 'fallbacks', 'utilization', 'atlas')})
# static upload: everything at rest
os.makedirs(os.path.join(HERE, 'texturing'), exist_ok=True)
up = mesh.copy(); up.data = mesh.data.copy(); up.name = 'Upload'
bpy.context.scene.collection.objects.link(up)
up.modifiers.clear(); up.parent = None; up.matrix_world = mesh.matrix_world.copy()
up.data.materials.clear()
for o in bpy.data.objects: o.select_set(o == up)
bpy.context.view_layer.objects.active = up
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, 'texturing', UPLOAD), use_selection=True,
                          export_format='GLB', export_yup=True, export_skins=False, export_animations=False,
                          export_materials='NONE', export_attributes=False)
print('UPLOAD tris', len(up.data.polygons))
bpy.data.objects.remove(up)
# per-triangle atlas UVs of each attachment (faces keep their order through the join and the unwrap)
me = mesh.data; uvl = me.uv_layers.active.data
mats = [m.name for m in me.materials]
for name in ATT:
    mi = mats.index(dict((a[0], a[2]) for a in att_counts)[name])
    faces = [p for p in me.polygons if p.material_index == mi]
    tri_uv = np.array([[tuple(uvl[l].uv) for l in p.loop_indices] for p in faces], np.float64)
    np.savez(os.path.join(HERE, 'work', f'{name}_atlas_uv.npz'), tri_uv=tri_uv)
    print('ATT_UV', name, len(faces))
# separate the attachments again (by material)
for name in ATT:
    mi = mats.index(dict((a[0], a[2]) for a in att_counts)[name])
    for o in bpy.data.objects: o.select_set(o == mesh)
    bpy.context.view_layer.objects.active = mesh
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.object.mode_set(mode='OBJECT')
    for p in me.polygons:
        p.select = p.material_index == mi
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
    sep = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name not in (MESH,) and o.name not in ATT
               and o.name.startswith(MESH))
    sep.name = name
    sep.modifiers.clear(); sep.parent = None
    sep.vertex_groups.clear()
for o in (mesh,):
    used = {p.material_index for p in o.data.polygons}
    for i in reversed(range(len(o.data.materials))):
        if i not in used:
            o.data.materials.pop(index=i)
print('AFTER', MESH, len(mesh.data.polygons), [m.name for m in mesh.data.materials],
      [(n, len(bpy.data.objects[n].data.polygons)) for n in ATT])
assert len(mesh.data.polygons) == nbody
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'uv.blend'))
print('SAVED uv.blend')
