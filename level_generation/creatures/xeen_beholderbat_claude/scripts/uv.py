"""Unwrap the Beholder Bat (TEXTURE_QUALITY_PASS.md section 0): claude_shared/uv_atlas.unwrap with the 2026-11-12
defaults (PartUV charts, seam pass, sparrow). The big eyeball (group Eye) is the face: twice the density. Geometry is
final (build_model.py). Saves work/anim_base.blend (the UV master the clips are keyed on) and work/uv_report.json.
Refuses to overwrite a layout that a paint already belongs to (textures/beholderbat_basecolor.png)."""
import bpy, os, sys, json
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, '..', 'claude_shared'))
import uv_atlas
if os.path.exists(os.path.join(HERE, 'textures', 'beholderbat_basecolor.png')) and '--force' not in sys.argv:
    raise SystemExit('textures/beholderbat_basecolor.png exists: pass --force after deleting it')
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'rig_v1.blend'))
mesh = bpy.data.objects['Bat']; rig = bpy.data.objects['Bat_Rig']
rig.data.pose_position = 'REST'
for o in bpy.data.objects: o.select_set(False)
bpy.context.view_layer.objects.active = mesh; mesh.select_set(True)
report = uv_atlas.unwrap(mesh, head_groups=('Eye',), head_factor=2.0)
json.dump(report, open(os.path.join(HERE, 'work', 'uv_report.json'), 'w'), indent=1, default=str)
print('UV_REPORT', {k: report.get(k) for k in ('charts_used', 'packer_used', 'fallbacks', 'utilization', 'atlas')})
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'anim_base.blend'))
print('SAVED anim_base.blend')
