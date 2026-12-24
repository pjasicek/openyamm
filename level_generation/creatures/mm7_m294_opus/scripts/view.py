"""Textured review render of a GLB in its clips, front faces only (as the game draws): view.py <glb> <out.png> <tier a|b|c> [cols=4] [lod=0] spec ...
spec = clip:frame:azimuth/elevation:x,y,z or @Bone[+x,y,z]:size (Blender metres). Tiers use work/maps/tier_m294_*.png (region_variants ramps, like the shader)."""
import bpy, os, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
MAPS_ = os.environ.get('MAPS', 'work/maps')          # MAPS=work/outfit/maps: the torn costume
def level(glb, k, out):
    """a copy of the GLB whose body node shows mesh LODk"""
    import json, struct
    b = open(glb, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); next(x for x in d['nodes'] if x.get('name') == 'Necromancer')['mesh'] = next(i for i, m in enumerate(d['meshes']) if m['name'] == f'Necromancer_LOD{k}'); j = json.dumps(d).encode(); j += b' ' * (-len(j) % 4); r = b[20 + n:]; f = out + '.lod.glb'; open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 20 + len(j) + len(r)) + struct.pack('<I4s', len(j), b'JSON') + j + r); return f
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; opt = dict(x.split('=') for x in a[3:] if '=' in x); specs = [x for x in a[3:] if '=' not in x]; glb, out, tier = a[:3]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; lod = int(opt.get('lod', 0)); name = 'Necromancer'; glb = level(glb, lod, out) if lod else glb; bpy.ops.import_scene.gltf(filepath=glb); ms = [o for o in bpy.data.objects if o.type == 'MESH']; print([o.name for o in ms])
for o in ms:
    if o.name != name: bpy.data.objects.remove(o)
body = bpy.data.objects[name]; arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); body.hide_render = False
def part_copies(me):
    """cover.py's turned copies lie exactly on their originals; the game culls one of the two, Cycles loses both: the copy moves .2 mm to its own side"""
    n = len(me.polygons); c = np.empty(n * 3); me.polygons.foreach_get('center', c); c = c.reshape(-1, 3); seen = {}
    for p in me.polygons: seen.setdefault(tuple(np.round(p.center, 5)), []).append(p)
    k = 0
    for ps in seen.values():
        for q in ps[1:]:
            if q.normal.dot(ps[0].normal) < -.99:
                for i in q.vertices: me.vertices[i].co += q.normal * 2e-4
                k += 1
    print('copies moved', k)
part_copies(body.data)
for s in body.material_slots:
    nt = s.material.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); f = P / (f'work/lod/far/tier{lod}_m294_{tier}.png' if '_LOD' in s.material.name else MAPS_ + f'/tier_m294_m294_{tier}.png')
    if 'Head' in s.material.name: f = P / (f'work/lod/far/tier{lod}_head_m294_{tier}.png' if '_LOD' in s.material.name else MAPS_ + f'/tier_m294_head_m294_{tier}.png')
    if f.exists() and not opt.get('raw'): im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(str(f)); nt.links.new(im.outputs[0], b.inputs['Base Color'])
    if opt.get('flat'): em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(b.inputs['Base Color'].links[0].from_socket, em.inputs[0]); b = em
    if not opt.get('flat'): [nt.links.remove(l) for l in list(nt.links) if l.to_socket == b.inputs['Metallic']]; b.inputs['Metallic'].default_value = 0; b.inputs['Specular IOR Level'].default_value = .25
    o_ = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); geo = nt.nodes.new('ShaderNodeNewGeometry'); mx = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); nt.links.new(geo.outputs['Backfacing'], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0])
S = int(opt.get('res', 640)); sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = opt.get('dn', '1') == '1'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.55, .6, .7, 1); bg.inputs[1].default_value = .55; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = S; sc.render.resolution_percentage = 100
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 2.6; sun.data.angle = .1; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; ims = []; arm.animation_data_create(); [arm.animation_data.nla_tracks.remove(t) for t in list(arm.animation_data.nla_tracks)]
for spec in specs:
    clip, fr, ang, at, size, *turn = spec.split(':'); act = next(x for x in bpy.data.actions if x.name == clip or x.name.startswith(clip + '_')); arm.animation_data.action = act
    if act.slots: arm.animation_data.action_slot = act.slots[0]
    sc.frame_set(int(act.frame_range[0]) + int(fr)); bpy.context.view_layer.update()
    if turn: arm.animation_data.action = None              # the pose stays, the action would put the head back at the render
    for n in ('B_Neck', 'B_Head') if turn else ():         # sixth field yaw/pitch: the look of the game laid over the clip, half on the neck, half on the head
        y_, p_ = (math.radians(float(x)) / 2 for x in turn[0].split('/')); b_ = arm.pose.bones[n]; I = arm.matrix_world.inverted(); at_ = arm.matrix_world @ b_.head; b_.matrix = I @ Matrix.Translation(at_) @ Matrix.Rotation(y_, 4, 'Z') @ Matrix.Rotation(-p_, 4, 'X') @ Matrix.Translation(-at_) @ arm.matrix_world @ b_.matrix; bpy.context.view_layer.update()
    if at[0] == '@': n, _, off = at[1:].partition('+'); at = arm.matrix_world @ arm.pose.bones[n].head + Vector([float(x) for x in off.split(',')] if off else (0, 0, 0))
    else: at = Vector([float(x) for x in at.split(',')])
    z, e = (math.radians(float(x)) for x in ang.split('/')); d = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); cam.location = at + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = float(size); sd = Vector((math.sin(z - .7), -math.cos(z - .7), 1.1)); sun.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out + '.tmp.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(S * S * 4, 'f4'); im.pixels.foreach_get(x); ims.append(x.reshape(S, S, 4)); bpy.data.images.remove(im)
n = int(opt.get('cols', 4)); rows = [np.concatenate((ims[i:i + n] + [np.zeros((S, S, 4), 'f4') + .1] * n)[:n], 1) for i in range(0, len(ims), n)]; A = np.concatenate(rows[::-1], 0); A[..., 3] = 1; im = bpy.data.images.new('o', A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); Path(out + '.tmp.png').unlink(); Path(out + '.lod.glb').unlink(missing_ok=True); print('VIEW', out)
