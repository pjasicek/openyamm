"""Pose strips: strip.py <rig npz> <clips npz> <out.png> [zoom=h,w,cz] <clip:view:t0,t1,..|n[@first-last]> ... One row each, workbench colours."""
import bpy, sys, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(P / a[0]); c = np.load(P / a[1]); out = a[2]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; exec((P / 'scripts/helpers.py').read_text().split("COL = ")[1].join(["COL = ", ""]).split("def mat(n)")[0])
V, W, B, BR = g['v'], g['w'], g['pos'], g['R']; mats = [str(x) for x in g['mats']]; base = bpy.data.meshes.new('b'); base.from_pydata(V.tolist(), [], g['f'].tolist())
for m in mats: k = bpy.data.materials.new(m); k.diffuse_color = (*COL[m], 1); base.materials.append(k)
base.polygons.foreach_set('material_index', g['mat'].astype(int)); base.polygons.foreach_set('use_smooth', [True] * len(base.polygons))
z_ = [x for x in a[3:] if x.startswith('zoom=')]; rows = [x for x in a[3:] if '=' not in x]; H, Wd, cz = (2.3, 1.7, 1.02) if not z_ else map(float, z_[0][5:].split(',')); wide = 0; NM = [str(x) for x in g['names']]; foll = [x[7:] for x in a[3:] if x.startswith('follow=')]
AC = 'across=1' in a; rows = [x for x in rows]          # across=1: one picture per row argument, all side by side
VIEW = {'front': 0, 'left': 90, 'right': -90, 'back': 180, 'tq': 35, 'tqr': -35}
for r, spec in enumerate(rows):
    clip, view, ts = spec.split(':'); R, p = c[clip + '|R'], c[clip + '|p']; n = len(R)
    if ',' in ts: fr = [min(n - 1, round(float(x) * 30)) for x in ts.split(',')]
    else: k, _, rg = ts.partition('@'); f0, f1 = map(int, rg.split('-')) if rg else (0, n - 1); fr = np.linspace(f0, min(f1, n - 1), int(k)).round().astype(int)
    az = math.radians(-(VIEW[view] if view in VIEW else float(view))); rot = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]]); wide = max(wide, len(fr))
    for k, f in enumerate(fr):
        k, r_ = (r, 0) if AC else (k, r)
        A = R[f] @ BR.transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, B); v = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t
        if foll: v = v - p[f, NM.index(foll[0])] + [0, 0, cz]
        q = v @ rot.T + [k * Wd, 0, -r_ * H]; me = base.copy(); me.vertices.foreach_set('co', q.astype('f4').ravel()); me.update()
        if foll:                                           # each cell shows only what lies near its hand
            u = v @ rot.T; F_ = g['f']; keep = (np.abs(u[F_][:, :, 0]).max(1) < Wd * .5) & (np.abs(u[F_][:, :, 2] - cz).max(1) < H * .5) & (np.linalg.norm(u[F_].mean(1) - [0, 0, cz], axis=1) < .75 * H); me = bpy.data.meshes.new('b'); me.from_pydata(q.tolist(), [], F_[keep].tolist())
            for m_ in base.materials: me.materials.append(m_)
            me.polygons.foreach_set('material_index', g['mat'][keep].astype(int)); me.polygons.foreach_set('use_smooth', [True] * int(keep.sum())); me.update()
        if 1: sc.collection.objects.link(bpy.data.objects.new('b', me)); x0 = k * Wd
        if not foll: me = bpy.data.meshes.new('fl'); me.from_pydata([(x0 - Wd / 2, 2, -r_ * H), (x0 + Wd / 2, 2, -r_ * H), (x0 + Wd / 2, 2, -r_ * H - .01), (x0 - Wd / 2, 2, -r_ * H - .01)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new('fl', me))
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_backface_culling = True; sc.display.render_aa = '8'; sc.world = bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1); sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; wide, nr = (len(rows), 1) if AC else (wide, len(rows)); tw, th = wide * Wd, nr * H; cam.data.ortho_scale = max(tw, th); cam.location = ((wide - 1) * Wd / 2, -20, -(nr - 1) * H / 2 + cz); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.clip_end = 100
k = min(2500 / tw, 2500 / th); sc.render.resolution_x, sc.render.resolution_y = round(tw * k), round(th * k); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
