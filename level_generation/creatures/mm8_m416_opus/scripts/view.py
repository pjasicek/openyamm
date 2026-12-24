"""Textured review render of a GLB in its clips, front faces only (as the game draws): view.py <glb> <out.png> <tier a|b|c> [cols=4] [lod=0] spec ...
spec = clip:frame:azimuth/elevation:x,y,z or @Bone[+x,y,z]:size (Blender metres). Tiers use work/maps/tier_m416_*.png (region_variants ramps, like the shader)."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
def level(glb, k, out, node='PirateCrossbowwoman'):
    """a copy of the GLB whose body node shows mesh LODk"""
    import json, struct
    b = open(glb, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); q = next(x for x in d['nodes'] if x.get('name') == node); q['mesh'] = next(i for i, m in enumerate(d['meshes']) if m['name'] == f'{node}_LOD{k}'); j = json.dumps(d).encode(); j += b' ' * (-len(j) % 4); r = b[20 + n:]; f = out + '.lod.glb'; open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 20 + len(j) + len(r)) + struct.pack('<I4s', len(j), b'JSON') + j + r); return f
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; opt = dict(x.split('=') for x in a[3:] if '=' in x); specs = [x for x in a[3:] if '=' not in x]; glb, out, tier = a[:3]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; lod = int(opt.get('lod', 0)); name = 'PirateCrossbowwoman'; glb = level(glb, lod, out) if lod else glb; bpy.ops.import_scene.gltf(filepath=glb); ms = [o for o in bpy.data.objects if o.type == 'MESH']; print([o.name for o in ms])
for o in ms:
    if o.name != name: bpy.data.objects.remove(o)
body = bpy.data.objects[name]; arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); body.hide_render = False
def part_copies(me):
    """cover.py's turned copies lie exactly on their originals; the game culls one of the two, Cycles loses both: the copy moves .2 mm to its own side"""
    from mathutils.kdtree import KDTree
    P_ = list(me.polygons); c = np.array([p.center for p in P_]); N_ = np.array([p.normal for p in P_]); k = 0; mv = {}; kd = KDTree(len(c)); [kd.insert(x, i) for i, x in enumerate(c)]; kd.balance()
    for a_, b_ in [(i, h[1]) for i, x in enumerate(c) for h in kd.find_range(x, 5e-5) if h[1] > i]:
        if N_[a_] @ N_[b_] < -.9:
            for i in P_[max(a_, b_)].vertices: mv.setdefault(i, []).append(N_[max(a_, b_)])
            k += 1
    for i, q in mv.items(): me.vertices[i].co += Vector(np.mean(q, 0) * 1e-3)
    print('copies moved', k)
part_copies(body.data); hold = {o.name: o for o in bpy.data.objects if o.name in ('Crossbow', 'Bolt', 'StringL', 'StringR', 'Quiver')}; X = P / 'work/export'; A_ = P.parents[2] / 'assets_source/worlds/mm8/models'
print('holders', {k: (o.parent.name if o.parent else None, o.parent_bone, bool(o.animation_data)) for k, o in hold.items()})
for n, q in dict(Crossbow='crossbow', Bolt='bolt', StringL='string_l', StringR='string_r', Quiver='quiver').items():      # the carried things on their nodes
    if opt.get('bare'): break
    f = X / f'mm8_m416_{q}.glb'; f = str(f if f.exists() else A_ / f.name); f = level(f, lod, out + n, n) if lod else f; had = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); Path(out + n + '.lod.glb').unlink(missing_ok=True)
    for o in set(bpy.data.objects) - had:
        if o.type == 'MESH': o.parent = hold[n]; o.matrix_parent_inverse.identity(); o.matrix_basis.identity()
for s in body.material_slots:
    nt = s.material.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); f = P / (f'work/lod/far/tier{lod}_m416_{tier}.png' if '_LOD' in s.material.name else f'work/maps/tier_m416_m416_{tier}.png')
    if 'Head' in s.material.name: f = P / (f'work/lod/far/tier{lod}_head_m416_{tier}.png' if '_LOD' in s.material.name else f'work/maps/tier_m416_head_m416_{tier}.png')
    if f.exists() and not opt.get('raw'): im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(str(f)); nt.links.new(im.outputs[0], b.inputs['Base Color'])
    if opt.get('flat'): em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(b.inputs['Base Color'].links[0].from_socket, em.inputs[0]); b = em
    if opt.get('nomap'): [nt.links.remove(l) for l in list(nt.links) if l.to_socket.name == 'Normal' and l.to_node.type == 'BSDF_PRINCIPLED']
    if not opt.get('flat'): [nt.links.remove(l) for l in list(nt.links) if l.to_socket == b.inputs['Metallic']]; b.inputs['Metallic'].default_value = 0; b.inputs['Specular IOR Level'].default_value = .25
    o_ = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); geo = nt.nodes.new('ShaderNodeNewGeometry'); mx = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); nt.links.new(geo.outputs['Backfacing'], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0])
S = int(opt.get('res', 640)); sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = opt.get('dn', '1') == '1'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.55, .6, .7, 1); bg.inputs[1].default_value = .55; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = S; sc.render.resolution_percentage = 100
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 2.6; sun.data.angle = .1; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; ims = []; arm.animation_data_create(); [arm.animation_data.nla_tracks.remove(t) for t in list(arm.animation_data.nla_tracks)]
Q = body.data; NV = len(Q.vertices); WT = np.zeros((NV, len(body.vertex_groups))); [WT.__setitem__((v.index, g_.group), g_.weight) for v in Q.vertices for g_ in v.groups]; WT /= WT.sum(1, keepdims=True).clip(1e-9); LV = np.empty(len(Q.loops), 'i4'); Q.loops.foreach_get('vertex_index', LV); RN = np.array([n.vector for n in Q.corner_normals]); RV = np.array([v.co for v in Q.vertices]); shown = Q.copy(); stat = bpy.data.objects.new('stat', shown); sc.collection.objects.link(stat); stat.matrix_world = body.matrix_world; body.hide_render = True
def still():
    """the body skinned here, normals turned with the bones like in the game: Blender's armature turns some custom normals inside out (black triangles)"""
    M = np.array([np.array(arm.pose.bones[g_.name].matrix @ arm.data.bones[g_.name].matrix_local.inverted()) if g_.name in arm.pose.bones else np.eye(4) for g_ in body.vertex_groups]); L_ = np.array(arm.matrix_world.inverted() @ body.matrix_world); X_ = np.linalg.inv(L_); K = X_ @ np.einsum('vb,bij->vij', WT, M) @ L_
    shown.vertices.foreach_set('co', (np.einsum('vij,vj->vi', K[:, :3, :3], RV) + K[:, :3, 3]).ravel()); n = np.einsum('lij,lj->li', K[LV][:, :3, :3], RN); shown.update(); shown.normals_split_custom_set((n / np.linalg.norm(n, axis=1, keepdims=True).clip(1e-9)).tolist()); shown.update()
for spec in specs:
    clip, fr, ang, at, size = spec.split(':'); act = next(x for x in bpy.data.actions if x.name == clip or x.name.startswith(clip + '_')); arm.animation_data.action = act
    slots = {x.name_display: x for x in act.slots}; arm.animation_data.action_slot = slots.get(arm.name) or act.slots[0]
    for n, o in hold.items():
        if n in slots: o.animation_data_create(); [o.animation_data.nla_tracks.remove(t) for t in list(o.animation_data.nla_tracks)]; o.animation_data.action = act; o.animation_data.action_slot = slots[n]
    sc.frame_set(int(act.frame_range[0]) + int(fr)); bpy.context.view_layer.update()
    still()
    if at[0] == '@': n, _, off = at[1:].partition('+'); at = arm.matrix_world @ arm.pose.bones[n].head + Vector([float(x) for x in off.split(',')] if off else (0, 0, 0))
    else: at = Vector([float(x) for x in at.split(',')])
    z, e = (math.radians(float(x)) for x in ang.split('/')); d = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); cam.location = at + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = float(size); sd = Vector((math.sin(z - .7), -math.cos(z - .7), 1.1)); sun.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out + '.tmp.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(S * S * 4, 'f4'); im.pixels.foreach_get(x); ims.append(x.reshape(S, S, 4)); bpy.data.images.remove(im)
n = int(opt.get('cols', 4)); rows = [np.concatenate((ims[i:i + n] + [np.zeros((S, S, 4), 'f4') + .1] * n)[:n], 1) for i in range(0, len(ims), n)]; A = np.concatenate(rows[::-1], 0); A[..., 3] = 1; im = bpy.data.images.new('o', A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); Path(out + '.tmp.png').unlink(); Path(out + '.lod.glb').unlink(missing_ok=True); print('VIEW', out)
