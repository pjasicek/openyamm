"""The Queen's egg sac as an actor (built like lane K7b's egg cluster and lane M's spawn pod): the intact sac
(export/hh_queen_eggsac.glb, LOD0) and the burst husk (export/hh_queen_eggsac_burst.glb, LOD0) as one skinned model with a three-bone rig, Root -> Pod and Root -> Husk, each
mesh 100 % on its bone (rigid), both bones' heads at the ground centre so uniform scale grows from the ground.
Clips (30 fps, uniform scale only): Standing 2.6 s and Walking (breathing 1.0-1.035), Fidget 1.2 s (shudder),
Hatch 2.4 s (for a behaviour perform{clip='Hatch'}: swell and shudder, the shells split at 0.70 s (husk in), a new
clutch swells back up from the base 1.4-2.4 s), Hit 0.5 s (flinch 0.93), Death 0.6 s (swell to 1.12, then the pod collapses as the husk grows in at 0.27-0.33 s),
Dead (husk only). The husk is collapsed (scale 0) in every clip but Death and Dead; tools/model_hide_collapsed_meshes.py
then hides the collapsed mesh node. Model in metres (binding scale 80 -> 150 units), front glTF +Z.
Writes work/hh_queen_eggsac_actor/hh_queen_eggsac_actor_raw.glb.
Usage: blender -b --factory-startup --python build_pod_actor.py"""
import math
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
work = os.path.join(PROJECT, 'work', 'hh_queen_eggsac_actor')
os.makedirs(work, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30


def load(path, bone):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    keep = next(o for o in new if o.type == 'MESH' and '_LOD' not in o.name)
    for o in new:
        if o is not keep:
            bpy.data.objects.remove(o, do_unlink=True)
    # Its static LOD mesh indices belonged to the source GLB. The skinned pod gets its own LODs.
    for key in ('openyamm_lods', 'openyamm_shadow_lods'):
        keep.data.pop(key, None)
    keep.parent = None
    keep.name = bone + 'Mesh'
    return keep


pod = load(os.path.join(PROJECT, 'export', 'hh_queen_eggsac.glb'), 'Pod')
husk = load(os.path.join(PROJECT, 'export', 'hh_queen_eggsac_burst.glb'), 'Husk')
arm_data = bpy.data.armatures.new('SacRig')
rig = bpy.data.objects.new('SacRig', arm_data)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
root = arm_data.edit_bones.new('Root')
root.head, root.tail = (0, 0, 0), (0, 0.3, 0)
for name in ('Pod', 'Husk'):
    b = arm_data.edit_bones.new(name)
    b.head, b.tail = (0, 0, 0), (0, 0, 0.5)
    b.parent = root
bpy.ops.object.mode_set(mode='OBJECT')
for mesh, bone in ((pod, 'Pod'), (husk, 'Husk')):
    group = mesh.vertex_groups.new(name=bone)
    group.add(list(range(len(mesh.data.vertices))), 1.0, 'REPLACE')
    mesh.parent = rig
    mod = mesh.modifiers.new('Armature', 'ARMATURE')
    mod.object = rig


def clip(name, frames, pod_keys, husk_keys):
    action = bpy.data.actions.new(name)
    rig.animation_data_create()
    rig.animation_data.action = action
    for bone, keys in (('Pod', pod_keys), ('Husk', husk_keys)):
        pb = rig.pose.bones[bone]
        for frame, value in keys:
            pb.scale = (value,) * 3
            pb.keyframe_insert('scale', frame=frame)
    root = rig.pose.bones['Root']
    root.scale = (1, 1, 1)
    root.keyframe_insert('scale', frame=0)
    root.keyframe_insert('scale', frame=frames)
    track = rig.animation_data.nla_tracks.new()
    track.name = name
    track.strips.new(name, 0, action)
    rig.animation_data.action = None


breath = [(f, 1.0 + 0.0175 * (1 - math.cos(2 * math.pi * f / 78))) for f in range(0, 79, 6)]
clip('Standing', 78, breath, [(0, 0.0), (78, 0.0)])
clip('Walking', 78, breath, [(0, 0.0), (78, 0.0)])
clip('Fidget', 36, [(0, 1.0), (6, 1.06), (12, 0.98), (18, 1.03), (26, 0.995), (36, 1.0)], [(0, 0.0), (36, 0.0)])
shudder = [(f, 1.0 + 0.05 * f / 18 + 0.02 * (-1) ** (f // 2)) for f in range(0, 19, 2)]
clip('Hatch', 72, [(0, 1.0)] + shudder[1:] + [(20, 1.10), (21, 0.0), (42, 0.0), (44, 0.22), (60, 0.9), (72, 1.0)],
     [(0, 0.0), (20, 0.0), (22, 1.04), (26, 0.98), (42, 1.0), (55, 0.0), (72, 0.0)])
clip('Hit', 15, [(0, 1.0), (4, 0.93), (9, 1.02), (15, 1.0)], [(0, 0.0), (15, 0.0)])
clip('Death', 18, [(0, 1.0), (7, 1.12), (8, 1.12), (10, 0.0), (18, 0.0)],
     [(0, 0.0), (8, 0.0), (10, 1.04), (13, 0.98), (18, 1.0)])
clip('Dead', 2, [(0, 0.0), (2, 0.0)], [(0, 1.0), (2, 1.0)])
for o in scene.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(work, 'hh_queen_eggsac_actor_raw.glb'), use_selection=True,
                          export_format='GLB', export_yup=True, export_skins=True, export_animations=True, export_extras=True,
                          export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_frame_step=1)
print('EGG_ACTOR', len(pod.data.polygons), len(husk.data.polygons))
