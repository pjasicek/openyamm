"""Wrist close-ups of the runtime GLB: blender -b --factory-startup -P lead_wrist_shots.py -- <glb> <out dir>"""
import bpy, sys, math
from mathutils import Vector
glb, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb)
sc = bpy.context.scene; fps = sc.render.fps
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); arm.animation_data_create()
for t in arm.animation_data.nla_tracks: t.mute = True
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name != 'FighterChain' and not o.name.startswith('FighterChain.'): o.hide_render = True
ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'
sc.render.resolution_x = sc.render.resolution_y = 520
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 70; cam.data.clip_start = .01
fwd = Vector((0, -1, 0))
for clip, hand, times in (('Attack', 'B_R_Hand', (.80, .95, 1.10)), ('Hit', 'B_L_Hand', (.17,))):
    act = next(a for a in bpy.data.actions if a.name.split('_')[0] == clip or a.name == clip)
    arm.animation_data.action = act
    if act.slots: arm.animation_data.action_slot = act.slots[0]
    for t in times:
        f = t * fps; sc.frame_set(int(f), subframe=f - int(f)); p = arm.matrix_world @ arm.pose.bones[hand].head
        side = -1 if '_R_' in hand else 1
        for v, d in (('front', Vector((0, -1, .1))), ('turn', Vector((side * .8, -.7, .2))), ('side', Vector((side, 0, .1)))):
            cam.location = p + d.normalized() * 1.1; cam.rotation_euler = (p - cam.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = f'{out}/wrist_{clip}_{int(t*100):03d}_{v}.png'; bpy.ops.render.render(write_still=True)
