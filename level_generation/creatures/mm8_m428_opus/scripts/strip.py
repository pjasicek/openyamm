"""Film strip of a clip on the game mesh with the dagger, clay colours: strip.py <out.png> <clip> <n> [rows=bf,bs,rf,rs,lf,ls,bb,sk] [f=a,b] [cell=300]
Rows: b? whole body (f front, s her left side, r her right side, b back, q three-quarter), r?/l? camera follows the right/left hand, h? the head, k? the skirt."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; out = str(Path(a[0]).resolve()); clip = a[1]; n = int(a[2]); kw = dict(x.split('=') for x in a[3:]); rows = kw.get('rows', 'bf,bs').split(','); S = int(kw.get('cell', 300))
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/rigged.blend')); sc = bpy.context.scene; o = bpy.data.objects['Woman']; o.vertex_groups.clear()
g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); V, W, B, BR = g['v'], g['w'], g['pos'], g['R']; NM = [str(x) for x in g['names']]; ix = {x: i for i, x in enumerate(NM)}
bpy.ops.import_scene.gltf(filepath=str(P.parents[0] / 'mm8_m424_opus/export/mm8_m424_dagger_opus.glb')); dg = max((x for x in bpy.data.objects if x.type == 'MESH' and x is not o), key=lambda x: len(x.data.polygons)); cv = np.array([(dg.matrix_world @ v.co)[:] for v in dg.data.vertices]) @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]).T
for x in list(bpy.data.objects):
    if x not in (o, dg): bpy.data.objects.remove(x)
dg.parent = None; dg.data.materials.clear(); m = bpy.data.materials.new('st'); m.diffuse_color = (.55, .57, .6, 1); dg.data.materials.append(m)
R, p = c[clip + '|R'], c[clip + '|p']; f0, f1 = map(int, kw['f'].split(',')) if 'f' in kw else (0, len(R) - 1); F = np.unique(np.linspace(f0, f1, n).round().astype(int))
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_backface_culling = kw.get('cull', '1') == '1'; sc.display.render_aa = '5'; sc.world = sc.world or bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.09, .1, .115); sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = False
import json                                                # lips, brows and iris as in shot.py
EY = {k: np.array(q) for k, q in json.loads((P / 'work/eyes.json').read_text()).items()}; c0 = (EY['L'] + EY['R']) / 2; uv = o.data.uv_layers.new(name='tint'); o.data.uv_layers.active = uv; sh.color_type = 'TEXTURE'
for i, m in enumerate(o.data.materials):
    if m.name.split('.')[0] in ('skin', 'eye'):
        e_ = m.name.startswith('eye'); q_ = bpy.data.materials.new('t'); q_.use_nodes = True; tx = q_.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(str(P / f'work/{"eye" if e_ else "face"}_tint.png')); tx.extension = 'EXTEND'; q_.node_tree.nodes.active = tx; o.data.materials[i] = q_
        for f_ in o.data.polygons:
            if f_.material_index != i: continue
            x_ = V[list(f_.vertices)]; far_ = (x_[:, 1] > c0[1] + .03).any() or (np.abs(x_[:, 0]) > .1).any() or (np.abs(x_[:, 2] - c0[2]) > .105).any(); b_ = EY['L' if x_[0, 0] > 0 else 'R'] if e_ else c0; k_ = .029 if e_ else .22
            for l_, y_ in zip(f_.loop_indices, x_): uv.data[l_].uv = (.02, .02) if far_ and not e_ else ((y_[0] - b_[0]) / k_ + .5, (y_[2] - b_[2]) / k_ + .5)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_start = .05; cam.data.clip_end = 50; fl = bpy.data.meshes.new('fl'); fl.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); fm = bpy.data.materials.new('fl'); fm.diffuse_color = (.10, .11, .12, 1); fl.materials.append(fm); sc.collection.objects.link(bpy.data.objects.new('fl', fl))
AZ = {'f': 0, 's': 90, 'r': -90, 'b': 180, 'q': 35, 'w': -35, 't': 0, 'c': 60, 'd': -60, 'e': 120, 'g': -120}; sc.render.resolution_x = sc.render.resolution_y = S; big = np.zeros((len(rows) * S, len(F) * S, 4), 'f4'); PJ = []
for k, f in enumerate(F):
    A = R[f] @ BR.transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, B); v = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; o.data.vertices.foreach_set('co', v.astype('f4').ravel()); o.data.update(); dg.matrix_world.identity(); dg.data.vertices.foreach_set('co', (cv @ R[f, ix['Dagger']].T + p[f, ix['Dagger']]).astype('f4').ravel()); dg.data.update()
    for r, w in enumerate(rows):
        z, e = math.radians(AZ[w[1]]), math.radians(80 if w[1] == 't' else 6); q = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); pe = p[f, ix['B_Pelvis']]
        at, size = {'b': (Vector((pe[0], pe[1], .93)), 2.15), 'r': (Vector(p[f, ix['Dagger']]), .60), 'l': (Vector(p[f, ix['B_L_Finger3']]), .50), 'h': (Vector(p[f, ix['B_Head']]) + Vector((0, 0, .06)), .62), 'k': (Vector((pe[0], pe[1], .45)), 1.25), 't': (Vector(p[f, ix['B_Spine1']]), .62), 'u': (Vector(p[f, ix['B_L_UpperArm']]), .42), 'v': (Vector(p[f, ix['B_R_UpperArm']]), .42)}[w[0]]
        cam.location = at + q * 8; cam.rotation_euler = (-q).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = size; sc.render.filepath = out + '.tmp.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(S * S * 4, 'f4'); im.pixels.foreach_get(x); bpy.data.images.remove(im); y = (len(rows) - 1 - r) * S; big[y:y + S, k * S:(k + 1) * S] = x.reshape(S, S, 4)
big[..., 3] = 1; big[:, ::S, :3] = .3; im = bpy.data.images.new('o', big.shape[1], big.shape[0]); im.pixels.foreach_set(big.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); Path(out + '.tmp.png').unlink(); print('STRIP', out, 'frames', F.tolist())
