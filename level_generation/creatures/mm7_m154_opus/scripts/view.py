"""Textured review render of the GLB's LOD0: view.py <glb> <out.png> <tiers, e.g. abc> spec ... ; spec = clip:frame:azimuth:elevation:x,y,z:size[:yaw,pitch] (metres, he faces -y; the last turns the head as the game does). One row per tier, front faces only."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; glb, out, tiers, specs = a[0], a[1], a[2], a[3:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; bpy.ops.import_scene.gltf(filepath=glb)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name != 'M154': bpy.data.objects.remove(o)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); body = bpy.data.objects['M154']; bpy.context.view_layer.objects.active = body; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); TX = {}
def cull(m):
    t = m.node_tree; o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); src = o.inputs[0].links[0].from_socket; tr = t.nodes.new('ShaderNodeBsdfTransparent'); ge = t.nodes.new('ShaderNodeNewGeometry'); mx = t.nodes.new('ShaderNodeMixShader'); t.links.new(ge.outputs['Backfacing'], mx.inputs[0]); t.links.new(src, mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0])
for s in body.material_slots:
    s.material = s.material.copy(); nt = s.material.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); im = nt.nodes.new('ShaderNodeTexImage'); TX[im] = 'm154_head' if 'Head' in s.material.name else 'm154'; nt.links.new(im.outputs[0], b.inputs['Base Color']); [nt.links.remove(l) for l in list(nt.links) if l.to_socket == b.inputs['Metallic']]; b.inputs['Metallic'].default_value = 0; b.inputs['Specular IOR Level'].default_value = .3; cull(s.material)
# bow and arrow: attachments on their joints, with the arrow's own scale track (0 = not there)
PR = {}
for n in ('bow', 'arrow'):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(P / f'export/mm7_m154_{n}_opus.glb')); new = [o for o in bpy.data.objects if o not in old]
    for o in new:
        if o.type == 'MESH' and o.name.split('.')[0] == n.capitalize(): PR[n.capitalize()] = o
        else: bpy.data.objects.remove(o)
from mathutils import Matrix
body.visible_shadow = body.visible_diffuse = body.visible_glossy = False                             # the backs of thin doubled sheets (feathers, cloth) shadowed their own fronts pure black in Cycles; the game does not do that
C3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))              # the importer turns the prop's y up; the joint frames are kept in rig.npz as they are
def props(clip, f):
    for n, o in PR.items():
        j = [str(x) for x in g['names']].index(n); R = c[clip + '|R'][f, j]; p = c[clip + '|p'][f, j]; s = float(c[clip + '|s'][f]) if n == 'Arrow' and clip + '|s' in c.files else 1.
        o.parent = None; o.matrix_world = Matrix.Translation(Vector(p.tolist())) @ (Matrix(R.tolist()) @ C3.transposed()).to_4x4() @ Matrix.Scale(max(s, 1e-4), 4); o.hide_render = s < .5
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 24; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.55, .6, .7, 1); bg.inputs[1].default_value = .55; sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 2.6; sun.data.angle = .1; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; S = 640; sc.render.resolution_x = sc.render.resolution_y = S; rows = []; arm.animation_data_create()
for T in tiers:
    for im, stem in TX.items(): im.image = bpy.data.images.load(str(P / (f'work/maps/m154_head_basecolor.png' if stem == 'm154_head' and T != 'w' else f'work/maps/tier_{stem}_m154_{T}.png')), check_existing=True)
    row = []
    for spec in specs:
        clip, f, az, el, at, size = spec.split(':')[:6]; turn = spec.split(':')[6:]; act = next(x for x in bpy.data.actions if x.name == clip or x.name.startswith(clip + '_')); [b_.matrix_basis.identity() for b_ in arm.pose.bones]; arm.animation_data.action = act      # bones without a track would keep the pose of the clip before
        if hasattr(arm.animation_data, 'action_slot') and act.slots: arm.animation_data.action_slot = act.slots[0]
        f = min(int(f), len(c[clip + '|R']) - 1); sc.frame_set(round(act.frame_range[0]) + f); props(clip, f)
        if turn:                                           # ActorModelAim.h: pitch, then yaw, half of the turn on the neck, half on the head
            from mathutils import Quaternion
            y_, p_ = (math.radians(float(x)) for x in turn[0].split(',')); ax_, an_ = (Quaternion((0, 0, 1), y_) @ Quaternion((-1, 0, 0), p_)).to_axis_angle(); sh_ = Matrix.Rotation(an_ / 2, 4, ax_); arm.animation_data.action = None
            for n_ in ('B_Neck', 'B_Head'): b_ = arm.pose.bones[n_]; w_ = arm.matrix_world @ b_.matrix; o_ = Matrix.Translation(w_.translation); b_.matrix = arm.matrix_world.inverted() @ o_ @ sh_ @ o_.inverted() @ w_; bpy.context.view_layer.update()
        e, z = math.radians(float(el)), math.radians(float(az)); d = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); at = Vector([float(x) for x in at.split(',')]); cam.location = at + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = float(size); sd = Vector((math.sin(z - .7), -math.cos(z - .7), 1.1)); sun.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out + '.tmp.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(S * S * 4, 'f4'); im.pixels.foreach_get(x); row.append(x.reshape(S, S, 4)); bpy.data.images.remove(im)
    rows.append(np.concatenate(row, 1))
A = np.concatenate(rows[::-1], 0); A[..., 3] = 1; im = bpy.data.images.new('o', A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); print('VIEW', out); Path(out + '.tmp.png').unlink()
