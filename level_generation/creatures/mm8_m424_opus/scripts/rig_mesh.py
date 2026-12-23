"""Step 2c: one mesh with skin weights on the donor's skeleton. Weights come from the MakeHuman body under the clothes, mapped
to the donor's joints; fingers, hair and the vest's skirt have their own joints. The dagger is a separate part (the game attaches it). Writes work/rigged.blend and work/rig.npz."""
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
JT = []                                                    # name, parent, position, axes, donor joint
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
        add(q + 'Hand', q + 'Forearm', j('wrist' + m), H, D + 'Hand'); A_ = un(GC['axis']); E_ = F * .87 + N * .5; E_ = un(E_ - A_ * (A_ @ E_)); add('Dagger', q + 'Hand', GC['centre'], np.c_[E_, A_, np.cross(E_, A_)])      # y up the blade, x towards the edge and the knuckle bow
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
bpy.ops.import_scene.gltf(filepath=str(P / 'export/mm8_m424_dagger_opus.glb')); d_ = next(o for o in bpy.context.selected_objects if o.type == 'MESH' and 'LOD' not in o.name and 'Shadow' not in o.name)
v = np.array([x.co[:] for x in d_.data.vertices]); v = np.c_[v[:, 0], v[:, 2], -v[:, 1]]; q_ = next(x for x in JT if x[0] == 'Dagger'); v = v @ q_[3].T + q_[2]; d_.parent = None; d_.matrix_world.identity(); d_.data.vertices.foreach_set('co', v.ravel().astype('f4')); d_.data.update(); d_.name = 'Dagger'; mt = bpy.data.materials.new('dagger'); mt.diffuse_color = (.45, .45, .5, 1); d_.data.materials.clear(); d_.data.materials.append(mt)
for p in d_.data.polygons: p.material_index = 0
bm = bmesh.new(); bm.from_mesh(d_.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(d_.data); bm.free(); O['Dagger'] = d_
HV = np.array([x.co[:] for x in O['Hair'].data.vertices]); HZ0, HZ1 = j('head')[2] + .010, HV[:, 2].min() + .012; CH = {'HairL': (.05, 1), 'HairB': (0, 0), 'HairR': (.05, -1)}
for n_, (lim, sg) in CH.items():                           # three hanging locks of three pieces: left, back, right
    q_ = HV[(HV[:, 0] * sg > lim) if sg else (np.abs(HV[:, 0]) < .035)]; q_ = q_[q_[:, 1] > -.05]; z_ = np.linspace(HZ0, HZ1, 4); m_ = [q_[np.abs(q_[:, 2] - z) < .02] for z in z_]; pts = []
    for z, x in zip(z_, m_): pts.append(np.r_[x[:, :2].mean(0), z] if len(x) else np.r_[pts[-1][:2], z])
    print(n_, np.round(pts, 3).tolist())
    for i in range(3): add(f'{n_}{i + 1}', 'B_Head' if i == 0 else f'{n_}{i}', pts[i], bone(pts[i + 1] - pts[i], Y))
SK = np.array([x.co[:] for n in ('Skirt_front', 'Skirt_back') for x in O[n].data.vertices]); top = SK[:, 2].max() - .05
for t, sg in (('L', 1), ('R', -1)):                        # the skirt's quarters turn about the hip with the thigh
    for q_, yy in (('F', -.09), ('B', .08)): add(f'Skirt{q_}{t}', 'B_Pelvis', np.array([sg * .08, yy, 1.03]), limb((0, 0, -1), -X))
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
sm = json.loads('0.0') if False else None
V, Fc, part, mat_, W = [], [], [], [], []; pn = sorted(O); mats = sorted({m.name for o in O.values() for m in o.data.materials if m})
def smooth(w, ed, it):
    n = np.bincount(ed.ravel(), minlength=len(w))[:, None]
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]]); np.add.at(a, ed[:, 1], w[ed[:, 0]]); w = .5 * w + .5 * a / np.maximum(n, 1)
    return w
sash = np.array([v.co.z for v in O['Belt'].data.vertices]); smid = (sash.min() + sash.max()) / 2; knee, ank = j('lowerleg01.L')[2], j('foot.L')[2]
for pi, n in enumerate(pn):
    o = O[n]; me = o.data; v = np.array([x.co[:] for x in me.vertices]); ed = np.array(me.edge_keys); w = np.zeros((len(v), NJ)); base = n.split('.')[0]; s = 'L' if n.endswith('.L') or '.L_' in n else 'R'; one = lambda b: w.__setitem__((slice(None), ix[b]), 1)
    trunk = lambda z: np.c_[1 - (g_ := .55 * ss(smid - .09, smid + .02, z)), g_]      # pelvis, spine
    if base == 'Eye': one('B_Head')
    elif base == 'Dagger': one('Dagger')
    elif base == 'Belt': w[:, [ix['B_Pelvis'], ix['B_Spine']]] = trunk(np.full(len(v), smid))
    elif base == 'Cuff': one(f'B_{s}_ForearmTwist')
    elif n.endswith('_cuff'): one(f'B_{s}_Calf')
    elif base in ('Pocket', 'Pocket_flap'): one('B_R_Thigh')
    elif base.startswith('Skirt'):
        w[:, [ix['B_Pelvis'], ix['B_Spine']]] = trunk(v[:, 2]); h = ss(1.045, .965, v[:, 2]); l = ss(-.055, .055, v[:, 0]); q = 'F' if base != 'Skirt_back' else 'B'; w *= 1 - h[:, None]; w[:, ix[f'Skirt{q}L']] = h * l; w[:, ix[f'Skirt{q}R']] = h * (1 - l)
    elif base == 'Cap':
        a_, e_ = j('upperarm01.' + s), j('lowerarm01.' + s); u = (v - a_) @ un(e_ - a_); k = .80 * ss(-.035, .045, u); w[:, ix[f'B_{s}_UpperArm']] = k; w[:, ix[f'B_{s}_Clavicle']] = 1 - k
    elif base == 'Hair':
        u = np.interp(-v[:, 2], [-HZ0 - 0, -HZ1], [0, 3]); az = [ss(.035, .075, v[:, 0]), None, ss(.035, .075, -v[:, 0])]; az[1] = 1 - az[0] - az[2]; q = np.clip(u - .5, -1, 2); q = np.where(v[:, 2] > HZ0 + .03, -1, q)
        for i, x in enumerate(q):
            lo = math.floor(x); fr = x - lo
            for b_, a_ in ((lo, 1 - fr), (lo + 1, fr)):
                if b_ < 0: w[i, ix['B_Head']] += a_
                else:
                    for c_, n_ in zip(az, CH): w[i, ix[f'{n_}{min(b_, 2) + 1}']] += a_ * c_[i]
    else:
        w = np.array([sample(p) for p in v])
        if base == 'Hand':
            gw = np.zeros_like(w); gi = {g.index: to(g.name) for g in o.vertex_groups}
            for x in me.vertices:
                for e in x.groups:
                    if gi.get(e.group): gw[x.index, ix[gi[e.group]]] += e.weight
            t_ = gw.sum(1); has = t_ > .2; w[has] = gw[has] / t_[has, None]; print(n, 'own weights', int(has.sum()), 'of', len(w))
        if base == 'Skin':
            hd = np.maximum(ss(1.535, 1.565, v[:, 2]) * ss(-.045, -.075, v[:, 1]), ss(1.60, 1.645, v[:, 2])); w = smooth(w, ed, 4); w = w * (1 - hd[:, None]); w[:, ix['B_Head']] += hd
            cl = [(lambda c_: (BVHTree.FromPolygons(c_, [p.vertices[:] for p in O[n_].data.polygons])))([x.co[:] for x in O[n_].data.vertices]) for n_ in ('Shirt', 'Collar')]; cov = np.zeros(len(v))
            for i, x in enumerate(me.vertices):            # chest skin under the shirt moves with the shirt
                if x.co.z < 1.53 and any(t.ray_cast(x.co - x.normal * .001, x.normal, .03)[0] is not None for t in cl): cov[i] = 1
            sk_cov = (len(V), cov)
        for t in 'LR':
            if base != 'Hand':
                for (f_, i_, s_), n_ in FJ.items(): w[:, ix[f'B_{s_}_Hand']] += w[:, ix[n_]]; w[:, ix[n_]] = 0
        if base in ('Shirt', 'Collar', 'Vest', 'Lapel'):                    # cloth does not follow the neck or the hand
            w[:, ix['B_Spine1']] += w[:, ix['B_Neck']] + w[:, ix['B_Head']]; w[:, ix['B_Neck']] = w[:, ix['B_Head']] = 0
            for t in 'LR': w[:, ix[f'B_{t}_Forearm']] += w[:, ix[f'B_{t}_Hand']]; w[:, ix[f'B_{t}_Hand']] = 0
            for t in 'LR': w[:, ix['B_Pelvis']] += w[:, ix[f'B_{t}_Thigh']]; w[:, ix[f'B_{t}_Thigh']] = 0
            if base in ('Vest', 'Lapel', 'Collar'):       # the vest hangs from the shoulders: half of the arm's pull goes to the collar bone
                for t in 'LR': m_ = w[:, ix[f'B_{t}_UpperArm']] * (.45 if base == 'Vest' else 1); w[:, ix[f'B_{t}_UpperArm']] -= m_; w[:, ix[f'B_{t}_Clavicle']] += m_
            w = smooth(w, ed, 5 if base in ('Shirt', 'Vest') else 8); h = ss(smid + .11, smid + .045, v[:, 2]) * (np.abs(v[:, 0]) < .20); w = w * (1 - h[:, None]); w[:, [ix['B_Pelvis'], ix['B_Spine']]] += trunk(np.maximum(v[:, 2], smid)) * h[:, None]
            if base == 'Shirt':                            # its side under the arm stays with the vest, so a lifted arm does not open the armhole
                h = ss(.225, .150, np.abs(v[:, 0])) * ss(1.36, 1.29, v[:, 2])
                for t in 'LR':
                    for b_ in ('UpperArm', 'Forearm'): k_ = ix[f'B_{t}_{b_}']; m_ = w[:, k_] * h * .9; w[:, k_] -= m_; w[:, ix['B_Spine1']] += m_
                q_ = smooth(w, ed, 18); z_ = np.exp(-((np.abs(v[:, 0]) - .19) / .05) ** 2) * np.exp(-((v[:, 2] - 1.29) / .07) ** 2); w = w * (1 - z_[:, None]) + q_ * z_[:, None]      # the change from arm to body runs over several rings
        if base == 'Trousers':
            w = smooth(w, ed, 14); q_ = ss(.66, .78, v[:, 2]) * ss(.10, .03, np.abs(v[:, 0])); sh = ss(-.045, .045, v[:, 0])      # between the legs the change from one thigh to the other goes by position, not by rings
            for n_ in [x for x in ix if x.startswith('B_L_') and x.replace('B_L_', 'B_R_') in ix]: l_, r_ = ix[n_], ix[n_.replace('B_L_', 'B_R_')]; T_ = w[:, l_] + w[:, r_]; w[:, l_] = w[:, l_] * (1 - q_) + T_ * sh * q_; w[:, r_] = w[:, r_] * (1 - q_) + T_ * (1 - sh) * q_
            h = ss(.93, 1.0, v[:, 2]); w = w * (1 - h[:, None]); w[:, ix['B_Pelvis']] += h
        if base == 'Boot':                                 # calf, foot and toe by position
            w[:] = 0; f = ss(ank + .075, ank + .015, v[:, 2]); t = ss(-.112, -.152, v[:, 1]) * f; w[:, ix[f'B_{s}_Calf']] = 1 - f; w[:, ix[f'B_{s}_Foot']] = f - t; w[:, ix[f'B_{s}_Toe0']] = t
    # roll is spread along the upper arm and the forearm
    for t in 'LR':
        for b, a_, c_, lo, hi, inv in (('UpperArm', 'upperarm01', 'lowerarm01', .05, .75, True), ('Forearm', 'lowerarm01', 'wrist', .15, .85, False)):
            p0, p1 = j(f'{a_}.{t}'), j(f'{c_}.{t}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(lo, hi, u) if inv else ss(lo, hi, u); x = w[:, ix[f'B_{t}_{b}']].copy(); w[:, ix[f'B_{t}_{b}']] = x * (1 - k); w[:, ix[f'B_{t}_{b}Twist']] += x * k
    w[w < .02] = 0; top = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, top, 0, 1); w[w < .01] = 0; w /= w.sum(1)[:, None]
    if 'lin_src' in o:
        m_ = o['lin_start']; dd = ((v[m_:, None] - v[None, :m_]) ** 2).sum(2); near_ = dd.argmin(1); print('lining', n, 'at most mm from its cloth', round(1000 * float(np.sqrt(dd.min(1)).max()), 1)); w[m_:] = w[near_]      # a lining moves with its cloth
    base_i = len(V); V += v.tolist(); W += w.tolist(); part += [pi] * len(v)
    for p in me.polygons: Fc.append([base_i + x for x in p.vertices]); mat_.append(mats.index(me.materials[p.material_index].name))
V, W, part = np.array(V), np.array(W), np.array(part); Fc = np.array(Fc)
b0, cov = sk_cov; e_ = np.array(O['Skin'].data.edge_keys); k_ = np.maximum(cov, smooth(cov[:, None], e_, 2)[:, 0]); src = np.nonzero(np.isin(part, [pn.index(x) for x in ('Shirt', 'Collar')]))[0]; print('chest skin that follows the shirt', int(cov.sum()))
for i in np.nonzero(k_ > .02)[0]:
    d = np.linalg.norm(V[src] - V[b0 + i], axis=1); n_ = np.argsort(d)[:3]; q = 1 / (d[n_] + 1e-4); W[b0 + i] = W[b0 + i] * (1 - k_[i]) + k_[i] * (q / q.sum()) @ W[src[n_]]
top = np.argsort(W, 1)[:, :-4]; np.put_along_axis(W, top, 0, 1); W[W < .01] = 0; W /= W.sum(1)[:, None]
me = bpy.data.meshes.new('M424'); me.from_pydata(V.tolist(), [], Fc.tolist()); o = bpy.data.objects.new('M424', me)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
sc.collection.objects.link(o)
for m in mats: me.materials.append(bpy.data.materials[m])
me.polygons.foreach_set('material_index', mat_); me.polygons.foreach_set('use_smooth', [True] * len(Fc)); at = me.attributes.new('part', 'INT', 'POINT'); at.data.foreach_set('value', part)
for i, n in enumerate(names):
    g = o.vertex_groups.new(name=n)
    for k in np.nonzero(W[:, i])[0]: g.add([int(k)], float(W[k, i]), 'REPLACE')
np.savez_compressed(P / 'work/rig.npz', v=V, f=Fc, w=W, part=part, parts=np.array(pn), mat=np.array(mat_), mats=np.array(mats), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), donor=np.array([x[4] or '' for x in JT]))
print('RIG', len(V), 'verts', len(Fc), 'tris; influences', np.bincount((W > 0).sum(1)).tolist()); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/rigged.blend'))
