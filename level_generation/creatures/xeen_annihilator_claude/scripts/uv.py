"""Unwrap the reduced Annihilator (TEXTURE_QUALITY_PASS.md section 0): claude_shared/uv_atlas.unwrap with the 2026-11-12
defaults (PartUV charts, seam pass, sparrow), cut_closed (separate closed hard-surface parts), the torso (chest, hood,
pauldrons: what the party faces) 1.25x denser. Saves work/anim_base.blend (the UV master the clips are keyed on),
work/uv_report.json and the static Meshy upload texturing/annihilator_upload.glb (rest pose). Refuses to overwrite an existing upload."""
import bpy, os, sys, json
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, '..', 'claude_shared'))
import uv_atlas
if os.path.exists(os.path.join(HERE, 'texturing', 'annihilator_upload.glb')):
    raise SystemExit('texturing/annihilator_upload.glb exists: a paint may belong to this layout')
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'rig_v1.blend'))
mesh = bpy.data.objects['Annihilator']; rig = bpy.data.objects['Annihilator_Rig']
rig.data.pose_position = 'REST'
for o in bpy.data.objects: o.select_set(False)
bpy.context.view_layer.objects.active = mesh; mesh.select_set(True)
print('TRIS', len(mesh.data.polygons))
report = uv_atlas.unwrap(mesh, head_groups=('Torso',), head_factor=1.25, cut_closed=True)
json.dump(report, open(os.path.join(HERE, 'work', 'uv_report.json'), 'w'), indent=1, default=str)
print('UV_REPORT', {k: report.get(k) for k in ('charts_used', 'packer_used', 'fallbacks', 'utilization', 'atlas', 'use')})
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'anim_base.blend'))
os.makedirs(os.path.join(HERE, 'texturing'), exist_ok=True)
up = mesh.copy(); up.data = mesh.data.copy(); up.name = 'AnnihilatorUpload'
bpy.context.scene.collection.objects.link(up)
up.modifiers.clear(); up.parent = None; up.matrix_world = mesh.matrix_world.copy()
up.data.materials.clear()
for o in bpy.data.objects: o.select_set(o == up)
bpy.context.view_layer.objects.active = up
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, 'texturing', 'annihilator_upload.glb'), use_selection=True,
                          export_format='GLB', export_yup=True, export_skins=False, export_animations=False,
                          export_materials='NONE', export_attributes=False)
print('UPLOAD tris', len(up.data.polygons))
