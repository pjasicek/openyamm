"""stills.py <out.png> cells=<clip:frame:az:el:at:size[:persp m]>;... [cols=n] [res=px] [asp=w/h] [model=new|old] [props=1|0]: chosen moments of the GLB with sword and arrows, back faces culled, no floor.
at = x,y,z in metres (z up) or a joint name with an optional shift, B_Head+0,0,.1. model=old is the installed model with its texture (read only)."""
import bpy, math, os, sys
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[1]; A = sys.argv[sys.argv.index('--') + 1:]; out = A[0]; K = dict(a.split('=', 1) for a in A[1:]); old = K.get('model') == 'old'; E = Path('/home/pjasicek/github/OpenYAMM/assets_source/worlds/mm7/models') if old else P / 'work/export'; x_ = '' if old else '_opus'
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30; bpy.ops.import_scene.gltf(filepath=str(E / 'mm7_m398.glb')); arm = next(o for o in S.objects if o.type == 'ARMATURE'); bad = lambda o: o.type == 'MESH' and (o.name.startswith('Icosphere') or any(k in o.name.upper() for k in ('LOD1', 'LOD2', 'LOD3', 'SHADOW')))
for f, b in (('sword', 'Sword'), ('arrows', 'Arrows'), ('arrows_flank', 'ArrowsFlank')) if K.get('props', '1') == '1' else ():
    had = set(S.objects); bpy.ops.import_scene.gltf(filepath=str(E / f'mm7_m398_{f}{x_}.glb')); new = [o for o in S.objects if o not in had]; e = bpy.data.objects.new('h', None); S.collection.objects.link(e); c = e.constraints.new('COPY_TRANSFORMS'); c.target = arm; c.subtarget = b; r = bpy.data.objects.new('t', None); S.collection.objects.link(r); r.parent = e; r.matrix_local = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    for o in new:
        if o.parent is None: m = o.matrix_world.copy(); o.parent = r; o.matrix_local = m
for o in S.objects: o.hide_render = bad(o)
S.render.engine = 'BLENDER_WORKBENCH'; sh = S.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE' if old and K.get('grey') != '1' else 'MATERIAL'; sh.show_cavity = True; sh.show_backface_culling = True; S.display.render_aa = '16'; w = bpy.data.worlds.new('w'); S.world = w; w.color = (.34, .37, .42); S.view_settings.view_transform = 'Standard'
for m in bpy.data.materials:
    n = next((x for x in (m.node_tree.nodes if m.node_tree else []) if x.type == 'BSDF_PRINCIPLED'), None)
    if n and not old: m.diffuse_color = n.inputs[0].default_value[:]
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; arm.animation_data_create(); acts = {x.name.split('_' + arm.name)[0]: x for x in bpy.data.actions}
for t in arm.animation_data.nla_tracks: t.mute = True
H = int(K.get('res', 500)); W = int(H * float(K.get('asp', 1))); S.render.resolution_x, S.render.resolution_y = W, H; cam.data.sensor_fit = 'VERTICAL'; cells = []; tmp = str(P / f'work/tmp/st{os.getpid()}.png')
for spec in K['cells'].split(';'):
    q = spec.split(':'); act = acts[q[0]]; arm.animation_data.action = act
    if act.slots: arm.animation_data.action_slot = act.slots[0]
    f = float(q[1]); S.frame_set(int(f), subframe=f % 1); az, el = math.radians(float(q[2])), math.radians(float(q[3])); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); j, _, sh_ = q[4].partition('+')
    at = Vector(map(float, j.split(','))) if ',' in j else arm.matrix_world @ arm.pose.bones[j].head + Vector(map(float, sh_.split(',')) if sh_ else (0, 0, 0)); size = float(q[5]); cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    if len(q) > 6: D = float(q[6]); cam.data.type = 'PERSP'; cam.data.angle_y = 2 * math.atan(size / 2 / D); cam.location = at + d * D
    else: cam.data.type = 'ORTHO'; cam.data.ortho_scale = size; cam.location = at + d * 6
    S.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp); b = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(b); bpy.data.images.remove(im); cells.append(b.reshape(H, W, 4))
os.remove(tmp); c = int(K.get('cols', len(cells))); r = -(-len(cells) // c); g = np.ones((r * H, c * W, 4), 'f4') * .1
for i, x in enumerate(cells): a, b = divmod(i, c); g[(r - 1 - a) * H:(r - a) * H, b * W:(b + 1) * W] = x
g[..., 3] = 1; im = bpy.data.images.new('s', c * W, r * H); im.pixels.foreach_set(g.ravel()); im.filepath_raw = out if out[0] == '/' else str(P / out); im.file_format = 'PNG'; im.save(); print('PICTURE', im.filepath_raw)
