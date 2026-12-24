"""My model over the masters: over.py <blend> <out.png> [body|head] [objs=A,B] [views=...]. Same framing as the master pictures, so the outlines can be compared
pixel by pixel. Top row: master beside clay; bottom row: master with my outline in red."""
import bpy, sys, math, json
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; blend, out = a[:2]; kind = a[2] if len(a) > 2 else 'body'
kw = dict(x.split('=', 1) for x in a[3:])
bpy.ops.wm.open_mainfile(filepath=str(P / blend)); sc = bpy.context.scene
objs = kw['objs'].split(',') if 'objs' in kw else None
for o in list(bpy.data.objects):
    if o.type == 'MESH': o.hide_render = bool(objs) and o.name.split('.')[0] not in objs
    elif o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
# view: file, azimuth, elevation, width, height, pixels per metre, x of the body's middle, y of the reference height, that height (m), depth offset
FR = json.loads((P / 'scripts/frames.json').read_text())[kind]
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.color_type = 'MATERIAL'
sc.display.render_aa = '8'; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
def load(f):
    im = bpy.data.images.load(str(f)); w, h = im.size; p = np.empty(w * h * 4, 'f4'); im.pixels.foreach_get(p); return p.reshape(h, w, 4)
ims = []; iou = []
for v in (kw['views'].split(',') if 'views' in kw else FR):
    q = FR[v]; w, h = q['size']; az, el = math.radians(q['az']), math.radians(q.get('el', 0)); s = q['ppm']; sc.render.resolution_x, sc.render.resolution_y = w, h
    cam.data.ortho_scale = max(w, h) / s; d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); r = Vector((math.cos(az), math.sin(az), 0)); u = d.cross(r)
    c = Vector(q['ref']); cam.location = c + r * ((w / 2 - q['px'][0]) / s) + u * ((q['px'][1] - h / 2) / s) + d * 5
    sc.render.filepath = str(P / f'work/tmp/over_{Path(out).stem}_{v}.png'); bpy.ops.render.render(write_still=True)
    m = load(P / q['file']); r_ = load(sc.render.filepath); am, ar = m[..., 3] > .5, r_[..., 3] > .5; iou.append((v, round(float((am & ar).sum() / (am | ar).sum()), 3)))
    bg = np.array([.35, .37, .40]); f = lambda x: np.dstack([x[..., :3] * x[..., 3:] + bg * (1 - x[..., 3:]), np.ones((h, w))]); mm, rr = f(m), f(r_)
    e = np.zeros((h, w), bool); e[2:-2, 2:-2] = ar[2:-2, 2:-2] & ~(ar[4:, 2:-2] & ar[:-4, 2:-2] & ar[2:-2, 4:] & ar[2:-2, :-4])
    ov = mm.copy(); ov[e] = [1, 0, 0, 1]; ims.append(np.concatenate([mm, rr, ov], 1))
if kind == 'body': row = np.concatenate(ims, 1)
else: row = np.concatenate(ims[::-1], 0)
st = int(kw.get('step', 2)); row = row[:row.shape[0] // st * st, :row.shape[1] // st * st]; row = row.reshape(row.shape[0] // st, st, row.shape[1] // st, st, 4).mean((1, 3))
im = bpy.data.images.new('o', row.shape[1], row.shape[0]); im.pixels.foreach_set(row.astype('f4').ravel()); im.filepath_raw = str(P / out); im.file_format = 'PNG'; im.save(); print('IOU', iou)
