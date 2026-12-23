"""Step 2c: one mesh with skin weights on the donor's skeleton. Weights come from the MakeHuman body under the clothes, mapped
to the donor's joints; rigid parts and hanging cloth get their own. Writes work/rigged.blend and work/rig.npz."""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/low.blend')); sc = bpy.context.scene
with bpy.data.libraries.load(str(P / 'work/body.blend')) as (a, b): b.objects = ['Body']
body = b.objects[0]; J = {k: (np.array(x), np.array(y)) for k, (x, y) in json.loads((P / 'work/body_joints.json').read_text()).items()}; GR = {k: np.array(v) for k, v in json.loads((P / 'work/grip.json').read_text()).items()}
un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
X, Y, Z = np.eye(3)
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]        # 3ds Biped axes: x back along the bone, y the hinge
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
j = lambda n: J[n][0]
JT = []                                                    # name, parent, position, axes, donor joint
def add(n, p, pos, R, d=None): JT.append((n, p, np.asarray(pos, float), R, d))
up = np.c_[-Z, X, -Y]
add('B_Pelvis', None, j('spine05'), up, 'Pelvis'); add('B_Spine', 'B_Pelvis', j('spine04') * [1, .6, 1], up, 'Spine'); add('B_Spine1', 'B_Spine', j('spine02') * [1, .8, 1], up, 'Chest')
add('B_Neck', 'B_Spine1', j('neck01'), bone(j('head') - j('neck01'), -Y), 'Neck'); add('B_Head', 'B_Neck', j('head'), up, 'Head')
for s, k in (('L', 1), ('R', -1)):
    m = '.' + s; q = f'B_{s}_'; D = f'{s} '
    add(q + 'Clavicle', 'B_Spine1', j('clavicle' + m), bone((k * .95, 0, -.22), Y), D + 'Clavicle')
    add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), limb(j('lowerarm01' + m) - j('upperarm01' + m), X), D + 'UpperArm')
    add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), JT[-1][3])
    add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), limb(j('wrist' + m) - j('lowerarm01' + m), X), D + 'Forearm')
    add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, JT[-1][3])
    if s == 'R':
        F = un(GR['along']); T = un(GR['axis'] - F * (GR['axis'] @ F)); N = np.cross(T, F); assert N @ GR['palm'] > .9; H = np.c_[-F, T, N]
        add(q + 'Hand', q + 'Forearm', j('wrist' + m), H, D + 'Hand'); add('Sword', q + 'Hand', GR['centre'], np.c_[F, T, np.cross(F, T)])      # y up the handle, x towards the edge (the knuckle side)
    else: F = un(j('finger3-1' + m) - j('wrist' + m)); T = j('finger2-1' + m) - j('finger5-1' + m); T = un(T - F * (T @ F)); add(q + 'Hand', q + 'Forearm', j('wrist' + m), np.c_[-F, -T, np.cross(F, T)], D + 'Hand')
    for f_ in range(1, 6):
        for q_ in range(1, 4):
            a_, b_ = J[f'finger{f_}-{q_}{m}']; add(f'{q}F{f_}{q_}', q + 'Hand' if q_ == 1 else f'{q}F{f_}{q_ - 1}', a_, limb(b_ - a_, T))
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X), D + 'Calf')
    fw = un((j('toe2-1' + m) - j('foot' + m)) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', (j('toe2-1' + m) * [1, 1, 0]) + [0, 0, .022], np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and o is not body and not o.name.startswith('Sickle')}
def chain(pre, parent, pts):
    for i in range(len(pts) - 1): add(f'{pre}{i + 1}', parent if i == 0 else f'{pre}{i}', pts[i], bone(pts[i + 1] - pts[i], Y))
    return pts
HF = np.load(P / 'work/head_frame.npz'); tl = HF['tail']; c1 = chain('Pony', 'B_Head', np.array([tl[3], tl[4], tl[5], tl[7]])); c2 = chain('RibbonEnd', 'B_Head', HF['ribbon'])
SL = {}
for s, k in (('L', 1), ('R', -1)):                         # the open part of each sleeve hangs from the forearm
    g_ = np.load(P / f'work/sleeve_{s}.npy'); hem = g_[-1]; e_, w_ = j('lowerarm01.' + s), j('wrist.' + s); d_ = un(w_ - e_); lowest = hem[np.argsort((hem - e_) @ un(hem.mean(0) - w_ + [0, 0, -1e-3]))[-12:]].mean(0); lowest = hem[np.argsort(hem[:, 2])[:14]].mean(0); p0 = e_ + d_ * .42 * np.linalg.norm(w_ - e_); SL[s] = chain(f'Sleeve{s}', f'B_{s}_Forearm', np.array([p0, p0 * .45 + lowest * .55, lowest])); print('sleeve chain', s, SL[s].round(3).tolist())
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); print('joints', NJ)
# --- body weights
def to(g):
    s = g[-1] if g[-2:] in ('.L', '.R') else ''; b = g[:-2] if s else g
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b in ('spine04', 'spine03'): return 'B_Spine'
    if b in ('spine02', 'spine01', 'breast'): return 'B_Spine1'
    if b.startswith('neck'): return 'B_Neck'
    if b.startswith('finger') and b[6].isdigit(): return f'B_{s}_F{b[6]}{b[8]}'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p): return f'B_{s}_{t}' if s else None
    return 'B_Head' if g in J else None
gm = {g.index: to(g.name) for g in body.vertex_groups}; bw = np.zeros((len(body.data.vertices), NJ))
for v in body.data.vertices:
    for e in v.groups:
        if gm.get(e.group): bw[v.index, ix[gm[e.group]]] += e.weight
none = bw.sum(1) < 1e-6; print('body verts without weights', none.sum()); bw /= np.maximum(bw.sum(1), 1e-9)[:, None]
bco = [v.co[:] for v in body.data.vertices]; bf = [p.vertices[:] for p in body.data.polygons]; BV = BVHTree.FromPolygons(bco, bf)
def sample(p):
    h, n, f, d = BV.find_nearest(Vector(p)); w = poly_3d_calc([Vector(bco[i]) for i in bf[f]], h); return np.array(w) @ bw[list(bf[f])]
V, Fc, part, mat_, W = [], [], [], [], []; pn = sorted(O); mats = sorted({m.name for o in O.values() for m in o.data.materials if m})
_pc = poly_3d_calc
def poly_3d_calc(q, h):                                    # a sliver gives no weights: take its nearest corner
    w = np.array(_pc(q, h)); return w if np.isfinite(w).all() and abs(w.sum() - 1) < .01 and w.min() > -.01 else np.eye(len(q))[int(np.argmin([(x - h).length for x in q]))]
def smooth(w, ed, it):
    n = np.bincount(ed.ravel(), minlength=len(w))[:, None]
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]]); np.add.at(a, ed[:, 1], w[ed[:, 0]]); w = .5 * w + .5 * a / np.maximum(n, 1)
    return w
sash = np.array([v.co.z for v in O['Sash'].data.vertices]); knee, ank = j('lowerleg01.L')[2], j('foot.L')[2]
leg = lambda z: ss(knee + .085, knee - .070, z); print('knee', knee)
HP = [-.010, .170, 0, .180, 8]; HP = next(([float(y) for y in x[3:].split(',')] for x in sys.argv if x.startswith('hp=')), HP)      # sleeve: where the cloth changes from the forearm to the hanging chain
for pi, n in enumerate(pn):
    o = O[n]; me = o.data; v = np.array([x.co[:] for x in me.vertices]); ed = np.array(me.edge_keys); w = np.zeros((len(v), NJ)); base = n.split('.')[0].replace('BlouseHem', 'Blouse'); s = 'L' if '.L' in n else 'R'; one = lambda b: w.__setitem__((slice(None), ix[b]), 1)
    if n.startswith(('Hair', 'Lock_', 'Eye', 'Ribbon_wrap', 'Ribbon_knot', 'Ribbon_up', 'Ribbon_side')): one('B_Head')
    elif base == 'Sash':                                   # follows the back like the blouse under it
        w = np.array([sample(p) for p in v]); a_ = [i for i, x in enumerate(names) if x in ('B_Pelvis', 'B_Spine', 'B_Spine1')]; x = w.sum(1) - w[:, a_].sum(1); w[:, [i for i in range(NJ) if i not in a_]] = 0; w[:, ix['B_Pelvis']] += x; w = smooth(w, ed, 6); h = ss(sash.min() + .105, sash.min() + .004, v[:, 2]); w *= (1 - h)[:, None]; w[:, ix['B_Pelvis']] += h; SW = (v, w.copy())      # its lower edge sits on the hips
    elif n.startswith(('Tail', 'Ribbon_end')):
        c, pre = (c2, 'RibbonEnd') if n == 'Ribbon_end' else (c1, 'Pony'); k = len(c) - 1; dd = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; best = np.full(len(v), 9.); u = np.zeros(len(v))
        for i in range(k):
            ab = c[i + 1] - c[i]; t_ = np.clip((v - c[i]) @ ab / (ab @ ab), 0, 1); r = np.linalg.norm(v - c[i] - np.outer(t_, ab), axis=1); m_ = r < best; best[m_] = r[m_]; u[m_] = i + t_[m_]
        if pre == 'Pony': u = np.where((v[:, 1] < c[0][1] - .008) & (v[:, 2] > c[0][2] - .060), 0, u)                    # the part above the skull goes with the head
        q = np.clip(u - .5, -.5, k - 1)
        for i, x in enumerate(q):
            lo = math.floor(x); fr = x - lo
            for b, a_ in ((lo, 1 - fr), (lo + 1, fr)): w[i, ix['B_Head'] if b < 0 else ix[f'{pre}{min(b, k - 1) + 1}']] += a_
        if pre == 'Pony': up_ = ss(.0, .30, u); keep_ = np.where(u <= 0, 1, 0); w = w * (1 - keep_[:, None]); w[:, ix['B_Head']] += keep_
    elif base == 'Hem': kn_ = leg(v[:, 2]); w[:, ix[f'B_{s}_Calf']] = kn_; w[:, ix[f'B_{s}_Thigh']] = 1 - kn_      # hem, trouser end and boot top bend as one
    elif base == 'Boot':                                   # calf, foot and toe by position
        f = ss(ank + .085, ank + .02, v[:, 2]); t = ss(-.112, -.152, v[:, 1]) * f; kn_ = leg(v[:, 2]) ; w[:, ix[f'B_{s}_Calf']] = (1 - f) * kn_; w[:, ix[f'B_{s}_Thigh']] = (1 - f) * (1 - kn_); w[:, ix[f'B_{s}_Foot']] = f - t; w[:, ix[f'B_{s}_Toe0']] = t
    elif base == 'Sleeve':                                 # upper part from the body, from the biceps on by the arm's own line, so cloth and lining agree
        k = 1 if s == 'L' else -1; S_, E_, W_ = j('upperarm01.' + s), j('lowerarm01.' + s), j('wrist.' + s); du, df = un(E_ - S_), un(W_ - E_); mid = un(du + df); b = np.array([sample(S_ + du * ((p - S_) @ du) * 0 + p) for p in v]); u_ = (v - S_) @ du; near = ss(.10, .045, u_) * ss(E_[2] + .05, E_[2] + .09, v[:, 2])
        tk = [ix[x] for x in ('B_Pelvis', 'B_Spine', 'B_Neck', 'B_Head')]; b[:, ix['B_Spine1']] += b[:, tk].sum(1); b[:, tk] = 0
        for x_ in ('Forearm', 'Hand'): b[:, ix[f'B_{s}_UpperArm']] += b[:, ix[f'B_{s}_{x_}']]; b[:, ix[f'B_{s}_{x_}']] = 0
        b[:, [i for i, n_ in enumerate(names) if f'_{s}_F' in n_ and n_[-1].isdigit()]] = 0; b /= np.maximum(b.sum(1), 1e-9)[:, None]
        el = ss(-.050, .055, (v - E_) @ mid); an_ = np.zeros_like(w); an_[:, ix[f'B_{s}_UpperArm']] = 1 - el; an_[:, ix[f'B_{s}_Forearm']] = el; w = b * near[:, None] + an_ * (1 - near[:, None])
        ch = SL[s]; Lh = np.linalg.norm(ch[-1] - ch[0]); dh = un(ch[-1] - ch[0]); q_ = v - E_; tf = q_ @ df; ax = E_ + np.outer(tf, df); dn = un(dh - df * (dh @ df)); lo_ = (v - ax) @ dn      # how far below the arm's line
        h1 = ss(HP[0], HP[1], lo_) * ss(HP[2], HP[3], tf); h2 = ss(.095, .215, lo_ + .35 * np.maximum(tf - np.linalg.norm(W_ - E_), 0)) * h1; f_ = w[:, ix[f'B_{s}_Forearm']] * h1; w[:, ix[f'B_{s}_Forearm']] -= f_; w[:, ix[f'Sleeve{s}2']] += f_ * h2; w[:, ix[f'Sleeve{s}1']] += f_ * (1 - h2); w_ = smooth(w, ed, int(HP[4])); q_ = ss(.0, .06, tf)[:, None]; w = w * (1 - q_) + w_ * q_
    elif base == 'Hand':
        w = np.array([sample(p) for p in v]); w[:, ix[f'B_{s}_Forearm']] += w[:, ix[f'B_{s}_UpperArm']]; w[:, ix[f'B_{s}_UpperArm']] = 0
    else:                                                  # skin, vest, blouse, collar, trousers and what is sewn on them
        w = np.array([sample(p) for p in v])
        if base == 'Skin':
            hd = np.maximum(ss(1.372, 1.402, v[:, 2]) * ss(-.045, -.08, v[:, 1]), ss(1.41, 1.45, v[:, 2])); w = smooth(w, ed, 4); w = w * (1 - hd[:, None]); w[:, ix['B_Head']] += hd
        else:
            w[:, ix['B_Spine1']] += w[:, ix['B_Neck']] + w[:, ix['B_Head']]; w[:, ix['B_Neck']] = w[:, ix['B_Head']] = 0
            if base != 'Trousers':
                for t in 'LR':
                    w[:, ix['B_Pelvis']] += w[:, ix[f'B_{t}_Thigh']]; w[:, ix[f'B_{t}_Thigh']] = 0; x_ = w[:, ix[f'B_{t}_UpperArm']] * (.55 if base != 'Blouse' else .55 * ss(.165, .140, np.abs(v[:, 0]))); w[:, ix[f'B_{t}_UpperArm']] -= x_; w[:, ix[f'B_{t}_Clavicle']] += x_      # the vest ends at the shoulder
                w = smooth(w, ed, 7)
                if base == 'Collar': w = w * .3; w[:, ix['B_Spine1']] += .7
                if n == 'Blouse': BLO = (len(V), len(v))
                if n.startswith('Toggle'): w[:] = w.mean(0)
            else: w = smooth(w, ed, 5); w_ = smooth(w, ed, 70); q_ = (ss(.110, .055, np.abs(v[:, 0])) * ss(.57, .65, v[:, 2]))[:, None]; w = w * (1 - q_) + w_ * q_; h = ss(sash.min() - .085, sash.min() - .005, v[:, 2]); w = w * (1 - h[:, None]); w[:, ix['B_Pelvis']] += h; low_ = ss(knee + .16, knee + .10, v[:, 2]); kn_ = leg(v[:, 2]); m_ = np.zeros_like(w); L_ = v[:, 0] > 0; [m_.__setitem__((np.nonzero(q_)[0], ix[f'B_{t}_Calf']), kn_[q_]) or m_.__setitem__((np.nonzero(q_)[0], ix[f'B_{t}_Thigh']), 1 - kn_[q_]) for t, q_ in (('L', L_), ('R', ~L_))]; w = w * (1 - low_[:, None]) + m_ * low_[:, None]
    # roll is spread along the upper arm and the forearm
    for t in 'LR':
        for b, a_, c_, lo, hi, inv in (('UpperArm', 'upperarm01', 'lowerarm01', .05, .75, True), ('Forearm', 'lowerarm01', 'wrist', .15, .85, False)):
            p0, p1 = j(f'{a_}.{t}'), j(f'{c_}.{t}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(lo, hi, u) if inv else ss(lo, hi, u); x = w[:, ix[f'B_{t}_{b}']].copy(); w[:, ix[f'B_{t}_{b}']] = x * (1 - k); w[:, ix[f'B_{t}_{b}Twist']] += x * k
    w = np.maximum(w, 0); top = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, top, 0, 1); w[w < .01] = 0; w /= w.sum(1)[:, None]
    base_i = len(V); V += v.tolist(); W += w.tolist(); part += [pi] * len(v)
    for p in me.polygons: Fc.append([base_i + x for x in p.vertices]); mat_.append(mats.index(me.materials[p.material_index].name))
V, W, part = np.array(V), np.array(W), np.array(part); Fc = np.array(Fc)
vf = Fc[part[Fc[:, 0]] == pn.index('Vest')]; VT_ = BVHTree.FromPolygons(V.tolist(), vf.tolist())      # what lies under the vest moves with the vest: weights of the nearest point on its surface
for n in ('Blouse', 'Skin', 'Trim'):
    for i in np.nonzero(part == pn.index(n))[0]:
        h_, _, k, d = VT_.find_nearest(Vector(V[i])); h = 1.0 if n == 'Trim' else float(ss(.030, .016, d)) * (1 if n == 'Blouse' else float(ss(1.34, 1.30, V[i, 2])))
        if h > 0: x = W[i] * (1 - h) + h * np.array(poly_3d_calc([Vector(V[a]) for a in vf[k]], h_)) @ W[vf[k]]; x[np.argsort(x)[:-4]] = 0; x[x < .01] = 0; W[i] = x / x.sum()
sv_, sw_ = SW                                              # the blouse takes the sash's weights where the sash holds it
for i in range(BLO[0], BLO[0] + BLO[1]):
    h = float(ss(sash.max() + .050, sash.max() - .005, V[i, 2]))
    if h > 0: q = np.linalg.norm(sv_ - V[i], axis=1); k = np.argsort(q)[:3]; a = 1 / (q[k] + 1e-4); x = W[i] * (1 - h) + h * (a[:, None] * sw_[k]).sum(0) / a.sum(); x[np.argsort(x)[:-4]] = 0; x[x < .01] = 0; W[i] = x / x.sum()
for i in np.nonzero((part == pn.index('Trousers')) & (V[:, 2] > sash.min() - .004))[0]:      # and the waistband under it moves with it
    q = np.linalg.norm(sv_ - V[i], axis=1); k = np.argsort(q)[:3]; a = 1 / (q[k] + 1e-4); h = float(ss(sash.min() - .004, sash.min() + .012, V[i, 2])); x = W[i] * (1 - h) + h * (a[:, None] * sw_[k]).sum(0) / a.sum(); x[np.argsort(x)[:-4]] = 0; x[x < .01] = 0; W[i] = x / x.sum()
bf_ = Fc[part[Fc[:, 0]] == pn.index('Blouse')]; BT_ = BVHTree.FromPolygons(V.tolist(), bf_.tolist())      # the hem of the opening moves with the blouse
import heapq; SEAM = {}
for n in ('Sleeve.L', 'Sleeve.R'):                         # the armhole seam moves with the blouse; from there the change to the arm is spread along the cloth, longest under the arm
    s = n[-1]; id_ = np.nonzero(part == pn.index(n))[0]; loc_ = {int(a): k for k, a in enumerate(id_)}; f_ = Fc[part[Fc[:, 0]] == pn.index(n)]; ed_ = np.unique(np.sort(np.vstack([f_[:, [0, 1]], f_[:, [1, 2]], f_[:, [2, 0]]]), 1), axis=0); nb = [[] for _ in id_]
    for a, c_ in ed_: L_ = float(np.linalg.norm(V[a] - V[c_])); nb[loc_[int(a)]].append((loc_[int(c_)], L_)); nb[loc_[int(c_)]].append((loc_[int(a)], L_))
    seam = {}
    for k, i in enumerate(id_):
        if abs(V[i, 0]) < .195 and V[i, 2] > 1.09:
            h_, _, t, d = BT_.find_nearest(Vector(V[i]))
            if d < .010: seam[k] = np.array(poly_3d_calc([Vector(V[a]) for a in bf_[t]], h_)) @ W[bf_[t]]
    SEAM[n] = id_[sorted(seam)]
    D_ = np.full(len(id_), 9.); src = np.zeros(len(id_), int); hp = []
    for k in seam: D_[k] = 0; src[k] = k; hp.append((0., k))
    heapq.heapify(hp)
    while hp:
        d, k = heapq.heappop(hp)
        if d > D_[k]: continue
        for q, l in nb[k]:
            if d + l < D_[q]: D_[q] = d + l; src[q] = src[k]; heapq.heappush(hp, (d + l, q))
    top_ = j('upperarm01.' + s)[2]; w = W[id_].copy(); arm_ = np.zeros_like(w); e_ = j('lowerarm01.' + s); S_ = j('upperarm01.' + s); du = un(e_ - S_)
    a1, a2 = ix[f'B_{s}_UpperArm'], ix[f'B_{s}_UpperArmTwist']; u_ = np.clip((V[id_] - S_) @ du / np.linalg.norm(e_ - S_), 0, 1); k_ = 1 - ss(.05, .75, u_)
    for k, i in enumerate(id_):
        if D_[k] > .5 or src[k] not in seam: continue
        drop = max(0, top_ - .03 - V[id_[src[k]], 2]); L_ = .075 + .95 * drop; h = float(np.clip(D_[k] / L_, 0, 1)); own = w[k].copy(); fr = own[[ix['B_Pelvis'], ix['B_Spine'], ix['B_Spine1'], ix[f'B_{s}_Clavicle']]].sum()
        own[[ix['B_Pelvis'], ix['B_Spine'], ix['B_Spine1'], ix[f'B_{s}_Clavicle']]] = 0; own[a1] += fr * (1 - k_[k]); own[a2] += fr * k_[k]; x = (1 - h) * seam[src[k]] + h * own; x[np.argsort(x)[:-4]] = 0; x[x < .01] = 0; W[i] = x / x.sum()
    sh_ = [(int(a), int(c_)) for a, c_ in ed_ if np.linalg.norm(V[a] - V[c_]) < .006]      # hem lip and lining move with the cloth they lie on
    for _ in range(4):
        for a, c_ in sh_: x = (W[a] + W[c_]) / 2; x[np.argsort(x)[:-4]] = 0; W[a] = W[c_] = x / x.sum()
    print('sleeve seam', n, len(seam), 'spread mm up to', round(1000 * (.075 + .95 * max(0, top_ - .03 - min(V[id_[k], 2] for k in seam)))))
for i in np.nonzero(part == pn.index('BlouseHem'))[0]: h_, _, k, d = BT_.find_nearest(Vector(V[i])); assert h_ is not None; x = np.array(poly_3d_calc([Vector(V[a]) for a in bf_[k]], h_)) @ W[bf_[k]]; x[np.argsort(x)[:-4]] = 0; x[x < .01] = 0; W[i] = x / x.sum()
# where a clip still tears the cloth the change of weights is spread further (scripts/relax.py); needs the clips of an earlier run
exec(open(P / 'scripts/relax.py').read()); CL_ = np.load(P / 'work/clips.npz') if (P / 'work/clips.npz').exists() else None
if CL_ is not None and CL_['Standing|p'].shape[1] == NJ:
    from mathutils.kdtree import KDTree
    pin_ = np.zeros(len(V), bool); tie_ = []
    for n in ('Sleeve.L', 'Sleeve.R'):
        i_ = np.nonzero(part == pn.index(n))[0]; kd = KDTree(len(i_)); [kd.insert(Vector(V[i]), int(i)) for i in i_]; kd.balance(); tie_ += [(int(i), k) for i in i_ if abs(V[i, 0]) > .30 for _, k, d in kd.find_range(Vector(V[i]), .0062) if k != i]; pin_[SEAM[n]] = True
    q_ = part == pn.index('Trousers'); pin_ |= q_ & ((V[:, 2] > sash.min() - .012) | (V[:, 2] < knee + .10)); q_ = np.isin(part, [pn.index(n) for n in ('Skin', 'Tail')]); pin_ |= q_ & (part == pn.index('Skin')) & ((W[:, ix['B_Head']] > .97) | (V[:, 2] < 1.36)); pin_ |= (part == pn.index('Tail')) & (np.linalg.norm(V - c1[0], axis=1) < .034)
    W = relax(V, W, Fc, part, pn, CL_, np.array([x[2] for x in JT]), np.array([x[3] for x in JT]), pin_, tie_, ['Sleeve.L', 'Sleeve.R', 'Trousers', 'Skin', 'Tail'])
else: print('relax: no clips yet, run rig_mesh.py again after clips.py')
exec(open(P / 'scripts/lining.py').read()); W = lining(V, W, part, list(pn))
me = bpy.data.meshes.new('Goblin'); me.from_pydata(V.tolist(), [], Fc.tolist()); o = bpy.data.objects.new('Goblin', me)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
sc.collection.objects.link(o)
for m in mats: me.materials.append(bpy.data.materials[m])
me.polygons.foreach_set('material_index', mat_); me.polygons.foreach_set('use_smooth', [True] * len(Fc)); at = me.attributes.new('part', 'INT', 'POINT'); at.data.foreach_set('value', part)
for i, n in enumerate(names):
    g = o.vertex_groups.new(name=n)
    for k in np.nonzero(W[:, i])[0]: g.add([int(k)], float(W[k, i]), 'REPLACE')
np.savez_compressed(P / 'work/rig.npz', v=V, f=Fc, w=W, part=part, parts=np.array(pn), mat=np.array(mat_), mats=np.array(mats), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), donor=np.array([x[4] or '' for x in JT]))
print('no weights', [(pn[part[i]], V[i].round(3).tolist()) for i in np.nonzero(~(W > 0).any(1))[0]]); print('RIG', len(V), 'verts', len(Fc), 'tris; influences', np.bincount((W > 0).sum(1)).tolist()); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/rigged.blend'))
