"""Pose strips without an armature: strip.py <out.png> <clip:view:t0,t1,..|n> ...  One row per clip, workbench colours, cutlass included. clips=<npz> takes another clips file."""
import bpy, sys, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/rigged.blend')); sc = bpy.context.scene; base = bpy.data.objects['Pirate']; base.vertex_groups.clear()
g = np.load(P / 'work/rig.npz'); c = np.load(next((x[6:] for x in a if x.startswith('clips=')), P / 'work/clips.npz')); V, W, B, BR = g['v'], g['w'], g['pos'], g['R']; NM = [str(x) for x in g['names']]; sw = NM.index('Sword')
bpy.ops.import_scene.gltf(filepath=str(P.parents[2] / 'assets_source/worlds/mm8/models/mm8_m412_cutlass.glb')); cut = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Sword') and 'LOD' not in o.name); cv = np.array([(cut.matrix_world @ v.co)[:] for v in cut.data.vertices]) @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]).T; cm = cut.data.copy()
for o in list(bpy.data.objects):
    if o is not base: bpy.data.objects.remove(o)
cm.materials.clear(); m = bpy.data.materials.new('st'); m.diffuse_color = (.45, .47, .5, 1); cm.materials.append(m)
zoom = [x for x in a[1:] if x.startswith('zoom=')]; rows = [x for x in a[1:] if '=' not in x]; H, Wd, cz = (2.15, 1.75, .95) if not zoom else map(float, zoom[0][5:].split(',')); wide = 0      # zoom=height,width,centre height
VIEW = {'front': 0, 'left': 90, 'right': -90, 'back': 180, 'tq': 35, 'tqr': -35}
for r, spec in enumerate(rows):
    clip, view, ts = spec.split(':'); R, p = c[clip + '|R'], c[clip + '|p']; n = len(R); fr = np.linspace(0, n - 1, int(ts)).round().astype(int) if ',' not in ts else [min(n - 1, round(float(x) * 30)) for x in ts.split(',')]; az = math.radians(-VIEW[view]); rot = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]]); wide = max(wide, len(fr))
    for k, f in enumerate(fr):
        A = R[f] @ BR.transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, B); v = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; s = cv @ R[f, sw].T + p[f, sw]
        for q, me, nm in ((v, base.data.copy(), 'b'), (s, cm.copy(), 's')):
            q = q @ rot.T + [k * Wd, 0, -r * H]; me.vertices.foreach_set('co', q.astype('f4').ravel()); me.update(); sc.collection.objects.link(bpy.data.objects.new(nm, me))
        x0 = k * Wd; me = bpy.data.meshes.new('fl'); me.from_pydata([(x0 - Wd / 2, 2, -r * H), (x0 + Wd / 2, 2, -r * H), (x0 + Wd / 2, 2, -r * H - .01), (x0 - Wd / 2, 2, -r * H - .01)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new('fl', me))
base.hide_render = True; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sc.display.render_aa = '8'; sc.world = sc.world or bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1); sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; tw, th = wide * Wd, len(rows) * H; cam.data.ortho_scale = max(tw, th); cam.location = ((wide - 1) * Wd / 2, -20, -(len(rows) - 1) * H / 2 + cz); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.clip_end = 100; cam.data.clip_start = .1
k = min(2400 / tw, 2400 / th); sc.render.film_transparent = False; sc.render.resolution_x, sc.render.resolution_y = round(tw * k), round(th * k); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
