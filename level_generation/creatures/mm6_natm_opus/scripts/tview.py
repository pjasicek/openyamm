"""Textured review render of the GLB's LOD0: tview.py <glb> <out.png> <tiers, e.g. abc> spec ... ; spec = clip:frame:azimuth:elevation:x,y,z:size (metres, he faces -y). One row per tier, front faces only. PX=<pixels per picture> (640). Colours as the engine's ramps give them."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; glb, out, tiers, specs = a[0], a[1], a[2], a[3:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; bpy.ops.import_scene.gltf(filepath=glb)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name != 'Natm': bpy.data.objects.remove(o)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); body = bpy.data.objects['Natm']; g = np.load(P / 'work/frozen/rig.npz'); c = np.load(P / 'work/frozen/clips.npz'); TX = {}
def flat(m):
    if not __import__('os').environ.get('FLAT'): return
    t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); e = t.nodes.new('ShaderNodeEmission'); t.links.new(b.inputs['Base Color'].links[0].from_socket, e.inputs[0]); t.links.new(e.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
def cull(m):
    if not __import__('os').environ.get('CULL'): return      # pictures of work/lod_src.glb (without the turned copies) are drawn two-sided
    t = m.node_tree; o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); src = o.inputs[0].links[0].from_socket; tr = t.nodes.new('ShaderNodeBsdfTransparent'); ge = t.nodes.new('ShaderNodeNewGeometry'); mx = t.nodes.new('ShaderNodeMixShader'); t.links.new(ge.outputs['Backfacing'], mx.inputs[0]); t.links.new(src, mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0])
for s in body.material_slots:
    s.material = s.material.copy(); nt = s.material.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); im = nt.nodes.new('ShaderNodeTexImage'); TX[im] = 'natm_head' if 'Head' in s.material.name else 'natm'; nt.links.new(im.outputs[0], b.inputs['Base Color']); [nt.links.remove(l) for l in list(nt.links) if l.to_socket == b.inputs['Metallic']]; b.inputs['Metallic'].default_value = 0; b.inputs['Specular IOR Level'].default_value = .3; [nt.links.remove(l) for l in list(nt.links) if __import__('os').environ.get('NONORM') and l.to_socket == b.inputs['Normal']]; flat(s.material); cull(s.material)
PR = []; K_ = 1.70 / float(g['v'][:, 2].max()); NM_ = [str(x) for x in g['names']]
for nm in ('Spear', 'Buckler'):      # the gear on its joint, drawn from its own GLB
    bpy.ops.import_scene.gltf(filepath=str(P / f'export/mm6_natm_{nm.lower()}_opus.glb')); o = next(x for x in bpy.data.objects if x.type == 'MESH' and x.name.startswith('Natm' + nm)); sv = np.array([v.co for v in o.data.vertices], float); sv = np.c_[sv[:, 0], sv[:, 2], -sv[:, 1]]; o.matrix_world.identity(); m = o.data.materials[0]; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); im = nt.nodes.new('ShaderNodeTexImage'); TX[im] = 'natm_gear'; nt.links.new(im.outputs[0], b.inputs['Base Color']); [nt.links.remove(l) for l in list(nt.links) if l.to_socket == b.inputs['Metallic']]; b.inputs['Metallic'].default_value = 0; cull(m); PR.append((o, sv, NM_.index(nm)))
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 24; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.55, .6, .7, 1); bg.inputs[1].default_value = .55; sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 2.6; sun.data.angle = .1; sun.data.use_shadow = not __import__('os').environ.get('NOSHADOW'); sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; S = int(__import__('os').environ.get('PX', 640)); sc.render.resolution_x = sc.render.resolution_y = S; rows = []; arm.animation_data_create()
for T in tiers:
    for im, stem in TX.items(): im.image = bpy.data.images.load(str(P / f'work/maps/tier_{stem}_{T}.png') if (P / f'work/maps/tier_{stem}_{T}.png').exists() else str(P / f'work/maps/{stem}_basecolor.png'), check_existing=True)
    row = []
    for spec in specs:
        clip, f, az, el, at, size = spec.split(':'); act = next(x for x in bpy.data.actions if x.name == clip or x.name.startswith(clip + '_')); arm.animation_data.action = act
        if hasattr(arm.animation_data, 'action_slot') and act.slots: arm.animation_data.action_slot = act.slots[0]
        f = min(int(f), len(c[clip + '|R']) - 1); sc.frame_set(round(act.frame_range[0]) + f); [(st.data.vertices.foreach_set('co', (sv @ c[clip + '|R'][f, j].T + c[clip + '|p'][f, j] * K_).ravel().astype('f4')), st.data.update()) for st, sv, j in PR]
        e, z = math.radians(float(el)), math.radians(float(az)); d = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); at = Vector([float(x) for x in at.split(',')]); cam.location = at + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = float(size); sd = Vector((math.sin(z - .7), -math.cos(z - .7), 1.1)); sun.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out + '.tmp.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(S * S * 4, 'f4'); im.pixels.foreach_get(x); row.append(x.reshape(S, S, 4)); bpy.data.images.remove(im)
    rows.append(np.concatenate(row, 1))
A = np.concatenate(rows[::-1], 0); A[..., 3] = 1; im = bpy.data.images.new('o', A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); print('VIEW', out); Path(out + '.tmp.png').unlink()
