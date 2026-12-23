"""Clay or colour views: shot.py <blend> <out.png> [views=front,back,left,right] [zoom=body|head|...] [objs=A,B]
Several shots in one run: separate their arguments with a single +. Orthographic, same framing for every view, laid out in one row."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
ALL = sys.argv[sys.argv.index('--') + 1:]; JOBS = [[]]
for x in ALL: JOBS.append([]) if x == '+' else JOBS[-1].append(x)
LASTB = None
for a in JOBS:
    blend, out = a[:2]; kw = dict(x.split('=', 1) for x in a[2:])
    if blend != LASTB: bpy.ops.wm.open_mainfile(filepath=str(Path(blend).resolve())); LASTB = blend
    sc = bpy.context.scene
    Z = {'body': ((0, 0, .90), 1.92), 'head': ((0, -.01, 1.62), .46), 'handr': ((-.62, -.05, .88), .30), 'handl': ((.62, -.05, .88), .30),
         'torso': ((0, 0, 1.22), .86), 'legs': ((0, 0, .45), .98), 'waist': ((0, 0, .95), .56), 'boot': ((.17, 0, .22), .52)}
    c, size = Z[kw.get('zoom', 'body')]; res = int(kw.get('res', 700))
    if 'at' in kw: c = tuple(float(x) for x in kw['at'].split(','))
    if 'size' in kw: size = float(kw['size'])
    objs = kw.get('objs', '').split(',') if kw.get('objs') else None
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = bool(objs) and o.name not in objs
        elif o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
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
        sc.render.filepath = str(Path(out).resolve()) + f'.{len(ims)}.tmp.png'; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(sc.render.filepath); px = np.empty(res * res * 4, 'f4'); im.pixels.foreach_get(px); ims.append(px.reshape(res, res, 4)); bpy.data.images.remove(im); Path(sc.render.filepath).unlink()
    row = np.concatenate(ims, 1); im = bpy.data.images.new('o', row.shape[1], res); im.pixels.foreach_set(row.ravel()); im.filepath_raw = str(Path(out).resolve()); im.file_format = 'PNG'; im.save()
