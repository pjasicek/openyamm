"""Clay or colour views: shot.py <blend> <out.png> [views=front,back,left,right] [zoom=body|head|...] [objs=A,B]
Orthographic, same framing for every view, laid out in one row."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; import os; blend, out = a[:2]; kw = dict(x.split('=', 1) for x in a[2:])
bpy.ops.wm.open_mainfile(filepath=str(Path(blend).resolve()))
sc = bpy.context.scene
Z = {'body': ((0, 0, .90), 1.92), 'head': ((0, -.01, 1.62), .46), 'hand': ((-.66, -.05, .84), .34), 'hook': ((.66, -.05, .80), .4),
     'torso': ((0, 0, 1.22), .86), 'legs': ((0, 0, .45), .98), 'waist': ((0, 0, .95), .56), 'boot': ((.17, 0, .22), .52)}
c, size = Z[kw.get('zoom', 'body')]; res = int(kw.get('res', 700))
if 'at' in kw: c = tuple(float(x) for x in kw['at'].split(','))
if 'size' in kw: size = float(kw['size'])
objs = kw.get('objs', '').split(',') if kw.get('objs') else None
if 'dagger' in kw:                                          # the installed dagger in the grip of the rest pose
    import json; P = Path(__file__).resolve().parents[1]; G = {k: np.array(v) for k, v in json.loads((P / 'work/grip.json').read_text()).items()}; F = G['along'] - G['axis'] * (G['along'] @ G['axis']); F /= np.linalg.norm(F); N = np.cross(G['axis'], F)
    bpy.ops.import_scene.gltf(filepath=kw['dagger']); d = next(o for o in bpy.context.selected_objects if o.type == 'MESH' and 'LOD' not in o.name and 'Shadow' not in o.name)
    for o in list(bpy.context.selected_objects):
        if o is not d: bpy.data.objects.remove(o)
    v = np.array([x.co[:] for x in d.data.vertices]); v = np.c_[v[:, 0], v[:, 2], -v[:, 1]] @ np.stack([F * .87 + N * .5, G['axis'], np.cross(F * .87 + N * .5, G['axis'])]) + G['centre']; d.parent = None; d.matrix_world.identity(); d.data.vertices.foreach_set('co', v.ravel().astype('f4')); d.data.update(); d.name = 'Dagger'
for o in bpy.data.objects:
    if o.type == 'MESH': o.hide_render = bool(objs) and o.name not in objs or o.name in kw.get('hide', '').split(',')
    elif o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
sh.light = 'STUDIO'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.color_type = kw.get('color', 'MATERIAL'); sh.show_shadows = False; sh.show_specular_highlight = 'gloss' in kw
sh.show_object_outline = False
for o in bpy.data.objects:                                  # the face shows its preview colours
    if o.type == 'MESH' and 'Tone' in o.data.color_attributes and 'tone' in kw: sh.color_type = 'VERTEX'; o.data.color_attributes.active_color = o.data.color_attributes['Tone']
if sh.color_type == 'VERTEX':
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'Tone' not in o.data.color_attributes and o.data.materials:
            q = o.data.color_attributes.new('Tone', 'FLOAT_COLOR', 'CORNER'); c_ = np.concatenate([np.tile(o.data.materials[p.material_index].diffuse_color[:], (len(p.vertices), 1)) for p in o.data.polygons]); q.data.foreach_set('color', c_.astype('f4').ravel()); o.data.color_attributes.active_color = q
sh.show_object_outline = False; sc.display.render_aa = '8'
if kw.get('wire'):
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and not o.hide_render:
            w = o.copy(); w.data = o.data.copy(); sc.collection.objects.link(w); w.modifiers.clear()
            m = w.modifiers.new('w', 'WIREFRAME'); m.thickness = .0012; m.use_replace = True; m.offset = 1
            k = bpy.data.materials.new('w'); k.diffuse_color = (0, 0, 0, 1); w.data.materials.clear(); w.data.materials.append(k)
sc.view_settings.view_transform = 'Standard'; sc.world = sc.world or bpy.data.worlds.new('w')
sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = size; sc.render.resolution_x = sc.render.resolution_y = res
VIEW = {'front': (0, 0), 'back': (180, 0), 'left': (90, 0), 'right': (-90, 0), 'tq': (35, 5), 'tqr': (-35, 5), 'top': (20, 40), 'btq': (145, 5), 'low': (-25, -20), 'btqr': (-145, 5)}
ims = []
for v in kw.get('views', 'front,back,left,right').split(','):
    az, el = VIEW[v] if v in VIEW else (float(x) for x in v.split('/'))
    az, el = math.radians(az), math.radians(el)
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))      # +90 = his left side
    cam.location = Vector(c) + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_thf_opus/work/tmp/shot_{os.getpid()}_{len(ims)}.png'; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(sc.render.filepath); px = np.empty(res * res * 4, 'f4'); im.pixels.foreach_get(px); os.unlink(sc.render.filepath); ims.append(px.reshape(res, res, 4))
row = np.concatenate(ims, 1); im = bpy.data.images.new('o', row.shape[1], res); im.pixels.foreach_set(row.ravel()); im.filepath_raw = str(Path(out).resolve()); im.file_format = 'PNG'; im.save()
