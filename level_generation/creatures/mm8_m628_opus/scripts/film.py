"""Films posed vertices (npz with <key>|v (n,verts,3), f, m, mats): film.py <in.npz> <out stem> <keys comma> [views=eyes,side,quarter] [stills=8] [step=1] [cell=300x340] [mp4=1]
eyes: perspective from the victim's eyes, 2.6 m in front of him; side: from his right, the way the sprite shows it. Sheet: one row per key and view; film: keys side by side, views below each other."""
import bpy, math, os, sys, subprocess
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; kv = dict(x.split('=', 1) for x in a[3:]); d = np.load(P / a[0]); KEYS = a[2].split(','); VW = kv.get('views', 'eyes,side').split(','); NS = int(kv.get('stills', 8)); STEP = int(kv.get('step', 1)); W, H = map(int, kv.get('cell', '300x340').split('x')); FR = [int(x) for x in kv['frames'].split(',')] if 'frames' in kv else None
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; COL = dict(boot=(.022, .022, .026), plate=(.40, .40, .39), limb=(.42, .10, .025), wrap=(.02, .02, .022), brass=(.42, .24, .06), redwood=(.26, .05, .015), steel=(.36, .37, .39), steeldark=(.10, .10, .11), string=(.30, .20, .10), shaft=(.45, .30, .16), feather=(.70, .64, .50), point=(.30, .30, .32), bone=(.60, .56, .43), mail=(.13, .10, .075), coat=(.12, .065, .04), belt=(.03, .03, .035), cloth=(.10, .24, .11), glove=(.012, .012, .014), hole=(.01, .008, .006))
me = bpy.data.meshes.new('b'); v0 = d[KEYS[0] + '|v'][0]; me.from_pydata(v0.tolist(), [], d['f'].tolist())
for n in d['mats']: m = bpy.data.materials.new(str(n)); m.diffuse_color = (*COL.get(str(n), (.3, .3, .3)), 1); me.materials.append(m)
me.polygons.foreach_set('material_index', d['m']); sc.collection.objects.link(bpy.data.objects.new('b', me)); fm = bpy.data.meshes.new('fl'); fm.from_pydata([(-3, -3, -.002), (3, -3, -.002), (3, 3, -.002), (-3, 3, -.002)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('fl'); m.diffuse_color = (.20, .21, .22, 1); fm.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('fl', fm))
sc.render.engine = 'BLENDER_WORKBENCH'; s = sc.display.shading; s.light = 'STUDIO'; s.color_type = 'MATERIAL'; s.show_cavity = True; s.show_backface_culling = True; s.background_type = 'VIEWPORT'; s.background_color = (.30, .32, .35); sc.display.render_aa = '8'; sc.world = bpy.data.worlds.new('w'); sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = W, H
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; tmp = str(P / f'work/tmp/film_{os.getpid()}.png')
def shot(k, f, view):
    v = d[k + '|v'][f]; me.vertices.foreach_set('co', v.ravel()); me.update(); z = float(kv.get('zoom', 2.3))
    if view == 'eyes': cam.data.type = 'PERSP'; cam.location = (0, -2.6, 1.62); cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = math.radians(float(kv.get('fov', 52))); dz = float(kv.get('look', 1.0)) - 1.62; cam.rotation_euler = (math.pi / 2 + math.atan2(dz, 2.6), 0, 0)
    elif view == 'top': cam.data.type = 'ORTHO'; cam.data.ortho_scale = z * max(W, H) / H; cam.location = (0, .15, 12); cam.rotation_euler = (0, 0, 0)
    else: az = {'side': -90, 'left': 90, 'quarter': 40, 'quarterR': -40, 'sideq': -62, 'front': 0, 'back': 180}[view]; q = math.radians(az); cam.data.type = 'ORTHO'; cam.data.ortho_scale = z * max(W, H) / H; cam.location = (math.sin(q) * 10, -math.cos(q) * 10, z / 2 - .04); cam.rotation_euler = (math.pi / 2, 0, q)
    sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp); x = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(x); bpy.data.images.remove(im); return x.reshape(H, W, 4)[::-1]
def save(x, path): im = bpy.data.images.new('o', x.shape[1], x.shape[0]); im.pixels.foreach_set(np.ascontiguousarray(x[::-1]).ravel()); im.filepath_raw = str(path); im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
N = {k: len(d[k + '|v']) for k in KEYS}; mp4 = kv.get('mp4', '1') == '1'; C = {}; pick = {k: [min(x, N[k] - 1) for x in FR] if FR else np.linspace(0, N[k] - 1, NS).round().astype(int).tolist() for k in KEYS}
for k in KEYS:
    for f in (range(0, N[k], STEP) if mp4 else []): C[k, f] = np.concatenate([shot(k, f, w) for w in VW])
    for f in pick[k]: C.setdefault((k, f), None)
    for f in pick[k]: C[k, f] = np.concatenate([shot(k, f, w) for w in VW]) if C[k, f] is None else C[k, f]
sep = np.ones((H * len(VW), 6, 4), 'f4') * .6; out = P / a[1]; per = int(kv.get('per', 1)); rows = []
for i in range(0, len(KEYS), per): rows.append(np.concatenate([y for k in KEYS[i:i + per] for f in pick[k] for y in ([C[k, f]] + ([sep] if f == pick[k][-1] else []))], 1)); rows.append(np.ones((4, rows[-1].shape[1], 4), 'f4'))
w = max(r.shape[1] for r in rows); save(np.concatenate([np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0))) for r in rows]), str(out) + '.png')
if mp4:
    q = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W * len(KEYS)}x{H * len(VW)}', '-r', str(30 / STEP), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', str(out) + '.mp4'], stdin=subprocess.PIPE); n = max(max(N.values()) + 12, 60)
    for f in range(0, n, STEP): q.stdin.write((np.concatenate([C[k, min(f, (N[k] - 1) // STEP * STEP)] for k in KEYS], 1).clip(0, 1) * 255).astype('u1').tobytes())
    q.stdin.close(); q.wait()
if os.path.exists(tmp): os.remove(tmp)
print('WROTE', out, KEYS, [pick[k] for k in KEYS][:2])
