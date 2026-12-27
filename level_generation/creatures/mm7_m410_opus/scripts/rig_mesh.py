"""Step 2c: one mesh with skin weights on the donor's skeleton. Weights come from the MakeHuman body under the clothes, mapped to the donor's joints; fingers, shoulder caps, sack and
sheath have their own joints. The dagger is there twice (the game attaches it to two joints): 'Dagger' under the right hand, held in the closed fist (hand_R, hand_p), and 'Dagger_Sheathed'
under the sheath. A step of scale in the clips shows one of them at a time, so a blend of two clips never carries a blade through the body. Sheath and Dagger hang under B_Spine: that is the upper body's root when he attacks while walking. Writes work/rigged.blend and work/rig.npz."""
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
GC = P / 'work/grip_close.json'; GC = {k: np.array(v) for k, v in json.loads(GC.read_text()).items() if k != 'turn'} if GC.exists() else GR      # where the closed hand really holds the grip (grip_fit.py)
un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
X, Y, Z = np.eye(3)
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]        # 3ds Biped axes: x back along the bone, y the hinge
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
j = lambda n: J[n][0]
HG = json.loads((P / 'work/hang.json').read_text()); HG = {k: np.array(v) for k, v in HG.items()}
ROLL_ = float(json.loads((P / 'scripts/shape.json').read_text()).get('grip_roll', 65)); JT = []                                                    # name, parent, position, axes, donor joint
def add(n, p, pos, R, d=None): JT.append((n, p, np.asarray(pos, float), R, d))
up = np.c_[-Z, X, -Y]
add('B_Pelvis', None, j('spine05'), up, 'Bip01 Spine'); add('B_Spine', 'B_Pelvis', j('spine04') * [1, .6, 1], up, 'Bip01 Spine1'); add('B_Spine1', 'B_Spine', j('spine02') * [1, .8, 1], up, 'Bip01 Spine2')
add('B_Neck', 'B_Spine1', j('neck01'), bone(j('head') - j('neck01'), -Y), 'Bip01 Neck'); add('B_Head', 'B_Neck', j('head'), up, 'Bip01 Head')
for s, k in (('L', 1), ('R', -1)):
    m = '.' + s; q = f'B_{s}_'; D = f'Bip01 {s} '
    add(q + 'Clavicle', 'B_Spine1', j('clavicle' + m), bone((k * .95, 0, -.22), Y), D + 'Clavicle')
    add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), limb(j('lowerarm01' + m) - j('upperarm01' + m), X), D + 'UpperArm')
    add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), JT[-1][3])
    add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), limb(j('wrist' + m) - j('lowerarm01' + m), X), D + 'Forearm')
    add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, JT[-1][3])
    if s == 'R':
        F = un(GR['along']); T = un(GR['axis'] - F * (GR['axis'] @ F)); N = np.cross(T, F); assert N @ GR['palm'] > .9; H = np.c_[-F, T, N]
        add(q + 'Hand', q + 'Forearm', j('wrist' + m), H, D + 'Hand'); A_ = un(GC['axis']); E_ = F * .87 + N * .5; E_ = un(E_ - A_ * (A_ @ E_)); HR, HP = H.T @ np.c_[E_, A_, np.cross(E_, A_)], H.T @ (GC['centre'] - j('wrist' + m))      # the dagger in the fist: y up the blade, x towards the edge
    else: F = un(j('wrist' + m) - j('lowerarm01' + m)); T = un(-Y - F * (-Y @ F)); add(q + 'Hand', q + 'Forearm', j('wrist' + m), np.c_[-F, -T, np.cross(F, T)], D + 'Hand')
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X), D + 'Calf')
    fw = un((j('toe2-1' + m) - j('foot' + m)) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', (j('toe2-1' + m) * [1, 1, 0]) + [0, 0, .022], np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
FJ = {}                                                    # finger joints: x back along the bone, y the hinge
for s, k in (('L', 1), ('R', -1)):
    H = JT[[x[0] for x in JT].index(f'B_{s}_Hand')][3]
    for f in range(1, 6):
        c_ = [j(f'finger{f}-{i}.{s}') for i in (1, 2, 3)] + [J[f'finger{f}-3.{s}'][1]]; h_ = np.cross(c_[1] - c_[0], c_[3] - c_[1]); h_ = un(h_) if np.linalg.norm(h_) > 1e-5 else H[:, 1]; h_ = h_ * (np.sign(h_ @ H[:, 1]) or 1)
        for i in range(3): n_ = f'B_{s}_Finger{f - 1}{i or ""}'; add(n_, f'B_{s}_Hand' if i == 0 else FJ[f, i, s], c_[i], limb(c_[i + 1] - c_[i], h_)); FJ[f, i + 1, s] = n_
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and o is not body}
X_, Y_ = HG['edge'], HG['down']; d_ = np.load(P / 'work/dagger.npz'); add('Sheath', 'B_Spine', HG['mouth'], np.c_[X_, Y_, np.cross(X_, Y_)]); add('Dagger_Sheathed', 'Sheath', HG['mouth'] - Y_ * .064, JT[-1][3])
_a = np.radians(ROLL_); HR = HR @ np.array([[np.cos(_a), 0, np.sin(_a)], [0, 1, 0], [-np.sin(_a), 0, np.cos(_a)]])      # the round grip is turned in the fist: so the wrist stays easy when he reaches across to the sheath
h_ = next(x for x in JT if x[0] == 'B_R_Hand'); add('Dagger', 'B_R_Hand', h_[2] + h_[3] @ HP, h_[3] @ HR)
MD = []
for n_, c_ in (('steel', (.52, .53, .57, 1)), ('grip', (.10, .05, .03, 1)), ('iron', (.10, .09, .09, 1))): mt = bpy.data.materials.get(n_) or bpy.data.materials.new(n_); mt.diffuse_color = c_; MD.append(mt)
for q_ in JT[-2:]:
    me = bpy.data.meshes.new(q_[0]); me.from_pydata((d_['v'] @ q_[3].T + q_[2]).tolist(), [], d_['f'].tolist()); O[q_[0]] = bpy.data.objects.new(q_[0], me); [me.materials.append(m_) for m_ in MD]; me.polygons.foreach_set('material_index', d_['m'].astype(int).tolist())
add('Sack', 'B_Pelvis', HG['sacktop'], limb((0, 0, -1), -X))
for s, k in (('L', 1), ('R', -1)): add(f'Cap_{s}', f'B_{s}_Clavicle', j('upperarm01.' + s), np.eye(3))
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); print('joints', NJ)
# --- body weights
def to(g):
    s = g[-1] if g[-2:] in ('.L', '.R') else ''; b = g[:-2] if s else g
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b in ('spine04', 'spine03'): return 'B_Spine'
    if b in ('spine02', 'spine01', 'breast'): return 'B_Spine1'
    if b.startswith('neck'): return 'B_Neck'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p) and b[:6] != 'finger': return f'B_{s}_{t}' if s else None
    if b.startswith('finger') and b[7:8] == '-' and s: return FJ[int(b[6]), int(b[8]), s]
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
def smooth(w, ed, it):
    n = np.bincount(ed.ravel(), minlength=len(w))[:, None]
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]]); np.add.at(a, ed[:, 1], w[ed[:, 0]]); w = .5 * w + .5 * a / np.maximum(n, 1)
    return w
ez = J['eye.L'][0][2]; bz = np.array([v.co.z for v in O['Belt'].data.vertices]); smid = (bz.min() + bz.max()) / 2; ank = j('foot.L')[2]; hip = j('upperleg01.L')[2]
LEGW = {}
pn.sort(key=lambda n: (n.startswith(('Tab', 'Stud', 'Frontpipe')), n))
for pi, n in enumerate(pn):
    o = O[n]; me = o.data; v = np.array([x.co[:] for x in me.vertices]); ed = np.array(me.edge_keys); w = np.zeros((len(v), NJ)); base = n.split('.')[0].split('_')[0]; s = 'L' if '.L' in n or '_L' in n else 'R'; base = base.rstrip('0123456789'); one = lambda b: w.__setitem__((slice(None), ix[b]), 1)
    trunk = lambda z: np.c_[1 - (g_ := .55 * ss(smid - .09, smid + .02, z)), g_]      # pelvis, spine
    if base.startswith(('Eye', 'Hat', 'Mask', 'Knot')): one('B_Head')
    elif base == 'Dagger': one(n)
    elif base == 'Cap': one(f'Cap_{s}')
    elif base in ('Belt', 'Pouch') or n == 'Sheath_loop': w[:, [ix['B_Pelvis'], ix['B_Spine']]] = trunk(np.full(len(v), smid))
    elif base == 'Bangle': one('B_R_ForearmTwist')
    elif base == 'Cuff': one('B_L_ForearmTwist')
    elif base == 'Ring': one('B_R_Finger3')
    elif n.endswith('_cuff') or n.endswith('_pipe') and base == 'Boot': one(f'B_{s}_Calf')
    elif base == 'Sheath': one('Sheath')
    elif n == 'Sack_loop': k = ss(.2, .8, np.linalg.norm(v - HG['sacktop'], axis=1) / np.linalg.norm(v - HG['sacktop'], axis=1).max()); w[:, ix['Sack']] = 1 - k; w[:, [ix['B_Pelvis'], ix['B_Spine']]] = trunk(np.full(len(v), smid)) * k[:, None]
    elif base == 'Sack': one('Sack')
    elif base == 'Collar': k = .30 * ss(0, 1, (v[:, 2] - np.interp(v[:, 1], [-.12, .06], [1.45, 1.52])) / .06); w[:, ix['B_Spine1']] = 1 - k; w[:, ix['B_Neck']] = k
    else:
        w = np.array([sample(p) for p in v])
        if base == 'Arm':
            gw = np.zeros_like(w); gi = {g.index: to(g.name) for g in o.vertex_groups}
            for x in me.vertices:
                for e in x.groups:
                    if gi.get(e.group): gw[x.index, ix[gi[e.group]]] += e.weight
            t_ = gw.sum(1); has = t_ > .2; w[has] = gw[has] / t_[has, None]; print(n, 'own weights', int(has.sum()), 'of', len(w))
        else:
            for (f_, i_, s_), n_ in FJ.items(): w[:, ix[f'B_{s_}_Hand']] += w[:, ix[n_]]; w[:, ix[n_]] = 0
        if base == 'Skin': hd = np.maximum(ss(ez - .11, ez - .08, v[:, 2]) * ss(-.045, -.075, v[:, 1]), ss(ez - .045, ez, v[:, 2])); w = smooth(w, ed, 4); w = w * (1 - hd[:, None]); w[:, ix['B_Head']] += hd
        if base == 'Skin': k = ss(0, 1, (v[:, 2] - np.interp(v[:, 1], [-.12, .06], [1.45, 1.52]) - .004) / .05); nk = w[:, ix['B_Neck']] + w[:, ix['B_Head']]; w[:, ix['B_Spine1']] += nk * (1 - k); w[:, ix['B_Neck']] *= k; w[:, ix['B_Head']] *= k      # what lies under vest and collar goes with the chest
        if base in ('Vest', 'Stud', 'Frontpipe'):                               # cloth does not follow neck, hand or thigh
            w[:, ix['B_Spine1']] += w[:, ix['B_Neck']] + w[:, ix['B_Head']]; w[:, ix['B_Neck']] = w[:, ix['B_Head']] = 0
            for t in 'LR':
                w[:, ix[f'B_{t}_Forearm']] += w[:, ix[f'B_{t}_Hand']]; w[:, ix[f'B_{t}_Hand']] = 0; w[:, ix['B_Pelvis']] += w[:, ix[f'B_{t}_Thigh']]; w[:, ix[f'B_{t}_Thigh']] = 0
            for t in 'LR': q_ = w[:, ix[f'B_{t}_UpperArm']] + w[:, ix[f'B_{t}_Forearm']]; w[:, ix[f'B_{t}_Forearm']] = 0; w[:, ix[f'B_{t}_UpperArm']] = q_ * .25; w[:, ix[f'B_{t}_Clavicle']] += q_ * .75      # the armhole goes a little with the arm
            w = smooth(w, ed, 5) if base == 'Vest' else w; h = ss(smid + .11, smid + .045, v[:, 2]); w = w * (1 - h[:, None]); w[:, [ix['B_Pelvis'], ix['B_Spine']]] += trunk(np.maximum(v[:, 2], smid)) * h[:, None]
            if base == 'Vest': LEGW['jv'], LEGW['jw'] = v, w.copy()
            else:                                          # studs and piping ride on the vest under them
                for i_, p_ in enumerate(v): d_ = np.linalg.norm(LEGW['jv'] - (v.mean(0) if base == 'Stud' else p_), axis=1); j_ = np.argsort(d_)[:4]; a_ = 1 / (d_[j_] + .004) ** 2; w[i_] = (LEGW['jw'][j_] * a_[:, None]).sum(0) / a_.sum()
        if base == 'Tab':
            for i_, p_ in enumerate(v): d_ = np.linalg.norm(LEGW['v'] - p_, axis=1); j_ = np.argsort(d_)[:6]; a_ = 1 / (d_[j_] + .004) ** 2; w[i_] = (LEGW['w'][j_] * a_[:, None]).sum(0) / a_.sum()
            k = (.85 * ss(BZ_ := smid - .010, smid - .10, v[:, 2]))[:, None]; w = w * k + np.eye(NJ)[ix['B_Pelvis']] * .45 * (1 - k) + np.eye(NJ)[ix['B_Spine']] * .55 * (1 - k)
        if base == 'Trousers':
            w = smooth(w, ed, 14); q_ = ss(hip - .19, hip - .12, v[:, 2]) * ss(.10, .03, np.abs(v[:, 0])); sh = ss(-.075, .075, v[:, 0])      # between the legs the change from one thigh to the other goes by position, not by rings
            for n_ in [x for x in ix if x.startswith('B_L_') and x.replace('B_L_', 'B_R_') in ix]: l_, r_ = ix[n_], ix[n_.replace('B_L_', 'B_R_')]; T_ = w[:, l_] + w[:, r_]; w[:, l_] = w[:, l_] * (1 - q_) + T_ * sh * q_; w[:, r_] = w[:, r_] * (1 - q_) + T_ * (1 - sh) * q_
            for t in 'LR': k = ss(.455, .545, v[:, 2]); w[:, ix[f'B_{t}_Calf']] += w[:, ix[f'B_{t}_Thigh']] * (1 - k); w[:, ix[f'B_{t}_Thigh']] *= k      # inside the boot top the cloth goes with the boot
            h = ss(hip - .035, hip + .030, v[:, 2]); w = w * (1 - h[:, None]); w[:, ix['B_Pelvis']] += h; h = ss(smid - .05, smid - .01, v[:, 2])[:, None] * .5; T_ = trunk(v[:, 2]); w = w * (1 - h); w[:, [ix['B_Pelvis'], ix['B_Spine']]] += T_ * h
        if base == 'Boot':                                 # calf, foot and toe by position
            w[:] = 0; f = ss(ank + .075, ank + .015, v[:, 2]); t = ss(-.112, -.152, v[:, 1]) * f; w[:, ix[f'B_{s}_Calf']] = 1 - f; w[:, ix[f'B_{s}_Foot']] = f - t; w[:, ix[f'B_{s}_Toe0']] = t
        if base == 'Trousers': LEGW['v'], LEGW['w'] = v, w.copy()
    # roll is spread along the upper arm and the forearm
    for t in 'LR':
        for b, a_, c_, lo, hi, inv in (('UpperArm', 'upperarm01', 'lowerarm01', .05, .75, True), ('Forearm', 'lowerarm01', 'wrist', .15, .85, False)):
            p0, p1 = j(f'{a_}.{t}'), j(f'{c_}.{t}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(lo, hi, u) if inv else ss(lo, hi, u); x = w[:, ix[f'B_{t}_{b}']].copy(); w[:, ix[f'B_{t}_{b}']] = x * (1 - k); w[:, ix[f'B_{t}_{b}Twist']] += x * k
    w[w < .02] = 0; top = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, top, 0, 1); w[w < .01] = 0; w /= w.sum(1)[:, None]
    base_i = len(V); V += v.tolist(); W += w.tolist(); part += [pi] * len(v)
    for p in me.polygons: Fc.append([base_i + x for x in p.vertices]); mat_.append(mats.index(me.materials[p.material_index].name))
V, W, part = np.array(V), np.array(W), np.array(part); Fc = np.array(Fc)
me = bpy.data.meshes.new('M410'); me.from_pydata(V.tolist(), [], Fc.tolist()); o = bpy.data.objects.new('M410', me)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
sc.collection.objects.link(o)
for m in mats: me.materials.append(bpy.data.materials[m])
me.polygons.foreach_set('material_index', mat_); me.polygons.foreach_set('use_smooth', [True] * len(Fc)); at = me.attributes.new('part', 'INT', 'POINT'); at.data.foreach_set('value', part)
for i, n in enumerate(names):
    g = o.vertex_groups.new(name=n)
    for k in np.nonzero(W[:, i])[0]: g.add([int(k)], float(W[k, i]), 'REPLACE')
np.savez_compressed(P / 'work/rig.npz', v=V, f=Fc, w=W, part=part, hand_R=HR, hand_p=HP, parts=np.array(pn), mat=np.array(mat_), mats=np.array(mats), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), donor=np.array([x[4] or '' for x in JT]))
print('RIG', len(V), 'verts', len(Fc), 'tris; influences', np.bincount((W > 0).sum(1)).tolist()); [setattr(me.vertices[i], 'co', V[part == pn.index('Dagger')].mean(0)) for i in np.flatnonzero(part == pn.index('Dagger'))]; bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/rigged.blend'))      # in the open hand of the rest pose the drawn dagger is hidden
