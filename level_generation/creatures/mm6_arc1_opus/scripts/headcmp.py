"""headcmp.py <out.png> <name=glb[:tier]> ...: heads side by side in the same light and size: front, three-quarter, side of Standing frame 0, one row per model; top painted, below untextured (clay=1).
GLBs of any rig: the head is found by the crown of the body mesh. Options after the models: clay=0|1, size=.40 (metres on a 1.7 m woman), res=600, az=0,40,90, clip=Standing, frame=0. Front faces only, like the game."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; opt = {k: v for k, v in (x.split('=', 1) for x in a[1:]) if k in ('clay', 'size', 'res', 'az', 'clip', 'frame', 'el')}; mods = [x.split('=', 1) for x in a[1:] if x.split('=', 1)[0] not in opt]
import json, struct
def apart(glb, out):
    """Blender welds a turned copy (cover.py) with its original and keeps one of them: a hole that the game does not show. The copies are moved 1 mm to their own side (closer, they lie in each other's shadow; the game has a shadow mesh without them)."""
    import json, struct
    b = bytearray(open(glb, 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); o = 28 + n; T = {5123: '<u2', 5125: '<u4', 5126: '<f4'}
    def acc(i, k): q = d['accessors'][i]; v = d['bufferViews'][q['bufferView']]; return np.frombuffer(b, T[q['componentType']], q['count'] * k, o + v.get('byteOffset', 0) + q.get('byteOffset', 0)).reshape(-1, k)
    for m in d['meshes']:
        for p in m['primitives'] if 'Shadow' not in m['name'] else []:
            f = acc(p['indices'], 1).reshape(-1, 3).astype(int); X = acc(p['attributes']['POSITION'], 3); w = np.unique(X.round(6), axis=0, return_inverse=True)[1].reshape(-1); _, i = np.unique(np.sort(w[f], 1), axis=0, return_index=True); k = f[np.setdiff1d(np.arange(len(f)), i)]; e = np.cross(X[k[:, 1]] - X[k[:, 0]], X[k[:, 2]] - X[k[:, 0]]); N = np.zeros_like(X); [np.add.at(N, k[:, j], e) for j in range(3)]; j = np.unique(k); X[j] += N[j] / np.maximum(np.linalg.norm(N[j], axis=1), 1e-20)[:, None] * 1e-3 * float(np.ptp(X, 0).max() / 1.8)
    q = out + '.apart.glb'; open(q, 'wb').write(b); return q
S = int(opt.get('res', 600)); az = [float(x) for x in opt.get('az', '0,40,90').split(',')]; size = float(opt.get('size', .40)); rows = []
for name, spec in mods:
    glb, _, tier = spec.partition(':'); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; src_ = glb if glb.startswith('/') else str(P / glb); src_ = apart(src_, str(P / f'work/tmp/{Path(out).stem}_{name}')); bpy.ops.import_scene.gltf(filepath=src_); Path(src_).unlink(); ms = [o for o in bpy.data.objects if o.type == 'MESH']
    body = max((o for o in ms if 'LOD' not in o.name and 'Shadow' not in o.name and 'Icosphere' not in o.name), key=lambda o: len(o.data.polygons)); [bpy.data.objects.remove(o) for o in ms if o != body]; body.hide_render = False
    arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    if arm:
        arm.animation_data_create(); [arm.animation_data.nla_tracks.remove(t) for t in list(arm.animation_data.nla_tracks)]; c = opt.get('clip', 'Standing'); act = next(x for x in bpy.data.actions if x.name == c or x.name.startswith(c + '_')); arm.animation_data.action = act
        if act.slots: arm.animation_data.action_slot = act.slots[0]
        sc.frame_set(int(act.frame_range[0]) + int(opt.get('frame', 0)))
    for s in body.material_slots:
        nt = s.material.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); im_ = s.material.name
        if tier and 'Head' not in im_ and 'head' not in im_: t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(P / f'work/maps/tier_arc1_{tier}.png')); nt.links.new(t.outputs[0], b.inputs['Base Color'])
        [nt.links.remove(l) for l in list(nt.links) if l.to_socket == b.inputs['Metallic']]; b.inputs['Metallic'].default_value = 0; b.inputs['Specular IOR Level'].default_value = .25; ou = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); g = nt.nodes.new('ShaderNodeNewGeometry'); mx = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); nt.links.new(g.outputs['Backfacing'], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs[0])
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); M = np.array(body.matrix_world); V = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; H = np.ptp(V[:, 2])
    # crown = top of the hair: the highest corner near the body's axis
    ax = np.median(V[V[:, 2] > V[:, 2].min() + .75 * H][:, :2], 0); near = np.linalg.norm(V[:, :2] - ax, axis=1) < .07 * H; k = V[near][V[near][:, 2].argmax()]; top = V[V[:, 2] > k[2] - .12 * H]; top = top[np.linalg.norm(top[:, :2] - ax, axis=1) < .1 * H]; at = Vector((float(np.median(top[:, 0])), float((top[:, 1].min() + top[:, 1].max()) / 2), float(k[2] - .36 * size * H / 1.72))); w_ = size * H / 1.72; print('HEAD', name, 'height', round(float(H), 3), 'at', [round(x, 3) for x in at])
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.55, .6, .7, 1); bg.inputs[1].default_value = .55; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = S; sc.render.resolution_percentage = 100
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 2.6; sun.data.angle = .1; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = w_
    for clay in ((0, 1) if int(opt.get('clay', 1)) else (0,)):
        if clay:
            m = bpy.data.materials.new('clay'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.42, .40, .38, 1); b.inputs['Roughness'].default_value = .8; ou = next(n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'); g = m.node_tree.nodes.new('ShaderNodeNewGeometry'); mx = m.node_tree.nodes.new('ShaderNodeMixShader'); tr = m.node_tree.nodes.new('ShaderNodeBsdfTransparent'); L_ = m.node_tree.links; L_.new(g.outputs['Backfacing'], mx.inputs[0]); L_.new(b.outputs[0], mx.inputs[1]); L_.new(tr.outputs[0], mx.inputs[2]); L_.new(mx.outputs[0], ou.inputs[0])
            for s in body.material_slots: s.material = m
        row = []
        for z in az:
            z = math.radians(z); d = Vector((math.sin(z), -math.cos(z), 0)); cam.location = at + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sd = Vector((math.sin(z - .7), -math.cos(z - .7), 1.1)); sun.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(P / f'work/tmp/{Path(out).stem}_t.png'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(S * S * 4, 'f4'); im.pixels.foreach_get(x); row.append(x.reshape(S, S, 4)); bpy.data.images.remove(im)
        rows.append(np.concatenate(row, 1))
A = np.concatenate(rows[::-1], 0); A[..., 3] = 1; im = bpy.data.images.new('o', A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = str(P / out); im.file_format = 'PNG'; im.save(); print('HEADCMP', out)
