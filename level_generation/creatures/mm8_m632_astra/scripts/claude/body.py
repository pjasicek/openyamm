"""The skin of the dark dwarf: an MPFB (MakeHuman, CC0) man with this face, his right hand closed round the stock of the crossbow (20 mm radius where he holds it),
every joint until its pad touches the wood. Method and solver from the accepted mm6_dwa1_opus/scripts/body.py. Writes work/claude/body.blend (mapped to the frame in which the face is
sculpted) and work/claude/adult.npz (posed, before any mapping: skin.py cuts arms, hands and thighs out of it)."""
import bpy, json, math, os, sys
from pathlib import Path
import numpy as np
import addon_utils
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[2]; OUT = P / 'work/claude'; OUT.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
macro = {"gender": 1.0, "age": 0.72, "muscle": 0.97, "weight": 0.62, "proportions": 0.5, "height": 0.45, "cupsize": 0.5, "firmness": 0.5, "race": {"asian": 0.0, "caucasian": 1.0, "african": 0.0}}
h = HumanService.create_human(macro_detail_dict=macro); data = Path(os.environ['BLENDER_USER_EXTENSIONS']) / 'blender_org/mpfb/data/targets'
for name, value in json.loads((P / 'scripts/claude/face_targets.json').read_text()).items():
    hits = list(data.glob(f'**/{name}.target*')); assert hits, name
    TargetService.load_target(h, str(hits[0]), weight=value, name=name)
rig = HumanService.add_builtin_rig(h, "default"); bpy.context.view_layer.update()
def head(b, tail=False): pb = rig.pose.bones[b]; return rig.matrix_world @ (pb.tail if tail else pb.head)
def A(b, tail=False): return np.array(head(b, tail))
def setm(pb, m): pb.matrix = rig.matrix_world.inverted() @ m; bpy.context.view_layer.update()
def aim(bone, child_tail, direction):
    pb = rig.pose.bones[bone]; a = head(bone); d = (head(*child_tail) - a).normalized(); q = d.rotation_difference(Vector(direction).normalized()); setm(pb, Matrix.Translation(a) @ q.to_matrix().to_4x4() @ Matrix.Translation(-a) @ rig.matrix_world @ pb.matrix)
def bend(bone, deg, axis):
    pb = rig.pose.bones[bone]; a = head(bone); setm(pb, Matrix.Translation(a) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-a) @ rig.matrix_world @ pb.matrix)
AB = 38.
for s, k in (('.L', 1), ('.R', -1)):
    aim('upperarm01' + s, ('lowerarm01' + s,), (k * math.sin(math.radians(AB)), 0.03, -math.cos(math.radians(AB)))); aim('lowerarm01' + s, ('wrist' + s,), (k * math.sin(math.radians(AB - 3)), -0.16, -math.cos(math.radians(AB - 3))))
# ---- hands
def palm(s):
    w = A('wrist' + s); K = {f: A(f'finger{f}-1' + s) for f in range(2, 6)}; al = np.mean(list(K.values()), axis=0) - w; al /= np.linalg.norm(al); ax = K[2] - K[5]; ax -= al * (ax @ al); ax /= np.linalg.norm(ax); pn = np.cross(al, ax); pn *= np.sign(pn @ (A('finger1-3' + s, True) - w)) or 1
    return w, K, al, ax, pn
def curl(s, tab, splay=1.0):
    w, K, al, ax, pn = palm(s); sg = 1 if np.dot(np.cross(ax, al), pn) > 0 else -1
    for f in range(2, 6):
        b = f'finger{f}-1' + s; d = A(f'finger{f}-3' + s, True) - A(b); bend(b, splay * math.degrees(math.atan2(d @ ax, d @ al)) * -np.sign(np.cross(al, ax) @ pn), pn)
    for f, a_ in tab.items():
        for j, d_ in zip((1, 2, 3), a_): bend(f'finger{f}-{j}' + s, d_ * sg, ax)
    return w, K, al, ax, pn
# The axe hand: the real shaft (20 mm radius at the socket, axe.py) stands in the hand and every joint closes until the pad touches it.
s = '.R'; HAND = 1.45; HAFT = .0205 / HAND; GAP = .0004; fb = [f'finger{f}-{j_}{s}' for f in range(1, 6) for j_ in (1, 2, 3)]
class Fit:
    def __init__(s, x, c): s.x, s.cost = x, c
def least_squares(f, x0, bounds):                        # Levenberg-Marquardt inside a box (Blender's Python has no scipy)
    lo, hi = np.array(bounds[0], float), np.array(bounds[1], float); x = np.clip(np.array(x0, float), lo, hi); r = f(x); c = .5 * r @ r; mu = 1e-2
    for _ in range(60):
        J_ = np.stack([(f(np.where(np.arange(len(x)) == i, x + 1e-5, x)) - r) / 1e-5 for i in range(len(x))], 1); H_ = J_.T @ J_; y = np.clip(x - np.linalg.solve(H_ + mu * np.diag(np.diag(H_) + 1e-9), J_.T @ r), lo, hi); r2 = f(y); c2 = .5 * r2 @ r2
        if c2 < c: done = c - c2 < 1e-9 * max(c, 1e-9); x, r, c, mu = y, r2, c2, max(mu * .4, 1e-9)
        else: done = mu > 1e8; mu *= 4
        if done: break
    return Fit(x, c)
def nearest(P_, Q_): return np.sqrt(((np.asarray(Q_)[:, None] - P_[None]) ** 2).sum(-1)).min(1)
for m_ in h.modifiers:
    if m_.type == 'MASK': m_.show_viewport = False
names_ = {g.index: g.name for g in h.vertex_groups}; dom = np.array([max([(e.weight, names_[e.group]) for e in v.groups if names_[e.group] in rig.pose.bones] or [(0, '')])[1] for v in h.data.vertices]); nb = np.zeros(len(dom), bool)
for v in h.data.vertices: nb[v.index] = v.index < 13380      # the body itself, not MakeHuman's helper cages
def skin_now():
    e_ = h.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e_.to_mesh(); c = np.array([h.matrix_world @ v.co for v in m.vertices]); e_.to_mesh_clear(); assert len(c) == len(dom); return c
def line(p, a, g): d = np.asarray(p) - a; return np.linalg.norm(d - np.outer(d @ g, g) if d.ndim == 2 else d - g * (d @ g), axis=-1)
w, K, al, ax, pn = curl(s, {}); base = {b: rig.pose.bones[b].matrix_basis.copy() for b in fb}; w, K, al, ax, pn = palm(s); sg = 1 if np.dot(np.cross(ax, al), pn) > 0 else -1
g = ax + al * .38; g /= np.linalg.norm(g); REST = {f: np.array([A(f'finger{f}-1' + s), A(f'finger{f}-2' + s), A(f'finger{f}-3' + s), A(f'finger{f}-3' + s, True)]) for f in range(2, 6)}      # the shaft lies a little aslant, as in a real fist
rot = lambda v, an: v * math.cos(an) + np.cross(ax, v) * math.sin(an) + ax * (ax @ v) * (1 - math.cos(an))
def chain(f, x):
    q = REST[f]; o_ = [q[0]]; an = 0
    for k in range(3): an += x[k] * sg; o_.append(o_[-1] + rot(q[k + 1] - q[k], an))
    return np.array(o_)
kn = np.mean([K[f] for f in range(2, 6)], axis=0); dp = HAFT + .012; dl = -.021; TH = {(f, k): .0085 for f in range(2, 6) for k in range(3)}
for rnd in range(9):
    for b in fb: rig.pose.bones[b].matrix_basis = base[b]
    bpy.context.view_layer.update(); gc = kn + pn * dp + al * dl; X = {}
    for f in range(2, 6):
        def cost(x):                                       # every phalanx lies on the shaft with its middle and enters it nowhere
            c = chain(f, x); r_ = []
            for k in range(3):
                d_ = np.array([line(c[k] * (1 - u_) + c[k + 1] * u_, gc, g) for u_ in (.3, .5, .7, .9, 1.)]) - HAFT - TH[f, k]; r_ += [900 * min(0, z) for z in d_]; r_.append(170 * (d_[1] if k < 2 else d_[2]))
            return np.r_[r_, .10 * (x - [1.1, 1.15, .75])]
        x = min((least_squares(cost, x0, bounds=([.15, .1, .05], [1.60, 1.90, 1.25])) for x0 in ([1.1, 1.1, .7], [.8, 1.3, .8], [.7, .8, .6], [1.3, .8, .5])), key=lambda r: r.cost).x
        X[f] = x
        for k in range(3): bend(f'finger{f}-{k + 1}' + s, math.degrees(X[f][k]) * sg, ax)
    c = skin_now(); pal = nb & np.array([d_.endswith(s) and d_.startswith(('wrist', 'metacarpal')) for d_ in dom]); near = pal & (np.abs((c - gc) @ g) < .055); gp = line(c[near], gc, g).min() - HAFT; dp -= .8 * (gp - GAP); say = []
    for f in range(2, 6):
        for k in range(3): m_ = nb & (dom == f'finger{f}-{k + 1}' + s); q_ = line(c[m_], gc, g).min() - HAFT; TH[f, k] -= .8 * (q_ - GAP); TH[f, k] = min(max(TH[f, k], .005), .015); say.append(round(float(q_ * HAND * 1000), 1))
    print('grip round', rnd, 'palm gap mm', round(gp * HAND * 1000, 1), 'finger gaps mm', say)
print('finger angles', {f: np.degrees(x).round().tolist() for f, x in X.items()})
# the thumb closes over the first two fingers: its joints are solved against the skin of the hand and the shaft
tilt = g; T0 = np.array([A('finger1-1' + s), A('finger1-2' + s), A('finger1-3' + s), A('finger1-3' + s, True)]); mid = A('finger2-3' + s) * .60 + A('finger3-3' + s) * .40; out_ = (mid - gc) - g * ((mid - gc) @ g); out_ /= np.linalg.norm(out_)
c = skin_now(); fs = c[nb & np.array([d_.startswith(('finger2', 'finger3')) and d_.endswith(s) for d_ in dom])]; goal = mid + out_ * .0195
def rv_(r): a_ = np.linalg.norm(r); k_ = r / max(a_, 1e-9); Kx = np.array([[0, -k_[2], k_[1]], [k_[2], 0, -k_[0]], [-k_[1], k_[0], 0]]); return np.eye(3) + math.sin(a_) * Kx + (1 - math.cos(a_)) * Kx @ Kx
HX = np.cross(T0[1] - T0[0], T0[3] - T0[1]); HX /= np.linalg.norm(HX); HX *= np.sign(np.cross(HX, T0[3] - T0[1]) @ (goal - T0[3])) or 1
def tchain(x):
    Q = np.eye(3); o_ = [T0[0]]; hx = HX
    for k in range(3): Q = Q @ (rv_(x[:3]) if k == 0 else rv_(hx * x[2 + k])); o_.append(o_[-1] + Q @ (T0[k + 1] - T0[k]))
    return np.array(o_)
def tcost(x):
    q = tchain(x); pts = np.concatenate([q[1:2], [q[1] * (1 - u) + q[2] * u for u in (.35, .7, 1)], [q[2] * (1 - u) + q[3] * u for u in (.35, .7, .95)]]); d_ = nearest(fs, pts)
    axd = q[3] - q[2]; axd = axd / np.linalg.norm(axd)
    return np.r_[(q[2] * .35 + q[3] * .65 - goal) * 45, 700 * np.maximum(0, .0104 - d_), 900 * np.maximum(0, HAFT + .0128 - line(pts, gc, g)), .22 * x[:3], .25 * x[3:]]
rng = np.random.default_rng(3); ST = [np.r_[rng.uniform(-1.2, 1.2, 3), rng.uniform(.05, .9, 2)] for _ in range(70)]; best = min((least_squares(tcost, x0, bounds=([-1.5] * 3 + [-.05, .05], [1.5] * 3 + [1.0, 1.1])) for x0 in ST), key=lambda r: r.cost); x = best.x; hx = HX; a0 = np.linalg.norm(x[:3]); bend('finger1-1' + s, math.degrees(a0), x[:3] / a0); hx1 = rv_(x[:3]) @ hx
for k in (1, 2): bend(f'finger1-{k + 1}' + s, math.degrees(x[2 + k]), hx1)
c = skin_now(); tb = c[nb & np.array([d_.startswith('finger1') and d_.endswith(s) and d_[8] != '1' for d_ in dom])]; tj = tchain(x); print('thumb pad to goal mm', ((tj[2] * .35 + tj[3] * .65 - goal) * 1200).round(1), x.round(2), 'cost %.4f' % best.cost, 'to fingers mm', (nearest(fs, tb).min() * HAND * 1000).round(1), 'to shaft mm', round((line(tb, gc, g).min() - HAFT) * HAND * 1000, 1)); RAD = HAFT
GRIP = {'centre': gc, 'axis': tilt, 'palm': pn, 'along': al}
curl('.L', {2: (18, 26, 16), 3: (24, 30, 18), 4: (28, 34, 20), 5: (30, 36, 20)}, .55)
w, K, al, ax, pn = palm('.L'); bend('finger1-1.L', 10, np.cross(al, pn) * 1.0); PL = {'along': al, 'thumbward': ax, 'palm': pn}
mask = next(m for m in h.modifiers if m.type == 'MASK'); mask.show_viewport = True
J = {pb.name: np.array([list(head(pb.name)), list(head(pb.name, True))]) for pb in rig.pose.bones}
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o = bpy.data.objects.new('Body', me); bpy.context.scene.collection.objects.link(o); me.transform(h.matrix_world)
for g in h.vertex_groups:
    if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
co = np.array([v.co[:] for v in me.vertices]); print('adult', co.min(0).round(3), co.max(0).round(3), {k: J[k][0].round(3).tolist() for k in ('head', 'eye.L', 'neck01', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05')})
# ---- the dwarf's joints (metres, from the masters) and how thick each piece becomes
un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def seg(a, b, a2, b2, t, t2=None, side=(1, 0, 0)):
    """Affine map: a->a2, b->b2 along the bone, thickness times t (across `side`) and t2."""
    d, d2 = b - a, np.asarray(b2, float) - a2; L, L2 = np.linalg.norm(d), np.linalg.norm(d2); e, e2 = d / L, d2 / L2; q = np.array(Vector(e).rotation_difference(Vector(e2)).to_matrix())
    x = un(np.asarray(side, float) - e2 * (e2 @ np.asarray(side, float))); y = np.cross(e2, x); S = np.outer(e2, e2) * L2 / L + np.outer(x, x) * t + np.outer(y, y) * (t2 or t); M = S @ q; return M, np.asarray(a2, float) - M @ a
def unif(a, a2, s): return np.diag(np.broadcast_to(s, 3)).astype(float), np.asarray(a2, float) - np.diag(np.broadcast_to(s, 3)) @ a
g0 = lambda b, i=0: J[b][i]; T, N = {}, {}
HT_S = np.array([1.11, 1.07, 1.09]); ht = lambda p: (np.asarray(p, float) - HT_A) * HT_S + HT_B; HT_A, HT_B = np.array([0, -.06, 1.16]), np.array([0, -.075, 1.205])      # the face is sculpted in the frame of mm7_m190's head (head.py) and carried over by this map
eye = (g0('eye.L') + g0('eye.R')) / 2; HS = np.array([.99, .95, .89]) * HT_S; T['head'] = unif(eye, ht((0, -.092, 1.160)), HS); hp = T['head'][0] @ g0('head') + T['head'][1]
nk = g0('neck01'); N['neck01'] = np.array([0, .018, 1.055]); T['neck'] = seg(nk, g0('head'), N['neck01'], hp, 1.30)
SHO, HIP = np.array([.215, .010, .995]), np.array([.100, .010, .618]); sh, hi = g0('upperarm01.L'), g0('upperleg01.L')
sz = (SHO[2] - HIP[2]) / (sh[2] - hi[2]); sx = 1.10; sy = 1.18; T['trunk'] = (np.diag([sx, sy, sz]), np.array([0, .012 - sy * hi[1], HIP[2] - sz * hi[2]]))
for s, k in (('.L', 1), ('.R', -1)):
    m = np.array([k, 1, 1.]); S_ = SHO * m; E_ = S_ + .220 * un([k * math.sin(math.radians(AB)), .09, -math.cos(math.radians(AB))]); W_ = E_ + .218 * un([k * math.sin(math.radians(AB - 3)), -.17, -math.cos(math.radians(AB - 3))]); H_, K_, F_ = HIP * m, np.array([.126, -.006, .388]) * m, np.array([.146, .020, .098]) * m
    T['upperarm' + s] = seg(g0('upperarm01' + s), g0('lowerarm01' + s), S_, E_, 1.26, 1.22); T['lowerarm' + s] = seg(g0('lowerarm01' + s), g0('wrist' + s), E_, W_, 1.36, 1.30)
    q = np.array(Vector(un(g0('wrist' + s) - g0('lowerarm01' + s))).rotation_difference(Vector(un(W_ - E_))).to_matrix()); T['hand' + s] = (q * HAND, W_ - q @ g0('wrist' + s) * HAND)
    T['clav' + s] = seg(g0('clavicle' + s), g0('upperarm01' + s), T['trunk'][0] @ g0('clavicle' + s) + T['trunk'][1], S_, 1.15)
    T['upperleg' + s] = seg(g0('upperleg01' + s), g0('lowerleg01' + s), H_, K_, 1.28, 1.24); T['lowerleg' + s] = seg(g0('lowerleg01' + s), g0('foot' + s), K_, F_, 1.16)
    r = Matrix.Rotation(k * math.radians(12), 3, 'Z'); r = np.array(r); T['foot' + s] = (r * 1.12, F_ - r @ g0('foot' + s) * 1.12)
def key(g):
    s = g[-2:] if g[-2:] in ('.L', '.R') else ''; b = g[:-2] if s else g
    if b.startswith(('spine', 'root', 'pelvis', 'breast')): return 'trunk'
    if b.startswith('neck'): return 'neck'
    for p, t in (('clavicle', 'clav'), ('shoulder', 'clav'), ('upperarm', 'upperarm'), ('lowerarm', 'lowerarm'), ('wrist', 'hand'), ('finger', 'hand'), ('metacarpal', 'hand'), ('upperleg', 'upperleg'), ('lowerleg', 'lowerleg'), ('foot', 'foot'), ('toe', 'foot')):
        if b.startswith(p) and s: return t + s
    return 'head' if g in J else None
gm = {g.index: key(g.name) for g in o.vertex_groups}; ks = sorted(T); W = np.zeros((len(co), len(ks)))
for v in me.vertices:
    for e in v.groups:
        if gm.get(e.group): W[v.index, ks.index(gm[e.group])] += e.weight
bad = W.sum(1) < 1e-6; print('no weights', bad.sum()); W[bad, ks.index('head')] = 1; W /= W.sum(1)[:, None]
gn = sorted(g.name for g in o.vertex_groups if g.name in J); gx = {o.vertex_groups[n].index: i for i, n in enumerate(gn)}; WA = np.zeros((len(co), len(gn)), 'f4')
for v in me.vertices:
    for e in v.groups:
        if e.group in gx: WA[v.index, gx[e.group]] = e.weight
tri_ = [tuple(p.vertices) for p in me.polygons]
np.savez_compressed(OUT / 'adult.npz', v=co, f=np.array([(*t, -1) if len(t) == 3 else t for t in tri_ if len(t) in (3, 4)]), names=gn, w=WA, jn=list(J), j=np.array([J[k] for k in J]), hand=HAND, centre=GRIP['centre'], axis=GRIP['axis'], palm=GRIP['palm'], along=GRIP['along'])
new = sum(W[:, i][:, None] * (co @ T[k][0].T + T[k][1]) for i, k in enumerate(ks))
J2 = {b: np.array([T[key(b) or 'head'][0] @ x + T[key(b) or 'head'][1] for x in ab]) for b, ab in J.items()}
R = T['hand.R'][0]; GRIP = {'centre': (R @ GRIP['centre'] + T['hand.R'][1]).tolist(), **{k: (R @ GRIP[k]).tolist() for k in ('axis', 'palm', 'along')}, 'radius': float(RAD), **{'L_' + k: (T['hand.L'][0] @ v).tolist() for k, v in PL.items()}}
lo = new[:, 2].min(); print('sole at', lo.round(4)); me.vertices.foreach_set('co', new.ravel()); me.update()
(OUT / 'grip.json').write_text(json.dumps(GRIP)); (OUT / 'body_joints.json').write_text(json.dumps({k: v.tolist() for k, v in J2.items()}))
print('BODY', len(me.vertices), new.min(0).round(3), new.max(0).round(3), 'haft mm', round(RAD * 1000, 1)); print({k: J2[k][0].round(3).tolist() for k in ('head', 'eye.L', 'neck01', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05')})
for p in me.polygons: p.use_smooth = True
m = o.modifiers.new('s', 'SUBSURF'); m.levels = 1; m.render_levels = 1; m.show_viewport = False
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'body.blend'))
