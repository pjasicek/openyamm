"""Clay or colour views: shot.py <blend> <out.png> [views=front,back,left,right] [zoom=body|head|...] [objs=A,B]
Orthographic, same framing for every view, laid out in one row."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; blend, out = a[:2]; kw = dict(x.split('=', 1) for x in a[2:])
bpy.ops.wm.open_mainfile(filepath=str(Path(blend).resolve()))
sc = bpy.context.scene
Z = {'body': ((0, 0, .90), 1.92), 'head': ((0, -.01, 1.56), .42), 'hand': ((-.66, -.05, .84), .34), 'hook': ((.66, -.05, .80), .4),
     'torso': ((0, 0, 1.18), .80), 'legs': ((0, 0, .45), .98), 'waist': ((0, 0, .95), .56), 'boot': ((.17, 0, .22), .52)}
c, size = Z[kw.get('zoom', 'body')]; res = int(kw.get('res', 700))
if 'at' in kw: c = tuple(float(x) for x in kw['at'].split(','))
if 'size' in kw: size = float(kw['size'])
objs = kw.get('objs', '').split(',') if kw.get('objs') else None
for o in bpy.data.objects:
    if o.type == 'MESH': o.hide_render = bool(objs) and o.name not in objs
    elif o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
import json, gzip
from mathutils.bvhtree import BVHTree
PR = Path(__file__).resolve().parents[1]
if not kw.get('plain') and (PR / 'work/eyes.json').exists() and 'Skin' in bpy.data.objects:      # lips, brows, iris: the clay cannot be judged without them
    exec((PR / 'scripts/face_sculpt.py').read_text()); eye = {k: np.array(v) for k, v in json.loads((PR / 'work/eyes.json').read_text()).items()}; I = bpy.data.images.load(str(PR / 'work/face_tint.png')); E = bpy.data.images.load(str(PR / 'work/eye_tint.png')); paint(bpy.data.objects['Skin'], I, eye, 'skin'); [paint(bpy.data.objects[n], E, eye, 'eye') for n in ('Eye.L', 'Eye.R')]; kw.setdefault('color', 'TEXTURE')
for o in bpy.data.objects:
    if o.type == 'MESH' and 'nh' in o.data.attributes: o.data.normals_split_custom_set_from_vertices([q.vector[:] for q in o.data.attributes['nh'].data])
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
sh.light = 'STUDIO'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.color_type = kw.get('color', 'MATERIAL'); sh.show_shadows = False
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
    sc.render.filepath = f'{Path(out).resolve()}.{len(ims)}.tmp.png'; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(sc.render.filepath); px = np.empty(res * res * 4, 'f4'); im.pixels.foreach_get(px); ims.append(px.reshape(res, res, 4))
row = np.concatenate(ims, 1); im = bpy.data.images.new('o', row.shape[1], res); im.pixels.foreach_set(row.ravel()); im.filepath_raw = str(Path(out).resolve()); im.file_format = 'PNG'; im.save()
import os
for i in range(len(ims)): os.remove(f'{Path(out).resolve()}.{i}.tmp.png')
