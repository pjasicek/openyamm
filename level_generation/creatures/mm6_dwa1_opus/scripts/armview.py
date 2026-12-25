"""The armpits with the arms up, as the game draws them (front faces only, pink = open): rows Attack right arm, Death both arms. Writes review/armpits.png."""
import bpy, math, numpy as np
from pathlib import Path
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/rigged.blend')); sc = bpy.context.scene; o = next(x for x in bpy.data.objects if x.type == 'MESH'); g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); V, W, B, BR = g['v'], g['w'], g['pos'], g['R']; NM = [str(x) for x in g['names']]
for m in o.data.materials: m.use_backface_culling = True
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_backface_culling = True; sh.show_cavity = True; sh.background_type = 'VIEWPORT'; sh.background_color = (1, 0, 1); sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = 640; sc.display.render_aa = '8'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = .42; ims = []
for clip, f, s in (('Attack', 15, 'R'), ('Attack', 19, 'R'), ('Death', 25, 'L'), ('Death', 25, 'R')):
    R, p = c[clip + '|R'][f], c[clip + '|p'][f]; A = R @ BR.transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, B); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; o.data.vertices.foreach_set('co', X.astype('f4').ravel()); o.data.update(); k = 1 if s == 'L' else -1; ch = A[NM.index('B_Spine1')]; ct = Vector(A[NM.index('B_Spine1')] @ np.array([k * .21, .02, .87]) + t[NM.index('B_Spine1')])
    for d in ((k * .7, -1, -.1), (k, 0, -.15), (k * .7, 1, -.1), (k * .5, .3, -1)):
        d = Vector(ch @ np.array(d, float)).normalized(); u = Vector(ch @ np.array([0, 0, 1.])); q = d.to_track_quat('Z', 'Y').to_matrix(); y = (u - d * u.dot(d)).normalized(); x = y.cross(d); q = Matrix((x, y, d)).transposed(); cam.matrix_world = Matrix.Translation(ct + d * 3) @ q.to_4x4(); sc.render.filepath = str(P / 'work/tmp/arm.png'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); a = np.empty(640 * 640 * 4, 'f4'); im.pixels.foreach_get(a); ims.append(a.reshape(640, 640, 4))
r = np.concatenate([np.concatenate(ims[i:i + 4], 1) for i in (12, 8, 4, 0)], 0); im = bpy.data.images.new('o', r.shape[1], r.shape[0]); im.pixels.foreach_set(r.ravel()); im.filepath_raw = str(P / 'review/armpits.png'); im.file_format = 'PNG'; im.save()
