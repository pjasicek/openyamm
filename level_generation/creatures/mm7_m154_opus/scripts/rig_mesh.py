"""Step 2c: one mesh with skin weights on our skeleton (B_ names, twist joints, three joints per finger, a joint per shoulder plate, the quiver, the bow
with its string joints, the arrow, the release socket). Cloth takes its weights from the MakeHuman body under it, rigid parts get one joint.
The bow sits in his RIGHT hand; grip.json is solved in the mirror (see motion.py) and turned round here. Writes work/rigged.blend, work/rig.npz."""
import bpy, bmesh, json, math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/low.blend')); sc = bpy.context.scene
with bpy.data.libraries.load(str(P / 'work/body.blend')) as (a, b): b.objects = ['Body']
body = b.objects[0]; J = {k: (np.array(x), np.array(y)) for k, (x, y) in json.loads((P / 'work/body_joints.json').read_text()).items()}
un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
X, Y, Z = np.eye(3); j = lambda n: J[n][0]; JT = []
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]        # x back along the bone, y the hinge
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
def add(n, p, pos, R): JT.append((n, p, np.asarray(pos, float), R))
up = np.c_[-Z, X, -Y]
add('B_Pelvis', None, j('spine05'), up); add('B_Spine', 'B_Pelvis', j('spine04') * [1, .7, 1], up); add('B_Spine1', 'B_Spine', j('spine02') * [1, .9, 1], up)
add('B_Neck', 'B_Spine1', j('neck01'), bone(j('head') - j('neck01'), -Y)); add('B_Head', 'B_Neck', j('head'), up); add('B_Quiver', 'B_Spine1', [.15, .146, 1.445], up); GR = {}
for s, k in (('L', 1), ('R', -1)):
    m = '.' + s; q = f'B_{s}_'
    add(q + 'Clavicle', 'B_Spine1', j('clavicle' + m), bone(j('upperarm01' + m) - j('clavicle' + m), Y)); add(q + 'Pauldron', q + 'Clavicle', j('upperarm01' + m), up); ua = limb(j('lowerarm01' + m) - j('upperarm01' + m), X); add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), ua); add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), ua)
    fa = limb(j('wrist' + m) - j('lowerarm01' + m), X); add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), fa); add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, fa)
    w = j('wrist' + m); F = un(j('finger3-1' + m) - w); A = j('finger2-1' + m) - j('finger5-1' + m); A = un(A - F * (A @ F)); N = np.cross(F, A) * k; add(q + 'Hand', q + 'Forearm', w, np.c_[-F, A, np.cross(-F, A)]); GR[s] = (w, F, A, N)      # F along the hand, A towards the thumb, N out of the palm
    for f in range(1, 6):
        J3 = [j(f'finger{f}-{i}{m}') for i in (1, 2, 3)]; tip = J[f'finger{f}-3{m}'][1]; par = q + 'Hand'
        for i in range(3):
            d = (J3[i + 1] if i < 2 else tip) - J3[i]; h = np.cross(un(d), N) if f > 1 else np.cross(un(d), un(N * .55 - A * .6 + F * .1)); n = f'{q}Finger{f - 1}{i if i else ""}'; add(n, par, J3[i], limb(d, h)); par = n          # +angle about y closes the finger
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X)); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X))
    fw = un((j('toe2-1' + m) - j('foot' + m)) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw]); add(q + 'Toe0', q + 'Foot', (j('toe2-1' + m) * [1, 1, 0]) + [0, 0, .024], np.c_[-fw, np.cross(fw, Z), Z])
# the bow in his right fist: z up the limb towards the thumb, y towards the string and the wrist
BW_ = np.load(P / 'work/bow.npz'); BRC, TIE, NZ = (float(BW_[k]) for k in ('brace', 'tie', 'nz')); w, F, A, N = GR['R']; GP = json.loads((P / 'scripts/grip.json').read_text()); FAN = np.c_[F, A, N]; BR = np.c_[tuple(FAN @ np.array(x) for x in GP['axes'])]; BR[:, 0] *= -1; bow0 = w + FAN @ np.array(GP['origin'])      # solved by grip.py in the mirror
add('Bow', 'B_R_Hand', bow0, BR); tip, bot, nock = [0, BRC, TIE], [0, BRC, -TIE], [0, BRC, NZ]
for n, q in (('BowTop', tip), ('BowBottom', bot), ('BowNock', nock)): add(n, 'Bow', bow0 + BR @ q, BR)
for n in ('Arrow', 'Socket_Arrow_Release'): add(n, 'B_Pelvis', bow0 + BR @ [-.0155, -.1, NZ], np.c_[BR[:, 0], BR[:, 2], -BR[:, 1]])
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); print('joints', NJ); assert all(np.linalg.det(x[3]) > .99 for x in JT), [x[0] for x in JT if np.linalg.det(x[3]) < .99]
# --- body weights
def to(g):
    s = g[-1] if g[-2:] in ('.L', '.R') else ''; b = g[:-2] if s else g
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b in ('spine04', 'spine03'): return 'B_Spine'
    if b in ('spine02', 'spine01', 'breast'): return 'B_Spine1'
    if b.startswith('neck'): return 'B_Neck'
    if b.startswith('finger') and s: f, i = int(b[6]), int(b[8]); return f'B_{s}_Finger{f - 1}{i - 1 if i > 1 else ""}'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p): return f'B_{s}_{t}' if s else None
    return 'B_Head' if g in J else None
gm = {g.index: to(g.name) for g in body.vertex_groups}; bw = np.zeros((len(body.data.vertices), NJ))
for v in body.data.vertices:
    for e in v.groups:
        if gm.get(e.group): bw[v.index, ix[gm[e.group]]] += e.weight
none = bw.sum(1) < 1e-6; print('body verts without weights', none.sum()); bw /= np.maximum(bw.sum(1), 1e-9)[:, None]
bco = np.array([v.co[:] for v in body.data.vertices]); bf = [p.vertices[:] for p in body.data.polygons if not none[list(p.vertices)].any()]
def region(f): return bw[list(f)].mean(0)
armj = {s: [ix[x] for x in names if x.startswith(f'B_{s}_') and any(q in x for q in ('Arm', 'Forearm', 'Hand', 'Finger'))] for s in 'LR'}; legj = {s: [ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot', 'Toe0')] for s in 'LR'}; fr_ = np.array([region(f) for f in bf])
def tree(keep): fs = [f for f, k in zip(bf, keep) if k]; return BVHTree.FromPolygons(bco.tolist(), fs), fs
TR = {'all': tree(np.ones(len(bf), bool))} | {'arm' + s: tree(fr_[:, armj[s]].sum(1) > .45) for s in 'LR'} | {'leg' + s: tree(fr_[:, legj[s]].sum(1) > .4) for s in 'LR'}
def sample(p, k='all'): t, fs = TR[k]; h, n, f, d = t.find_nearest(Vector(p)); w = poly_3d_calc([Vector(bco[i]) for i in fs[f]], h); return np.array(w) @ bw[list(fs[f])]
def smooth(w, ed, it):
    n = np.bincount(ed.ravel(), minlength=len(w))[:, None]
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]]); np.add.at(a, ed[:, 1], w[ed[:, 0]]); w = .5 * w + .5 * a / np.maximum(n, 1)
    return w
def relax(w, v, ed, m, it):                                # smoothing by length: equal pull on every millimetre; m = share per vertex
    con = .002 / np.maximum(np.linalg.norm(v[ed[:, 0]] - v[ed[:, 1]], axis=1), .002); n = np.zeros(len(v)); np.add.at(n, ed[:, 0], con); np.add.at(n, ed[:, 1], con); m = np.reshape(m, (-1, 1))
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]] * con[:, None]); np.add.at(a, ed[:, 1], w[ed[:, 0]] * con[:, None]); w = w * (1 - m) + m * (.4 * w + .6 * a / np.maximum(n, 1e-9)[:, None])
    return w
def move(w, a, b, k=1.0): x = w[:, ix[a]] * k; w[:, ix[a]] -= x; w[:, ix[b]] += x
def near(v, src, m=6, e=.004):
    bv, bwt = src; o = []
    for p in v: d = np.linalg.norm(bv - p, axis=1); q = np.argsort(d)[:m]; k = 1 / (d[q] + e); o.append(bwt[q[0]] if d[q[0]] < 1e-4 else (k[:, None] * bwt[q]).sum(0) / k.sum())
    return np.array(o)
# the string: a thin tube with a knee at the nock, in the body mesh so that every level has it
def mat(n, c):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color = (*c, 1); return m
ring = np.array([[math.cos(a), math.sin(a)] for a in (0, 2.094, 4.189)]) * .0016; sv = [bow0 + BR @ [x, BRC + y, z] for z in (-TIE, NZ, TIE) for x, y in ring]; sf = [(r * 3 + i, r * 3 + (i + 1) % 3, r * 3 + 3 + (i + 1) % 3, r * 3 + 3 + i) for r in range(2) for i in range(3)]
me = bpy.data.meshes.new('String'); me.from_pydata([tuple(q) for q in sv], [], sf); me.materials.append(mat('string', (.6, .57, .5))); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); sc.collection.objects.link(bpy.data.objects.new('String.low', me))
O = {o.name[:-4]: o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('.low')}; pn = sorted(O); mats = sorted({m.name for o in O.values() for m in o.data.materials if m}); res = {}
RIGID = {**{k: 'B_Head' for k in ('Eye', 'Helmet', 'Horn', 'Socket', 'Spike', 'SpikeBase', 'Stud')}, **{k: 'B_Quiver' for k in ('Quiver', 'Arrows', 'Fletching')}, 'Pauldron': 'B_{}_Pauldron', 'Knobs': 'B_{}_Pauldron'}
for n in sorted(pn, key=lambda n: (n not in ('Tunic',), n not in ('Skin',), n[:4] != 'Hand')):
    o = O[n]; me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces)
    cut = {'Skin': lambda c: c.z < 1.318 or (c.z < 1.385 and math.hypot(c.x, c.y + .005) > .088 and not (c.z > 1.352 and c.y < -.070)), 'Thighs': lambda c: c.z > .895}.get(n)      # what tunic and gorget always hide
    if cut: d_ = [f for f in bm.faces if cut(f.calc_center_median())]; print(n, 'hidden faces off', len(d_)); bmesh.ops.delete(bm, geom=d_, context='FACES'); bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context='VERTS')
    bm.to_mesh(me); bm.free()
    v = np.array([o.matrix_world @ x.co for x in me.vertices]); ed = np.array([e.vertices[:] for e in me.edges]); w = np.zeros((len(v), NJ)); base = n.split('.')[0]; s = n[-1] if n[-2:] in ('.L', '.R') else None; z = v[:, 2]
    if base == 'Tunic': k_ = ss(.932, .945, z) * ss(1.002, .989, z) * .006 / np.maximum(np.hypot(v[:, 0], v[:, 1]), .05); v = v * (1 - k_[:, None] * [1, 1, 0])      # room under the belt
    if base == 'Tunic': k_ = ss(.880, .815, z) * ss(.055, .100, np.abs(v[:, 0])) * .004; v = v + k_[:, None] * np.c_[v[:, 0], v[:, 1], 0 * z] / np.maximum(np.hypot(v[:, 0], v[:, 1]), .05)[:, None]      # room for the thighs
    if base == 'Skin': ye = np.interp(z, [1.348, 1.370, 1.388, 1.407, 1.430, 1.480, 1.540], [-.0600, -.0630, -.0665, -.0695, -.0700, -.0685, -.0660]); k_ = ss(ye + .010, ye + .026, v[:, 1]) * ss(1.53, 1.51, z) * ss(1.36, 1.39, z) * .007 / np.maximum(np.hypot(v[:, 0], v[:, 1]), .05); v = v * (1 - k_[:, None] * [1, 1, 0])      # ears and nape stay under the coif
    if base == 'Mail': cnt = np.zeros(len(v)); np.add.at(cnt, np.array([e_ for e_, k_ in __import__('collections').Counter(tuple(sorted(x)) for p_ in me.polygons for x in p_.edge_keys).items() if k_ == 1]).ravel(), 1); up_ = (cnt > 0) & (z > 1.12); c_ = v[up_].mean(0); v = np.where(up_[:, None], c_ + (v - c_) * .66 + np.array([-np.sign(c_[0]) * .014, 0, .018]), v)      # reaches further up into the short sleeve
    if base == 'Mail': a_, x_ = j('upperarm01.' + s), un(j('lowerarm01.' + s) - j('upperarm01.' + s)); al_ = (v - a_) @ x_; r_ = v - a_ - np.outer(al_, x_); v = v - r_ / np.maximum(np.linalg.norm(r_, axis=1), .02)[:, None] * ((.0085 * ss(.150, .122, al_) + .010 * ss(.140, .095, al_)) * ss(-.02, .03, al_))[:, None]      # lies closer to the arm where the short sleeve covers it
    if base == 'Mail' and s == 'L': a_, x_ = j('lowerarm01.L'), un(j('wrist.L') - j('lowerarm01.L')); al_ = (v - a_) @ x_; r_ = v - a_ - np.outer(al_, x_); v = v - r_ / np.maximum(np.linalg.norm(r_, axis=1), .01)[:, None] * (.011 * ss(.125, .160, al_))[:, None]      # its hidden end lies inside the gauntlet's cuff
    if base == 'Thighs': k_ = ss(.725, .672, z)[:, None] * .13; ax = np.c_[np.sign(v[:, 0]) * .121, np.full(len(v), -.020), z]; v = v + (ax - v) * k_      # the knee end stays inside the boot
    if base in RIGID: w[:, ix[RIGID[base].format(s)]] = 1
    elif base == 'String':
        for i, b in enumerate(('BowBottom', 'BowNock', 'BowTop')): w[i * 3:i * 3 + 3, ix[b]] = 1
    elif base in ('Strap', 'Belt', 'Buckle'):
        w = near(v, res['Tunic'])
        if base != 'Strap':                                 # the strap lies on the shoulder's cloth and rises with it
            for t in 'LR': [move(w, names[i], 'B_Spine1') for i in armj[t]]
        w = np.repeat(w.mean(0)[None], len(w), 0) if base == 'Buckle' else smooth(w, ed, 4)
    elif base == 'Coif':                                   # as the skin under it, below the collar with the chest
        c = ss(1.395, 1.350, z)[:, None]; w = near(v, res['Skin'], 5, .003) * (1 - c); w[:, ix['B_Spine1']] += c[:, 0]; w = smooth(w, ed, 1)
    elif base == 'Gorget': c = ss(1.375, 1.400, z) * .35; w[:, ix['B_Neck']] = c; w[:, ix['B_Spine1']] = 1 - c; k_ = ss(1.365, 1.315, z)[:, None]; w = smooth(w * (1 - k_) + near(v, res['Tunic'], 8, .008) * k_, ed, 3)      # the bib moves with the cloth under it
    else:
        k = {'Mail': 'arm', 'Cuff': 'arm', 'Hand': 'arm', 'Boot': 'leg', 'Sole': 'leg'}.get(base); w = np.array([sample(p, k + s if k else 'all') for p in v])
        if base == 'Skin': hd = np.maximum(ss(1.415, 1.450, z) * ss(-.045, -.080, v[:, 1]), ss(1.45, 1.49, z)); w = smooth(w, ed, 3) * (1 - hd[:, None]); w[:, ix['B_Head']] += hd; [move(w, names[i], f'B_{t}_Clavicle') for t in 'LR' for i in armj[t]]; w = relax(w, v, ed, ss(1.398, 1.382, z) * ss(1.335, 1.350, z), 120)
        if base == 'Tunic':
            move(w, 'B_Neck', 'B_Spine1'); move(w, 'B_Head', 'B_Spine1')
            for t in 'LR':
                [move(w, names[i], f'B_{t}_UpperArm') for i in armj[t]]; sl = (np.abs(v[:, 0]) > .14) & (v[:, 0] * (1 if t == 'L' else -1) > 0); w[~sl] = w[~sl]; move(w, f'B_{t}_Clavicle', 'B_Spine1', .3); [move(w, f'B_{t}_{q}', f'B_{t}_Thigh') for q in ('Calf', 'Foot', 'Toe0')]
            w = smooth(w, ed, 8)
            GW = .058; FA, FQ = .010, -.55; QF = -.20; under = np.ones(len(v))                                # only the under side of the sleeve belongs to it; front and top go with the arm
            for t in 'LR': p0, ax_ = j('upperarm01.' + t), un(j('lowerarm01.' + t) - j('upperarm01.' + t)); al_ = (v - p0) @ ax_; r_ = v - p0 - np.outer(al_, ax_); up_ = un(np.array([0, 0, 1.]) - ax_ * ax_[2]); q = (r_ @ up_) / np.maximum(np.linalg.norm(r_, axis=1), .01); on = v[:, 0] * p0[0] > 0; under = np.where(on, (1 - ss(.035, .12, al_) * ss(-.80, QF, q)) * (1 - ss(.10, .145, al_)), under); lo = ss(.15, -.75, q); k_ = ss(.170, .200, np.abs(v[:, 0])) * ss(.120, .095, np.linalg.norm(r_, axis=1)) * np.where(on & (z > 1.05), ss(.03 * (1 - lo) + .10 * lo, .105 * (1 - lo) + .142 * lo, al_), 0); w = w * (1 - k_[:, None]); w[:, ix[f'B_{t}_UpperArm']] += k_; h_ = .05 * ss(-.35, -.95, q) * ss(.09, .14, al_) * (on & (z > 1.05)) * ss(.170, .200, np.abs(v[:, 0])); w = w * (1 - h_[:, None]); w[:, ix['B_Spine1']] += h_ * .6; w[:, ix['B_Spine']] += h_ * .4      # the hem stays a ring round the arm, its under side gives a little
            for q in ((.06, .08, .075, 1.16), (.090, .1215, .116, 1.08)):         # the gusset: all the cloth under the arm shares the pull of a raised arm, by length, so that no short edge takes it alone
                pit = np.exp(-((np.abs(v[:, 0]) - .17) ** 2 / q[0] ** 2 + v[:, 1] ** 2 / q[1] ** 2 + (z - q[3]) ** 2 / q[2] ** 2))[:, None] * under[:, None]
                if q[0] < .07:
                    for _ in range(160): w = w * (1 - pit) + smooth(w, ed, 1) * pit
                else: w = relax(w, v, ed, pit, 800)
            for t in 'LR':                                         # front and top of the sleeve are the arm's alone, or the ring falls in when the arm swings up
                p0, ax_ = j('upperarm01.' + t), un(j('lowerarm01.' + t) - j('upperarm01.' + t)); al_ = (v - p0) @ ax_; r_ = v - p0 - np.outer(al_, ax_); up_ = un(np.array([0, 0, 1.]) - ax_ * ax_[2]); q = (r_ @ up_) / np.maximum(np.linalg.norm(r_, axis=1), .01); k_ = ss(FA, FA + .035, al_) * ss(FQ, FQ + .30, q) * (v[:, 0] * p0[0] > 0) * ss(.13, .16, np.abs(v[:, 0])) * ss(.12, .09, np.linalg.norm(r_, axis=1))
                [move(w, x, f'B_{t}_UpperArmTwist', k_) for x in ('B_Spine', 'B_Spine1', f'B_{t}_Clavicle')]
            gb = BVHTree.FromObject(O['Gorget'], bpy.context.evaluated_depsgraph_get()); k_ = np.array([gb.find_nearest(Vector(x))[3] for x in v]); k_ = ss(GW, .012, k_) * ss(1.20, 1.25, z)      # the collar holds down the cloth it covers
            for t in 'LR': [move(w, names[i], 'B_Spine1', k_) for i in list(armj[t]) + [ix[f'B_{t}_Clavicle']]]
            dl = np.linalg.norm(v[ed[:, 0]] - v[ed[:, 1]], axis=1)
            for _ in range(6):                                     # outside and inside of a hem move as one
                for e_ in ed[dl < .0042]: w[e_] = w[e_].mean(0)
        if base == 'Thighs': k_ = ss(.785, .835, z)[:, None]; w = smooth(w, ed, 4); w = w * (1 - k_) + near(v, res['Tunic']) * k_; w = relax(w, v, ed, ss(.105, .070, np.abs(v[:, 0])) * ss(.72, .76, z), 150); k_ = ss(.782, .822, z)[:, None]; v = v - (v - np.c_[np.sign(v[:, 0]) * .04, np.full(len(v), -.015), z]) * k_ * .18      # hidden under the skirt: well inside it
        if base == 'Mail':
            [move(w, names[i], f'B_{s}_Forearm') for i in armj[s] if 'Hand' in names[i] or 'Finger' in names[i]]; w = smooth(w, ed, 3); p0, p1 = j('upperarm01.' + s), j('lowerarm01.' + s); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); c = ss(.22, -.05, u) * .6; x = w[:, ix[f'B_{s}_UpperArm']] * c; [move(w, q, f'B_{s}_Clavicle') for q in ('B_Spine1', 'B_Spine', 'B_Neck')]; w[:, ix[f'B_{s}_UpperArm']] -= x; w[:, ix[f'B_{s}_Clavicle']] += x; al_ = (v - p0) @ un(p1 - p0); c = ss(.250, .115, al_)[:, None]; tv, tw = res['Tunic']; m_ = tv[:, 0] * p0[0] > 0; w = w * (1 - c) + near(v, (tv[m_], tw[m_]), 6, .004) * c; q = w[:, [ix['B_Pelvis'], ix['B_Spine'], ix['B_Spine1']]] * ss(.145, .095, al_)[:, None]; w[:, [ix['B_Pelvis'], ix['B_Spine'], ix['B_Spine1']]] -= q; w[:, ix[f'B_{s}_UpperArm']] += q.sum(1)      # under the short sleeve it goes with the sleeve
        if base == 'Cuff': p0, p1 = j('lowerarm01.' + s), j('wrist.' + s); c = ss(.050, .012, (p1 - v) @ un(p1 - p0))[:, None]; w[:] = 0; w[:, ix[f'B_{s}_Forearm']] = 1; w = w * (1 - c) + near(v, res['Hand.' + s], 6, .002) * c      # its narrow end goes with the glove
        if base == 'Hand': w = smooth(w, ed, 1)
        if base in ('Boot', 'Sole'):
            other = 'R' if s == 'L' else 'L'; [move(w, f'B_{other}_{q}', f'B_{s}_{q}') for q in ('Thigh', 'Calf', 'Foot', 'Toe0')]; [move(w, q, f'B_{s}_Thigh') for q in ('B_Pelvis', 'B_Spine')]; w = smooth(w, ed, 4)
            ank = j('foot.' + s); fw = un((j('toe2-1.' + s) - ank) * [1, 1, 0]); f = ss(.150, .090, z); u = (v - ank) @ fw; t0 = (j('toe2-1.' + s) - ank) @ fw; t = ss(t0 - .014, t0 + .022, u) * ss(.10, .08, z) * f; w = w * (1 - f[:, None]); w[:, ix[f'B_{s}_Foot']] += f - t; w[:, ix[f'B_{s}_Toe0']] += t
    for t in 'LR':                                         # roll is spread along the upper arm and the forearm
        for b, a_, c_, lo, hi, inv in (('UpperArm', 'upperarm01', 'lowerarm01', .05, .75, True), ('Forearm', 'lowerarm01', 'wrist', .15, .85, False)):
            p0, p1 = j(f'{a_}.{t}'), j(f'{c_}.{t}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(lo, hi, u) if inv else ss(lo, hi, u); k = k * 0 + 1 if base == 'Tunic' and inv else k; x = w[:, ix[f'B_{t}_{b}']].copy(); w[:, ix[f'B_{t}_{b}']] = x * (1 - k); w[:, ix[f'B_{t}_{b}Twist']] += x * k
    top = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, top, 0, 1); w[w < .01] = 0; assert (w.sum(1) > 0).all(), n; w /= w.sum(1)[:, None]; res[n] = (v, w)
V, Fc, part, mat_, W, NRM = [], [], [], [], [], []
for pi, n in enumerate(pn):
    v, w = res[n]; me = O[n].data; b0 = len(V); V += v.tolist(); W += w.tolist(); part += [pi] * len(v); nr = np.array([x.normal[:] for x in me.vertices])
    if n.split('.')[0] in ('Gorget', 'Pauldron', 'Helmet', 'Socket', 'Buckle', 'Sole', 'SpikeBase', 'Belt'):      # metal: the large faces decide the light, so narrow bevels read as edges and not as soft cloth
        t = np.array([p.vertices[:] for p in me.polygons]); q = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); a = np.linalg.norm(q, axis=1)[:, None]; nw = np.zeros_like(v); [np.add.at(nw, t[:, k], q * a ** .5) for k in range(3)]; g = np.linalg.norm(nw, axis=1) > 1e-12; nw[g] /= np.linalg.norm(nw[g], axis=1)[:, None]; nr[g] = nw[g]
    NRM += nr.tolist()
    for p in me.polygons: Fc.append([b0 + x for x in p.vertices]); mat_.append(mats.index(me.materials[p.material_index].name))
V, W, part, Fc = np.array(V), np.array(W), np.array(part), np.array(Fc); NRM = np.array(NRM)
ti = pn.index('Tunic'); pv = np.isin(part, [i for i, n in enumerate(pn) if n.split('.')[0] in ('Pauldron', 'Gorget')])
_t = np.nonzero(part == ti)[0]; dp = np.array([np.linalg.norm(V[pv] - x, axis=1).min() for x in V[_t]]); V[_t] -= NRM[_t] * (ss(.030, .014, dp) * ss(1.17, 1.21, V[_t][:, 2]) * .007)[:, None]      # room under plates and collar
def loops(n):
    """Open edges of a part as ordered rings of vertex numbers."""
    pi = pn.index(n); f = Fc[part[Fc[:, 0]] == pi]; k = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel(); rep = {a: b for b, a in reversed(list(enumerate(k))) if part[b] == pi}; E = {}
    for t in k[f]:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): E[(a, b)] = 1
    nx = {a: b for a, b in E if (b, a) not in E}; out = []
    while nx:
        a = next(iter(nx)); q = []
        while a in nx: q.append(a); a = nx.pop(a)
        out.append(np.array([rep[x] for x in q]))
    return out
def grow_(v, w, n, f, p, m): global V, W, part, Fc, NRM; b = len(V); V = np.vstack([V, v]); W = np.vstack([W, w]); NRM = np.vstack([NRM, n]); part = np.r_[part, np.full(len(v), pn.index(p))]; Fc = np.vstack([Fc, np.array(f) + b]); mat_.extend([mats.index(m)] * len(f))
def top4(w): w = w.copy(); w[np.argsort(w)[:-4]] = 0; return w / w.sum()
def cap(n, pick, shift, face, m, inn=0., own=None):                          # closes a ring inside a sleeve, boot or skirt; the limb passes through it
    for q in [q for q in loops(n) if pick(V[q].mean(0)) and len(q) > 9]:
        c = V[q].mean(0); sh = np.array(shift, float) * [np.sign(c[0]) or 1, 1, 1]; fc = un(np.array(face, float) * [np.sign(c[0]) or 1, 1, 1]); v = np.vstack([V[q] + (c + sh - V[q]) * inn, c + sh]); f = [(i, (i + 1) % len(q), len(q)) for i in range(len(q))]; nn = sum(np.cross(v[b] - v[a], v[d] - v[a]) for a, b, d in f); f = f if nn @ fc > 0 else [(b, a, d) for a, b, d in f]; wq = np.vstack([W[q], top4(W[q].mean(0))])
        if own: a_ = np.zeros(W.shape[1]); a_[names.index(own.format('L' if c[0] > 0 else 'R'))] = 1; wq = np.array([top4(x * .15 + a_ * .85) for x in wq])      # inside the sleeve it stays with the arm
        grow_(v, wq, np.repeat(fc[None], len(v), 0), f, n, m); print('cap', n, c.round(3), len(f))
cap('Tunic', lambda c: abs(c[0]) > .15, (-.008, 0, .008), (.6, 0, -.8), 'dark', .64, 'B_{}_UpperArmTwist'); cap('Tunic', lambda c: c[2] < 1.0, (0, 0, .012), (0, 0, -1), 'dark', .22)
for s in 'LR':
    cap('Boot.' + s, lambda c: c[2] > .5, (0, 0, -.006), (0, 0, 1), 'dark')
cap('Gorget', lambda c: c[2] > 1.33, (0, 0, .004), (0, 0, 1), 'dark')
def lining(n, keep, d, m):                                 # the inside of a thin part, 1.5 mm under it
    pi = pn.index(n); f = Fc[(part[Fc[:, 0]] == pi)]; f = f[[keep(V[t].mean(0)) for t in f]]; u, i = np.unique(f, return_inverse=True); f = i.reshape(-1, 3)[:, ::-1]; grow_(V[u] - NRM[u] * d, W[u], -NRM[u], f.tolist(), n, m); print('lining', n, len(f))
q_ = loops('Strap')
for q in q_: V[q] = V[q] - NRM[q] * .003
for q in loops('Gorget'):
    if V[q].mean(0)[2] < 1.32:
        ti = pn.index('Tunic'); bt = BVHTree.FromPolygons(V.tolist(), [t.tolist() for t in Fc if part[t[0]] == ti])
        for i in q: h, n_, _, d_ = bt.find_nearest(Vector(V[i])); V[i] = np.array(h) - np.array(n_) * .004 if d_ < .035 else V[i]      # its lower edge lies on the cloth
me = bpy.data.meshes.new('M154'); me.from_pydata(V.tolist(), [], Fc.tolist()); o = bpy.data.objects.new('M154', me)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
sc.collection.objects.link(o)
for m in mats: me.materials.append(bpy.data.materials[m])
me.polygons.foreach_set('material_index', mat_); me.polygons.foreach_set('use_smooth', [True] * len(Fc)); at = me.attributes.new('part', 'INT', 'POINT'); at.data.foreach_set('value', part); me.normals_split_custom_set_from_vertices(NRM)
for i, n in enumerate(names):
    g = o.vertex_groups.new(name=n)
    for k in np.nonzero(W[:, i])[0]: g.add([int(k)], float(W[k, i]), 'REPLACE')
tips = {s: np.array([J[f'finger{f}-3.{s}'][1] for f in range(1, 6)]) for s in 'LR'}
np.savez_compressed(P / 'work/rig.npz', v=V, n=np.array(NRM), f=Fc, w=W, part=part, parts=np.array(pn), mat=np.array(mat_), mats=np.array(mats), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), handL=np.array(GR['L']), handR=np.array(GR['R']), tipsL=tips['L'], tipsR=tips['R'], nockz=NZ, brace=BRC, tie=TIE)
print('RIG', len(V), 'verts', len(Fc), 'tris; influences', np.bincount((W > 0).sum(1)).tolist()); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/rigged.blend'))
