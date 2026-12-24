"""Pose strips without an armature: strip.py <out.png> <clip:view:t0,t1,..|n|a-b|@t> ... [zoom=height,width,centre height] [at=Joint] [cols=n]
One row per clip (or cols= pictures per row), bow, string and arrow included. @t is one moment, n that many frames over the clip, a-b every frame between two times.
Views: front left right back tq tqr top, or az/el in degrees. Back faces are left out, as the game draws them (cull=0 shows both sides). mesh=high shows the detailed mesh (high_rig.py first), clay=1 all in one grey. at=Joint keeps that joint in the middle."""
import bpy, sys, math, os
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; hi = '_high' if 'mesh=high' in a else ''; bpy.ops.wm.open_mainfile(filepath=str(P / f'work/rigged{hi}.blend')); sc = bpy.context.scene; base = bpy.data.objects['M154']; base.vertex_groups.clear()
kv = dict(x.split('=', 1) for x in a[1:] if '=' in x); rows = [x for x in a[1:] if '=' not in x]; g = np.load(P / f'work/rig{hi}.npz'); c = np.load(P / ('work/' + kv.get('clips', 'clips.npz'))); V, W, B, BR = g['v'], g['w'], g['pos'], g['R']; NM = [str(x) for x in g['names']]
COL = dict(wrap=(.16, .09, .045), riser=(.16, .03, .018), wood=(.13, .085, .045), horn=(.06, .05, .04), bronze=(.40, .24, .09), shaft=(.25, .30, .05), nock=(.7, .7, .65), copper=(.45, .16, .05), fletch=(.72, .72, .78), fl=(.12, .12, .12)); MM = {}
for k, col in COL.items(): m = bpy.data.materials.new('p_' + k); m.diffuse_color = (*col, 1); MM[k] = m
ST = [(k, NM.index(n), dict(np.load(P / f'work/{k}.npz'))) for k, n in (('bow', 'Bow'), ('arrow', 'Arrow'))]; H, Wd, cz = map(float, kv.get('zoom', '1.95,1.45,.9').split(',')); at = NM.index(kv['at']) if 'at' in kv else None; off = np.array([float(x) for x in kv.get('off', '0,0,0').split(',')])
VIEW = {'front': (0, 0), 'left': (90, 0), 'right': (-90, 0), 'back': (180, 0), 'tq': (35, 0), 'tqr': (-35, 0), 'btq': (145, 0), 'btqr': (-145, 0), 'top': (0, 89.9), 'low': (0, -50)}
def link(v, f, mi, names, nm): me = bpy.data.meshes.new(nm); me.from_pydata(v.tolist(), [], f.tolist()); [me.materials.append(MM[x]) for x in names]; me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', [False] * len(f)); sc.collection.objects.link(bpy.data.objects.new(nm, me))
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_backface_culling = kv.get('cull', '1') == '1'; sc.display.render_aa = '8'; sc.world = sc.world or bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1); sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.location = (0, -20, 0); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.clip_end = 100; cam.data.clip_start = .1; base.hide_render = True
def frames(spec):
    clip, view, ts = spec.split(':'); n = len(c[clip.split('+')[0] + '|R'])
    if ts[0] == '@': fr = [round(float(ts[1:]) * 30)]
    elif ',' in ts: fr = [round(float(x) * 30) for x in ts.split(',')]
    elif '-' in ts: fr = range(round(float(ts.split('-')[0]) * 30), round(float(ts.split('-')[1]) * 30) + 1)
    else: fr = np.linspace(0, n - 1, int(ts)).round().astype(int)
    return clip, view, [min(n - 1, int(f)) for f in fr]
ROW = [frames(x) for x in rows]; wide = int(kv.get('cols', max(len(x[2]) for x in ROW))); cells = []; r = 0; PAR = np.load(P / 'work/rig.npz')['parent'].astype(int)
def turned(R, p, f, deg):                                  # Clip+40: the head looks 40 degrees to his left, two fifths of it in the neck
    R, p = R.copy(), p.copy()
    for n_, k in (('B_Neck', .4), ('B_Head', .6)):
        j = NM.index(n_); sub = [i for i in range(len(NM)) if (lambda i: any(i == j or (i := int(PAR[i])) == j for _ in range(12)))(i)]; a = math.radians(deg * k); Q = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); o_ = p[f, j].copy(); R[f, sub] = Q @ R[f, sub]; p[f, sub] = (p[f, sub] - o_) @ Q.T + o_
    return R, p
for clip, view, fr in ROW:
    for i, f in enumerate(fr): cells.append((clip, view, f, len(cells) // wide if 'cols' in kv else r + i // wide, len(cells) % wide if 'cols' in kv else i % wide))
    r += (len(fr) - 1) // wide + 1
nr = cells[-1][3] + 1; px = float(kv.get('px', 2400)); k_ = min(px / (wide * Wd), px / (nr * H)); pw, ph = round(Wd * k_), round(H * k_); sc.render.resolution_x, sc.render.resolution_y = pw, ph; cam.data.ortho_scale = max(Wd, H); sheet = np.zeros((ph * nr, pw * wide, 4), 'f4'); sheet[...] = (.075 ** .4545, .085 ** .4545, .1 ** .4545, 1); tmp = str(P / f'work/tmp/strip_{os.getpid()}_{Path(out).stem}.png')
for clip, view, f, r, k in cells:
    clip, _, look = clip.partition('+'); R, p, s_ = c[clip + '|R'], c[clip + '|p'], c[clip + '|s']; R, p = turned(R, p, f, float(look)) if look else (R, p); az, el = VIEW[view] if view in VIEW else tuple(float(x) for x in view.split('/')); az, el = math.radians(-az), math.radians(el); rot = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]]); re = np.array([[1, 0, 0], [0, math.cos(el), -math.sin(el)], [0, math.sin(el), math.cos(el)]]); ce = np.array([0, 0, cz])
    old = [o for o in sc.collection.objects if o not in (base, cam)]; A = R[f] @ BR.transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, B); v = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; o_ = (p[f, at] + off) if at is not None else ce; put = lambda q: ((q - o_) @ rot.T) @ re.T
    me = base.data.copy(); me.vertices.foreach_set('co', put(v).astype('f4').ravel()); me.update(); nq = None if hi else ((np.einsum('vj,jab,vb->va', W, A, g['n'], optimize=True) @ rot.T) @ re.T)
    if not hi: me.normals_split_custom_set_from_vertices((nq / np.linalg.norm(nq, axis=1)[:, None]).tolist())
    if 'clay' in kv:
        for m_ in base.data.materials: m_.diffuse_color = (.42, .40, .38, 1)
    sc.collection.objects.link(bpy.data.objects.new('b', me))
    for kind, i, d in ST:
        s1 = 1 if kind == 'bow' else s_[f]
        if s1 > .01: link(put(d['v'] * s1 @ R[f, i].T + p[f, i]), d['f'], d['m'], [str(x) for x in d['mats']], kind)
    if at is None: link(put(np.array([[-.9, -1.3, -.003], [.9, -1.3, -.003], [.9, 1.3, -.003], [-.9, 1.3, -.003]])), np.array([[0, 1, 2, 3]]), [0], ['fl'], 'fl')
    for o in old: m_ = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m_)
    sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp); a_ = np.empty(pw * ph * 4, 'f4'); im.pixels.foreach_get(a_); bpy.data.images.remove(im); y = ph * (nr - 1 - r); sheet[y:y + ph, k * pw:(k + 1) * pw] = a_.reshape(ph, pw, 4)
os.remove(tmp); im = bpy.data.images.new('o', sheet.shape[1], sheet.shape[0]); im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = str((P / out).resolve()); im.file_format = 'PNG'; im.save(); print('WROTE', out, sheet.shape)
