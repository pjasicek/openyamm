"""hand_view.py <out.png>: the two bare hands of work/body.blend with the sickle in the grip, before the garments are built."""
import bpy, sys, json, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; out = sys.argv[-1]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/body.blend')); b = bpy.data.objects['Body']; m = b.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = 2
import bmesh; bm = bmesh.new(); bm.from_mesh(b.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if abs(v.co.x) < .28], context='VERTS'); bm.to_mesh(b.data); bm.free()
for p in b.data.polygons: p.use_smooth = True
k = bpy.data.materials.new('skin'); k.diffuse_color = (.17, .29, .045, 1); b.data.materials.clear(); b.data.materials.append(k)
with bpy.data.libraries.load(str(Path(__file__).resolve().parents[1] / 'work/sickle.blend') if (P / 'work/sickle.blend').exists() else '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/sickle.blend') as (a, c): c.objects = ['Sickle']
o = c.objects[0]; bpy.context.scene.collection.objects.link(o); G = {k: np.array(v) for k, v in json.loads((P / 'work/grip.json').read_text()).items()}; un = lambda v: v / np.linalg.norm(v); F = un(G['along']); T = un(G['axis'] - F * (G['axis'] @ F)); M = np.c_[F, T, np.cross(F, T)]
v = np.array([x.co[:] for x in o.data.vertices]) @ M.T + G['centre']; o.data.vertices.foreach_set('co', v.astype('f4').ravel()); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/tmp/hand_view.blend'))
J = json.loads((P / 'work/body_joints.json').read_text()); c1 = G['centre']; c2 = np.array(J['finger3-1.L'][0]); im = []
for c, vs in ((c1, 'front,left,right,-150/-10'), (c2, 'front,left,right,back')):
    sys.argv = ['b', '--', str(P / 'work/tmp/hand_view.blend'), str(P / 'work/tmp/hv.png'), 'views=' + vs, 'at=' + ','.join(f'{x:.3f}' for x in c), 'size=.22', 'res=650', 'objs=Body,Sickle']; exec(compile((Path(__file__).parent / 'shot.py').read_text(), 'shot', 'exec'), {'__file__': str(Path(__file__).parent / 'shot.py')})
    i = bpy.data.images.load(str(P / 'work/tmp/hv.png'), check_existing=False); px = np.empty(i.size[0] * i.size[1] * 4, 'f4'); i.pixels.foreach_get(px); im.append(px.reshape(i.size[1], i.size[0], 4))
im = np.concatenate(im[::-1], 0); o = bpy.data.images.new('o2', im.shape[1], im.shape[0]); o.pixels.foreach_set(im.ravel()); o.filepath_raw = out; o.file_format = 'PNG'; o.save()
