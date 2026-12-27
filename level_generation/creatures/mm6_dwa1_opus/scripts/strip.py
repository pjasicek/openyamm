"""Pose strips without an armature: strip.py <out.png> <clip:view:t0,t1,..|n> ... [clip=work/x.npz] [zoom=height,width,centre] [on=<joint>]  One row per clip, workbench colours, axe included."""
import bpy, sys, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; npz = next((x[5:] for x in a if x.startswith('clip=')), 'work/clips.npz'); bpy.ops.wm.open_mainfile(filepath=str(P / 'work/rigged.blend')); sc = bpy.context.scene; base = bpy.data.objects['Dwarf']; base.vertex_groups.clear()
g = np.load(P / 'work/rig.npz'); c = np.load(P / npz); V, W, B, BR = g['v'], g['w'], g['pos'], g['R']; NM = [str(x) for x in g['names']]; sw = NM.index('Axe')
_ax = np.load(P / 'work/axe.npz'); cv = _ax['v']; cm = bpy.data.meshes.new('axe'); cm.from_pydata(cv.tolist(), [], _ax['f'].tolist())
for o in list(bpy.data.objects):
    if o is not base: bpy.data.objects.remove(o)
for n_, c_ in (('wood', (.50, .30, .10)), ('brass', (.62, .40, .10)), ('steel', (.45, .47, .5))): m = bpy.data.materials.new('ax_' + n_); m.diffuse_color = (*c_, 1); cm.materials.append(m)
cm.polygons.foreach_set('material_index', _ax['mat'].astype('i4'))
zoom = [x for x in a[1:] if x.startswith('zoom=')]; rows = [x for x in a[1:] if '=' not in x]; H, Wd, cz = (1.75, 1.5, .72) if not zoom else map(float, zoom[0][5:].split(',')); wide = 0      # zoom=height,width,centre height
on = next((x[3:] for x in a if x.startswith('on=')), None)      # on=<joint>: every cell is centred on it and cut at its edges
VIEW = {'backl': 145, 'backr': -145, 'front': 0, 'left': 90, 'right': -90, 'back': 180, 'tq': 35, 'tqr': -35}
for r, spec in enumerate(rows):
    clip, view, ts = spec.split(':'); R, p = c[clip + '|R'], c[clip + '|p']; n = len(R); fr = np.linspace(0, n - 1, int(ts)).round().astype(int) if ',' not in ts else [min(n - 1, round(float(x) * 30)) for x in ts.split(',')]; az = math.radians(-VIEW[view]); rot = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]]); wide = max(wide, len(fr))
    for k, f in enumerate(fr):
        A = R[f] @ BR.transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, B); v = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; s = cv @ R[f, sw].T + p[f, sw]
        for q, me, nm in ((v, base.data.copy(), 'b'), (s, cm.copy(), 's')):
            q = q @ rot.T
            if on: q = q - (p[f, NM.index(on)] @ rot.T) * [1, 0, 1]; q[:, 0] = np.clip(q[:, 0], -Wd / 2 * .985, Wd / 2 * .985); q[:, 2] = np.clip(q[:, 2], cz - H / 2 * .985, cz + H / 2 * .985)      # a cell of its own, followed by the joint
            q = q + [k * Wd, 0, -r * H]; me.vertices.foreach_set('co', q.astype('f4').ravel()); me.update(); sc.collection.objects.link(bpy.data.objects.new(nm, me))
        x0 = k * Wd; me = bpy.data.meshes.new('fl'); me.from_pydata([(x0 - Wd / 2, 2, -r * H), (x0 + Wd / 2, 2, -r * H), (x0 + Wd / 2, 2, -r * H - .01), (x0 - Wd / 2, 2, -r * H - .01)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new('fl', me))
base.hide_render = True; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sc.display.render_aa = '8'; sc.world = sc.world or bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1); sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; tw, th = wide * Wd, len(rows) * H; cam.data.ortho_scale = max(tw, th); cam.location = ((wide - 1) * Wd / 2, -20, -(len(rows) - 1) * H / 2 + cz); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.clip_end = 100; cam.data.clip_start = .1
k = min(2400 / tw, 2400 / th); sc.render.film_transparent = False; sc.render.resolution_x, sc.render.resolution_y = round(tw * k), round(th * k); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
