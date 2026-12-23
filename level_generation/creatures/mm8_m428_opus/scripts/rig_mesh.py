"""Step 2c: one mesh with skin weights on Biped-like axes, so world rotations of LoMM and MM9 clips fit. Body weights come from the
MakeHuman body under the clothes; sleeves follow the arm's axis, the skirts 12 chains of 4 joints, the hair 5 chains, the scabbard its
own joint. Writes work/rigged.blend and work/rig.npz."""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
P = Path(__file__).resolve().parents[1]; NC = 12
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/low.blend')); sc = bpy.context.scene
with bpy.data.libraries.load(str(P / 'work/body.blend')) as (a, b): b.objects = ['Body']
body = b.objects[0]
with bpy.data.libraries.load(str(P / 'work/skirt.blend')) as (a, b): b.objects = ['Underskirt', 'Overskirt']
SKH = {n: np.array([v.co[:] for v in o.data.vertices]) for n, o in zip(('U', 'O'), b.objects)}
for o in b.objects: bpy.data.objects.remove(o)
J = {k: (np.array(x), np.array(y)) for k, (x, y) in json.loads((P / 'work/body_joints.json').read_text()).items()}; GR = {k: np.array(v) for k, v in json.loads((P / 'work/grip.json').read_text()).items()}
un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
X, Y, Z = np.eye(3)
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]        # 3ds Biped axes: x back along the bone, y the hinge
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
j = lambda n: J[n][0]
JT = []                                                    # name, parent, position, axes, role in the donor
def add(n, p, pos, R, d=None): JT.append((n, p, np.asarray(pos, float), R, d))
up = np.c_[-Z, X, -Y]; hip = (j('upperleg01.L') + j('upperleg01.R')) / 2
add('B_Pelvis', None, np.array([0, hip[1], j('spine05')[2]]), up, 'Pelvis'); add('B_Spine', 'B_Pelvis', j('spine04') * [1, .6, 1], up, 'Spine1'); add('B_Spine1', 'B_Spine', j('spine02') * [1, .8, 1], up, 'Spine2')
add('B_Neck', 'B_Spine1', j('neck01'), bone(j('head') - j('neck01'), Y), 'Neck'); JT[-1] = (*JT[-1][:3], np.c_[-un(j('head') - j('neck01')), X, np.cross(-un(j('head') - j('neck01')), X)], 'Neck'); add('B_Head', 'B_Neck', j('head'), up, 'Head')
for s, k in (('L', 1), ('R', -1)):
    m = '.' + s; q = f'B_{s}_'; D = f'{s} '
    add(q + 'Clavicle', 'B_Spine1', j('clavicle' + m), bone((k * .95, 0, -.22), Y), D + 'Clavicle')
    add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), limb(j('lowerarm01' + m) - j('upperarm01' + m), X), D + 'UpperArm')
    add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), JT[-1][3])
    add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), limb(j('wrist' + m) - j('lowerarm01' + m), X), D + 'Forearm')
    add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, JT[-1][3])
    if s == 'R':
        F = un(GR['along']); T = un(GR['axis'] - F * (GR['axis'] @ F)); N = np.cross(T, F); assert N @ GR['palm'] > .8, N @ GR['palm']; H = np.c_[-F, T, N]
        add(q + 'Hand', q + 'Forearm', j('wrist' + m), H, D + 'Hand'); add('Dagger', q + 'Hand', GR['centre'], np.c_[F, T, np.cross(F, T)])      # y along the blade, x towards the knuckles
    else:
        kn = (j('finger2-1' + m) + j('finger5-1' + m)) / 2; F = un(kn - j('wrist' + m)); side = un(j('finger2-1' + m) - j('finger5-1' + m)); T = un(side - F * (side @ F)); add(q + 'Hand', q + 'Forearm', j('wrist' + m), np.c_[-F, -T, np.cross(F, T)], D + 'Hand')
        for i in range(1, 6): p0, p1, p2 = j(f'finger{i}-1' + m), j(f'finger{i}-2' + m), J[f'finger{i}-3' + m][1]; add(f'{q}Finger{i}', q + 'Hand', p0, limb(p1 - p0, side)); add(f'{q}Finger{i}1', f'{q}Finger{i}', p1, limb(p2 - p1, side))
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X), D + 'Calf')
    fw = un((j('toe2-1' + m) - j('foot' + m)) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', (j('toe2-1' + m) * [1, 1, 0]) + [0, 0, .022], np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and o is not body}
def chain(pre, parent, pts):
    for i in range(len(pts) - 1): add(f'{pre}{i + 1}', parent if i == 0 else f'{pre}{i}', pts[i], bone(pts[i + 1] - pts[i], Y))
# skirt chains: on the bell, between the two skirts
CY = -.022; SA = -math.pi / 2 + (np.arange(NC) + .5) * 2 * math.pi / NC; SZ = np.array([.94, .73, .51, .29, .07]); U = SKH['U']; ua = np.arctan2(U[:, 1] - CY, U[:, 0]); ur = np.hypot(U[:, 0], U[:, 1] - CY); SP = np.zeros((NC, 5, 3))
for i, a in enumerate(SA):
    for k_, z in enumerate(SZ): m = (np.abs(np.angle(np.exp(1j * (ua - a)))) < .22) & (np.abs(U[:, 2] - z) < .02); r = ur[m].mean(); SP[i, k_] = [math.cos(a) * r, CY + math.sin(a) * r, z]
    o_ = np.array([math.cos(a), math.sin(a), 0])
    for k_ in range(4): add(f'Skirt{i:02d}_{k_ + 1}', 'B_Pelvis' if k_ == 0 else f'Skirt{i:02d}_{k_}', SP[i, k_], bone(SP[i, k_ + 1] - SP[i, k_], o_))
# hair chains: three down the back, one in each front lock
hv = np.array([v.co[:] for v in O['Hair_back'].data.vertices]); HZ = np.array([1.555, 1.44, 1.325, 1.20]); HX = np.array([.062, 0, -.062]); HC = []
def near(v, x, z): 
    for w in (.025, .04, .07, .12):
        m = (np.abs(v[:, 0] - x) < w) & (np.abs(v[:, 2] - z) < .035)
        if m.sum() > 2: return v[m].mean(0)
    m = np.abs(v[:, 2] - z) < .06; return v[m].mean(0)
for i, x in enumerate(HX):
    c = np.array([near(hv, x * f, z) for z, f in zip(HZ, (1, 1, .85, .5))]); c[:, 0] = x * np.array([1, 1, .85, .5]); c[:, 2] = HZ; HC.append(c); chain(f'HairB{i + 1}_', 'B_Head', c)
LC = {}
for s in 'LR': v = np.array([x.co[:] for x in O['Hair_lock.' + s].data.vertices]); z1 = v[:, 2].min(); LC[s] = np.array([[*v[np.abs(v[:, 2] - z) < .02].mean(0)[:2], z] for z in (1.575, (1.575 + z1) / 2, z1 + .004)]); chain(f'Hair{s}_', 'B_Head', LC[s])
sv = np.array([v.co[:] for v in O['Scab_mouth'].data.vertices]); st = np.array([v.co[:] for v in O['Scab_tip'].data.vertices]); s0 = sv[sv[:, 2] > np.percentile(sv[:, 2], 80)].mean(0); add('Scabbard', 'B_Pelvis', s0, bone(st.mean(0) - s0, X))
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); print('joints', NJ)
def to(g):
    s = g[-1] if g[-2:] in ('.L', '.R') else ''; b = g[:-2] if s else g
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b in ('spine04', 'spine03'): return 'B_Spine'
    if b in ('spine02', 'spine01', 'breast'): return 'B_Spine1'
    if b.startswith('neck'): return 'B_Neck'
    if b.startswith('finger') and s == 'L': return f'B_L_Finger{b[6]}' + ('1' if b[-1] in '23' else '')
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('finger', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p): return f'B_{s}_{t}' if s else None
    return 'B_Head' if g in J else None
gm = {g.index: to(g.name) for g in body.vertex_groups}; bw = np.zeros((len(body.data.vertices), NJ))
for v in body.data.vertices:
    for e in v.groups:
        if gm.get(e.group): bw[v.index, ix[gm[e.group]]] += e.weight
print('body verts without weights', (bw.sum(1) < 1e-6).sum()); bw /= np.maximum(bw.sum(1), 1e-9)[:, None]
bco = [v.co[:] for v in body.data.vertices]; bf = [p.vertices[:] for p in body.data.polygons]; BV = BVHTree.FromPolygons(bco, bf)
def sample(p): h, n, f, d = BV.find_nearest(Vector(p)); w = poly_3d_calc([Vector(bco[i]) for i in bf[f]], h); return np.array(w) @ bw[list(bf[f])]
def smooth(w, ed, it):
    n = np.bincount(ed.ravel(), minlength=len(w))[:, None]
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]]); np.add.at(a, ed[:, 1], w[ed[:, 0]]); w = .5 * w + .5 * a / np.maximum(n, 1)
    return w
def strip(w, i, u, ids, par, share=1.0):
    """Joint weights at u segments below the first joint of a chain."""
    q = min(max(u - .5, -1), len(ids) - 1); lo = math.floor(q); fr = q - lo
    for b, a_ in ((lo, 1 - fr), (lo + 1, fr)): w[i, ix[par] if b < 0 else ix[ids[min(b, len(ids) - 1)]]] += a_ * share
NH = []; V, Fc, part, mat_, W = [], [], [], [], []; pn = sorted(O); mats = sorted({m.name for o in O.values() for m in o.data.materials if m})
for pi, n in enumerate(pn):
    o = O[n]; me = o.data; v = np.array([x.co[:] for x in me.vertices]); ed = np.array(me.edge_keys); w = np.zeros((len(v), NJ)); base = n.split('.')[0].split('_')[0]; s = 'L' if n.endswith('.L') else 'R'; one = lambda b: w.__setitem__((slice(None), ix[b]), 1)
    if base == 'Eye' or n == 'Hair_fringe': one('B_Head')
    elif base in ('Belt', 'Buckle'): one('B_Pelvis')
    elif base in ('Scabbard', 'Scab'): one('B_Pelvis' if n == 'Scab_loop' else 'Scabbard')
    elif n.startswith('Hair_lock'):
        c = LC[s]
        for i, x in enumerate(v): strip(w, i, np.interp(-x[2], -c[:, 2], [0, 1, 2]) if x[2] < c[0, 2] else (c[0, 2] - x[2]) / .05, [f'Hair{s}_1', f'Hair{s}_2'], 'B_Head')
    elif n == 'Hair_back':
        for i, x in enumerate(v):
            u = np.interp(-x[2], -HZ, np.arange(4)) if x[2] < HZ[0] else (HZ[0] - x[2]) / .15; g = np.interp(-x[0], -HX * np.interp(x[2], HZ[::-1], [.5, .85, 1, 1]), [0, 1, 2]); g0 = min(int(g), 1); f = float(ss(0, 1, g - g0))
            for c, sh in ((g0, 1 - f), (g0 + 1, f)): strip(w, i, u, [f'HairB{c + 1}_{k_ + 1}' for k_ in range(3)], 'B_Head', sh)
        nk = np.array([sample(p) for p in v]); hd = ss(1.60, 1.645, v[:, 2]); nk *= 1 - hd[:, None]; nk[:, ix['B_Head']] += hd; dist = np.array([BV.find_nearest(Vector(p))[3] for p in v]); k_ = .97 * ss(1.67, 1.60, v[:, 2]) * ss(1.36, 1.44, v[:, 2]) * ss(.080, .042, dist)      # beside the neck it goes with the skin it lies on, so the edge cannot sink into it
        w = smooth(w * (1 - k_[:, None]) + nk * k_[:, None], ed, 4)
    elif base in ('Overskirt', 'Underskirt'):
        a = np.arctan2(v[:, 1] - CY, v[:, 0]); g = ((a - SA[0]) / (2 * math.pi / NC)) % NC
        if base == 'Overskirt':                            # the two edges of the split never share a chain
            fr = np.abs(np.angle(np.exp(1j * (a + math.pi / 2)))) < math.pi / NC; g[fr] = np.where(np.angle(np.exp(1j * (a[fr] + math.pi / 2))) >= 0, 0, NC - 1)
        for i, x in enumerate(v):
            u = np.interp(-x[2], -SZ, np.arange(5)); g0 = int(g[i]) % NC; f = float(g[i] - int(g[i])); top = 1 - float(ss(1.0, .86, x[2])); w[i, ix['B_Pelvis']] += top
            for c, sh in ((g0, 1 - f), ((g0 + 1) % NC, f)):
                q = min(max(u - .5, 0), 3); lo = int(q); fr_ = q - lo
                for b_, a_ in ((lo, 1 - fr_), (min(lo + 1, 3), fr_)): w[i, ix[f'Skirt{c:02d}_{b_ + 1}']] += a_ * sh * (1 - top)
            if n == 'Underskirt_disc': k_ = float(i == len(v) - 1); w[i] *= 1 - k_; w[i, ix['B_L_Calf']] += k_ / 2; w[i, ix['B_R_Calf']] += k_ / 2
    else:
        w = np.array([sample(p) for p in v])
        if base == 'Skin': hd = np.maximum(ss(1.545, 1.572, v[:, 2]) * ss(-.070, -.095, v[:, 1]), ss(1.60, 1.645, v[:, 2])); w = smooth(w, ed, 3); w = w * (1 - hd[:, None]); w[:, ix['B_Head']] += hd; k_ = ss(1.350, 1.315, v[:, 2]) * ss(.170, .145, np.abs(v[:, 0])); h1 = ss(1.115, 1.20, v[:, 2]); h2 = ss(1.19, 1.31, v[:, 2]); w *= 1 - k_[:, None]; w[:, ix['B_Pelvis']] += k_ * (1 - h1); w[:, ix['B_Spine']] += k_ * h1 * (1 - h2); w[:, ix['B_Spine1']] += k_ * h1 * h2      # under the bodice it moves as the bodice does
        if base in ('Bodice', 'Chemise', 'Welt', 'Lace', 'Eyelet'):        # stiff cloth: pelvis, spine and chest by height only
            w[:] = 0; h1 = ss(1.115, 1.20, v[:, 2]); h2 = ss(1.19, 1.31, v[:, 2]); w[:, ix['B_Pelvis']] = 1 - h1; w[:, ix['B_Spine']] = h1 * (1 - h2); w[:, ix['B_Spine1']] = h1 * h2
        if base == 'Strap': k_ = ss(1.405, 1.46, v[:, 2])[:, None]; w = w * k_; w[:, ix['B_Spine1']] += 1 - k_[:, 0]      # the ends stay on the bodice
        if base == 'Slide': c_ = .45 * ss(1.40, 1.45, v[:, 2]); w[:] = 0; w[:, ix['B_Spine1']] = 1 - c_; w[:, ix[f'B_{s}_Clavicle']] = c_
        if base in ('Sleeve', 'Armband', 'Flounce'):       # by the arm's own axis
            a, e, h = j('upperarm01.' + s), j('lowerarm01.' + s), j('wrist.' + s); L1, L2 = np.linalg.norm(e - a), np.linalg.norm(h - e); d1, d2 = (e - a) / L1, (h - e) / L2; d = np.where((v - e) @ un(d1 + d2) < 0, (v - a) @ d1, L1 + (v - e) @ d2); f = ss(L1 - .055, L1 + .05, d); w = smooth(w, ed, 8 if base in ('Sleeve', 'Armband') else 0); t = ss(.02, .075, d); keep = [ix[x] for x in (f'B_{s}_Clavicle', f'B_{s}_UpperArm', 'B_Spine1')]; b_ = np.zeros_like(w); b_[:, keep] = w[:, keep]; b_ /= np.maximum(b_.sum(1), 1e-9)[:, None]
            w = b_ * (1 - t[:, None]); w[:, ix[f'B_{s}_UpperArm']] += t * (1 - f); w[:, ix[f'B_{s}_Forearm']] += t * f
        if base == 'Shoe': w[:] = 0; fw = un((j('toe2-1.' + s) - j('foot.' + s)) * [1, 1, 0]); y = (v - j('foot.' + s)) @ fw; t = ss(.075, .115, y); w[:, ix[f'B_{s}_Foot']] = 1 - t; w[:, ix[f'B_{s}_Toe0']] = t
        if base == 'Leg': f = ss(j('foot.L')[2] + .05, j('foot.L')[2] - .01, v[:, 2]); w[:] = 0; w[:, ix[f'B_{s}_Calf']] = 1 - f; w[:, ix[f'B_{s}_Foot']] = f
    for t in 'LR':                                         # roll is spread along the upper arm and the forearm
        for b, a_, c_, lo, hi, inv in (('UpperArm', 'upperarm01', 'lowerarm01', .05, .75, True), ('Forearm', 'lowerarm01', 'wrist', .15, .85, False)):
            p0, p1 = j(f'{a_}.{t}'), j(f'{c_}.{t}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(lo, hi, u) if inv else ss(lo, hi, u); x = w[:, ix[f'B_{t}_{b}']].copy(); w[:, ix[f'B_{t}_{b}']] = x * (1 - k); w[:, ix[f'B_{t}_{b}Twist']] += x * k
    top = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, top, 0, 1); w[w < .01] = 0; w /= w.sum(1)[:, None]
    NH += [q.vector[:] for q in me.attributes['nh'].data] if 'nh' in me.attributes else [(0, 0, 0)] * len(v)
    base_i = len(V); V += v.tolist(); W += w.tolist(); part += [pi] * len(v)
    for p in me.polygons: Fc.append([base_i + x for x in p.vertices]); mat_.append(mats.index(me.materials[p.material_index].name))
V, W, part = np.array(V), np.array(W), np.array(part); Fc = np.array(Fc)
me = bpy.data.meshes.new('Woman'); me.from_pydata(V.tolist(), [], Fc.tolist()); o = bpy.data.objects.new('Woman', me)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
sc.collection.objects.link(o)
for m in mats: me.materials.append(bpy.data.materials[m])
me.polygons.foreach_set('material_index', mat_); me.polygons.foreach_set('use_smooth', [True] * len(Fc)); at = me.attributes.new('part', 'INT', 'POINT'); at.data.foreach_set('value', part)
for i, n in enumerate(names):
    g = o.vertex_groups.new(name=n)
    for k in np.nonzero(W[:, i])[0]: g.add([int(k)], float(W[k, i]), 'REPLACE')
np.savez_compressed(P / 'work/rig.npz', nh=np.array(NH), v=V, f=Fc, w=W, part=part, parts=np.array(pn), mat=np.array(mat_), mats=np.array(mats), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), donor=np.array([x[4] or '' for x in JT]), skirt=SP, skirt_a=SA)
print('RIG', len(V), 'verts', len(Fc), 'tris; influences', np.bincount((W > 0).sum(1)).tolist()); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/rigged.blend'))
