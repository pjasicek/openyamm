"""shots.py <out.png> <cols> <cell w>x<cell h> <spec.json>: Workbench clay pictures of numpy meshes, one sheet.
spec: {"shots":[{"mesh":"file.npz","az":0,"el":0,"at":[x,y,z],"size":m,"label":"..."}]}; npz holds v, f and optionally c (face or vertex colour) and smooth angle. az 0 = front (-Y), 90 = his left."""
import bpy, sys, json, math, os
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; out, cols, cell, spec = a[0], int(a[1]), a[2], json.loads(open(a[3]).read()); W, H = map(int, cell.split('x'))
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'BLENDER_WORKBENCH'; sh = S.display.shading; sh.light = 'STUDIO'; sh.color_type = 'VERTEX'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_backface_culling = True; S.display.render_aa = '8'; S.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); S.world = w; w.color = (.16, .18, .21); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; S.render.resolution_x, S.render.resolution_y = W, H; cam.data.sensor_fit = 'VERTICAL'
S.render.image_settings.file_format = 'PNG'; objs = {}
def get(p):
    if p in objs: return objs[p]
    g = np.load(p); v, f = g['v'], g['f']; m = bpy.data.meshes.new(p); m.from_pydata(v.tolist(), [], [[int(i) for i in q if i >= 0] for q in f]); m.update()
    for q in m.polygons: q.use_smooth = True
    c = m.color_attributes.new('c', 'BYTE_COLOR', 'CORNER'); col = g['c'] if 'c' in g.files else np.tile([.52, .52, .52], (len(f), 1)); lp = np.concatenate([np.repeat(k, q.loop_total) for k, q in enumerate(m.polygons)]); vi = np.empty(len(m.loops), int); m.loops.foreach_get('vertex_index', vi)
    cc = col[lp] if len(col) == len(f) else col[vi]; c.data.foreach_set('color', np.c_[cc, np.ones(len(cc))].ravel()); m.color_attributes.active_color = c
    if 'sharp' in g.files: m.set_sharp_from_angle(angle=math.radians(float(g['sharp'])))
    o = bpy.data.objects.new(p, m); S.collection.objects.link(o); objs[p] = o; return o
cells = []
for q in spec['shots']:
    for o in objs.values(): o.hide_render = True
    for p in ([q['mesh']] if isinstance(q['mesh'], str) else q['mesh']): get(p).hide_render = False
    A, E = math.radians(q.get('az', 0)), math.radians(q.get('el', 0)); d = Vector((math.sin(A) * math.cos(E), -math.cos(A) * math.cos(E), math.sin(E))); cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); at = Vector(q['at']); pr = q.get('persp')
    if pr: cam.data.type = 'PERSP'; cam.data.angle_y = 2 * math.atan(q['size'] / 2 / pr); cam.location = at + d * pr
    else: cam.data.type = 'ORTHO'; cam.data.ortho_scale = q['size']; cam.location = at + d * 6
    cam.data.clip_start = .02; S.render.filepath = out + f'.cell{os.getpid()}.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(S.render.filepath); px = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(px); bpy.data.images.remove(im); cells.append(px.reshape(H, W, 4)); os.remove(S.render.filepath)
R = -(-len(cells) // cols); sheet = np.ones((R * H, cols * W, 4), 'f4') * .08
for i, x in enumerate(cells): r, c = divmod(i, cols); sheet[(R - 1 - r) * H:(R - r) * H, c * W:(c + 1) * W] = x
sheet[..., 3] = 1; im = bpy.data.images.new('s', cols * W, R * H); im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); print('PICTURE', out, cols * W, R * H)
