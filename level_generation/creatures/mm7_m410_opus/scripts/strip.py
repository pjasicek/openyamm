"""Pose strips of the skinned mesh without an armature: strip.py <out.png> <clip:view[@R|@L]:t0,t1,..|n[:from-to]> ... [zoom=height,width,centre] [only=part,part] + <out.png> ...
One row per spec; view@R or @L: the camera follows that hand. traj=<clip>:<blow s> adds the paths of dagger tip, right and left hand (one ball per frame, blow big)
to one body in the blow's pose: rows front, left side, top."""
import bpy, sys, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; jobs = ' '.join(sys.argv[sys.argv.index('--') + 1:]).split(' + '); g = np.load(P / 'work/rig.npz'); c = dict(np.load(P / 'work/clips.npz')); c.update(np.load(P / 'work/look.npz') if (P / 'work/look.npz').exists() else {}); V, W, B, BR = g['v'], g['w'], g['pos'], g['R']; NM = [str(x) for x in g['names']]
VIEW = {'front': 0, 'left': 90, 'right': -90, 'back': 180, 'tq': 35, 'tqr': -35, 'q1': -45, 'q3': -135}
def mat(n, col): m = bpy.data.materials.new(n); m.diffuse_color = (*col, 1); return m
def posed(clip, f):
    R, p = c[clip + '|R'][f], c[clip + '|p'][f]; A = R @ BR.transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, B); return np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t
for job in jobs:
    a = job.split(); out = a[0]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/rigged.blend')); sc = bpy.context.scene; base = bpy.data.objects['M410']; base.vertex_groups.clear(); base.hide_render = True
    kw = dict(x.split('=', 1) for x in a[1:] if '=' in x); rows = [x for x in a[1:] if '=' not in x]; H, Wd, cz = map(float, kw.get('zoom', '2.15,1.6,.95').split(',')); wide = 1
    def put(v, x, r): me = base.data.copy(); me.vertices.foreach_set('co', (v + [x, 0, -r * H]).astype('f4').ravel()); me.update(); sc.collection.objects.link(bpy.data.objects.new('b', me))
    def turn(az): az = math.radians(-az); return np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]])
    if 'traj' in kw:
        clip, tb = kw['traj'].split(':'); R, p = c[clip + '|R'], c[clip + '|p']; fb = round(float(tb) * 30); k = NM.index('Dagger'); pts = {'tip': (p[:, k] + R[:, k] @ [0, .38, 0], (.9, .05, .03)), 'R': (p[:, k], (1, .75, .05)), 'L': (p[:, NM.index('B_L_Hand')], (.1, .35, 1))}; S = posed(clip, fb)
        top = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); T = [turn(0), turn(90), top @ np.diag([1, 1, 1])]; wide = 3
        for i, M in enumerate(T):
            of = np.array([i * Wd, 0, 0]) + (0 if i < 2 else np.array([0, 0, cz - .42])); sc.collection.objects.link(o := bpy.data.objects.new('b', base.data.copy())); o.data.vertices.foreach_set('co', (S @ M.T + of).astype('f4').ravel()); o.data.update()
            for n, (q, col) in pts.items():
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); s0 = bpy.context.object; bv = np.array([v.co[:] for v in s0.data.vertices]); bf = [x.vertices[:] for x in s0.data.polygons]; bpy.data.objects.remove(s0); Q = q @ M.T + of; Q[:, 1] -= 2.5; vs, fs = [], []
                for f, x in enumerate(Q): fs += [tuple(j + len(vs) * len(bv) for j in t) for t in bf]; vs.append(bv * (.030 if f == fb else .011) + x)
                me = bpy.data.meshes.new(n); me.from_pydata(np.concatenate(vs).tolist(), [], fs); me.materials.append(mat(n, col)); sc.collection.objects.link(bpy.data.objects.new(n, me))
        rows = ['x']
    else:
        for r, spec in enumerate(rows):
            s_ = spec.split(':'); clip, view, ts = s_[:3]; R, p = c[clip + '|R'], c[clip + '|p']; n = len(R); lo, hi = map(int, s_[3].split('-')) if len(s_) > 3 else (0, n - 1); fr = np.linspace(lo, hi, int(ts)).round().astype(int) if ',' not in ts else [min(n - 1, round(float(x) * 30)) for x in ts.split(',') if x]
            vs_ = view.split(','); cells = [(x, f) for x in vs_ for f in fr]; wide = max(wide, len(cells))      # several views: side by side
            for k, (view, f) in enumerate(cells):
                view, _, hand = view.partition('@'); M = turn(VIEW[view]); v = posed(clip, f)
                if len(hand) > 1: v = v - p[f, NM.index(hand)] + [0, 0, cz]      # view@B_Spine1: the camera follows that joint
                elif hand: v = v - (p[f, NM.index(f'B_{hand}_Hand')] * .7 + (p[f, NM.index('Dagger')] if hand == 'R' and np.linalg.norm(p[f, NM.index('Dagger')] - p[f, NM.index('B_R_Hand')]) < .15 else p[f, NM.index('B_R_Finger2')] if hand == 'R' else p[f, NM.index('B_L_Finger2')]) * .3) + [0, 0, cz]
                v = v @ M.T; x0 = k * Wd
                if 'only' in kw: v[~np.isin(g['part'], [i for i, n in enumerate(g['parts']) if str(n).startswith(tuple(kw['only'].split(',')))])] += 50
                if hand: keep = (np.abs(v[:, 0]) < Wd / 2) & (np.abs(v[:, 2] - cz) < H / 2)
                put(v, x0, r)
                if not hand: me = bpy.data.meshes.new('fl'); me.from_pydata([(x0 - Wd / 2, 2, -r * H), (x0 + Wd / 2, 2, -r * H), (x0 + Wd / 2, 2, -r * H - .01), (x0 - Wd / 2, 2, -r * H - .01)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new('fl', me))
                else:                                      # crop to the cell
                    ob = sc.collection.objects[-1]; import bmesh; bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(~keep)[0]], context='VERTS'); bm.to_mesh(ob.data); bm.free()
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sc.display.render_aa = '8'; sc.world = sc.world or bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1); sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; tw, th = wide * Wd, len(rows) * H; cam.data.ortho_scale = max(tw, th); cam.location = ((wide - 1) * Wd / 2, -20, -(len(rows) - 1) * H / 2 + cz); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.clip_end = 100; cam.data.clip_start = .1
    k = min(2500 / tw, 2500 / th); sc.render.resolution_x, sc.render.resolution_y = round(tw * k), round(th * k); sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('STRIP', out)
