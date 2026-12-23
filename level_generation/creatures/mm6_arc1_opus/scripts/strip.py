"""Pose strips without an armature: strip.py <out.png> <clip:view:t0,t1,..|n> ... [zoom=height,width,centre height] [at=Joint] One row per clip, bow, string and arrow included.
Views: front left right back tq tqr top, or az/el in degrees. Every picture is rendered by itself with its
whole mesh and with back faces left out, as the game draws them (cull=0 shows both sides). at=Joint keeps that joint in the middle of each picture (close-ups of a hand)."""
import bpy, sys, math, os
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/rigged.blend')); sc = bpy.context.scene; base = bpy.data.objects['Archer']; base.vertex_groups.clear()
kv = dict(x.split('=', 1) for x in a[1:] if '=' in x); rows = [x for x in a[1:] if '=' not in x]; g = np.load(P / 'work/rig.npz'); c = np.load(P / ('work/' + kv.get('clips', 'clips.npz'))); V, W, B, BR = g['v'], g['w'], g['pos'], g['R']; NM = [str(x) for x in g['names']]; ST = [(k, NM.index(n), np.load(P / f'work/{k}.npz')) for k, n in (('bow', 'Bow'), ('arrow', 'Arrow'))]; MM = {}
for k, col in (('bow', (.62, .38, .08, 1)), ('arrow', (.75, .70, .60, 1)), ('fl', (.3, .3, .3, 1))): m = bpy.data.materials.new(k); m.diffuse_color = col; MM[k] = m
H, Wd, cz = map(float, kv.get('zoom', '2.15,1.75,.95').split(',')); wide = 0; at = NM.index(kv['at']) if 'at' in kv else None; off = np.array([float(x) for x in kv.get('off', '0,0,0').split(',')])
VIEW = {'front': (0, 0), 'left': (90, 0), 'right': (-90, 0), 'back': (180, 0), 'tq': (35, 0), 'tqr': (-35, 0), 'top': (0, 89.9), 'low': (0, -50)}
def link(v, f, m, nm): me = bpy.data.meshes.new(nm); me.from_pydata(v.tolist(), [], f.tolist()); me.materials.append(MM[m]); me.polygons.foreach_set('use_smooth', [m != 'fl'] * len(f)); sc.collection.objects.link(bpy.data.objects.new(nm, me))
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_backface_culling = kv.get('cull', '1') == '1'; sc.display.render_aa = '8'; sc.world = sc.world or bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1); sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.location = (0, -20, 0); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.clip_end = 100; cam.data.clip_start = .1; base.hide_render = True; CELLS = []
def frames(spec):
    clip, view, ts = spec.split(':'); n = len(c[clip + '|R']); fr = np.linspace(0, n - 1, int(ts)).round().astype(int) if ',' not in ts and '-' not in ts else [min(n - 1, round(float(x) * 30)) for x in ts.split(',')] if ',' in ts else range(*[round(float(x) * 30) + i for i, x in enumerate(ts.split('-'))]); return clip, view, list(fr)
wide = max(len(frames(x)[2]) for x in rows); k_ = min(float(kv.get('px', 2400)) / (wide * Wd), float(kv.get('px', 2400)) / (len(rows) * H)); pw, ph = round(Wd * k_), round(H * k_); sc.render.resolution_x, sc.render.resolution_y = pw, ph; cam.data.ortho_scale = max(Wd, H); sheet = np.zeros((ph * len(rows), pw * wide, 4), 'f4'); sheet[...] = (.075 ** .4545, .085 ** .4545, .1 ** .4545, 1); tmp = str(P / f'work/tmp/strip_{os.getpid()}_{Path(out).stem}.png')
for r, spec in enumerate(rows):
    clip, view, fr = frames(spec); R, p, s_ = c[clip + '|R'], c[clip + '|p'], c[clip + '|s'] if clip + '|s' in c else None
    az, el = VIEW[view] if view in VIEW else tuple(float(x) for x in view.split('/')); az, el = math.radians(-az), math.radians(el); rot = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]]); re = np.array([[1, 0, 0], [0, math.cos(el), -math.sin(el)], [0, math.sin(el), math.cos(el)]]); ce = np.array([0, 0, cz])
    for k, f in enumerate(fr):
        old = [o for o in sc.collection.objects if o not in (base, cam)]; A = R[f] @ BR.transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, B); v = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; o_ = (p[f, at] + off) if at is not None else ce; put = lambda q: ((q - o_) @ rot.T) @ re.T
        me = base.data.copy(); me.vertices.foreach_set('co', put(v).astype('f4').ravel()); me.update(); nq = ((np.einsum('vj,jab,vb->va', W, A, g['n'], optimize=True) @ rot.T) @ re.T); me.normals_split_custom_set_from_vertices((nq / np.linalg.norm(nq, axis=1)[:, None]).tolist()); sc.collection.objects.link(bpy.data.objects.new('b', me))
        for kind, i, d in ST:
            q = d['v'] * (1 if kind == 'bow' else (s_[f] if s_ is not None else 0))
            if kind == 'bow' or (s_ is not None and s_[f] > .01): link(put(q @ R[f, i].T + p[f, i]), d['f'], kind, kind)
        if at is None: link(put(np.array([[-.9, -1.3, -.003], [.9, -1.3, -.003], [.9, 1.3, -.003], [-.9, 1.3, -.003]])), np.array([[0, 1, 2, 3]]), 'fl', 'fl')
        for o in old: m_ = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m_)
        sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp); a_ = np.empty(pw * ph * 4, 'f4'); im.pixels.foreach_get(a_); bpy.data.images.remove(im); y = ph * (len(rows) - 1 - r); sheet[y:y + ph, k * pw:(k + 1) * pw] = a_.reshape(ph, pw, 4)
os.remove(tmp); im = bpy.data.images.new('o', sheet.shape[1], sheet.shape[0]); im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = str((P / out).resolve()); im.file_format = 'PNG'; im.save(); print('WROTE', out, sheet.shape)
