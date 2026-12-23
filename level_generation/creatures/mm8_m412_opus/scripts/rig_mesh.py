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
        add(q + 'Hand', q + 'Forearm', j('wrist' + m), H, D + 'Hand'); add('Sword', q + 'Hand', GR['centre'], np.c_[un(F * .87 + N * .5), T, np.cross(un(F * .87 + N * .5), T)])      # y up the blade, x towards the edge and the knuckle bow
    else: F = un(j('wrist' + m) - j('lowerarm01' + m)); T = un(-Y - F * (-Y @ F)); add(q + 'Hand', q + 'Forearm', j('wrist' + m), np.c_[-F, -T, np.cross(F, T)], D + 'Hand')
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X), D + 'Calf')
    fw = un((j('toe2-1' + m) - j('foot' + m)) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', (j('toe2-1' + m) * [1, 1, 0]) + [0, 0, .022], np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and o is not body}
def path(n, k):                                            # centre line of a hanging strip
    v = np.array([x.co[:] for x in O[n].data.vertices]); z = v[:, 2]; e = np.linspace(z.max(), z.min(), k + 1); return np.array([v[np.abs(z - x) < .022].mean(0) for x in e])
def chain(pre, parent, pts):
    for i in range(len(pts) - 1): add(f'{pre}{i + 1}', parent if i == 0 else f'{pre}{i}', pts[i], bone(pts[i + 1] - pts[i], Y))
    return pts
c1 = chain('SashTail', 'B_Pelvis', path('Tail_long', 4)); c2 = chain('ScarfTail', 'B_Head', (path('Scarf_tail.L', 2) + path('Scarf_tail.R', 2)) / 2)
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); print('joints', NJ)
# --- body weights
def to(g):
    s = g[-1] if g[-2:] in ('.L', '.R') else ''; b = g[:-2] if s else g
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b in ('spine04', 'spine03'): return 'B_Spine'
    if b in ('spine02', 'spine01', 'breast'): return 'B_Spine1'
    if b.startswith('neck'): return 'B_Neck'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('finger', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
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
sm = json.loads('0.0') if False else None
V, Fc, part, mat_, W = [], [], [], [], []; pn = sorted(O); mats = sorted({m.name for o in O.values() for m in o.data.materials if m})
def smooth(w, ed, it):
    n = np.bincount(ed.ravel(), minlength=len(w))[:, None]
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]]); np.add.at(a, ed[:, 1], w[ed[:, 0]]); w = .5 * w + .5 * a / np.maximum(n, 1)
    return w
sash = np.array([v.co.z for v in O['Sash'].data.vertices]); smid = (sash.min() + sash.max()) / 2; knee, ank = j('lowerleg01.L')[2], j('foot.L')[2]
for pi, n in enumerate(pn):
    o = O[n]; me = o.data; v = np.array([x.co[:] for x in me.vertices]); ed = np.array(me.edge_keys); w = np.zeros((len(v), NJ)); base = n.split('.')[0]; s = 'L' if n.endswith('.L') or '.L_' in n else 'R'; one = lambda b: w.__setitem__((slice(None), ix[b]), 1)
    if base in ('Scarf', 'Scarf_knot', 'Patch', 'Strap_up', 'Strap_side', 'Eye', 'Moustache', 'Earring'): one('B_Head')
    elif base in ('Sash', 'Belt', 'Buckle', 'Buckle_pin', 'Knot'): one('B_Pelvis')
    elif base in ('Hook', 'Hook_cup'): one('B_L_ForearmTwist')
    elif base == 'Cuff': one(f'B_{s}_ForearmTwist')
    elif n.endswith('_cuff'): one(f'B_{s}_Calf')
    elif base in ('Scarf_tail', 'Tail_long', 'Tail_short'):
        c, pre, par = (c2, 'ScarfTail', 'B_Head') if base == 'Scarf_tail' else (c1, 'SashTail', 'B_Pelvis'); k = len(c) - 1; u = np.interp(-v[:, 2], -c[:, 2], np.arange(k + 1))      # 0 at the knot
        q = np.clip(u - .5, -.5, k - 1); 
        for i, x in enumerate(q):
            lo = math.floor(x); fr = x - lo
            for b, a_ in ((lo, 1 - fr), (lo + 1, fr)): w[i, ix[par] if b < 0 else ix[f'{pre}{min(b, k - 1) + 1}']] += a_
    else:
        w = np.array([sample(p) for p in v])
        if base == 'Skin':
            hd = np.maximum(ss(1.535, 1.565, v[:, 2]) * ss(-.045, -.075, v[:, 1]), ss(1.60, 1.645, v[:, 2])); w = smooth(w, ed, 4); w = w * (1 - hd[:, None]); w[:, ix['B_Head']] += hd
        if base in ('Shirt', 'Collar'):                    # cloth does not follow the neck or the hand
            w[:, ix['B_Spine1']] += w[:, ix['B_Neck']] + w[:, ix['B_Head']]; w[:, ix['B_Neck']] = w[:, ix['B_Head']] = 0
            for t in 'LR': w[:, ix[f'B_{t}_Forearm']] += w[:, ix[f'B_{t}_Hand']]; w[:, ix[f'B_{t}_Hand']] = 0
            for t in 'LR': w[:, ix['B_Pelvis']] += w[:, ix[f'B_{t}_Thigh']]; w[:, ix[f'B_{t}_Thigh']] = 0
            w = smooth(w, ed, 5 if base == 'Shirt' else 8); h = ss(smid + .15, smid + .068, v[:, 2]) * (np.abs(v[:, 0]) < .27); w = w * (1 - h[:, None]); w[:, ix['B_Pelvis']] += h
        if base == 'Trousers': w = smooth(w, ed, 5); h = ss(smid - .16, smid - .075, v[:, 2]); w = w * (1 - h[:, None]); w[:, ix['B_Pelvis']] += h
        if base == 'Boot':                                 # calf, foot and toe by position
            w[:] = 0; f = ss(ank + .075, ank + .015, v[:, 2]); t = ss(-.112, -.152, v[:, 1]) * f; w[:, ix[f'B_{s}_Calf']] = 1 - f; w[:, ix[f'B_{s}_Foot']] = f - t; w[:, ix[f'B_{s}_Toe0']] = t
    # roll is spread along the upper arm and the forearm
    for t in 'LR':
        for b, a_, c_, lo, hi, inv in (('UpperArm', 'upperarm01', 'lowerarm01', .05, .75, True), ('Forearm', 'lowerarm01', 'wrist', .15, .85, False)):
            p0, p1 = j(f'{a_}.{t}'), j(f'{c_}.{t}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(lo, hi, u) if inv else ss(lo, hi, u); x = w[:, ix[f'B_{t}_{b}']].copy(); w[:, ix[f'B_{t}_{b}']] = x * (1 - k); w[:, ix[f'B_{t}_{b}Twist']] += x * k
    top = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, top, 0, 1); w[w < .01] = 0; w /= w.sum(1)[:, None]
    base_i = len(V); V += v.tolist(); W += w.tolist(); part += [pi] * len(v)
    for p in me.polygons: Fc.append([base_i + x for x in p.vertices]); mat_.append(mats.index(me.materials[p.material_index].name))
V, W, part = np.array(V), np.array(W), np.array(part); Fc = np.array(Fc)
me = bpy.data.meshes.new('Pirate'); me.from_pydata(V.tolist(), [], Fc.tolist()); o = bpy.data.objects.new('Pirate', me)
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
