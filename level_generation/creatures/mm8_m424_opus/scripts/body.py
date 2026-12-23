"""Step 1a: the man under the clothes. MPFB (MakeHuman, CC0) base body with this dark elf's build, face and long ears, arms hanging out
a little, the right hand closed round the dagger grip, the left hand relaxed. Writes work/body.blend ('Body'), body_joints.json, grip.json."""
import bpy, json, math, sys, os
from pathlib import Path
import numpy as np
import addon_utils
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
T = json.loads(Path(next((a for a in sys.argv if a.endswith('.json')), P / 'scripts/shape.json')).read_text())
h = HumanService.create_human(macro_detail_dict=T['macro'])
data = Path(os.environ['BLENDER_USER_EXTENSIONS']) / 'blender_org/mpfb/data/targets'
for name, value in T['targets'].items():
    for n in ([f'l-{name[3:]}', f'r-{name[3:]}'] if name.startswith('lr-') else [name]):
        hits = list(data.glob(f'**/{n}.target*')); assert hits, n
        TargetService.load_target(h, str(hits[0]), weight=value, name=n)
rig = HumanService.add_builtin_rig(h, "default"); bpy.context.view_layer.update()
def head(b, tail=False):
    pb = rig.pose.bones[b]; return rig.matrix_world @ (pb.tail if tail else pb.head)
def bend(bone, deg, axis):
    pb = rig.pose.bones[bone]; a = head(bone); m = Matrix.Translation(a) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-a) @ rig.matrix_world @ pb.matrix; pb.matrix = rig.matrix_world.inverted() @ m; bpy.context.view_layer.update()
def aim(bone, child, direction):
    a = head(bone); d = (head(*child) - a).normalized(); q = d.rotation_difference(Vector(direction).normalized()); ax, ang = q.to_axis_angle(); bend(bone, math.degrees(ang), ax)
A = T['pose']; sn, cs = lambda d: math.sin(math.radians(d)), lambda d: math.cos(math.radians(d))
for s, k in (('.L', 1), ('.R', -1)):
    aim('upperarm01' + s, ('lowerarm01' + s,), (k * sn(A['upper']), 0.02, -cs(A['upper'])))
    aim('lowerarm01' + s, ('wrist' + s,), (k * sn(A['lower']), -0.14, -cs(A['lower'])))
    aim('upperleg01' + s, ('lowerleg01' + s,), (k * sn(A['leg']), -0.01, -cs(A['leg'])))
    aim('lowerleg01' + s, ('foot' + s,), (k * sn(A['leg'] * .8), 0.03, -cs(A['leg'] * .8)))
def hand(s):
    w = np.array(head('wrist' + s)); K = {f: np.array(head(f'finger{f}-1' + s)) for f in range(2, 6)}; along = np.mean(list(K.values()), axis=0) - w; along /= np.linalg.norm(along)
    ax = K[2] - K[5]; ax -= along * (ax @ along); ax /= np.linalg.norm(ax); pn = np.cross(along, ax); th = np.array(head('finger1-3' + s, True)); pn *= np.sign(pn @ (th - w)) or 1
    return w, K, along, ax, pn, 1 if np.dot(np.cross(ax, along), pn) > 0 else -1
# the left hand: neutral roll, fingers curl more towards the little one, the thumb lies beside the first finger
w, K, along, ax, pn, sg = hand('.L')
for f, (a1, a2, a3), sp in ((2, (14, 20, 12), 2), (3, (19, 25, 14), 0), (4, (23, 28, 16), -2), (5, (26, 30, 18), -5)):
    b = f'finger{f}-1.L'; d = np.array(head(f'finger{f}-3.L', True)) - np.array(head(b)); bend(b, (math.degrees(math.atan2(d @ ax, d @ along)) * .62 - sp * .3) * -np.sign(np.cross(along, ax) @ pn), pn)      # less splay than the base mesh
    for j, a in ((1, a1), (2, a2), (3, a3)): bend(f'finger{f}-{j}.L', a * sg, ax)
gl = np.array(head('finger2-1.L')) + along * .012 + pn * .022
for b, st in (('finger1-1.L', 10), ('finger1-2.L', 12), ('finger1-3.L', 8)):
    t0 = np.array(head('finger1-3.L', True)); a_ = np.array(head(b)); x_ = np.cross(t0 - a_, gl - a_); n_ = np.linalg.norm(x_); ang = math.degrees(math.asin(min(1, n_ / np.linalg.norm(t0 - a_) / np.linalg.norm(gl - a_)))); bend(b, min(st, ang), x_ / n_)
# the right hand closes round the grip
w, K, along, ax_, pn, sg = hand('.R'); s = '.R'
for f in range(2, 6):
    b = f'finger{f}-1' + s; d = np.array(head(f'finger{f}-3' + s, True)) - np.array(head(b)); bend(b, math.degrees(math.atan2(d @ ax_, d @ along)) * -np.sign(np.cross(along, ax_) @ pn), pn)
OPEN = {pb.name: rig.matrix_world @ pb.matrix.copy() for pb in rig.pose.bones if pb.name.startswith('finger') and pb.name.endswith('.R')}
for f, (a1, a2, a3) in {2: (56, 82, 44), 3: (62, 86, 48), 4: (67, 87, 50), 5: (71, 86, 48)}.items():
    for j, d_ in ((1, a1), (2, a2), (3, a3)): bend(f'finger{f}-{j}' + s, d_ * sg, ax_)
cs_ = []; rs = []
for f in range(2, 6):
    p = np.array([K[f] + pn * .004, *(np.array(head(f'finger{f}-{j}' + s, True)) for j in (1, 2, 3))]); u, v = p @ along, p @ pn
    M = np.c_[2 * u, 2 * v, np.ones(4)]; x_ = np.linalg.lstsq(M, u * u + v * v, rcond=None)[0]; cs_.append(along * x_[0] + pn * x_[1] + ax_ * (K[f] @ ax_)); rs.append(math.sqrt(x_[2] + x_[0] ** 2 + x_[1] ** 2))
gc = np.mean(cs_, axis=0); tilt = cs_[0] - cs_[3]; tilt /= np.linalg.norm(tilt); RAD = min(.0135, np.mean(rs) - .0082); print('GRIP', gc.round(3), tilt.round(2), 'channel mm', (np.array(rs) * 1000).round(1), 'handle', round(RAD * 1000, 1))
# the circle runs through the bones; the skin decides: each finger opens until its own skin leaves room for the grip, and the axis moves to the middle of the hole
WN = []; GN = {g.index: g.name for g in h.vertex_groups}; RT = .0118
def hand_skin():
    bpy.context.view_layer.update(); e = h.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); M = np.array(h.matrix_world); X, w_ = [], []; WN.clear()
    for v in m.vertices:
        q = max(((x.weight, GN.get(x.group, '')) for x in v.groups if GN.get(x.group, '') in rig.pose.bones), default=(0, '')); n = q[1]
        if n.endswith('.R') and n.startswith(('finger', 'metacarpal', 'wrist')) and not n.startswith('finger1'): X.append(v.co[:]); WN.append(n); w_.append(int(n[6]) if n.startswith('finger') else 0)
    e.to_mesh_clear(); X = np.array(X) @ M[:3, :3].T + M[:3, 3]; return X, np.array(w_)
def gap(X, w_, c, t):
    q = X - c; y = q @ t; r = np.linalg.norm(q - np.outer(y, t), axis=1); r[(y < -.046) | (y > .044) | (w_ == 0) & ((y < -.036) | (y > .028))] = 1; return {f: float(r[w_ == f].min()) for f in (0, 2, 3, 4, 5)}
opened = {f: 0 for f in range(2, 6)}; X, w_ = hand_skin(); print('grip room before mm', {k: round(1000 * v, 1) for k, v in gap(X, w_, gc, tilt).items()})
e1 = np.cross(tilt, ax_); e1 = pn - tilt * (pn @ tilt); e1 /= np.linalg.norm(e1); e2_ = np.cross(tilt, e1)
for it in range(24):
    score = lambda c, t: sum(min(x, RT) * (2 if f == 0 else 1) for f, x in gap(X, w_, c, t).items()); b_ = (score(gc, tilt), gc, tilt); c0, tl = gc, tilt
    for step in (.004, .0015):
        c0, tl = b_[1], b_[2]
        for i in (-1, 0, 1):
            for j_ in (-1, 0, 1):
                for a in (-1, 0, 1):
                    for b in (-1, 0, 1): c = c0 + e1 * i * step + e2_ * j_ * step; t = tl + (e1 * a + e2_ * b) * step * 12; t = t / np.linalg.norm(t); s_ = score(c, t); b_ = (s_, c, t) if s_ > b_[0] + 1e-6 else b_
    gc, tilt = b_[1], b_[2]; g_ = gap(X, w_, gc, tilt); tight = [f for f in range(2, 6) if g_[f] < RT and opened[f] < 45]
    if not tight: break
    for f in tight:
        k_ = min(4, max(1, (RT - g_[f]) * 1000)); opened[f] += k_
        for j, q_ in ((1, .7), (2, 1.0), (3, .6)): bend(f'finger{f}-{j}' + s, -k_ * q_ * sg, ax_)
    X, w_ = hand_skin()
q = X - gc; y_ = q @ tilt; r_ = np.linalg.norm(q - np.outer(y_, tilt), axis=1)
for f in (0, 2, 5):
    for y0 in np.arange(-.05, .05, .0125):
        m_ = (w_ == f) & (y_ >= y0) & (y_ < y0 + .0125)
        if m_.any(): k = np.nonzero(m_)[0][r_[m_].argmin()]; print('room', f, round(y0, 3), 'mm', round(1000 * r_[k], 1), 'towards palm', round(1000 * float(q[k] @ e1), 1), 'along fingers', round(1000 * float(q[k] @ e2_), 1), WN[k])
print('grip room after mm', {k: round(1000 * v, 1) for k, v in gap(X, w_, gc, tilt).items()}, 'opened deg', opened, 'centre', gc.round(4), 'axis', tilt.round(2))
# the thumb wraps over the first two fingers: search the five angles of its three joints with a plain chain, then bend the bones
seg = lambda f, j: (np.array(head(f'finger{f}-{j}' + s)), np.array(head(f'finger{f}-{j}' + s, True)))
rot = lambda ax, a: np.array(Matrix.Rotation(a, 3, Vector(ax)))
t0 = [np.array(head(f'finger1-{j}' + s)) for j in (1, 2, 3)] + [np.array(head('finger1-3' + s, True))]
fs = [seg(f, j) for f in (2, 3) for j in (1, 2, 3)]; m2, m3 = sum(seg(2, 2)) / 2, sum(seg(3, 2)) / 2; o_ = (m2 + m3) / 2 - gc; o_ -= tilt * (o_ @ tilt); o_ /= np.linalg.norm(o_); e2, e3 = (seg(f, 2)[0] * .45 + seg(f, 2)[1] * .55 for f in (2, 3)); goal = e2 * .12 + e3 * .88 + o_ * .0155
def dist(p, a, b): d = b - a; u = np.clip((p - a) @ d / (d @ d), 0, 1); return np.linalg.norm(p - a - d * u)
def chain(x):
    d1 = t0[1] - t0[0]; h_ = np.cross(d1, gc - t0[0]); h_ /= np.linalg.norm(h_); R1 = rot(h_, x[0]) @ rot(np.cross(h_, d1 / np.linalg.norm(d1)), x[1]) @ rot(d1 / np.linalg.norm(d1), x[2]); hz = R1 @ h_
    p1 = t0[0] + R1 @ d1; R2 = rot(hz, x[3]) @ R1; p2 = p1 + R2 @ (t0[2] - t0[1]); R3 = rot(hz, x[4]) @ R2; return [t0[0], p1, p2, p2 + R3 @ (t0[3] - t0[2])], (R1, R2, R3)
def cost(x):
    q, _ = chain(x); c = 110 * np.linalg.norm(q[3] - goal) + .25 * abs(x[2]) + .06 * np.abs(x).sum() + 3 * max(0, -x[3]) + 3 * max(0, -x[4])
    for i in range(3):
        for u in (.3, .65, 1.):
            p = q[i] * (1 - u) + q[i + 1] * u; e = p - gc; c += 160 * max(0, RAD + .0085 - np.linalg.norm(e - tilt * (e @ tilt)))
            if i: c += 160 * sum(max(0, .0155 - dist(p, a, b)) for a, b in fs)
    return c
rng = np.random.default_rng(1); best = np.zeros(5); bc = cost(best); lim = np.radians([[-40, 60], [-40, 40], [-35, 35], [0, 70], [0, 78]])
for i in range(9000):
    x = np.clip(best + rng.normal(0, .5 * (1 - i / 9000) ** 2 + .01, 5), lim[:, 0], lim[:, 1]) if i > 800 else rng.uniform(lim[:, 0], lim[:, 1]); c = cost(x)
    if c < bc: best, bc = x, c
q, RR = chain(best); print('THUMB', np.degrees(best).round(), 'cost', round(bc, 3), 'tip from goal mm', round(1000 * np.linalg.norm(q[3] - goal), 1))
prev = np.eye(3)
for j, Rj in zip((1, 2, 3), RR):
    ax_t, an = Matrix((Rj @ prev.T).tolist()).to_quaternion().to_axis_angle(); bend(f'finger1-{j}' + s, math.degrees(an), ax_t); prev = Rj
GRIP = {'centre': list(map(float, gc)), 'axis': list(map(float, tilt)), 'palm': list(map(float, pn)), 'along': list(map(float, along)), 'radius': float(RAD), 'knuckles': list(map(float, ax_))}
# how far each finger bone of the fist turns back to the open hand (world rotation): the fidget throws and catches the dagger
GRIP['open'] = {n: [list(map(float, r)) for r in (OPEN[n].to_3x3().normalized() @ (rig.matrix_world @ rig.pose.bones[n].matrix).to_3x3().normalized().inverted())] for n in OPEN}
next(m for m in h.modifiers if m.type == 'MASK').show_viewport = True
J = {pb.name: [list(head(pb.name)), list(head(pb.name, True))] for pb in rig.pose.bones}
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
o = bpy.data.objects.new('Body', me); bpy.context.scene.collection.objects.link(o); me.transform(h.matrix_world)
for g in h.vertex_groups:
    if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
co = np.array([v.co[:] for v in me.vertices]); lo = co[:, 2].min(); co[:, 2] -= lo
J = {k: [[a[0], a[1], a[2] - lo], [b[0], b[1], b[2] - lo]] for k, (a, b) in J.items()}; GRIP['centre'][2] -= lo
# long elf ears: the upper part of the ear is drawn out to a point, up, back and a little outwards. Which vertices are ear, and how
# much, comes from MakeHuman's own "move the ear" target
import gzip
E = T['ear']; EARW = np.zeros(len(co))
for k, sd in ((1, 'l'), (-1, 'r')):
    w_ = np.zeros(len(co))
    for l in gzip.open(data / f'ears/{sd}-ear-trans-up.target.gz', 'rt'):
        if l[0] != '#' and l.strip():
            i, *d = l.split()
            if int(i) < len(co): w_[int(i)] = np.linalg.norm([float(x) for x in d])
    w_ /= w_.max(); EARW = np.maximum(EARW, w_); i = np.nonzero(w_ > .02)[0]; q = co[i] * [k, 1, 1]; w_ = w_[i]; full = q[w_ > .6]; z0, z1 = full[:, 2].min(), full[:, 2].max(); top = full[full[:, 2] > z1 - .006].mean(0); base = np.array([0, 0, z0 + (z1 - z0) * E['from']]); base[:2] = full[np.abs(full[:, 2] - base[2]) < .008].mean(0)[:2]
    tip = top + [E['out'], E['back'], E['up']]; t = np.clip((q[:, 2] - base[2]) / (z1 - base[2]), 0, 1); c0 = base + np.outer(t, top - base); c1 = base + np.outer(t, tip - base) - np.outer(np.sin(np.pi * t), [0, 1, 0]) * E['bow']
    e2 = c1 + (q - c0) * (1 - E['thin'] * t ** 1.3)[:, None]; out_ = np.clip((q[:, 0] - np.interp(q[:, 2], [base[2], z1], [full[:, 0].min(), full[:, 0].min()]) - E["root"]) / .008, 0, 1); s_ = np.clip((w_ - .5) / .4, 0, 1) * out_ * np.clip(t * 5, 0, 1) ** .8; q = q * (1 - s_[:, None]) + e2 * s_[:, None]; co[i] = q * [k, 1, 1]
    print('ear', sd, len(full), 'z', (z0 - J['eye.L'][0][2]).round(3), (z1 - J['eye.L'][0][2]).round(3), 'tip', tip.round(3))
me.vertices.foreach_set('co', co.ravel()); me.update(); np.save(P / 'work/ear_w.npy', EARW)
tri = np.array([p.vertices[:3] for p in me.polygons])
def wid(z, lim=1.):                                        # width and depth of the skin at a height: the build is tuned against the sprite's widths
    q = co[(np.abs(co[:, 2] - z) < .012) & (np.abs(co[:, 0]) < lim)]; return (round(float(np.ptp(q[:, 0])), 3), round(float(np.ptp(q[:, 1])), 3))
print('WIDTH shoulder joints', round(2 * J['upperarm01.L'][0][0], 3), 'armpit', wid(J['upperarm01.L'][0][2] - .10, J['upperarm01.L'][0][0] - .005), 'under chest', wid(1.25, .2), 'waist', wid(1.11, .2), 'hips', wid(.95, .24), 'neck', wid(J['neck01'][0][2] + .035, .1), 'head', wid(J['eye.L'][0][2] - .02, .085))
q = co[(np.abs(co[:, 2] - .80) < .01) & (co[:, 0] > .02) & (co[:, 0] < .3)]; print('THIGH', np.ptp(q[:, 0]).round(3), 'knee', np.ptp(co[(np.abs(co[:, 2] - J['lowerleg01.L'][0][2]) < .01) & (co[:, 0] > .02) & (co[:, 0] < .3)][:, 0]).round(3), 'height', co[:, 2].max().round(3), 'hip z', round(J['upperleg01.L'][0][2], 3))
if '--probe' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/tmp' / (Path(next(a for a in sys.argv if a.endswith('.json'))).stem + '.blend'))); sys.exit()
(P / 'work/grip.json').write_text(json.dumps(GRIP)); (P / 'work/body_joints.json').write_text(json.dumps(J))
print('BODY', len(me.vertices), len(me.polygons), co.min(0).round(3), co.max(0).round(3))
for k in ('head', 'neck01', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05', 'eye.L'): print(k, np.round(J[k][0], 3))
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/body.blend'))
