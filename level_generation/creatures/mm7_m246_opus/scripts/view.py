"""Textured views of the final GLB with the sword: view.py <glb> <out.png> [res=640] [cols=4] spec ...; spec = tier:clip:seconds:azimuth:elevation:x,y,z:size (project metres)."""
import bpy, sys, math; from pathlib import Path; import numpy as np; from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; kw = dict(x.split('=') for x in a[2:] if '=' in x); specs = [x for x in a[2:] if '=' not in x]; KS = 92.8 / 110; S = int(kw.get('res', 640)); n = int(kw.get('cols', 4))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; bpy.ops.import_scene.gltf(filepath=a[0]); body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name == 'M246'); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
bpy.ops.import_scene.gltf(filepath=a[0].replace('.glb', '_sword.glb')); sw = next(o for o in bpy.context.selected_objects if o.type == 'MESH' and 'LOD' not in o.name)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o not in (body, sw): bpy.data.objects.remove(o)
imgs = [bpy.data.images.load(str(P / f'work/maps/tier_{v}.png')) for v in 'abc']; slot = []
for o in (body, sw):
    for s in o.material_slots:
        nt = s.material.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); s.material.use_backface_culling = True
        for l in list(nt.links):
            if l.to_socket == b.inputs['Metallic']: nt.links.remove(l)
        b.inputs['Metallic'].default_value = 0; b.inputs['Specular IOR Level'].default_value = .35
        if o is body and 'Head' not in s.material.name: t = nt.nodes.new('ShaderNodeTexImage'); nt.links.new(t.outputs[0], b.inputs['Base Color']); slot.append(t)
g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); J = [str(x) for x in g['names']].index('Sword'); cv = g['sv'] * KS; sw.parent = None; q = np.array([v.co[:] for v in sw.data.vertices]); q = np.array([(sw.matrix_world @ v.co)[:] for v in sw.data.vertices]) @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float).T;      # back to the node's axes, as the game attaches it
assert abs(np.ptp(q, 0) - np.ptp(cv, 0)).max() < 1e-3, (np.ptp(q, 0), np.ptp(cv, 0))
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .6, .7, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6; sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 2.8; sun.data.angle = .1; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; sc.render.resolution_x = sc.render.resolution_y = S; ims = []; arm.animation_data_create()
for spec in specs:
    tier, clip, t, az, el, at, size = spec.split(':')
    for s in slot: s.image = imgs['abc'.index(tier)]
    act = next(x for x in bpy.data.actions if x.name == clip or x.name.startswith(clip + '_')); arm.animation_data.action = act
    if act.slots: arm.animation_data.action_slot = act.slots[0]
    f = min(round(float(t) * 30), len(c[clip + '|R']) - 1); sc.frame_set(int(act.frame_range[0]) + f); R, p = c[clip + '|R'][f, J], c[clip + '|p'][f, J] * KS; sw.matrix_world.identity(); sw.data.vertices.foreach_set('co', (q @ R.T + p).ravel().astype('f4')); sw.data.update()
    e, z = math.radians(float(el)), math.radians(float(az)); d = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); at = Vector([float(x) * KS for x in at.split(',')]); cam.location = at + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = float(size) * KS
    sd = Vector((math.sin(z - .7), -math.cos(z - .7), 1.1)); sun.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = a[1] + '.tmp.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(S * S * 4, 'f4'); im.pixels.foreach_get(x); ims.append(x.reshape(S, S, 4)); bpy.data.images.remove(im)
rows = [np.concatenate((ims[i:i + n] + [np.zeros((S, S, 4), 'f4') + .1] * n)[:n], 1) for i in range(0, len(ims), n)]; A = np.concatenate(rows[::-1], 0); im = bpy.data.images.new('o', A.shape[1], A.shape[0]); A[..., 3] = 1; im.pixels.foreach_set(A.ravel()); im.filepath_raw = a[1]; im.file_format = 'PNG'; im.save(); print('VIEW', a[1])
