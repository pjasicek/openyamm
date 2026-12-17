"""Export n/work/anim_<tag>.blend (rig, mesh, every clip) to n/work/anim_<tag>.glb, no materials (motion checks).
Args: <tag>"""
import bpy, os, sys

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if a != '--']
TAG = argv[0]
bpy.ops.wm.open_mainfile(filepath=os.path.join(N, 'work', f'anim_{TAG}.blend'))
rig = bpy.data.objects['Spider_Rig']; mesh = bpy.data.objects['Spider']
for o in bpy.data.objects:
    o.select_set(o in (mesh, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=os.path.join(N, 'work', f'anim_{TAG}.glb'), use_selection=True, export_format='GLB',
                          export_yup=True, export_animations=True, export_animation_mode='ACTIONS',
                          export_force_sampling=True, export_frame_step=1, export_skins=True,
                          export_all_influences=False, export_materials='NONE', export_attributes=False,
                          export_morph=False, export_reset_pose_bones=True, export_anim_slide_to_zero=True)
print('EXPORTED', f'anim_{TAG}.glb', sorted(a.name for a in bpy.data.actions))
