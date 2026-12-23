"""As the game draws it: back faces culled over magenta, so every hole shows as magenta inside the figure.
cull.py <out.png> clip:frame:azimuth/elevation[:x,y,z:size] ...  (without x,y,z the whole body)"""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/rigged.blend')); sc = bpy.context.scene; o = bpy.data.objects['Peasant']; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); V, W, me = g['v'], g['w'], o.data; o.vertex_groups.clear()
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_backface_culling = True; sh.background_type = 'VIEWPORT'; sh.background_color = (.1, .1, .1) if a[0].count('grey') else (1, 0, 1); sc.view_settings.view_transform = 'Standard'; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; S = 640; sc.render.resolution_x = sc.render.resolution_y = S; G = np.ones((S, S * (len(a) - 1), 4), 'f4')
for k, spec in enumerate(a[1:]):
    q = spec.split(':'); f = int(q[1]); az, el = (math.radians(float(x)) for x in q[2].split('/')); A = c[q[0] + '|R'][f] @ g['R'].transpose(0, 2, 1); t = c[q[0] + '|p'][f] - np.einsum('jab,jb->ja', A, g['pos']); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; me.vertices.foreach_set('co', X.astype('f4').ravel()); me.update()
    if len(q) > 3: i = np.argmin(((V - [float(x) for x in q[3].split(',')]) ** 2).sum(1)); at = Vector(X[i]); size = float(q[4])      # a point of the rest pose, followed
    else: at = Vector((X.min(0) + X.max(0)) / 2); size = 2.0
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); cam.location = at + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = size; sc.render.filepath = str(P / 'work/tmp/cull.png'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(S * S * 4, 'f4'); im.pixels.foreach_get(x); bpy.data.images.remove(im); G[:, k * S:(k + 1) * S] = x.reshape(S, S, 4)
G[..., 3] = 1; im = bpy.data.images.new('o', G.shape[1], S); im.pixels.foreach_set(G.ravel()); im.filepath_raw = a[0]; im.file_format = 'PNG'; im.save(); print('CULL', a[0])
