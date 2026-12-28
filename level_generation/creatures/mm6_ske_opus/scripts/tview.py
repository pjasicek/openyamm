"""Textured review render of work/film/body_All.glb (body and cutlass, frozen paint): tview.py <out.png> <tiers, e.g. abc> spec ... ; spec = clip:frame:azimuth:elevation:x,y,z:size (metres, he faces -y; 0 = front).
One row per tier. Colours from work/maps/tier_<set>_<a|b|c>.png (tiermap.py), eyes glow as in ramps.json. PX = pixels per picture (640). EYE=1: from the victim's eyes, 1.6 m high, 1.3 m in front (az, el, at, size are ignored)."""
import bpy, sys, math, os, json
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; out, tiers, specs = a[0], a[1], a[2:]; M = P / 'work/maps'; eyes = json.loads((M / 'ramps.json').read_text())['eyes']; dark = os.environ.get('DARK')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; bpy.ops.import_scene.gltf(filepath=str(P / 'work/film/body_All.glb'))
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); TX = []
if os.environ.get('DEC'):      # DEC=<share of triangles kept>: rough far level, only to see what the bones look like with fewer triangles
    for o in [x for x in bpy.data.objects if x.type == 'MESH']:
        bpy.context.view_layer.objects.active = o; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = float(os.environ['DEC']); bpy.ops.object.modifier_move_to_index(modifier='d', index=0); n0 = len(o.data.polygons); bpy.ops.object.modifier_apply(modifier='d'); print('VIEW triangles', o.name, n0, len(o.data.polygons))
for m in bpy.data.materials:
    if not m.use_nodes: continue
    t = m.node_tree; b = next((n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b: continue
    im = next((l.from_node for l in t.links if l.to_socket == b.inputs['Base Color']), None); stem = 'ske_head' if 'Head' in m.name else 'ske_sword' if 'Sword' in m.name else 'ske'
    im = t.nodes.new('ShaderNodeTexImage'); t.links.new(im.outputs[0], b.inputs['Base Color']); TX.append((im, stem, b)); m.use_backface_culling = True
    o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); src = o.inputs[0].links[0].from_socket; tr = t.nodes.new('ShaderNodeBsdfTransparent'); ge = t.nodes.new('ShaderNodeNewGeometry'); mx = t.nodes.new('ShaderNodeMixShader'); t.links.new(ge.outputs['Backfacing'], mx.inputs[0]); t.links.new(src, mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0])
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 24; sc.render.threads_mode = 'FIXED'; sc.render.threads = 4; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.55, .6, .7, 1); bg.inputs[1].default_value = .06 if dark else .55; sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = .5 if dark else 2.6; sun.data.angle = .1; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; S = int(os.environ.get('PX', 640)); sc.render.resolution_x = sc.render.resolution_y = S; rows = []; arm.animation_data_create()
for T in tiers:
    for im, stem, b in TX:
        im.image = bpy.data.images.load(str(M / f'tier_{stem}_{T}.png'), check_existing=True)
        if stem == 'ske_head': b.inputs['Emission Strength'].default_value = 2.0 * eyes['ske_' + T][0]
    row = []
    for spec in specs:
        clip, f, az, el, at, size = spec.split(':'); act = next(x for x in bpy.data.actions if x.name == clip or x.name.startswith(clip + '_')); arm.animation_data.action = act
        if hasattr(arm.animation_data, 'action_slot') and act.slots: arm.animation_data.action_slot = act.slots[0]
        sc.frame_set(round(act.frame_range[0]) + int(f)); e, z = math.radians(float(el)), math.radians(float(az)); d = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e)))
        if at[0].isalpha(): n, *q = at.replace('~', ':').split('+'); at = (arm.matrix_world @ arm.pose.bones[n].head) + Vector([float(x) for x in q[0].split(',')]) if q else arm.matrix_world @ arm.pose.bones[n].head
        else: at = Vector([float(x) for x in at.split(',')])
        cam.location = at + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = float(size); (setattr(cam.data, 'type', 'PERSP'), setattr(cam.data, 'angle', math.radians(80)), setattr(cam, 'location', Vector((0, -1.3, 1.6))), setattr(cam, 'rotation_euler', Vector((0, 1.3, -.45)).to_track_quat('-Z', 'Y').to_euler())) if os.environ.get('EYE') else None; sd = Vector((math.sin(z - .7), -math.cos(z - .7), 1.1)); sun.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out + '.tmp.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(S * S * 4, 'f4'); im.pixels.foreach_get(x); row.append(x.reshape(S, S, 4)); bpy.data.images.remove(im)
    rows.append(np.concatenate(row, 1))
A = np.concatenate(rows[::-1], 0); A[..., 3] = 1; im = bpy.data.images.new('o', A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); print('VIEW', out); Path(out + '.tmp.png').unlink()
