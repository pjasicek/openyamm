"""farview.py <glb> <out.png>: LOD1, LOD2 and LOD3 (rows) with their own base colour, front faces only, no light: standing front, side, back, then Attack 11, Running 6, Death 35."""
import bpy, sys, math
import numpy as np
from mathutils import Vector
glb, out = sys.argv[sys.argv.index('--') + 1:][:2]; 
# the far levels are meshes without a node, which the importer skips: a copy with a node for each
import json, struct, os
b = open(glb, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o0 = next(i for i, x in enumerate(j['nodes']) if 'mesh' in x); up = next(x for x in j['nodes'] if o0 in x.get('children', []))
for m, x in enumerate(j['meshes']):
    if x['name'][:-1].endswith('_LOD'): up['children'].append(len(j['nodes'])); j['nodes'].append(dict(j['nodes'][o0], mesh=m, name=x['name']))
s = json.dumps(j).encode(); s += b' ' * (-len(s) % 4); r = b[20 + n:]; glb = out + '.tmp.glb'; open(glb, 'wb').write(b[:8] + struct.pack('<I', 20 + len(s) + len(r)) + struct.pack('<I', len(s)) + b'JSON' + s + r)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; bpy.ops.import_scene.gltf(filepath=glb); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); L = [bpy.data.objects[f'M154_LOD{i}'] for i in (1, 2, 3)]
for o in bpy.data.objects:
    if o.type == 'MESH': o.hide_render = True
for o in L:
    for s in o.material_slots:
        m = s.material; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); O = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); e = t.nodes.new('ShaderNodeEmission'); src = b.inputs['Base Color'].links; src and t.links.new(src[0].from_socket, e.inputs[0]); tr = t.nodes.new('ShaderNodeBsdfTransparent'); g = t.nodes.new('ShaderNodeNewGeometry'); x = t.nodes.new('ShaderNodeMixShader'); t.links.new(g.outputs['Backfacing'], x.inputs[0]); t.links.new(e.outputs[0], x.inputs[1]); t.links.new(tr.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], O.inputs[0])
sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.transparent_max_bounces = 24; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.9, .2, .9, 1); sc.view_settings.view_transform = 'Standard'; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; S = 500; sc.render.resolution_x = sc.render.resolution_y = S; rows = []; arm.animation_data_create()
for o in L:
    for y in L: y.hide_render = y is not o
    row = []
    for clip, f, az, el, at, size in (('Standing', 0, 0, 2, (0, 0, .9), 1.1), ('Standing', 0, 90, 2, (0, 0, .9), 1.1), ('Standing', 0, 180, 2, (0, 0, .9), 1.1), ('Attack', 11, 30, 2, (0, -.1, 1.1), 1.5), ('Running', 6, 40, 2, (0, -.1, .9), 1.4), ('Death', 35, 60, 25, (0, .4, .2), 1.9)):
        act = next(x for x in bpy.data.actions if x.name == clip or x.name.startswith(clip + '_')); [b_.matrix_basis.identity() for b_ in arm.pose.bones]; arm.animation_data.action = act      # bones without a track would keep the pose of the clip before
        if hasattr(arm.animation_data, 'action_slot') and act.slots: arm.animation_data.action_slot = act.slots[0]
        sc.frame_set(round(act.frame_range[0]) + f); e, z = math.radians(el), math.radians(az); d = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); cam.location = Vector(at) + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = size; sc.render.filepath = out + '.tmp.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(S * S * 4, 'f4'); im.pixels.foreach_get(x); row.append(x.reshape(S, S, 4)); bpy.data.images.remove(im)
    rows.append(np.concatenate(row, 1))
A = np.concatenate(rows[::-1], 0); A[..., 3] = 1; im = bpy.data.images.new('o', A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); print('FAR', out)
os.unlink(out + '.tmp.png'); os.unlink(glb)
