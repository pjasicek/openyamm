"""Blender (headless): a Mixamo FBX clip -> GLB (armature + its animation only, Y up), as a donor for
donor_attack.py. Prints the armature's bone names and the action. Args: -- <fbx> <out glb> <action name>"""
import os
import sys

import bpy

a = sys.argv[sys.argv.index('--') + 1:]
fbx, out, name = a[0], a[1], a[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.abspath(fbx), automatic_bone_orientation=False)
arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
for o in list(bpy.context.scene.objects):
    if o.type == 'MESH':
        bpy.data.objects.remove(o, do_unlink=True)
act = arm.animation_data.action
act.name = name
print('BONES', [b.name for b in arm.data.bones][:80])
print('ACTION', act.name, act.frame_range[:], bpy.context.scene.render.fps)
bpy.context.scene.frame_start, bpy.context.scene.frame_end = int(act.frame_range[0]), int(act.frame_range[1])
bpy.ops.export_scene.gltf(filepath=os.path.abspath(out), export_format='GLB', export_animations=True,
                          export_animation_mode='ACTIONS', export_force_sampling=True, export_skins=False,
                          export_yup=True)
print('WROTE', out)
