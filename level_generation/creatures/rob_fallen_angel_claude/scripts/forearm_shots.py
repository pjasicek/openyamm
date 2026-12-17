"""Forearm fix (rob_fix_fa, 2026-12-12): close shots of both forearms of GLBs with a humanoid rig, LOD0 only.
For each pose (rest, or <clip>@<seconds>) and each arm (R, L), orthographic views centred on the forearm (front,
front quarter from the arm's own side, outside, back), textured and/or clay (one grey material, no maps).
Eevee, grey sky, one sun. Output: <out>_<pose>_<arm>_<view>_<tex|clay>.png (900 x 900).
Usage: run_creature_blender.sh ... forearm_shots.py -- <glb> <out prefix> <pose> [<pose> ...]
       run_creature_blender.sh ... forearm_shots.py -- @<jobs file>   (one job per line: glb out pose...; several GLBs
       in one Blender run)
Env FA_MODES=tex,clay (default both), FA_VIEWS=front,quarter,side,back, FA_SCALE=0.5 (ortho width in m)."""
import math
import os
import re
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
modes = os.environ.get('FA_MODES', 'tex,clay').split(',')
scale = float(os.environ.get('FA_SCALE', '0.5'))
all_views = {'front': 0.0, 'quarter': 35.0, 'side': 90.0, 'back': 180.0}
views = [(v, all_views[v]) for v in os.environ.get('FA_VIEWS', 'front,quarter,side,back').split(',')]


def side_of(name):
    n = name.lower()
    if re.search(r'(^|[ _.])l([ _.]|$)|left', n):
        return 'L'
    if re.search(r'(^|[ _.])r([ _.]|$)|right', n):
        return 'R'
    return None


def find_bone(arm, side, kind):
    for b in sorted(arm.pose.bones, key=lambda b: len(b.name)):
        n = b.name.lower()
        if side_of(b.name) != side or 'twist' in n or 'socket' in n or n.endswith('_h'):
            continue
        if kind == 'forearm' and 'forearm' in n:
            return b
        if kind == 'hand' and re.search(r'hand$|hand[ _.]?(l|r|left|right)$', n) and 'sleeve' not in n:
            return b
    raise KeyError((side, kind, [b.name for b in arm.pose.bones]))


def shoot(glb, out, poses):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    for o in bpy.data.objects:
        if o.type == 'MESH' and ('LOD' in o.name or 'Shadow' in o.name or 'LOD' in o.data.name
                                 or 'Shadow' in o.data.name or o.name.startswith('Icosphere')):
            o.hide_render = True
    bodies = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]
    tex_mats = {o.name: [s.material for s in o.material_slots] for o in bodies}
    clay = bpy.data.materials.new('clay')
    clay.use_nodes = True
    bsdf = clay.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (0.62, 0.6, 0.58, 1)
    bsdf.inputs['Roughness'].default_value = 0.55
    sc = bpy.context.scene
    try:
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
    except TypeError:
        sc.render.engine = 'BLENDER_EEVEE'
    sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.45, 0.47, 0.52, 1)
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy = 2.5
    sun.rotation_euler = (math.radians(50), 0, math.radians(200))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = scale
    sc.render.resolution_x = sc.render.resolution_y = 900
    fps = sc.render.fps / sc.render.fps_base
    if 'head' in poses:          # rest-pose head close-ups (front, 3/4, profile), textured and clay
        poses = [p for p in poses if p != 'head']
        for b in arm.pose.bones:
            b.matrix_basis.identity()
        if arm.animation_data:
            arm.animation_data.action = None
        bpy.context.view_layer.update()
        hb = next(b for b in arm.pose.bones if re.search(r'(^|[_ ])head$', b.name.lower()))
        hc = arm.matrix_world @ (hb.head * 0.4 + hb.tail * 0.6)
        cam.data.ortho_scale = 0.32
        for vname, az in (('front', 0.0), ('quarter', 40.0), ('profile', 90.0)):
            a = math.radians(az)
            d = Vector((-math.sin(a), math.cos(a), -0.05))
            d.normalize()
            cam.location = hc - d * 3
            cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
            for mode in ('tex', 'clay'):
                for o in bodies:
                    for i, s in enumerate(o.material_slots):
                        s.material = clay if mode == 'clay' else tex_mats[o.name][i]
                sc.render.filepath = f'{out}_head_{vname}_{mode}.png'
                bpy.ops.render.render(write_still=True)
        cam.data.ortho_scale = scale
    for pose in poses:
        if arm.animation_data is None:
            arm.animation_data_create()
        for t in arm.animation_data.nla_tracks:
            t.mute = True
        if pose == 'rest':
            arm.animation_data.action = None
            for b in arm.pose.bones:
                b.matrix_basis.identity()
            sc.frame_set(0)
        else:
            clip, sec = pose.split('@')
            act = next((a for a in bpy.data.actions if a.name == clip or a.name.startswith(clip + '_')
                        or a.name.startswith(clip + '.')), None)
            assert act is not None, (clip, [a.name for a in bpy.data.actions])
            arm.animation_data.action = act
            f = act.frame_range[0] + float(sec) * fps
            sc.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
        bpy.context.view_layer.update()
        for side in ('R', 'L'):
            e = arm.matrix_world @ find_bone(arm, side, 'forearm').head
            h = arm.matrix_world @ find_bone(arm, side, 'hand').head
            ctr = e * 0.55 + h * 0.45
            sign = 1.0 if ctr.x > 0 else -1.0   # look at the arm from its own side of the body
            for vname, az in views:
                a = math.radians(az) * sign
                # the creature faces -Y in Blender; az 0 looks at its front, az 90 from that arm's side
                d = Vector((-math.sin(a), math.cos(a), -0.12))
                d.normalize()
                cam.location = ctr - d * 3
                cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
                for mode in modes:
                    for o in bodies:
                        for i, s in enumerate(o.material_slots):
                            s.material = clay if mode == 'clay' else tex_mats[o.name][i]
                    sc.render.filepath = f'{out}_{pose.replace("@", "_")}_{side}_{vname}_{mode}.png'
                    bpy.ops.render.render(write_still=True)
    print('RENDERED', out, flush=True)


if args[0].startswith('@'):
    jobs = [line.split() for line in open(args[0][1:]) if line.strip()]
else:
    jobs = [args]
for job in jobs:
    try:
        shoot(job[0], job[1], job[2:])
    except Exception as exc:  # one bad model must not stop the batch
        print('FAILED', job[0], repr(exc)[:300], flush=True)
