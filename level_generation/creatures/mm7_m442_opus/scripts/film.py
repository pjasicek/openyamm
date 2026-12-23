"""Pictures of a clip on the game mesh with the real sickle (Workbench).
film.py <out.png> traj <clip> <blow frame>          path of the tip (red), sickle hand (yellow), free hand (blue): front, right, above; one ball per frame, the blow large
film.py <out.png> hand <clip> <R|L> f0,f1,...|n     the frames, camera following that hand: whole body front and right, hand from the front, from outside, from above"""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/rigged.blend')); sc = bpy.context.scene; G = bpy.data.objects['Goblin']; G.vertex_groups.clear()
g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); V, W, B, BR = g['v'], g['w'], g['pos'], g['R']; NM = [str(x) for x in g['names']]; sw = NM.index('Sword')
with bpy.data.libraries.load(str(P / 'work/sickle.blend')) as (a_, b_): b_.objects = ['Sickle_low']
S = b_.objects[0]; sc.collection.objects.link(S); S.matrix_world.identity(); cv = np.array([v.co[:] for v in S.data.vertices]); S.hide_render = False
for o in list(bpy.data.objects):
    if o not in (G, S): bpy.data.objects.remove(o)
clip = a[2]; R, p = c[clip + '|R'], c[clip + '|p']; TIPL = np.array([.179, .290, 0])
def pose(f):
    A = R[f] @ BR.transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, B); v = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; G.data.vertices.foreach_set('co', v.astype('f4').ravel()); G.data.update(); S.data.vertices.foreach_set('co', (cv @ R[f, sw].T + p[f, sw]).astype('f4').ravel()); S.data.update()
me = bpy.data.meshes.new('fl'); me.from_pydata([(-3, -3, -.002), (3, -3, -.002), (3, 3, -.002), (-3, 3, -.002)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('fl'); m.diffuse_color = (.16, .17, .18, 1); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('fl', me))
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_backface_culling = True; sc.display.render_aa = '8'; sc.world = sc.world or bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1); sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_end = 50; tmp = str(P / f'work/tmp/film_{Path(out).stem}.png')
def shot(at, az, el, size, px):
    e, z = math.radians(el), math.radians(az); q = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); cam.location = Vector(at) + q * 6; cam.rotation_euler = (-q).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = size; sc.render.resolution_x = sc.render.resolution_y = px; sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp, check_existing=False); x = np.empty(px * px * 4, 'f4'); im.pixels.foreach_get(x); bpy.data.images.remove(im); return x.reshape(px, px, 4)
if a[1] == 'traj':
    blow = int(a[3]); pose(blow); tr = {'tip': (np.einsum('nij,j->ni', R[:, sw], TIPL) + p[:, sw], (.9, .05, .03)), 'R': (p[:, sw], (.95, .75, .05)), 'L': (p[:, NM.index('B_L_F31')], (.1, .35, .95))}
    for k, (q, col) in tr.items():
        m = bpy.data.materials.new(k); m.diffuse_color = (*col, 1)
        for f, x in enumerate(q): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=.026 if f == blow else .0085, location=x); bpy.context.object.data.materials.append(m)
        cu = bpy.data.curves.new(k, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0022; sp = cu.splines.new('POLY'); sp.points.add(len(q) - 1); [setattr(sp.points[i], 'co', (*x, 1)) for i, x in enumerate(q)]; cu.materials.append(m); sc.collection.objects.link(bpy.data.objects.new(k, cu))
    img = np.concatenate([shot((0, -.1, 1.02), az, el, 2.1, 1000) for az, el in ((0, 3), (-90, 3), (-25, 62))], 1)
elif a[1] == 'at':                                         # at <clip> <joint> f0,f1,.. <size>: close to one joint, front, left, back, right
    j_, fr, sz = NM.index(a[3]), [int(x) for x in a[4].split(',')], float(a[5]); cols = []
    for f in fr: pose(f); cols.append(np.concatenate([shot(p[f, j_], az, 5, sz, 420) for az in (-90, 180, 90, 0)], 0))
    img = np.concatenate(cols, 1)
elif a[1] == 'mask':                                       # mask <clip> <frame> az,az,.. <height> <size>: her outline in black on white, no floor
    bpy.data.objects['fl'].hide_render = True; sh.light = 'FLAT'; sh.color_type = 'SINGLE'; sh.single_color = (0, 0, 0); sh.show_cavity = False; sh.background_color = (1, 1, 1)
    pose(int(a[3])); x = p[int(a[3]), 0]; img = np.concatenate([shot((x[0], x[1], float(a[5])), float(z), 3, float(a[6]), 900) for z in a[4].split(',')], 1)
elif a[1] == 'views':                                      # views <clip> <frame> az,az,.. <height> <size>: whole figure from these sides
    pose(int(a[3])); x = p[int(a[3]), 0]; img = np.concatenate([shot((x[0], x[1], float(a[5])), float(z), 3, float(a[6]), 900) for z in a[4].split(',')], 1)
elif a[1] == 'sleeves':                                    # sleeves <clip> <frame> <size>: right sleeve from outside and above, left sleeve from outside and above
    f = int(a[3]); pose(f); r_ = []; o_ = p[f, NM.index('B_Spine1')]
    for s_ in 'RL':
        w_ = p[f, NM.index(f'B_{s_}_Forearm')] * .45 + p[f, NM.index(f'B_{s_}_Hand')] * .55 + [0, 0, -.03]; d_ = w_ - o_; az_ = math.degrees(math.atan2(d_[0], -d_[1])); r_ += [shot(w_, az_, 5, float(a[4]), 900), shot(w_, az_, 62, float(a[4]), 900)]
    img = np.concatenate(r_, 1)
else:
    s, fr = a[3], a[4]; fr = [int(x) for x in fr.split(',')] if ',' in fr else np.unique(np.linspace(0, len(R) - 1, int(fr)).round().astype(int)); h = p[:, sw] if s == 'R' else p[:, NM.index('B_L_F31')]; cols = []; k = -1 if s == 'R' else 1
    for f in fr: pose(f); x = h[f]; b = (p[f, 0][0], p[f, 0][1], .95); cols.append(np.concatenate([shot(*q, 330) for q in ((x, 0, 65, .62), (x, k * 90, 5, .62), (x, 0, 5, .62), (b, -90, 4, 2.1), (b, 0, 4, 2.1))], 0))
    img = np.concatenate(cols, 1); print('FILM frames', list(map(int, fr)))
img[..., 3] = 1; im = bpy.data.images.new('o', img.shape[1], img.shape[0]); im.pixels.foreach_set(img.ravel()); im.filepath_raw = str(Path(out).resolve()); im.file_format = 'PNG'; im.save(); print('FILM', out)
