"""Film strips of the skinned game mesh in clay.  film.py <out folder> clip[:rows[:frames]] ...
rows: any of b (whole body front), s (whole body from his right), S (from his left), q (three-quarter), r R (right hand front / from his right),
l L (left hand front / from his left). frames: count, or a+b+c. Default rows bs, 10 frames."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; out = Path(a[0]).resolve(); out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/rigged.blend')); sc = bpy.context.scene; o = bpy.data.objects['Peasant']; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; V, W = g['v'], g['w']; me = o.data; o.vertex_groups.clear()
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.color_type = 'MATERIAL'; sc.display.render_aa = '8'; sc.view_settings.view_transform = 'Standard'; sc.world = sc.world or bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1)
fl = bpy.data.meshes.new('fl'); fl.from_pydata([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [], [(0, 1, 2, 3)]); fo = bpy.data.objects.new('fl', fl); m = bpy.data.materials.new('fl'); m.diffuse_color = (.10, .11, .12, 1); fl.materials.append(m); sc.collection.objects.link(fo)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; S = 330; sc.render.resolution_x = sc.render.resolution_y = S
ROW = {'b': (None, 0, 6, 2.1), 's': (None, -90, 4, 2.1), 'S': (None, 90, 4, 2.1), 'q': (None, 35, 8, 2.1), 'B': (None, 180, 6, 2.1), 'r': ('B_R_Hand', 0, 8, .52), 'R': ('B_R_Hand', -90, 8, .52), 'l': ('B_L_Hand', 0, 8, .52), 'L': ('B_L_Hand', 90, 8, .52), 'h': ('B_Head', 0, 0, .55), 'H': ('B_Head', -90, 0, .55), 't': ('B_Spine1', 20, 10, .95), 'a': ('B_R_UpperArm', -50, -5, .5), 'A': ('B_L_UpperArm', 50, -5, .5), 'p': ('B_Pelvis', -25, 5, .6), 'T': ('B_Pelvis', 165, 5, .6)}
for spec in a[1:]:
    clip, rows, fr = (spec.split(':') + ['', ''])[:3]; rows = rows or 'bs'; R, p = c[clip + '|R'], c[clip + '|p']; n = len(R); F = [int(x) for x in fr.split('+')] if '+' in fr else np.unique(np.linspace(0, n - 1, int(fr or 10)).round().astype(int)).tolist()
    G = np.ones((len(rows) * S, len(F) * S, 4), 'f4')
    for k, f in enumerate(F):
        A = R[f] @ g['R'].transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, g['pos']); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; me.vertices.foreach_set('co', X.astype('f4').ravel()); me.update()
        for r, w in enumerate(rows):
            j, az, el, size = ROW[w]; e, z = math.radians(el), math.radians(az); q = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); at = Vector(p[f, ix[j]]) if j else Vector((p[f, 0][0], p[f, 0][1], .92)); cam.location = at + q * 5; cam.rotation_euler = (-q).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = size
            sc.render.filepath = str(P / f'work/tmp/film_{clip}.png'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(S * S * 4, 'f4'); im.pixels.foreach_get(x); bpy.data.images.remove(im); y = (len(rows) - 1 - r) * S; G[y:y + S, k * S:(k + 1) * S] = x.reshape(S, S, 4)
    G[..., 3] = 1; im = bpy.data.images.new('o', G.shape[1], G.shape[0]); im.pixels.foreach_set(G.ravel()); im.filepath_raw = str(out / f'{clip}_{rows}.png'); im.file_format = 'PNG'; im.save(); print('FILM', im.filepath_raw, 'frames', F)
