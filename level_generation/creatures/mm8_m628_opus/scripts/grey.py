"""clay.py <out.png> <part files,comma> which=low|high view=az:el[,..] at=x,y,z size=<m> res=<px> [persp=<m>] [only=a,b] [skip=a,b] [cols=n] [cull=0|1]: grey pictures of the sculpted parts (Blender, workbench)."""
import bpy, math, sys, os
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; A = sys.argv[sys.argv.index('--') + 1:]; out = A[0]; files = A[1].split(','); K = dict(a.split('=') for a in A[2:])
COL = dict(steel=(.50, .52, .55), gold=(.72, .55, .25), bone=(.78, .72, .60), cloth=(.42, .42, .58), flesh=(.55, .22, .16), dark=(.10, .08, .08), feather=(.85, .85, .9), wood=(.5, .38, .28))
def kind(n):
    k = n.split('.')[0]
    return next((c for w, c in (('Dark', 'dark'), ('Breech', 'cloth'), ('Lining', 'dark'), ('Mail', 'steel'), ('Coat', 'wood'), ('Belt', 'dark'), ('Button', 'gold'), ('Buckle', 'gold'), ('Glove', 'dark'), ('Boot', 'dark'), ('Shoe', 'dark'), ('Band', 'steel'), ('Rim', 'gold'), ('Ring', 'gold'), ('Pommel', 'gold'), ('Helm', 'steel'), ('Cuir', 'steel'), ('Cuff', 'steel'), ('Hand', 'steel'), ('Finger', 'steel'), ('Boot', 'steel'), ('Blade', 'steel'), ('Guard', 'steel'), ('Lining', 'dark'), ('Plug', 'dark'), ('Sinew', 'flesh'), ('Grip', 'dark'), ('Feather', 'feather'), ('Shaft', 'wood')) if k.startswith(w)), 'bone')
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; tot = 0; lo_ = K.get('which', 'low')[0]; pts = []
for f in files:
    z = np.load(P / f'work/{f}.npz', allow_pickle=True)
    for n in map(str, z['names']):
        if ('only' in K and not any(n.startswith(x) for x in K['only'].split(','))) or ('skip' in K and any(n.startswith(x) for x in K['skip'].split(','))): continue
        for side in ((1, -1) if n.endswith('.L') and K.get('mirror', '0') == '1' else (1,)):
            v, t = np.asarray(z[f'{n}|{lo_}v'], float) * [side, 1, 1], z[f'{n}|{lo_}f']; t = t if side > 0 else t[:, ::-1]; tot += len(t); pts.append(v); me = bpy.data.meshes.new(n); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype('f4').ravel()); me.loops.add(len(t) * 3); me.loops.foreach_set('vertex_index', t.astype('i4').ravel()); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(len(t), dtype='i4') * 3); me.polygons.foreach_set('loop_total', np.full(len(t), 3, 'i4')); me.update(); me.validate()
            o = bpy.data.objects.new(n, me); S.collection.objects.link(o); m = bpy.data.materials.get(kind(n)) or bpy.data.materials.new(kind(n)); m.diffuse_color = (*COL[kind(n)], 1); me.materials.append(m)
            me.polygons.foreach_set('use_smooth', np.ones(len(t), bool)); me.update()
            if lo_ == 'l' and K.get('smooth', '1') == '1':
                thr = -.1 if n.startswith(('Rim', 'Sinew', 'Bone.rib', 'Finger', 'Shaft', 'Bone.neck', 'Grip')) else .5; fn = np.empty(len(t) * 3, 'f4'); me.polygons.foreach_get('normal', fn); fn = fn.reshape(-1, 3); ar = np.empty(len(t), 'f4'); me.polygons.foreach_get('area', ar); at = [[] for _ in v]
                for i, q in enumerate(t):
                    for x in q: at[x].append(i)
                N = np.empty((len(t) * 3, 3), 'f4')
                for i, q in enumerate(t):
                    for k_, x in enumerate(q): j = [a for a in at[x] if fn[a] @ fn[i] > thr]; s = (fn[j] * ar[j][:, None]).sum(0); N[i * 3 + k_] = s / (np.linalg.norm(s) + 1e-12)
                me.normals_split_custom_set(N)
print('TRIANGLES', tot, flush=True); pts = np.concatenate(pts)
S.render.engine = 'BLENDER_WORKBENCH'; sh = S.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.cavity_ridge_factor = 1.2; sh.cavity_valley_factor = 1.6; sh.show_shadows = True; sh.shadow_intensity = .35; sh.show_backface_culling = K.get('cull', '1') == '1'; S.display.render_aa = '16'; S.display.light_direction = (-.45, .55, .7)
w = bpy.data.worlds.new('w'); S.world = w; w.color = (.28, .29, .31); S.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; res = int(K.get('res', 700)); asp = float(K.get('asp', 1)); W, H = int(res * asp), res; S.render.resolution_x, S.render.resolution_y = W, H; at = Vector(map(float, K['at'].split(','))) if 'at' in K else Vector((pts.min(0) + pts.max(0)) / 2); size = float(K.get('size', np.ptp(pts, 0).max() * 1.06)); cam.data.sensor_fit = 'VERTICAL'; cells = []
for v in K.get('view', '0:0,40:5,90:0,180:0').split(','):
    az, el = map(float, v.split(':')); a, e = math.radians(az), math.radians(el); q = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); cam.rotation_euler = q.to_track_quat('Z', 'Y').to_euler()
    if 'persp' in K: cam.data.type = 'PERSP'; D = float(K['persp']); cam.data.angle_y = 2 * math.atan(size / 2 / D); cam.location = at + q * D
    else: cam.data.type = 'ORTHO'; cam.data.ortho_scale = size; cam.location = at + q * 6
    S.render.filepath = str(P / f'work/tmp/cell{os.getpid()}.png'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(S.render.filepath); b = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(b); bpy.data.images.remove(im); cells.append(b.reshape(H, W, 4))
os.remove(P / f'work/tmp/cell{os.getpid()}.png'); c = int(K.get('cols', len(cells))); r = -(-len(cells) // c); sh_ = np.ones((r * H, c * W, 4), 'f4') * .1
for i, x in enumerate(cells): a, b = divmod(i, c); sh_[(r - 1 - a) * H:(r - a) * H, b * W:(b + 1) * W] = x
im = bpy.data.images.new('s', c * W, r * H); im.pixels.foreach_set(sh_.ravel()); im.filepath_raw = str(P / out); im.file_format = 'PNG'; im.save(); print('PICTURE', P / out)
