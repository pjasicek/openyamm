"""Pose strips of the skinned mesh: strip.py <out.png> <clip:view[@R|@L|@H]:n or t0,t1,..[:from-to]> ... [zoom=height,width,centre] [hide=Cloak,Hood] [color=1] [px=2500] + <out.png> ...
One row per spec, several views (front,left) side by side; @R @L @H: the camera follows that hand or the head. traj=<clip>:<blow s> adds the paths of both blades' tips and both hands (a ball per frame,
the blow big) to the body in the blow's pose: front, left side, top. Back faces are culled, as in the game. Clips from work/clips.npz and work/look.npz."""
import bpy, bmesh, sys, math, re
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; jobs = ' '.join(sys.argv[sys.argv.index('--') + 1:]).split(' + '); g = np.load(P / 'work/rig.npz'); c = {}
for f in ('clips', 'look'):
    if (P / f'work/{f}.npz').exists(): c.update(np.load(P / f'work/{f}.npz'))
V, W, B, BR = g['v'], g['w'], g['pos'], g['R']; NM = [str(x) for x in g['names']]; PT = np.array([str(x) for x in g['parts']])[g['part']]; COL = eval(re.search(r'COL = (\{.*?\})', (P / 'scripts/helpers.py').read_text(), re.S).group(1)); COL['steelM'] = (.62, .64, .68)
VIEW = {'front': 0, 'left': 90, 'right': -90, 'back': 180, 'tq': 35, 'tqr': -35, 'q3': -135, 'btq': 145, 'in': -20, 'out': 160}; HAND = {'R': 'Bip01 R Middle1', 'L': 'Bip01 L Middle1', 'H': 'Bip01 Head'}
def posed(clip, f):
    R, p = c[clip + '|R'][f], c[clip + '|p'][f]; S = c[clip + '|S'][f] if clip + '|S' in c else None; A = R @ BR.transpose(0, 2, 1); A = A * S[:, None, None] if S is not None else A; t = p - np.einsum('jab,jb->ja', A, B); return np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t
def turn(az):
    if az == 'top': return np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])
    az = math.radians(-az); return np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]])
for job in jobs:
    a = job.split(); out = a[0]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; kw = dict(x.split('=', 1) for x in a[1:] if '=' in x); rows = [x for x in a[1:] if '=' not in x]; H, Wd, cz = map(float, kw.get('zoom', '2.15,1.6,.95').split(',')); wide = 1
    hide = tuple(kw['hide'].split(',')) if 'hide' in kw else (); only = tuple(kw['only'].split(',')) if 'only' in kw else None; fk = np.array([not PT[f[0]].startswith(hide or ('#',)) and (only is None or PT[f[0]].startswith(only)) for f in g['f']]); F = g['f'][fk]; FM = g['mat'][fk]
    def mat(n, col): m = bpy.data.materials.new(n); m.diffuse_color = (*col, 1); return m
    MT = [mat(str(m), COL.get(str(m), (.5, .5, .5)) if 'color' in kw else (.62, .62, .62)) for m in g['mats']]
    def mesh(v, F_=F, fm=FM, crop=None):
        me = bpy.data.meshes.new('b'); me.from_pydata(v.tolist(), [], F_.tolist()); [me.materials.append(m) for m in MT]; me.polygons.foreach_set('material_index', fm); me.polygons.foreach_set('use_smooth', [True] * len(F_)); me.set_sharp_from_angle(angle=1.1)
        if crop is not None: bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(~crop)[0]], context='VERTS'); bm.to_mesh(me); bm.free()
        sc.collection.objects.link(bpy.data.objects.new('b', me))
    if 'traj' in kw:
        clip, tb = kw['traj'].split(':'); R, p = c[clip + '|R'], c[clip + '|p']; n = len(R); fps = (n - 1) / float(c[clip + '|s']); fb = round(float(tb) * fps); S, D = NM.index('Ybasesword'), NM.index('Ybasedagger'); pts = {'tipR': (p[:, S] + R[:, S] @ [.25, 0, 0], (.9, .05, .03)), 'tipL': (p[:, D] + R[:, D] @ [.25, 0, 0], (.1, .35, 1)), 'R': (p[:, NM.index(HAND['R'])], (1, .75, .05)), 'L': (p[:, NM.index(HAND['L'])], (.1, .8, .9))}; X = posed(clip, fb); T = [turn(0), turn(90), np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]])]; wide = 3
        for i, M in enumerate(T):
            of = np.array([i * Wd, 0, 0]) + (0 if i < 2 else np.array([0, 0, cz - .42])); mesh(X @ M.T + of)
            for n_, (q, col) in pts.items():
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); s0 = bpy.context.object; bv = np.array([v.co[:] for v in s0.data.vertices]); bf = [x.vertices[:] for x in s0.data.polygons]; bpy.data.objects.remove(s0); Q = q @ M.T + of; Q[:, 1] -= 2.5; vs, fs = [], []
                for f, x in enumerate(Q): fs += [tuple(j + len(vs) * len(bv) for j in t) for t in bf]; vs.append(bv * (.030 if f == fb else .011) + x)
                me = bpy.data.meshes.new(n_); me.from_pydata(np.concatenate(vs).tolist(), [], fs); me.materials.append(mat(n_, col)); sc.collection.objects.link(bpy.data.objects.new(n_, me))
        rows = ['x']
    else:
        for r, spec in enumerate(rows):
            s_ = spec.split(':'); clip, view, ts = s_[:3]; p = c[clip + '|p']; n = len(p); lo, hi = map(int, s_[3].split('-')) if len(s_) > 3 else (0, n - 1); dur = float(c[clip + '|s']) if clip + '|s' in c else 1; fr = np.linspace(lo, hi, int(ts)).round().astype(int) if ',' not in ts else [min(n - 1, round(float(x) * (n - 1) / dur)) for x in ts.strip(',').split(',')]
            cells = [(x, f) for x in view.split(',') for f in fr]; wide = max(wide, len(cells))
            for k, (vw, f) in enumerate(cells):
                vw, _, hand = vw.partition('@'); M = turn(VIEW[vw] if vw in VIEW else vw if vw == 'top' else float(vw)); v = posed(clip, f); of = np.array([k * Wd, 0, -r * H])
                if hand: v = v - p[f, NM.index(HAND[hand])] + [0, 0, cz]
                v = v @ M.T; mesh(v + of, crop=(np.abs(v[:, 0]) < Wd / 2 + .05) & (np.abs(v[:, 2] - cz) < H / 2 + .05) if hand else None)
                if not hand: me = bpy.data.meshes.new('fl'); x0 = k * Wd; me.from_pydata([(x0 - Wd / 2, 2, -r * H), (x0 + Wd / 2, 2, -r * H), (x0 + Wd / 2, 2, -r * H - .01), (x0 - Wd / 2, 2, -r * H - .01)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new('fl', me))
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_specular_highlight = False; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_backface_culling = True; sc.display.render_aa = '8'; sc.world = bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1); sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = .5 if 'color' in kw else 0
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; tw, th = wide * Wd, len(rows) * H; cam.data.ortho_scale = max(tw, th); cam.location = ((wide - 1) * Wd / 2, -20, -(len(rows) - 1) * H / 2 + cz); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.clip_end = 100; cam.data.clip_start = .1
    px = float(kw.get('px', 2500)); k = min(px / tw, px / th); sc.render.resolution_x, sc.render.resolution_y = round(tw * k), round(th * k); sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('STRIP', out)
