"""Step 1a: trunk, arms and legs. An MPFB (MakeHuman, CC0) base gives the muscles; every limb is then moved to the joints read from the masters
(JN, metres, 1.70 m to the fin tips) with its own length and girth. Head, hands and feet are cut off here and modelled in organic.py.
Writes work/body.blend ('Body') and work/body_joints.json."""
import bpy, bmesh, json, math, sys, os
from pathlib import Path
import numpy as np
import addon_utils
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
macro = {"gender": 1.0, "age": 0.5, "muscle": 0.66, "weight": 0.42, "proportions": 0.75, "height": 0.45, "cupsize": 0.5, "firmness": 0.5, "race": {"asian": 0.33, "caucasian": 0.34, "african": 0.33}}
h = HumanService.create_human(macro_detail_dict=macro); rig = HumanService.add_builtin_rig(h, "default"); bpy.context.view_layer.update()
def hd(b, tail=False): pb = rig.pose.bones[b]; return rig.matrix_world @ (pb.tail if tail else pb.head)
def aim(bone, child, direction):
    pb = rig.pose.bones[bone]; a = hd(bone); d = (hd(child) - a).normalized(); q = d.rotation_difference(Vector(direction).normalized()); m = rig.matrix_world @ pb.matrix
    pb.matrix = rig.matrix_world.inverted() @ (Matrix.Translation(a) @ q.to_matrix().to_4x4() @ Matrix.Translation(-a) @ m); bpy.context.view_layer.update()
JN = {'spine05': (0, .088, .90), 'spine04': (0, .100, .99), 'spine02': (0, .096, 1.13), 'neck01': (0, .082, 1.375), 'head': (0, .030, 1.505), 'clavicle': (.035, .060, 1.345), 'upperarm01': (.185, .088, 1.322), 'lowerarm01': (.282, .100, 1.095),
      'wrist': (.388, .018, .915), 'upperleg01': (.100, .076, .865), 'lowerleg01': (.183, .012, .540), 'foot': (.197, .085, .130)}
N = {}
for k, v in JN.items():
    if v[0] == 0: N[k] = np.array(v)
    else: N[k + '.L'] = np.array(v); N[k + '.R'] = np.array(v) * [-1, 1, 1]
for s in ('.L', '.R'):
    for a, b in (('upperarm01', 'lowerarm01'), ('lowerarm01', 'wrist'), ('upperleg01', 'lowerleg01'), ('lowerleg01', 'foot')): aim(a + s, b + s, N[b + s] - N[a + s])
mask = next(m for m in h.modifiers if m.type == 'MASK'); mask.show_viewport = True
OLD = {k: np.array(hd(k)) for k in N}; OLD['toe'] = 0
me = bpy.data.meshes.new_from_object(h.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get()); me.transform(h.matrix_world)
co = np.array([v.co[:] for v in me.vertices]); gn = {g.index: g.name for g in h.vertex_groups}
SEG = {'Pelvis': ('spine05', 'spine04'), 'Spine': ('spine04', 'spine02'), 'Spine1': ('spine02', 'neck01'), 'Neck': ('neck01', 'head')}
for s in 'LR': m = '.' + s; SEG.update({f'{s}_Clavicle': ('clavicle' + m, 'upperarm01' + m), f'{s}_UpperArm': ('upperarm01' + m, 'lowerarm01' + m), f'{s}_Forearm': ('lowerarm01' + m, 'wrist' + m), f'{s}_Thigh': ('upperleg01' + m, 'lowerleg01' + m), f'{s}_Calf': ('lowerleg01' + m, 'foot' + m)})
GIRTH = json.loads((P / 'scripts/girth.json').read_text())
def to(g):
    s = g[-1] if g[-2:] in ('.L', '.R') else ''; b = g[:-2] if s else g
    if b in ('root', 'pelvis', 'spine05'): return 'Pelvis'
    if b in ('spine04', 'spine03'): return 'Spine'
    if b in ('spine02', 'spine01', 'breast'): return 'Spine1'
    if b.startswith('neck'): return 'Neck'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Forearm'), ('finger', 'Forearm'), ('metacarpal', 'Forearm'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Calf'), ('toe', 'Calf')):
        if b.startswith(p): return f'{s}_{t}' if s else None
    return 'Neck' if g in rig.data.bones else None
names = list(SEG); ix = {n: i for i, n in enumerate(names)}; W = np.zeros((len(co), len(names)))
for v in me.vertices:
    for e in v.groups:
        t = to(gn[e.group])
        if t: W[v.index, ix[t]] += e.weight
W /= np.maximum(W.sum(1), 1e-9)[:, None]; new = np.zeros_like(co)
for n, (a, b) in SEG.items():
    o0, o1, n0, n1 = OLD[a], OLD[b], N[a], N[b]; d0, d1 = (o1 - o0), (n1 - n0); L0, L1 = np.linalg.norm(d0), np.linalg.norm(d1); x0, x1 = d0 / L0, d1 / L1; q = np.array(Vector(x0).rotation_difference(Vector(x1)).to_matrix()); g = GIRTH[n.split('_')[-1]]; g = np.array(g if isinstance(g, list) else [g, g])
    if '_' not in n: q = np.eye(3); x1 = x0 = np.array([0, 0, 1.]); L1, L0 = n1[2] - n0[2], o1[2] - o0[2]
    r = (co - o0) @ q.T; al = r @ x1; pe = r - np.outer(al, x1); u = np.clip(al / L0, 0, 1)[:, None]
    if '_' in n: k = np.interp(u[:, 0], np.linspace(0, 1, len(g)), g)[:, None]; pe = pe * k
    else: pe = pe * np.array([g[0], g[1], 1])
    new += W[:, [ix[n]]] * (n0 + pe + np.outer(al * L1 / L0, x1))
me.vertices.foreach_set('co', new.astype('f4').ravel()); me.update()
o = bpy.data.objects.new('Body', me); bpy.context.scene.collection.objects.link(o); o.vertex_groups.clear()
for n in names: o.vertex_groups.new(name=n)
for i in range(len(names)):
    for v in np.nonzero(W[:, i] > .001)[0]: o.vertex_groups[i].add([int(v)], float(W[v, i]), 'REPLACE')
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
def cut(point, normal, where):
    bm = bmesh.new(); bm.from_mesh(me); n = Vector(normal).normalized(); point = Vector(point); fs = [f for f in bm.faces if where(f.calc_center_median())]; g = set(fs)
    for f in fs: g.update(f.verts); g.update(f.edges)
    bmesh.ops.bisect_plane(bm, geom=list(g), dist=1e-5, plane_co=point, plane_no=n); bmesh.ops.delete(bm, geom=[f for f in bm.faces if where(f.calc_center_median()) and (f.calc_center_median() - point).dot(n) > 0], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(me); bm.free()
cut((0, .06, 1.43), (0, -.25, 1), lambda c: abs(c.x) < .15 and c.z > 1.3)
for s, k in (('.L', 1), ('.R', -1)):
    w, e = N['wrist' + s], N['lowerarm01' + s]; cut(w - (w - e) * .02, w - e, lambda c, k=k: c.x * k > .25 and c.z < 1.1); cut(N['foot' + s] + [0, 0, .03], (0, 0, -1), lambda c, k=k: c.x * k > 0 and c.z < .4)
me.materials.clear(); m = bpy.data.materials.new('skin'); m.diffuse_color = (.10, .26, .30, 1); me.materials.append(m)
for p in me.polygons: p.use_smooth = True; p.material_index = 0
(P / 'work/body_joints.json').write_text(json.dumps({k: v.tolist() for k, v in N.items()})); v = np.array([x.co[:] for x in me.vertices]); print('BODY', len(v), v.min(0).round(3), v.max(0).round(3))
def sec(name, c, ax, r):
    if not ((np.abs((v - c) @ ax) < .012) & (np.linalg.norm(v - c, axis=1) < r)).any(): return print(name, 'none')
    k = (np.abs((v - c) @ ax) < .012) & (np.linalg.norm(v - c, axis=1) < r); q = v[k] - c; print(name, 'x', q[:, 0].min().round(3), q[:, 0].max().round(3), 'y', q[:, 1].min().round(3), q[:, 1].max().round(3))
for z, r in ((1.25, .24), (1.15, .19), (1.03, .2), (.93, .22), (.86, .3)): sec(f'trunk z {z}', np.array([0, .03, z]), np.array([0, 0, 1.]), r)
for z, u in ((.75, 1), (.62, 1), (.54, 1), (.45, 1), (.3, 1), (.2, 1)): kn, an, hp = N['lowerleg01.L'], N['foot.L'], N['upperleg01.L']; c = np.array([np.interp(z, [an[2], kn[2], hp[2]], [an[i], kn[i], hp[i]]) for i in range(3)]); sec(f'leg z {z}', c, np.array([0, 0, 1.]), .12)
for t in (.2, .5, .9): a, b = N['upperarm01.L'], N['lowerarm01.L']; sec(f'upper arm {t}', a + (b - a) * t, (b - a) / np.linalg.norm(b - a), .09)
for t in (.2, .5, .9): a, b = N['lowerarm01.L'], N['wrist.L']; sec(f'forearm {t}', a + (b - a) * t, (b - a) / np.linalg.norm(b - a), .08)
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/body.blend'))
