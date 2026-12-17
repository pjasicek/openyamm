"""Clay renders of a skinned GLB at clip times (LOD0 body only; the flame shells and fx hidden unless 'flames').
Usage: run_creature_blender.sh ... render_clip.py -- <glb> <out_prefix> <clip:seconds:az[:el]> ... [flames]
Writes <out_prefix>_<clip>_<seconds>_<az>.png (500x700, orthographic, framed on the body)."""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
glb, out = args[0], args[1]
flames = 'flames' in args
shots = [a for a in args[2:] if a != 'flames']
os.makedirs(os.path.dirname(out), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
clay = bpy.data.materials.new('clay'); clay.use_nodes = True
bsdf = next(n for n in clay.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
bsdf.inputs['Base Color'].default_value = (0.62, 0.55, 0.5, 1)
body = None
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    if 'LOD' in o.name or o.name.startswith('Icosphere') or 'Shadow' in o.name:
        o.hide_render = True
        continue
    for i, m in enumerate(o.data.materials):
        if m and (m.name.startswith('Rob_') or 'Body' in m.name):
            o.data.materials[i] = clay; body = o
        elif not flames:
            pass
    if not flames:
        # hide flame/fx faces by deleting them from a copy of the mesh data
        me = o.data
        keep = [m and m.name == 'clay' for m in me.materials]
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep[f.material_index]], context='FACES')
        bm.to_mesh(me); bm.free()
sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE'
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.45, 0.47, 0.52, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.0; sun.rotation_euler = (math.radians(40), 0, math.radians(-25))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = float(os.environ.get('ORTHO', '2.9'))
sc.render.resolution_x = 500; sc.render.resolution_y = 700
sc.render.fps = 24
tracks = {}
if arm.animation_data:
    for t in arm.animation_data.nla_tracks:
        for s in t.strips:
            tracks[s.action.name.split('|')[0] if '|' in s.action.name else s.action.name] = s.action
    for t in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(t)
acts = {a.name: a for a in bpy.data.actions}
for shot in shots:
    parts = shot.split(':')
    clip, sec, az = parts[0], float(parts[1]), float(parts[2])
    el = float(parts[3]) if len(parts) > 3 else 5.0
    act = tracks.get(clip) or next(a for n, a in acts.items() if n.startswith(clip))
    arm.animation_data_create()
    arm.animation_data.action = act
    if hasattr(arm.animation_data, 'action_slot') and act.slots:
        arm.animation_data.action_slot = act.slots[0]
    f0 = act.frame_range[0]
    sc.frame_set(int(round(f0 + sec * 24)))
    bpy.context.view_layer.update()
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), -math.sin(e)))
    ctr = Vector(tuple(float(x) for x in os.environ.get('CTR', '0,0,1.35').split(',')))
    cam.location = ctr - d * 6; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}_{clip}_{sec:g}_{int(az)}.png'
    bpy.ops.render.render(write_still=True)
print('CLIPS', list(tracks) or list(acts))
