"""blender -b --factory-startup -P board.py -- <glb> <spec.json> <out.png> <view,view> [cell w] [cell h]: rows = clips, columns = chosen frames.
spec: {"rows": [[label, clip, [frame, ...], [column label, ...]], ...]}. Views: eye = from the victim's eyes (2.6 m in front, 1.45 m up), side = from his right, sideL, top, quarter, back."""
import bpy, json, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; glb, spec, out, views = a[:4]; W, H = (int(a[4]), int(a[5])) if len(a) > 5 else (210, 250); rows = json.loads(Path(spec).read_text())['rows']
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30; bpy.ops.import_scene.gltf(filepath=glb); arm = next(o for o in S.objects if o.type == 'ARMATURE')
for o in S.objects:
    if o.type == 'MESH' and o.name.startswith('Icosphere'): o.hide_render = True
S.render.engine = 'BLENDER_WORKBENCH'; sh = S.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_shadows = False; S.display.render_aa = '8'; w = bpy.data.worlds.new('w'); S.world = w; w.color = (.10, .115, .135); S.view_settings.view_transform = 'Standard'
for m in bpy.data.materials:
    n = next((x for x in (m.node_tree.nodes if m.node_tree else []) if x.type == 'BSDF_PRINCIPLED'), None)
    if n: m.diffuse_color = n.inputs[0].default_value[:]
bpy.ops.mesh.primitive_grid_add(x_subdivisions=1, y_subdivisions=1, size=12, location=(0, 0, -.002)); fl = bpy.context.object; fm = bpy.data.materials.new('f'); fm.diffuse_color = (.05, .06, .075, 1); fl.data.materials.append(fm)
for i in range(-6, 7):      # half-metre lines on the floor
    for ax in (0, 1): bpy.ops.mesh.primitive_plane_add(size=1, location=((i * .5, 0, -.0012) if ax else (0, i * .5, -.0012))); q = bpy.context.object; q.scale = (.006, 6, 1) if ax else (6, .006, 1); lm = bpy.data.materials.get('l') or bpy.data.materials.new('l'); lm.diffuse_color = (.13, .15, .18, 1); q.data.materials.append(lm)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; S.render.resolution_x, S.render.resolution_y = W, H; S.render.image_settings.file_format = 'PNG'
CAM = dict(front=((0, -6, .95), (0, 0, .95), 2.5), eye=((0, -2.6, 1.45), (0, 0, .95), None), side=((-6, -.28, .95), (0, -.28, .95), 2.5), sideL=((6, -.28, .95), (0, -.28, .95), 2.5), sfront=((0, -6, .8), (0, 0, .8), 2.0), sside=((-6, 0, .8), (0, 0, .8), 2.0), sback=((0, 6, .8), (0, 0, .8), 2.0), ffront=((-.12, -6, .74), (-.12, 0, .74), 1.75), fside=((-6, .12, .74), (0, .12, .74), 1.75), floor=((-2.2, -2.4, 1.5), (-.1, .12, .62), None), quarter=((-2.2, -2.4, 1.6), (0, 0, .9), None), top=((0, -.001, 6), (0, 0, 0), 2.4), back=((0, 3, 1.5), (0, 0, .95), None))
acts = {x.name.split('_' + arm.name)[0]: x for x in bpy.data.actions}; arm.animation_data_create()
for t in arm.animation_data.nla_tracks: t.mute = True
nc = max(len(r[2]) for r in rows); vs = views.split(','); LH = 14; f = str(Path(out).with_suffix('.cell.png')); sheet = np.ones((len(rows) * len(vs) * (H + LH), nc * W, 3), 'f4') * .08; TXT = []
for i, (lab, clip, fr, cl) in enumerate(rows):
    act = acts[clip]; arm.animation_data.action = act
    if hasattr(arm.animation_data, 'action_slot') and act.slots: arm.animation_data.action_slot = act.slots[0]
    for j, v in enumerate(vs):
        pos, to, orth = CAM[v]; cam.location = pos; cam.rotation_euler = (Vector(to) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); cam.data.type = 'ORTHO' if orth else 'PERSP'; cam.data.ortho_scale = orth or 1; cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = .84 if v == 'eye' else .66 if v == 'quarter' else .52 if v == 'floor' else 1.05; r = i * len(vs) + j
        for c, k in enumerate(fr):
            S.frame_set(int(k)); S.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); p = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(p); bpy.data.images.remove(im); y = r * (H + LH) + LH; sheet[y:y + H, c * W:(c + 1) * W] = p.reshape(H, W, 4)[::-1, :, :3]; TXT.append((c * W + 3, r * (H + LH) + 1, (lab + '  ' if c == 0 else '') + cl[c]))
im = bpy.data.images.new('o', sheet.shape[1], sheet.shape[0]); im.pixels.foreach_set(np.concatenate([sheet[::-1], np.ones(sheet.shape[:2] + (1,), 'f4')], 2).ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); Path(out).with_suffix('.txt.json').write_text(json.dumps(TXT)); Path(f).unlink(); print('SHEET', out, sheet.shape)
