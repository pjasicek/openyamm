"""Film strips from baked vertex positions: strips_np.py <npz> <out.png> [az=35,90] [n=9] tag tag ... One row per tag and view. Blender workbench."""
import bpy, sys, math
import numpy as np
from pathlib import Path
a = sys.argv[sys.argv.index('--') + 1:]; d = np.load(a[0]); out = a[1]; kw = dict(x.split('=') for x in a[2:] if '=' in x); tags = [x for x in a[2:] if '=' not in x]; az = [float(x) for x in kw.get('az', '35,90').split(',')]; n = int(kw.get('n', 9)); Wd = float(kw.get('w', 1.45)); H = float(kw.get('h', 2.0)); cz = float(kw.get('cz', .85))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; F = d['f']; col = d['col'][F[:, 0]]; C = d['pal'] if 'pal' in d.files else np.array([(.35, .5, .5), (.75, .3, .2), (.25, .4, .8)]); mats = []
for c in C: m = bpy.data.materials.new('m'); m.diffuse_color = (*map(float, c), 1); mats.append(m)
base = bpy.data.meshes.new('b'); base.from_pydata(d[tags[0].split(':')[0]][0].tolist(), [], F.tolist())
for m in mats: base.materials.append(m)
def near(x):                                               # only what lies round the joint
    k = np.linalg.norm(x, axis=1) < .29; me = bpy.data.meshes.new('n'); q = k[F].all(1); me.from_pydata(x.tolist(), [], F[q].tolist())
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', col[q].astype('i4')); me.polygons.foreach_set('use_smooth', [True] * int(q.sum())); return me
base.polygons.foreach_set('material_index', col.astype('i4')); base.polygons.foreach_set('use_smooth', [True] * len(F)); r = 0; fo = kw.get('follow')      # follow=<joint>: the camera stays on that joint
if fo: cl = np.load(Path(a[0]).parent / 'clips.npz'); gi = [str(x) for x in np.load(Path(a[0]).parent / 'rig.npz')['names']].index(fo)
for tag in tags:
    tg, _, rg = tag.partition(':'); X = d[tg] - (cl[tg + '|p'][:, gi][:, None] if fo else 0); lo, hi = (map(int, rg.split('-')) if rg else (0, len(X) - 1)); fr = np.unique(np.linspace(lo, hi, n).round().astype(int))
    for z in az:
        q = math.radians(-z); M = np.array([[math.cos(q), -math.sin(q), 0], [math.sin(q), math.cos(q), 0], [0, 0, 1]])
        for k, f in enumerate(fr):
            me = base.copy() if not fo else near(X[f])
            me.vertices.foreach_set('co', (X[f] @ M.T + [k * Wd, 0, -r * H]).astype('f4').ravel()); me.update(); sc.collection.objects.link(bpy.data.objects.new('x', me))
        if fo: r += 1; continue
        me = bpy.data.meshes.new('fl'); me.from_pydata([(-Wd / 2, 3, -r * H), (n * Wd - Wd / 2, 3, -r * H), (n * Wd - Wd / 2, 3, -r * H - .01), (-Wd / 2, 3, -r * H - .01)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new('fl', me)); r += 1
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sc.display.render_aa = '8'; sc.world = bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1); sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; tw, th = n * Wd, r * H; cam.data.ortho_scale = max(tw, th); cam.location = ((n - 1) * Wd / 2, -30, -(r - 1) * H / 2 + cz); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.clip_end = 100
k = min(2500 / tw, 2500 / th); sc.render.resolution_x, sc.render.resolution_y = round(tw * k), round(th * k); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
