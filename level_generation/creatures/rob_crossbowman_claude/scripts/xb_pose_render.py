"""Crossbowman (lane L6b): textured renders of a review GLB (xb_viewer.py) at clip times, for reading poses, hands and
props before the viewer shots. Each spec is clip:time:view with view one of
  front, back, left, right, quarter (whole figure, orthographic, framed on the posed body),
  rhand, lhand (close-ups on the posed hand joint, 0.32 m wide, from the palm's side: the camera at the hand's position
  pushed away from the body centre), head (0.45 m on B_Head, from the front).
  R_back, R_palm, R_distal, R_radial, R_front (and L_...): 0.24 m close-ups in the hand's own frame (from the
  back of the hand, the palm, the fingertips, the thumb side; front = from the model's front).
  C|tx,ty,tz|dx,dy,dz|scale|label: an explicit orthographic camera (Blender coordinates), written as <label>.
Usage: run_creature_blender.sh --token T rob_crossbowman_claude/scripts/xb_pose_render.py -- <glb> <out prefix> <size>
       <spec> [...]   -> <out prefix>_<clip>_<time>_<view>.png"""
import math
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
glb, out, size, specs = args[0], args[1], int(args[2]), args[3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
sc = bpy.context.scene
arm = next(o for o in sc.objects if o.type == 'ARMATURE')
for o in sc.objects:
    if o.type == 'MESH' and ('LOD' in o.name or 'Shadow' in o.name or 'LOD' in o.data.name or 'Shadow' in o.data.name):
        o.hide_render = True
body = [o for o in sc.objects if o.type == 'MESH' and not o.hide_render]
sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [
    e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
sc.world = bpy.data.worlds.new('w')
sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.42, 0.44, 0.48, 1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sc.collection.objects.link(sun)
sun.data.energy = 2.5
sun.rotation_euler = (math.radians(45), 0, math.radians(200))
sc.render.resolution_x = sc.render.resolution_y = size
sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = 'ORTHO'
fps = sc.render.fps / sc.render.fps_base
acts = {a.name.split('|')[-1]: a for a in bpy.data.actions}
print('ACTIONS', sorted(acts))
for spec in specs:
    clip, t, view = spec.split(':')
    act = acts.get(clip) or next(a for n, a in acts.items() if n.startswith(clip))
    arm.animation_data.action = act
    if getattr(act, 'slots', None) is not None and len(act.slots):
        arm.animation_data.action_slot = act.slots[0]
    f = float(t) * fps
    sc.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in body:
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        pts += [o.matrix_world @ me.vertices[i].co for i in range(0, len(me.vertices), 7)]
        e.to_mesh_clear()
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    centre = (lo + hi) / 2
    dirs = {'front': Vector((0, 1, -0.05)), 'back': Vector((0, -1, -0.05)), 'left': Vector((-1, 0, -0.05)),
            'right': Vector((1, 0, -0.05)), 'quarter': Vector((-0.7, 0.7, -0.15))}
    if view.startswith('C|'):
        # explicit camera (xb_tiller_views.py): C|target x,y,z|direction x,y,z|ortho scale|label, Blender coordinates
        _, tv, dv, sv, label = view.split('|')
        target = Vector(tuple(float(x) for x in tv.split(',')))
        d = Vector(tuple(float(x) for x in dv.split(','))).normalized()
        cam.data.ortho_scale = float(sv)
        view = label
        # a slab 8 cm in front of the target to 10 cm behind it: no prod, body or other hand in the way
        cam.data.clip_start, cam.data.clip_end = 4.0 - 0.08, 4.0 + 0.10
    elif view[:2] in ('R_', 'L_'):
        # hand-frame close-ups: wrist = hand bone head, kn = finger root heads' centroid, h = wrist -> kn,
        # a = little root -> index root (made orthogonal to h), n = the palm normal (handedness by side)
        side, kind = view.split('_', 1)
        pbn = arm.pose.bones
        W = lambda b: arm.matrix_world @ pbn[b].head
        wrist = W(f'B_{side}_Hand')
        roots = [f'B_{side}_Finger{k}' for k in '1234']
        kn = sum((W(b) for b in roots), Vector()) / 4
        h = (kn - wrist).normalized()
        a = W(roots[0]) - W(roots[3])
        a = (a - h * a.dot(h)).normalized()
        n = h.cross(a) * (1 if side == 'R' else -1)
        target = (wrist + kn) / 2 + n * 0.02
        d = {'back': n, 'palm': -n, 'distal': -h, 'radial': -a, 'front': Vector((0, 1, -0.1)).normalized()}[kind]
        cam.data.ortho_scale = 0.24
    elif view in dirs:
        d = dirs[view].normalized()
        target = centre
        cam.data.ortho_scale = max(hi.z - lo.z, hi.x - lo.x, hi.y - lo.y) * 1.08
    else:
        bone = {'rhand': 'B_R_Hand', 'lhand': 'B_L_Hand', 'head': 'B_Head'}[view.rstrip('2')]
        pb = arm.pose.bones[bone]
        target = arm.matrix_world @ ((pb.head + pb.tail) / 2 if view.startswith('head') else pb.tail)
        if view.startswith('head'):
            d = Vector((0, 1, -0.05)).normalized()
            cam.data.ortho_scale = 0.45
        else:
            away = (target - Vector((centre.x, centre.y, target.z)))
            away.z = 0
            d = (-away.normalized() + Vector((0, 0.35, -0.25)))
            if view.endswith('2'):
                d = Vector((0, 1, -0.3))
            d = d.normalized()
            cam.data.ortho_scale = 0.32
    if not spec.split(':')[2].startswith('C|'):
        cam.data.clip_start, cam.data.clip_end = 0.1, 100.0
    cam.location = target - d * 4.0
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}_{clip}_{float(t):.3f}_{view}.png'
    bpy.ops.render.render(write_still=True)
print('POSES DONE', len(specs))
