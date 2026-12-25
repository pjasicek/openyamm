"""Textured review render of the GLB's LOD0: tview.py <glb> <out.png> <tiers, e.g. abc> spec ... ; spec = clip:frame:azimuth:elevation:x,y,z:size (metres, she faces -y). One row per tier, front faces only. PX=<pixels per picture> (640). Colours as the engine's ramps give them."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; glb, out, tiers, specs = a[0], a[1], a[2], a[3:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; bpy.ops.import_scene.gltf(filepath=glb)
LOD = int(__import__('os').environ.get('LOD') or 0)            # LOD=1..3: that level with the textures of the file (tier a)
pick = 'Barbarian'      # files of lodview.py
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name != pick: bpy.data.objects.remove(o)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); body = bpy.data.objects[pick]; g = np.load(P / 'work/frozen/rig.npz'); c = np.load(P / 'work/clips.npz'); TX = {}
def cull(m):
    t = m.node_tree; o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); src = o.inputs[0].links[0].from_socket; tr = t.nodes.new('ShaderNodeBsdfTransparent'); ge = t.nodes.new('ShaderNodeNewGeometry'); mx = t.nodes.new('ShaderNodeMixShader'); t.links.new(ge.outputs['Backfacing'], mx.inputs[0]); t.links.new(src, mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0])
for s in body.material_slots:
    if LOD > 1: s.material = s.material.copy(); cull(s.material); continue
    s.material = s.material.copy(); nt = s.material.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); im = nt.nodes.new('ShaderNodeTexImage'); TX[im] = 'bar1_head' if 'Head' in s.material.name else 'bar1'; nt.links.new(im.outputs[0], b.inputs['Base Color']); [nt.links.remove(l) for l in list(nt.links) if l.to_socket == b.inputs['Metallic']]; b.inputs['Metallic'].default_value = 0; b.inputs['Specular IOR Level'].default_value = .08; cull(s.material)
PR = []
K = 1.693 / float(g['v'][:, 2].max()); bpy.ops.import_scene.gltf(filepath=str(P / 'export/mm6_bar1_sword_opus.glb')); kn = next(o for o in bpy.context.selected_objects if o.type == 'MESH'); kn.data.transform(kn.matrix_world); kn.parent = None; kn.matrix_world.identity(); [cull(s.material) for s in kn.material_slots]; k0 = np.empty(len(kn.data.vertices) * 3, 'f4'); kn.data.vertices.foreach_get('co', k0); k0 = k0.reshape(-1, 3)      # Blender turns y up into z up: (x, y, z) of the file is (x, -z, y) here
k0 = np.c_[k0[:, 0], k0[:, 2], -k0[:, 1]]; PR.append((kn, k0, 'K'))
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 24; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.55, .6, .7, 1); bg.inputs[1].default_value = .55; sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 2.6; sun.data.angle = .1; sun.data.use_shadow = not __import__('os').environ.get('NOSHADOW'); sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; S = int(__import__('os').environ.get('PX', 640)); sc.render.resolution_x = sc.render.resolution_y = S; rows = []; arm.animation_data_create()
for T in tiers:
    for im, stem in TX.items(): im.image = bpy.data.images.load(str(P / f'work/maps/tier_{stem}_bar1_{T}.png') if (P / f'work/maps/tier_{stem}_bar1_{T}.png').exists() else str(P / f'work/maps/{stem}_basecolor.png'), check_existing=True)
    row = []
    for spec in specs:
        clip, f, az, el, at, size = spec.split(':'); act = next(x for x in bpy.data.actions if x.name == clip or x.name.startswith(clip + '_')); arm.animation_data.action = act
        if hasattr(arm.animation_data, 'action_slot') and act.slots: arm.animation_data.action_slot = act.slots[0]
        f = min(int(f), len(c[clip + '|R']) - 1); sc.frame_set(round(act.frame_range[0]) + f); [(st.data.vertices.foreach_set('co', (sv @ c[clip + '|KR'][f].T + c[clip + '|Kp'][f] * K).ravel().astype('f4')), st.data.update()) for st, sv, j in PR]
        e, z = math.radians(float(el)), math.radians(float(az)); d = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); at = Vector([float(x) for x in at.split(',')]); cam.location = at + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = float(size); sd = Vector((math.sin(z - .7), -math.cos(z - .7), 1.1)); sun.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out + '.tmp.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(S * S * 4, 'f4'); im.pixels.foreach_get(x); row.append(x.reshape(S, S, 4)); bpy.data.images.remove(im)
    rows.append(np.concatenate(row, 1))
A = np.concatenate(rows[::-1], 0); A[..., 3] = 1; im = bpy.data.images.new('o', A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); print('VIEW', out); Path(out + '.tmp.png').unlink()
