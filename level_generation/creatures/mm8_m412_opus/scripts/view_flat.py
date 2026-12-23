"""Textured review render of a GLB's LOD0 in rest or a clip pose: view.py <glb> <out.png> <tier 0-2> spec ... ; spec = clip:time:azimuth:elevation:x,y,z:size (Blender metres)."""
import bpy, sys, math, json, struct
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; glb, out, tier = a[0], a[1], int(a[2]); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=glb); sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name != 'Pirate': bpy.data.objects.remove(o)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); body = bpy.data.objects['Pirate']
for i, s in enumerate(body.material_slots):                # the tier colours the way the engine's shader ramps them
    nt = s.material.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); f = P / f"work/maps/tier_{'m412_head' if 'Head' in s.material.name else 'm412'}_{'pirate_' + 'abc'[tier]}.png"; im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(str(f)); nt.links.new(im.outputs[0], b.inputs['Base Color'])
    for l in list(nt.links):
        if l.to_socket == b.inputs['Metallic']: nt.links.remove(l)
    b.inputs['Metallic'].default_value = 0; nt.links.new(im.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1; b.inputs['Base Color'].default_value = (0, 0, 0, 1); [nt.links.remove(l) for l in list(nt.links) if l.to_socket == b.inputs['Base Color']]; b.inputs['Specular IOR Level'].default_value = .3
bpy.ops.import_scene.gltf(filepath=str(P.parents[2] / 'assets_source/worlds/mm8/models/mm8_m412_cutlass.glb')); cut = next(o for o in bpy.context.selected_objects if o.type == 'MESH' and 'LOD' not in o.name and 'Shadow' not in o.name)
for o in list(bpy.context.selected_objects):
    if o.type == 'MESH' and o is not cut: bpy.data.objects.remove(o)
cv = np.array([(cut.matrix_world @ v.co)[:] for v in cut.data.vertices]) @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]) @ np.eye(3); cut.parent = None; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); sw = [str(x) for x in g['names']].index('Sword'); cv = np.array([v.co[:] for v in cut.data.vertices]) if np.ptp(cv[:, 1]) < np.ptp(cv[:, 2]) and np.ptp(np.array([v.co[:] for v in cut.data.vertices])[:, 1]) > .5 else cv
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .6, .7, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55; sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 2.6; sun.data.angle = .1; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; S = 640; sc.render.resolution_x = sc.render.resolution_y = S; ims = []
sc.render.fps = 30; arm.animation_data_create()
for spec in a[3:]:
    clip, t, az, el, at, size = spec.split(':'); act = next(x for x in bpy.data.actions if x.name == clip or x.name.startswith(clip + '_')); arm.animation_data.action = act
    if hasattr(arm.animation_data, 'action_slot') and act.slots: arm.animation_data.action_slot = act.slots[0]
    f = round(float(t) * 30); sc.frame_set(int(act.frame_range[0]) + f); f = min(f, len(c[clip + '|R']) - 1); R, p = c[clip + '|R'][f, sw], c[clip + '|p'][f, sw]; cut.matrix_world.identity(); cut.location = (0, 0, 0); cut.rotation_mode = 'QUATERNION'; cut.rotation_quaternion = (1, 0, 0, 0); cut.scale = (1, 1, 1); cut.data.vertices.foreach_set('co', (cv @ R.T + p).ravel().astype('f4')); cut.data.update()
    e, z = math.radians(float(el)), math.radians(float(az)); d = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); at = Vector([float(x) for x in at.split(',')]); cam.location = at + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = float(size)
    sd = Vector((math.sin(z - .7), -math.cos(z - .7), 1.1)); sun.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out + '.tmp.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(S * S * 4, 'f4'); im.pixels.foreach_get(x); ims.append(x.reshape(S, S, 4)); bpy.data.images.remove(im)
n = 4; rows = [np.concatenate((ims[i:i + n] + [np.zeros((S, S, 4), 'f4') + .1] * n)[:n], 1) for i in range(0, len(ims), n)]; A = np.concatenate(rows[::-1], 0); im = bpy.data.images.new('o', A.shape[1], A.shape[0]); A[..., 3] = 1; im.pixels.foreach_set(A.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); print('VIEW', out)
