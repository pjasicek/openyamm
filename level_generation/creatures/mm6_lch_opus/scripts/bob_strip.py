"""bob_strip.py (Blender) -- <glb> <out stem> [clip=Walking] [scale=1]: LOD0 at 8 points of the loop, from the front and from the side, on one ground line, one camera for all: <stem>_front.png, <stem>_side.png and
the head's heights in <stem>.json. bob_sheet.py puts several models under one another."""
import bpy, json, math, os, sys; from mathutils import Vector; import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; glb, out = a[:2]; clip = a[2] if len(a) > 2 else 'Walking'; k = float(a[3]) if len(a) > 3 else 1.; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; bpy.ops.import_scene.gltf(filepath=glb)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and any(x in o.name for x in ('LOD', 'Shadow', 'Icosphere')): bpy.data.objects.remove(o)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); arm.animation_data_create(); [t.__setattr__('mute', True) for t in arm.animation_data.nla_tracks]; act = next(x for x in bpy.data.actions if x.name == clip or x.name.startswith(clip + '_')); arm.animation_data.action = act
if hasattr(arm.animation_data, 'action_slot') and act.slots: arm.animation_data.action_slot = act.slots[0]
for m in bpy.data.materials: m.use_backface_culling = True
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 16; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.55, .6, .7, 1); bg.inputs[1].default_value = .7; sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 2.6; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; W, H = 260, 420; sc.render.resolution_x, sc.render.resolution_y = W, H; cam.data.ortho_scale = 2.15 / k; f0, f1 = act.frame_range; res = {}
for name, az in (('front', 0), ('side', 90)):
    row = []; z = math.radians(az); d = Vector((math.sin(z), -math.cos(z), 0)); cam.location = Vector((0, 0, .98 / k)) + d * 6; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sun.rotation_euler = (-Vector((math.sin(z - .7), -math.cos(z - .7), 1.1))).to_track_quat('-Z', 'Y').to_euler(); hs = []
    for i in range(8):
        f = f0 + (f1 - f0) * i / 8; sc.frame_set(int(f), subframe=f - int(f)); h = arm.matrix_world @ arm.pose.bones['B_Head'].head; hs.append([h.x * k, h.y * k, h.z * k]); sc.render.filepath = f'{out}.tmp.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(x); row.append(x.reshape(H, W, 4)); bpy.data.images.remove(im)
    A = np.concatenate(row, 1); A[..., 3] = 1; im = bpy.data.images.new(name, A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = f'{out}_{name}.png'; im.file_format = 'PNG'; im.save(); res[name] = hs
os.unlink(f'{out}.tmp.png'); json.dump(dict(head=res['front'], per_m=H / 2.15, centre=.98, size=[W, H]), open(out + '.json', 'w')); print('STRIP', out)
