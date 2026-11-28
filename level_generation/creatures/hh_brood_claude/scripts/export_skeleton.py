"""Export the Brood's rig, body and clips (30 fps, sockets kept as non-deforming bones) to work/skeleton.glb and bake
short-range body AO to textures/body_ao.png. Usage: blender -b --factory-startup --python export_skeleton.py"""
import os, sys, runpy, bpy
from mathutils import Matrix
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(P, 'work', 'anim.blend'))
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; scene = bpy.context.scene
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis = Matrix.Identity(4)
scene.render.fps = 30; scene.render.fps_base = 1
body.name = 'BroodBody'  # the root bone is called Body: give the mesh node its own name
for o in bpy.context.scene.objects: o.select_set(o in (rig, body))
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=os.path.join(P, 'work', 'skeleton.glb'), use_selection=True, export_format='GLB',
                          export_yup=True, export_animations=True, export_animation_mode='ACTIONS',
                          export_force_sampling=True, export_frame_step=1, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_materials='NONE', export_morph=False,
                          export_reset_pose_bones=True, export_anim_slide_to_zero=True, export_def_bones=False)
if '--no-ao' not in sys.argv:
    bake = os.path.join(P, '..', 'claude_shared', 'bake_creature_ao.py')
    sys.argv = [bake, '--', 'BroodBody', os.path.join(P, 'textures', 'body_ao.png'), '.04', '2048']
    runpy.run_path(bake, run_name='__main__')
print('EXPORT_DONE')
