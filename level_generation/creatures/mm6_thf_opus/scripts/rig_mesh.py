"""Step 2a: one mesh with skin weights. Joint names are the installed model's (the binding and the look nodes use them), their places are this body's, their axes the donor's bind axes turned onto
this body's bones. Weights come from the MakeHuman body under the clothes; both daggers are added in the fists' grips (grip_fit.py). The cloak only gets a stand-in here (everything on the chest):
cloak_fit.py gives it its own joints after the simulation. Writes work/rig0.npz."""
import bpy, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/low.blend')); sc = bpy.context.scene
with bpy.data.libraries.load(str(P / 'work/body.blend')) as (a, b): b.objects = ['Body']
body = b.objects[0]; J = {k: (np.array(x), np.array(y)) for k, (x, y) in json.loads((P / 'work/body_joints.json').read_text()).items()}; D = np.load(P / 'work/donor.npz'); dn = [str(x) for x in D['names']]
un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
X, Y, Z = np.eye(3); j = lambda n: J[n][0]; JT = []; NZ = j('neck01')[2]
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]        # x back along the bone, y the hinge
def donor_axes(n, child, d):                               # the donor's bind axes, turned by the least angle so that its bone lies along ours
    i, k = dn.index(n), dn.index(child); a = un(D['bind_p'][k] - D['bind_p'][i]); d = un(d); v = np.cross(a, d); s = np.linalg.norm(v); c = a @ d; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return (np.eye(3) + K + K @ K * ((1 - c) / max(s * s, 1e-12))) @ D['bind_R'][i]
own = lambda n: D['bind_R'][dn.index(n)].copy()
def add(n, p, pos, R, d=None): JT.append((n, p, np.asarray(pos, float), R, d))
B = 'Bip01 '; sp = [('Pelvis', None, j('spine05') * [0, 1, 1]), ('Spine', 'Pelvis', j('spine04') * [0, .7, 1]), ('Spine1', 'Spine', j('spine03') * [0, .7, 1]), ('Spine2', 'Spine1', j('spine02') * [0, .8, 1]), ('Spine3', 'Spine2', j('spine01') * [0, .8, 1]), ('Neck', 'Spine3', j('neck01') * [0, 1, 1]), ('Head', 'Neck', j('head') * [0, 1, 1])]
for n, p, q in sp: add(B + n, B + p if p else None, q, own(B + n), B + n)
FJ = {}; FN = {1: 'Thumb', 2: 'Index', 3: 'Middle', 4: 'Ring', 5: 'Pinky'}
for s, k in (('L', 1), ('R', -1)):
    m = '.' + s; q = f'{B}{s} '
    add(q + 'Clavicle', B + 'Spine3', j('clavicle' + m), donor_axes(q + 'Clavicle', q + 'UpperArm', (k * .95, 0, -.10)), q + 'Clavicle')
    up, fo = j('lowerarm01' + m) - j('upperarm01' + m), j('wrist' + m) - j('lowerarm01' + m); hin = un(np.cross(up, fo)) * -1
    add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), limb(up, hin), q + 'UpperArm'); add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), JT[-1][3])
    add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), limb(fo, hin), q + 'Forearm'); add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, JT[-1][3])
    F = un(j('finger3-1' + m) - j('wrist' + m)); T = un(j('finger2-1' + m) - j('finger5-1' + m)); T = un(T - F * (T @ F)); N = np.cross(T, F) * (1 if s == 'R' else -1)      # along the hand, to the thumb, out of the palm
    H = np.c_[-F, T, np.cross(-F, T)]; add(q + 'Hand', q + 'Forearm', j('wrist' + m), H, q + 'Hand')
    for f in range(1, 6):
        c = [j(f'finger{f}-{i}.{s}') for i in (1, 2, 3)] + [J[f'finger{f}-3.{s}'][1]]; h = np.cross(c[1] - c[0], c[3] - c[1]); h = un(h) if np.linalg.norm(h) > 1e-5 else T; h = h * (np.sign(h @ T) or 1)
        for i in range(3): n_ = f'{q}{FN[f]}{i + 1}'; add(n_, q + 'Hand' if i == 0 else FJ[f, i, s], c[i], limb(c[i + 1] - c[i], h)); FJ[f, i + 1, s] = n_
    add('Ybasesword' if s == 'R' else 'Ybasedagger', q + 'Hand', j('wrist' + m) * .5 + j('finger3-1' + m) * .5 + N * .03, np.c_[T, F, np.cross(T, F)])
    add(q + 'Thigh', B + 'Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X), q + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X), q + 'Calf')
    fw = un((j('toe2-1' + m) - j('foot' + m)) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw], q + 'Foot'); add(q + 'Toe0', q + 'Foot', (j('toe2-1' + m) * [1, 1, 0]) + [0, 0, .024], np.c_[-fw, np.cross(fw, Z), Z], q + 'Toe0')
add('Pouch', B + 'Pelvis', (-.115, -.145, 1.075), np.eye(3))
GF = P / 'work/grip_close.json'; GC = json.loads(GF.read_text()) if GF.exists() else None
if GC:
    for n in ('Ybasesword', 'Ybasedagger'): i = [x[0] for x in JT].index(n); JT[i] = (n, JT[i][1], np.array(GC[n]['centre']), np.array(GC[n]['axes']), None)
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); print('joints', NJ)
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and o is not body}; DG = np.load(P / 'work/daggers.npz')
for s, n in (('R', 'Ybasesword'), ('L', 'Ybasedagger')):
    q = JT[ix[n]]; me = bpy.data.meshes.new('Dagger.' + s); me.from_pydata((DG[s + '_x'] @ q[3].T + q[2]).tolist(), [], DG[s + '_t'].tolist()); o = bpy.data.objects.new('Dagger.' + s, me); sc.collection.objects.link(o); me.materials.append(bpy.data.materials.get('steelM') or bpy.data.materials.new('steelM')); O[o.name] = o
def to(g):
    s = g[-1] if g[-2:] in ('.L', '.R') else ''; b = g[:-2] if s else g
    for p, t in (('root', 'Pelvis'), ('pelvis', 'Pelvis'), ('spine05', 'Pelvis'), ('spine04', 'Spine'), ('spine03', 'Spine1'), ('spine02', 'Spine2'), ('spine01', 'Spine3'), ('breast', 'Spine3'), ('neck', 'Neck')):
        if b.startswith(p): return B + t
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p): return f'{B}{s} {t}' if s else None
    if b.startswith('finger') and b[7:8] == '-' and s: return FJ[int(b[6]), int(b[8]), s]
    return B + 'Head' if g in J else None
gm = {g.index: to(g.name) for g in body.vertex_groups}; bw = np.zeros((len(body.data.vertices), NJ))
for v in body.data.vertices:
    for e in v.groups:
        if gm.get(e.group): bw[v.index, ix[gm[e.group]]] += e.weight
print('body verts without weights', int((bw.sum(1) < 1e-6).sum())); bw /= np.maximum(bw.sum(1), 1e-9)[:, None]; bco = [v.co[:] for v in body.data.vertices]; bf = [p.vertices[:] for p in body.data.polygons]; BV = BVHTree.FromPolygons(bco, bf)
def sample(p): h, n, f, d = BV.find_nearest(Vector(p)); w = poly_3d_calc([Vector(bco[i]) for i in bf[f]], h); return np.array(w) @ bw[list(bf[f])]
def smooth(w, ed, it):
    n = np.bincount(ed.ravel(), minlength=len(w))[:, None]
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]]); np.add.at(a, ed[:, 1], w[ed[:, 0]]); w = .5 * w + .5 * a / np.maximum(n, 1)
    return w
V, Fc, part, mat_, W = [], [], [], [], []; pn = sorted(O); mats = sorted({m.name for o in O.values() for m in o.data.materials if m}); SPN = [ix[B + x] for x in ('Pelvis', 'Spine', 'Spine1', 'Spine2', 'Spine3')]; SPZ = np.array([JT[i][2][2] for i in SPN]); BELT = 1.10
def trunk(z):                                              # belt and what hangs from it: pelvis and the two spines round it, by height
    t = ss(BELT - .06, BELT + .06, z); w = np.zeros((len(z), NJ)); w[:, ix[B + 'Pelvis']] = 1 - .62 * t; w[:, ix[B + 'Spine']] = .62 * t * (1 - .45 * t); w[:, ix[B + 'Spine1']] = .62 * t * .45 * t; return w
for pi, n in enumerate(pn):
    o = O[n]; me = o.data; v = np.array([x.co[:] for x in me.vertices]); ed = np.array(me.edge_keys); w = np.zeros((len(v), NJ)); base = n.split('.')[0]; s = 'L' if '.L' in n else 'R'; one = lambda b: w.__setitem__((slice(None), ix[b]), 1)
    if base in ('Eye', 'Cap', 'Fringe', 'Strand', 'Ring', 'Beard'): one(B + 'Head')
    elif base == 'Dagger': one('Ybasesword' if s == 'R' else 'Ybasedagger')
    elif base in ('Belt', 'Buckle', 'Tongue', 'SheathLoop', 'Sheath', 'Hilt', 'Guard', 'Gem'): w = trunk(np.full(len(v), BELT))
    elif base in ('Pouch', 'PouchTongue'): one('Pouch')
    elif base == 'BootCuff': one(f'{B}{s} Calf')
    elif base == 'Cloak': one(B + 'Spine3')
    elif base == 'Hood':                                   # the free part turns with the head, the edge on the shoulders stays, the neck between them takes half
        p_ = np.array([d.value for d in me.attributes['hp'].data]); h = ss(.0, .24, p_); lo = ss(.08, -.08, p_); w[:, ix[B + 'Head']] = h; w[:, ix[B + 'Spine3']] = (1 - h) * lo; w[:, ix[B + 'Neck']] = (1 - h) * (1 - lo)
    elif base in ('Skirt', 'Tunic'):                       # pelvis at the belt, the thighs at the hem; the change between the legs goes by position
        z = v[:, 2]; t = .97 * ss(1.03, .86, z); sd = ss(-.060, .060, v[:, 0]); w[:, ix[B + 'L Thigh']] = t * sd; w[:, ix[B + 'R Thigh']] = t * (1 - sd); q = trunk(z); w += q * (1 - t)[:, None]
    else:
        w = np.array([sample(p) for p in v])
        if base == 'Skin':
            hd = np.maximum(ss(NZ - .015, NZ + .018, v[:, 2]) * ss(-.045, -.075, v[:, 1]), ss(NZ + .050, NZ + .095, v[:, 2])); w = smooth(w, ed, 4); w = w * (1 - hd[:, None]); w[:, ix[B + 'Head']] += hd; c = ss(NZ - .010, NZ - .040, v[:, 2])[:, None]; w *= 1 - c; w[:, ix[B + 'Spine3']] += c[:, 0]
        if base != 'Hand':
            for (f_, i_, s_), n_ in FJ.items(): w[:, ix[f'{B}{s_} Hand']] += w[:, ix[n_]]; w[:, ix[n_]] = 0
            for t in 'LR':
                if base != 'Skin': w[:, ix[f'{B}{t} Forearm']] += w[:, ix[f'{B}{t} Hand']]; w[:, ix[f'{B}{t} Hand']] = 0
        if base in ('Vest', 'Under'):                                 # the jerkin follows neither neck nor thighs, and only half of the arm's pull
            w[:, SPN[-1]] += w[:, ix[B + 'Neck']] + w[:, ix[B + 'Head']]; w[:, ix[B + 'Neck']] = w[:, ix[B + 'Head']] = 0
            for t in 'LR':
                w[:, ix[B + 'Pelvis']] += w[:, ix[f'{B}{t} Thigh']]; w[:, ix[f'{B}{t} Thigh']] = 0
                for a_ in ('UpperArm', 'Forearm'): m_ = w[:, ix[f'{B}{t} {a_}']] * (.5 if a_ == 'UpperArm' else 1); w[:, ix[f'{B}{t} {a_}']] -= m_; w[:, ix[f'{B}{t} Clavicle']] += m_
            w = smooth(w, ed, 6); h = ss(BELT + .10, BELT + .03, v[:, 2])[:, None]; w = w * (1 - h) + trunk(np.maximum(v[:, 2], BELT)) * h
        if base == 'Sleeve': w[:, ix[f'{B}{s} UpperArm']] += w[:, ix[B + 'Spine3']] * .5; w[:, ix[B + 'Spine3']] *= .5; w = smooth(w, ed, 3)
        if base == 'Trousers':
            w = smooth(w, ed, 12); q_ = ss(.66, .78, v[:, 2]) * ss(.10, .03, np.abs(v[:, 0])); sh = ss(-.065, .065, v[:, 0])
            for n_ in [x for x in ix if x.startswith(B + 'L ')]: l_, r_ = ix[n_], ix[n_.replace(' L ', ' R ')]; T_ = w[:, l_] + w[:, r_]; w[:, l_] = w[:, l_] * (1 - q_) + T_ * sh * q_; w[:, r_] = w[:, r_] * (1 - q_) + T_ * (1 - sh) * q_
        if base == 'Boot':                                 # calf, foot and toe by position
            w[:] = 0; an = j('foot.' + s)[2]; f = ss(an + .080, an + .015, v[:, 2]); a0, t0 = j('foot.' + s), j('toe2-1.' + s); fw = un((t0 - a0) * [1, 1, 0]); t = ss(-.035, .020, (v - t0) @ fw) * f; w[:, ix[f'{B}{s} Calf']] = 1 - f; w[:, ix[f'{B}{s} Foot']] = f - t; w[:, ix[f'{B}{s} Toe0']] = t
    for t in 'LR':                                         # roll is spread along the upper arm and the forearm
        for b_, a_, c_, lo, hi, inv in (('UpperArm', 'upperarm01', 'lowerarm01', .05, .75, True), ('Forearm', 'lowerarm01', 'wrist', .15, .85, False)):
            p0, p1 = j(f'{a_}.{t}'), j(f'{c_}.{t}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(lo, hi, u) if inv else ss(lo, hi, u); x = w[:, ix[f'{B}{t} {b_}']].copy(); w[:, ix[f'{B}{t} {b_}']] = x * (1 - k); w[:, ix[f'{B}{t} {b_}Twist']] += x * k
    w[w < .02] = 0; top = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, top, 0, 1); w[w < .01] = 0; w /= w.sum(1)[:, None]
    if 'lin_src' in o: m_ = o['lin_start']; dd = ((v[m_:, None] - v[None, :m_]) ** 2).sum(2); w[m_:] = w[dd.argmin(1)]
    b0 = len(V); V += v.tolist(); W += w.tolist(); part += [pi] * len(v)
    for p in me.polygons: Fc.append([b0 + x for x in p.vertices]); mat_.append(mats.index(me.materials[p.material_index].name))
V, W, part, Fc = np.array(V), np.array(W), np.array(part), np.array(Fc)
def onto(name, cloth):
    m = part == pn.index(name); f_ = Fc[part[Fc[:, 0]] == pn.index(cloth)]; t_ = BVHTree.FromPolygons(V.tolist(), f_.tolist()); q = []
    for p in V[m]: h, _n, k, _d = t_.find_nearest(Vector(p)); q.append(np.array(poly_3d_calc([Vector(V[i]) for i in f_[k]], h)) @ W[f_[k]])
    W[m] = np.array(q)
onto('Strap', 'Vest'); m = part == pn.index('Strap'); k = ss(1.095, 1.050, V[m][:, 2])[:, None]; pw = np.zeros(NJ); pw[ix['Pouch']] = 1; W[m] = W[m] * (1 - k) + pw * k
top = np.argsort(W, 1)[:, :-4]; np.put_along_axis(W, top, 0, 1); W[W < .01] = 0; W /= W.sum(1)[:, None]
sharp = np.concatenate([(lambda me: (np.array([d.value for d in me.attributes['sharp_edge'].data]) if 'sharp_edge' in me.attributes else np.zeros(len(me.edges), bool)))(O[n].data) for n in pn])
np.savez_compressed(P / 'work/rig0.npz', v=V, f=Fc, w=W, part=part, parts=np.array(pn), mat=np.array(mat_), mats=np.array(mats), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), donor=np.array([x[4] or '' for x in JT]), src=np.array([d.value for d in O['Cloak'].data.attributes['src'].data]))
print('RIG', len(V), 'verts', len(Fc), 'tris; influences', np.bincount((W > 0).sum(1)).tolist(), 'mats', mats)
