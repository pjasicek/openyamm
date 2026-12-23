"""run_strip.py <out.png> <front|side> <clip> name=glb[:tier] ...: one row per model, eight even moments of the clip, still camera, a thin line at the mean height of the head joint and, from the front, at its mean side place. HEAD_BOB.md asks for it."""
import bpy, sys, math; from pathlib import Path; import numpy as np; from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; out, view, clip = a[:3]; N, S = 8, 400; HT = 560; rows = []; q_ = (P / 'scripts/headcmp.py').read_text(); exec(q_[q_.index('import json, struct\ndef apart'):q_.index('\nS = int(')])
for name, spec in (x.split('=', 1) for x in a[3:]):
    glb, _, tier = spec.partition(':'); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; src = apart(str(P / glb), str(P / f'work/tmp/{Path(out).stem}_{name}')); bpy.ops.import_scene.gltf(filepath=src); Path(src).unlink(); ms = [o for o in bpy.data.objects if o.type == 'MESH']
    body = max((o for o in ms if 'LOD' not in o.name and 'Shadow' not in o.name and 'Icosphere' not in o.name), key=lambda o: len(o.data.polygons)); [bpy.data.objects.remove(o) for o in ms if o != body]; arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); arm.animation_data_create(); [arm.animation_data.nla_tracks.remove(t) for t in list(arm.animation_data.nla_tracks)]; act = next(x for n_ in (clip, 'Jog') for x in bpy.data.actions if x.name.split('_')[0] == n_); arm.animation_data.action = act; arm.hide_render = True
    if act.slots: arm.animation_data.action_slot = act.slots[0]
    for s in body.material_slots:
        nt = s.material.node_tree; im_ = next((l.from_node for l in nt.links if l.to_socket.name == 'Base Color' and l.from_node.type == 'TEX_IMAGE'), None) or next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
        if tier and 'head' not in s.material.name.lower(): im_.image = bpy.data.images.load(str(P / f'work/maps/tier_arc1_{tier}.png'))
        nt.nodes.active = im_
    f0, f1 = act.frame_range; head = next(b.name for b in arm.pose.bones if b.name.endswith('Head')); fr = [f0 + (f1 - f0) * k / 32 for k in range(32)]; Q = []
    for f in fr: sc.frame_set(int(f), subframe=f % 1); Q.append(arm.matrix_world @ arm.pose.bones[head].head)
    Q = np.array(Q); h = Q[:, 2].mean(); fw = 1.35 if view == 'side' else 1.15; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_backface_culling = True; sc.display.render_aa = '8'; sc.world = bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.3, .34, .4); sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; H = h / 1.545 * 1.95; cam.data.ortho_scale = H; sc.render.resolution_x, sc.render.resolution_y = S, HT; c = Vector((Q[:, 0].mean(), Q[:, 1].mean() if view == 'side' else 0, H * .47)); d = Vector((1, 0, 0)) if view == 'side' else Vector((0, -1, 0)); cam.location = c + d * 10; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); row = []
    for k in range(N):
        f = fr[k * 4]; sc.frame_set(int(f), subframe=f % 1); sc.render.filepath = str(P / f'work/tmp/{Path(out).stem}_t.png'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(S * HT * 4, 'f4'); im.pixels.foreach_get(x); bpy.data.images.remove(im); x = x.reshape(HT, S, 4); y = int((h - (c.z - H / 2)) / H * HT); x[y, ::2, :3] = 1
        if view == 'front': x[::2, S // 2, :3] = 1
        row.append(x)
    rows.append(np.concatenate(row, 1)); print('ROW', name, 'head', round(h, 3), 'up mm', np.round((Q[::2, 2] - h) * 1000).astype(int).tolist(), 'side mm', np.round((Q[::2, 0] - Q[:, 0].mean()) * 1000).astype(int).tolist())
A = np.concatenate(rows[::-1], 0); A[..., 3] = 1; im = bpy.data.images.new('o', A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = str(P / out); im.file_format = 'PNG'; im.save(); print('STRIP', out)
