"""Grey and coloured pictures of the bow at rest and drawn (Blender, workbench): bow_shots.py -> review/stop0/bow_*.png. Poses come from work/bow_pose.npz (bow_pose.py)."""
import bpy, math, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; OUT = sys.argv[-1] if sys.argv[-1].startswith('stop') else 'stop0'; d = np.load(P / 'work/bow_pose.npz'); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
COL = dict(plate=(.40, .40, .39), limb=(.42, .10, .025), wrap=(.02, .02, .022), brass=(.42, .24, .06), redwood=(.27, .055, .018), steel=(.36, .37, .39), steeldark=(.10, .10, .11), string=(.16, .10, .055), shaft=(.30, .19, .10), feather=(.66, .60, .48), point=(.30, .30, .32)); names = [str(x) for x in d['mats']]
def obj(k, clay):
    me = bpy.data.meshes.new(k); me.from_pydata(d[k].tolist(), [], d['f'].tolist())
    for n in names: m = bpy.data.materials.new(n); m.diffuse_color = (.42, .41, .39, 1) if clay else (*COL[n], 1); me.materials.append(m)
    me.polygons.foreach_set('material_index', d['m']); o = bpy.data.objects.new(k, me); sc.collection.objects.link(o); return o
sc.render.engine = 'BLENDER_WORKBENCH'; s = sc.display.shading; s.light = 'STUDIO'; s.color_type = 'MATERIAL'; s.show_cavity = True; s.show_backface_culling = True; s.background_type = 'VIEWPORT'; s.background_color = (.16, .17, .19); sc.display.render_aa = '16'; sc.world = bpy.data.worlds.new('w'); sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
def shot(out, k, clay, az, el, c, h, W, H):
    for o in [o for o in sc.collection.objects if o != cam]: bpy.data.objects.remove(o)
    obj(k, clay); az, el = math.radians(az), math.radians(el); c = np.array(c, float); dirv = np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)]); cam.location = c + dirv * 8; cam.rotation_euler = (math.pi / 2 - el, 0, az); cam.data.ortho_scale = h * max(W, H) / H; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.filepath = out; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(out); a = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(H, W, 4)
def sheet(name, cells):
    a = np.concatenate([shot(str(P / 'work/tmp/shot.png'), *c) for c in cells], 1); im = bpy.data.images.new('o', a.shape[1], a.shape[0]); im.pixels.foreach_set(a.ravel()); im.filepath_raw = str(P / f'review/{OUT}/{name}.png'); im.file_format = 'PNG'; im.save(); print('WROTE', name, a.shape)
W, H = 560, 1300
for nm, clay in (('bow_grey', 1), ('bow_colour', 0)): sheet(nm, [('rest', clay, 90, 0, (0, .10, 0), 1.62, 560, H), ('half', clay, 90, 0, (0, .10, 0), 1.62, 760, H), ('full', clay, 90, 0, (0, .20, 0), 1.62, 900, H), ('full', clay, 0, 0, (0, 0, 0), 1.62, 300, H), ('full', clay, 145, 8, (0, .2, 0), 1.62, 640, H)])
sheet('bow_parts', [('full', 0, 90, 0, (0, -.03, .22), .48, 800, 800), ('rest', 0, 90, 0, (0, .17, .69), .34, 800, 800), ('full', 0, 90, 0, (0, .22, .65), .34, 800, 800), ('rest', 0, 40, 15, (0, -.05, .2), .48, 800, 800), ('rest', 0, 50, 20, (0, .06, -.6), .48, 800, 800)])
