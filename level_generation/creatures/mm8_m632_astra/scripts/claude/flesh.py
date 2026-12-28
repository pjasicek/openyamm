"""Arms, thighs and hands: the MPFB man of body.py (adult.npz), every segment carried onto the joints of this rig and given the thickness measured on the sprite.
The right hand is closed round the stock; the left one is its mirror picture and opens and closes with the finger joints. Writes work/claude/flesh.npz (bind pose, mm, x his left,
y forward, z up) and flesh_joints.json (finger joints in the frame of the grip)."""
import bpy, bmesh, json, math
from pathlib import Path
import numpy as np
from mathutils import Vector
Q = Path(__file__).resolve().parents[2] / 'work/claude'; d = np.load(Q / 'adult.npz'); V, F, W, NM = d['v'].astype(float), d['f'], d['w'], d['names'].tolist(); J = dict(zip(d['jn'].tolist(), d['j'])); un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); OUT = {}
HANDS = 1.40; WR = (48., -98., -34.); L1, L2, T1, T2 = 256., 212., 251., 237.      # hand scale, wrist seen from the grip, bone lengths of the rig
def group(*keys): return sum(W[:, i] for i, n in enumerate(NM) if any(n.startswith(k) and n.endswith('.R') for k in keys))
def part(name, sel, lv=2):
    """the faces whose corners all belong to sel, smooth subdivided; returns vertices, triangles and weights of the finer mesh"""
    f = F[(sel[np.maximum(F, 0)] | (F < 0)).all(1)]; u = np.unique(f[f >= 0]); ix = np.full(len(V), -1); ix[u] = np.arange(len(u)); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], [[int(ix[k]) for k in q if k >= 0] for q in f]); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for i in range(W.shape[1]):
        k = np.nonzero(W[u, i] > 1e-4)[0]
        if len(k): g = o.vertex_groups.new(name=NM[i]); [g.add([int(q)], float(W[u[q], i]), 'REPLACE') for q in k]
    bpy.context.view_layer.objects.active = o; o.select_set(True); m = o.modifiers.new('s', 'SUBSURF'); m.levels = lv; bpy.ops.object.modifier_apply(modifier='s'); o.select_set(False); return o
def data(o):
    v = np.array([p.co[:] for p in o.data.vertices]); w = np.zeros((len(v), len(o.vertex_groups)))
    for p in o.data.vertices:
        for g in p.groups: w[p.index, g.group] = g.weight
    return v, w, [g.name for g in o.vertex_groups]
def put(o, v): o.data.vertices.foreach_set('co', np.asarray(v, float).ravel()); o.data.update()
def save(name, o, n, dens=None, flip=False):
    """detailed mesh and its thinned copy; the weights go through the collapse with the points (by distance the thumb of a fist takes over those of the finger it touches); both sides (the other one mirrored)"""
    v, w, gn = data(o); o.data.calc_loop_triangles(); f = np.array([t.vertices[:] for t in o.data.loop_triangles]); vol = np.einsum('ij,ij->i', v[f[:, 0]] - v.mean(0), np.cross(v[f[:, 1]] - v.mean(0), v[f[:, 2]] - v.mean(0))).sum(); f = f if vol > 0 else f[:, ::-1]
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); have = len(bm.faces); bm.free(); bpy.context.view_layer.objects.active = o; o.select_set(True); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True
    if dens is not None:
        g = o.vertex_groups.new(name='dens')
        for p in o.data.vertices: g.add([p.index], float(np.clip(1 - dens(np.array(p.co)), 0, 1)), 'REPLACE')
        m.vertex_group = 'dens'; m.vertex_group_factor = .001 if name == 'Palm' else .0004
    bpy.ops.object.modifier_apply(modifier='d'); o.select_set(False); lv = np.array([p.co[:] for p in o.data.vertices]); o.data.calc_loop_triangles(); lf = np.array([t.vertices[:] for t in o.data.loop_triangles]); _, lw, ln = data(o); lw = lw[:, [ln.index(x) for x in gn]]
    lw /= lw.sum(1)[:, None]; vol = np.einsum('ij,ij->i', lv[lf[:, 0]] - lv.mean(0), np.cross(lv[lf[:, 1]] - lv.mean(0), lv[lf[:, 2]] - lv.mean(0))).sum(); lf = lf if vol > 0 else lf[:, ::-1]
    for s, side in ((-1, 'R'), (1, 'L')):                       # built as his right side
        k = [-s, 1, 1]; OUT.update({f'{name}{side}|hv': (v * k).astype('f4'), f'{name}{side}|hf': f if s < 0 else f[:, ::-1], f'{name}{side}|v': lv * k, f'{name}{side}|f': lf if s < 0 else lf[:, ::-1], f'{name}{side}|w': lw, f'{name}{side}|hw': w.astype('f4'), f'{name}{side}|g': np.array(gn)})
    print('FLESH', name, 'detailed', len(f), 'low', len(lf))
def frame(a, b): z = un(b - a); y = un(np.array([0, -1., 0]) - z * (np.array([0, -1., 0]) @ z)); return np.array([np.cross(y, z) * -1, y, z])      # rows: outward for the right side is -x, forward, along
def limb(name, a, b, c, keys, to, la, lb, ra, rb, top, end, n, shape=None, dens=None, twist=(0, 0)):
    """a, b, c: joints of the man; to: place of the first joint in the rig, the limb hangs straight down; ra, rb: thickness (sideways, front to back) of the two segments"""
    A, B, C_ = J[a][0], J[b][0], J[c][0]; fa, fb = frame(A, B), frame(B, C_); la0, lb0 = np.linalg.norm(B - A), np.linalg.norm(C_ - B); u = (V - A) @ fa[2] / la0; w_ = (V - B) @ fb[2] / lb0; g = group(*keys); o = part(name, (g > .35) & (u > top) & (w_ < end)); v, w, gn = data(o); q1 = (v - A) @ fa.T; q2 = (v - B) @ fb.T
    out = np.sign(fa[0][0]) * -1; r = np.array([[out, 0], [0, 1]]); p1 = np.c_[q1[:, 0] * ra[0], q1[:, 1] * ra[1], -q1[:, 2] / la0 * la]; p2 = np.c_[q2[:, 0] * rb[0], q2[:, 1] * rb[1], -la - q2[:, 2] / lb0 * lb]; p1[:, 0] *= out; p2[:, 0] *= out
    k = ss(-.22, .22, q2[:, 2] / lb0)[:, None]; p = p1 * (1 - k) + p2 * k; p = p if shape is None else shape(p); print(name, 'widths mm at', [(z, *(round(float(np.ptp(p[abs(p[:, 2] + z) < 6][:, i])), 0) for i in (0, 1))) for z in range(40, int(la + lb * end), 40)]); put(o, p + to); bm = bmesh.new(); bm.from_mesh(o.data)      # the open upper end runs on into plate or shirt
    e_ = [e for e in bm.edges if e.is_boundary and min(q.co.z for q in e.verts) > to[2] - la * .45]; r_ = bmesh.ops.extrude_edge_only(bm, edges=e_)['geom']; q_ = [x for x in r_ if isinstance(x, bmesh.types.BMVert)]; c_ = np.mean([q.co[:] for q in q_], 0)
    for q in q_: x_ = np.array(q.co); x_[:2] = c_[:2] + (x_[:2] - c_[:2]) * (.80 if name == 'Arm' else .98) + ([26, 0] if name == 'Arm' else [0, 0]); x_[2] = max(x_[2] + 24, to[2] + (20 if name == 'Arm' else 62)); q.co = Vector(x_)
    bm.to_mesh(o.data); bm.free(); save(name, o, n, dens)
def armshape(p):
    x, y, z = p.T; r = np.hypot(x, y) + 1e-6; an = np.arctan2(y, -x); d = 0 * z                                                      # 0 = outward, 90 degrees = front
    g = lambda a, sa, h, sh: np.exp(-(((np.degrees(an) - a + 180) % 360 - 180) / sa) ** 2 - ((z - h) / sh) ** 2)
    d += 7 * g(88, 42, -150, 46) + 6 * g(-80, 40, -122, 50) + 6 * g(5, 50, -52, 44)                                    # biceps, triceps, deltoid
    d -= 5 * g(25, 12, -132, 44) + 4.5 * g(-32, 13, -112, 46) + 3.5 * g(160, 16, -150, 44)                             # the grooves between them
    d += 4 * g(35, 30, -250, 30) + 3 * g(-90, 26, -258, 14); return p + np.c_[x / r, y / r, 0 * z] * d[:, None]
def legshape(p):
    x, y, z = p.T; r = np.hypot(x, y) + 1e-6; an = np.arctan2(y, -x); d = 0 * z; g = lambda a, sa, h, sh: np.exp(-(((np.degrees(an) - a + 180) % 360 - 180) / sa) ** 2 - ((z - h) / sh) ** 2)
    d += 7 * g(80, 26, -120, 62) + 7 * g(38, 24, -158, 46) + 8 * g(140, 26, -182, 34) - 4.5 * g(112, 10, -160, 44) - 4 * g(58, 9, -165, 44) - 4.5 * g(8, 13, -140, 62); d += 6 * g(90, 30, -248, 20) - 4 * g(90, 24, -218, 9) - 3 * g(-90, 34, -246, 16)
    return p + np.c_[x / r, y / r, 0 * z] * d[:, None]
limb('Arm', 'upperarm01.R', 'lowerarm01.R', 'wrist.R', ('upperarm', 'lowerarm', 'shoulder', 'wrist'), [-237., 35, 922], L1, L2, (1360., 1100.), (1200., 1130.), .02, .93, 330, armshape, lambda c: .5 - .35 * (c[2] < 922 - 330) + .3 * (abs(c[2] - 666) < 45))
limb('Leg', 'upperleg01.R', 'lowerleg01.R', 'foot.R', ('upperleg', 'lowerleg', 'pelvis'), [-113., 0, 523], T1, T2, (940., 860.), (900., 860.), -.03, .45, 330, legshape, lambda c: .5 + .3 * (abs(c[2] - 272) < 50))
# ---------------------------------------------------------------- hands
C, ax, pa, al = d['centre'], un(d['axis']), un(d['palm']), un(d['along']); E = np.array([pa, al, ax]); tog = lambda p: (np.asarray(p, float) - C) @ E.T * HANDS * 1000      # frame of the grip: x out of the palm, y to the fingers, z to the thumb side
g = group('wrist', 'metacarpal', 'finger', 'lowerarm02'); o = part('Palm', (g > .5) & ((V - C) @ al * HANDS * 1000 > -146)); v, w, gn = data(o); p = tog(v)
JO = {f'{i - 1}{j}': [tog(J[f'finger{i}-{j + 1}.R'][k]).tolist() for k in (0, 1)] for i in range(1, 6) for j in range(3)}
# a dwarf's hand: thick fingers and heels, knuckles and tendons; nothing enters the wood (20 mm)
fi_ = sum(w[:, i] for i, n in enumerate(gn) if n.startswith('finger')); o.data.vertices.foreach_set('co', p.ravel()); o.data.update(); n_ = np.array([q.normal[:] for q in o.data.vertices]); n_ *= np.sign((n_ * (p - p.mean(0))).sum()); wr = 1 + 0 * p[:, 1]; amt = (4.4 * fi_ + 4.0 * (1 - fi_)) * wr
nail = np.zeros(len(p))
for i in range(5):
    a, b = np.array(JO[f'{i}2'][0]), np.array(JO[f'{i}2'][1]); m = np.linalg.norm(p - (b - (b - a) * .12), axis=1); amt *= 1 - .45 * np.exp(-(m / 11) ** 4)
    for j, h, r_ in ((0, 5.0, 13), (1, 3.4, 10), (2, 1.8, 8)):
        if i == 0 and j == 0: continue
        q = np.array(JO[f'{i}{j}'][0]); out = -un(np.r_[-q[:2], 0]) * -1; back = np.maximum(0, n_ @ un(np.r_[q[:2] - np.array([12, 0]) * (j == 0), 0])); amt += h * np.exp(-(np.linalg.norm(p - q, axis=1) / r_ / 1.5) ** 2) * back ** 1.5
    if i:                                                       # tendon from the wrist to the knuckle on the back of the hand
        q = np.array(JO[f'{i}0'][0]); e = np.array([-62, -100, -28 + 7 * (2.5 - i)]); t = np.clip(((p - e) @ (q - e)) / ((q - e) @ (q - e)), 0, 1); amt += 2.2 * np.exp(-(np.linalg.norm((p - e - np.outer(t, q - e)) * [.35, 1, 1], axis=1) / 4.5) ** 2) * np.maximum(0, -n_[:, 0]) * ss(.12, .4, t) * ss(1, .8, t)
p2 = p + n_ * amt[:, None]; ed = np.array(o.data.edge_keys); dg = np.bincount(ed.ravel(), minlength=len(p))[:, None]
for it in range(3):
    a = np.zeros_like(p2); np.add.at(a, ed[:, 0], p2[ed[:, 1]]); np.add.at(a, ed[:, 1], p2[ed[:, 0]]); p2 += (a / dg - p2) * .35 * (1 - .7 * fi_[:, None])
rr = np.hypot(p2[:, 0], p2[:, 1]); lim = 20.6; k_ = np.where(rr < lim, lim / np.maximum(rr, 1), 1); p2[:, :2] *= k_[:, None]; print('pressed out of the wood', int((k_ > 1).sum()), 'of', len(p2), 'deepest', round(float(lim - rr.min()), 1)); p = p2; put(o, p)
(Q / 'flesh_joints.json').write_text(json.dumps(dict(joints=JO, wrist=tog(J['wrist.R'][0]).tolist(), WR=WR, HANDS=HANDS))); print('wrist', np.round(tog(J['wrist.R'][0]), 1), {k: np.round(q[0]).tolist() for k, q in JO.items()}, 'size', np.round(p.min(0)), np.round(p.max(0)))
tips = [np.array(JO[f'{i}2'][1]) for i in range(5)]; kn = [np.array(JO[f'{i}{j}'][0]) for i in range(5) for j in (0, 1, 2)]
save('Palm', o, 588, lambda c: .22 + .72 * max([math.exp(-(np.linalg.norm(c - t) / 19) ** 2) for t in tips] + [.6 * math.exp(-(np.linalg.norm(c - t) / 15) ** 2) for t in kn]))
np.savez_compressed(Q / 'flesh.npz', **OUT)
