"""Step 2c: one mesh with skin weights on the donor's skeleton layout (3ds Biped axes) plus finger joints and hanging chains for the vest's
skirt and the cord's ends. Body weights come from the MakeHuman body. Writes work/rigged.blend and work/rig.npz."""
OPEN = 'low.blend'; exec(open(__file__.replace('rig_mesh.py', 'helpers.py')).read())
from mathutils.interpolate import poly_3d_calc
with bpy.data.libraries.load(str(P / 'work/body.blend')) as (a, b): b.objects = ['Body']
body = b.objects[0]; un = lambda v: np.asarray(v, float) / np.linalg.norm(v); X, Y, Z = np.eye(3); j = lambda n: J[n][0]
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
JT = []
def add(n, p, pos, R, d=None): JT.append((n, p, np.asarray(pos, float), R, d))
up = np.c_[-Z, X, -Y]
add('B_Pelvis', None, j('spine05'), up, 'Bip01 Spine'); add('B_Spine', 'B_Pelvis', j('spine04') * [1, .6, 1], up, 'Bip01 Spine1'); add('B_Spine1', 'B_Spine', j('spine03') * [1, .7, 1], up, 'Bip01 Spine2'); add('B_Spine2', 'B_Spine1', j('spine02') * [1, .8, 1], up, 'Bip01 Spine3')
add('B_Neck', 'B_Spine2', j('neck01'), bone(j('head') - j('neck01'), -Y), 'Bip01 Neck'); add('B_Head', 'B_Neck', j('head'), up, 'Bip01 Head'); HG = {}
for s, k in (('L', 1), ('R', -1)):
    m = '.' + s; q = f'B_{s}_'; D = f'Bip01 {s} '
    add(q + 'Clavicle', 'B_Spine2', j('clavicle' + m), bone((k * .95, 0, -.22), Y), D + 'Clavicle'); add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), limb(j('lowerarm01' + m) - j('upperarm01' + m), X), D + 'UpperArm'); add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), JT[-1][3]); add(q + 'Elbow', q + 'UpperArm', j('lowerarm01' + m), JT[-1][3])
    add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), limb(j('wrist' + m) - j('lowerarm01' + m), X), D + 'Forearm'); add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, JT[-1][3])
    K = {i: j(f'finger{i}-1{m}') for i in range(2, 6)}; F = un(np.mean(list(K.values()), axis=0) - j('wrist' + m)); T = K[2] - K[5]; T = un(T - F * (T @ F)); H = np.c_[-F, T * -k, np.cross(-F, T * -k)]; add(q + 'Hand', q + 'Forearm', j('wrist' + m), H, D + 'Hand')
    for i in range(1, 6):
        for z in (1, 2, 3):
            a, b_ = J[f'finger{i}-{z}{m}']; hg = T if i > 1 else un(np.cross(b_ - a, H[:, 2])); add(f'{q}Finger{i}{z}', q + 'Hand' if z == 1 else f'{q}Finger{i}{z - 1}', a, limb(b_ - a, hg))
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X), D + 'Calf')
    fw = un((j('toe2-1' + m) - j('foot' + m)) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', (j('toe2-1' + m) * [1, 1, 0]) + [0, 0, .022], np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and o is not body}; YC = -.005
vv = vco(O['Vest'].data); vt = np.degrees(np.arctan2(vv[:, 0], -(vv[:, 1] - YC))); vr = np.hypot(vv[:, 0], vv[:, 1] - YC); CZ = [1.045, .945, .835]; CT = {'VestF.L': 34, 'VestS.L': 92, 'VestB.L': 155, 'VestF.R': -34, 'VestS.R': -92, 'VestB.R': -155}
for n, t in CT.items():                                   # chains down the skirt of the vest, on the cloth
    pts = []
    for z in CZ: m = (np.abs((vt - t + 180) % 360 - 180) < 26) & (np.abs(vv[:, 2] - z) < .035); r = vr[m].mean() if m.any() else np.linalg.norm(pts[-1][:2] - [0, YC]) + .004; pts.append(np.array([math.sin(math.radians(t)) * r, YC - math.cos(math.radians(t)) * r, z]))
    out_ = np.array([math.sin(math.radians(t)), -math.cos(math.radians(t)), 0]); pre, s = n.split('.')
    for i in range(2): add(f'{pre}{i + 1}_{s}', 'B_Pelvis' if i == 0 else f'{pre}1_{s}', pts[i], bone(pts[i + 1] - pts[i], out_))
CP = {}
for s in 'LR':
    v = vco(O[f'End.{s}'].data); z = v[:, 2]; e = np.linspace(z.max(), z.min(), 3); pts = [v[np.abs(z - q) < .02].mean(0) for q in e]; CP[s] = pts
    for i in range(2): add(f'Cord{i + 1}_{s}', 'B_Pelvis' if i == 0 else f'Cord1_{s}', pts[i], bone(pts[i + 1] - pts[i], -Y))
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); print('joints', NJ)
def to(g):
    s = g[-1] if g[-2:] in ('.L', '.R') else ''; b = g[:-2] if s else g
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b == 'spine04': return 'B_Spine'
    if b == 'spine03': return 'B_Spine1'
    if b in ('spine02', 'spine01', 'breast'): return 'B_Spine2'
    if b.startswith('neck'): return 'B_Neck'
    if b.startswith('finger') and s: i, z = b[6:].split('-'); return f'B_{s}_Finger{i}{z}'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p): return f'B_{s}_{t}' if s else None
    return 'B_Head' if g in J else None
gm = {g.index: to(g.name) for g in body.vertex_groups}; bw = np.zeros((len(body.data.vertices), NJ))
for v in body.data.vertices:
    for e in v.groups:
        if gm.get(e.group): bw[v.index, ix[gm[e.group]]] += e.weight
print('body verts without weights', (bw.sum(1) < 1e-6).sum()); bw /= np.maximum(bw.sum(1), 1e-9)[:, None]
be = np.array(body.data.edge_keys); bn = np.bincount(be.ravel(), minlength=len(bw))[:, None]
def smooth(w, ed, it, keep=None):
    n = np.bincount(ed.ravel(), minlength=len(w))[:, None]
    for _ in range(it):
        a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]]); np.add.at(a, ed[:, 1], w[ed[:, 0]]); q = .5 * w + .5 * a / np.maximum(n, 1); w = q if keep is None else np.where(keep[:, None], w, q)
    return w
bco = vco(body.data); fing = bw[:, [i for i, n in enumerate(names) if 'Finger' in n]].sum(1) > .02; bw = smooth(bw, be, 3, fing)
ns = (bco[:, 2] > 1.38) & (bco[:, 2] < 1.545) & (np.abs(bco[:, 0]) < .165); bw = smooth(bw, be, 22, ~ns)                        # a raised collarbone must not dent the neck
for s_ in 'LR':
    k_ = (1 - ss(.055, .135, np.abs(bco[:, 0]))) * ss(1.36, 1.42, bco[:, 2]); c_ = ix[f'B_{s_}_Clavicle']; mv = bw[:, c_] * k_; bw[:, c_] -= mv; bw[:, ix['B_Spine2']] += mv      # near the neck the collarbone hardly moves
    a_, f_, h_ = ix[f'B_{s_}_UpperArm'], ix[f'B_{s_}_Forearm'], ix[f'B_{s_}_Elbow']; e_ = j('lowerarm01.' + s_); d1 = un(e_ - j('upperarm01.' + s_)); d2 = un(j('wrist.' + s_) - e_); q_ = bco - e_; n_ = (np.linalg.norm(q_, axis=1) < .15) & (bw[:, a_] + bw[:, f_] > .5); sm = bw[:, a_] + bw[:, f_]
    t_ = np.clip((q_ @ un(d1 + d2) + .080) / .160, 0, 1); t_ = t_ * t_ * (3 - 2 * t_); bw[n_, a_] = (sm * np.maximum(0, 1 - 2 * t_))[n_]; bw[n_, f_] = (sm * np.maximum(0, 2 * t_ - 1))[n_]; bw[n_, h_] = (sm * (1 - np.abs(2 * t_ - 1)))[n_]      # the elbow bends in two halves
bcl = [Vector(v) for v in bco]; bf = [p.vertices[:] for p in body.data.polygons]; BV = BVHTree.FromPolygons(bcl, bf)
def sample(p): h, n, f, d = BV.find_nearest(Vector(p)); w = poly_3d_calc([bcl[i] for i in bf[f]], h); return np.array(w) @ bw[list(bf[f])]
V, Fc, part, mat_, W, INN = [], [], [], [], [], []; pn = sorted(O); mats = sorted({m.name for o in O.values() for m in o.data.materials if m}); ank = j('foot.L')[2]; eZ = j('eye.L')[2]
for pi, n in enumerate(pn):
    me = O[n].data; v = vco(me); ed = np.array(me.edge_keys); w = np.zeros((len(v), NJ)); base = n.split('.')[0]; s = 'L' if '.L' in n else 'R'; one = lambda b: w.__setitem__((slice(None), ix[b]), 1)
    if base in ('Hair', 'Eye'): one('B_Head')
    elif base in ('Cord_1', 'Cord_2', 'Knot'): one('B_Pelvis')
    elif base == 'Loop': one('B_Pelvis')
    elif base == 'End':
        u = np.interp(-v[:, 2], [-q[2] for q in CP[s]], [0, 1, 2]) - .5
        for i, x in enumerate(np.clip(u, -.5, 1)):
            lo = math.floor(x); fr = x - lo
            for b, a_ in ((lo, 1 - fr), (lo + 1, fr)): w[i, ix['B_Pelvis'] if b < 0 else ix[f'Cord{min(b, 1) + 1}_{s}']] += a_
    elif base == 'Boot':
        if n.endswith('_cuff'): one(f'B_{s}_Calf')
        else: f = ss(ank + .070, ank + .020, v[:, 2]); t = ss(-.105, -.145, v[:, 1]) * f; w[:, ix[f'B_{s}_Calf']] = 1 - f; w[:, ix[f'B_{s}_Foot']] = f - t; w[:, ix[f'B_{s}_Toe0']] = t
    else:
        inn = np.zeros(len(v), int)
        w = np.array([sample(p) for p in v])
        if base == 'Skin':
            hd = np.maximum(ss(eZ - .125, eZ - .100, v[:, 2]) * ss(-.030, -.060, v[:, 1]), ss(eZ - .078, eZ - .040, v[:, 2])); w = w * (1 - hd[:, None]); w[:, ix['B_Head']] += hd      # face, jaw, ears turn as one piece
        if base == 'Vest':                                 # shoulders and chest with the body, the skirt on its chains
            for t in 'LR':
                w[:, ix['B_Spine2']] += w[:, ix[f'B_{t}_Forearm']]; w[:, ix[f'B_{t}_Forearm']] = 0; cap = ss(.185, .235, np.abs(v[:, 0])) * ss(1.34, 1.40, v[:, 2]) * (v[:, 0] * (1 if t == 'L' else -1) > 0); a_ = ix[f'B_{t}_UpperArm']; q_ = np.maximum(w[:, a_], .80 * cap); w *= ((1 - q_) / np.maximum(1 - w[:, a_], 1e-6))[:, None]; w[:, a_] = q_; w[:, ix['B_Pelvis']] += w[:, ix[f'B_{t}_Thigh']]; w[:, ix[f'B_{t}_Thigh']] = 0
            w[:, ix['B_Spine2']] += w[:, ix['B_Neck']] + w[:, ix['B_Head']]; w[:, ix['B_Neck']] = w[:, ix['B_Head']] = 0; w = smooth(w, ed, 6)
            t = np.degrees(np.arctan2(v[:, 0], -(v[:, 1] - YC))); cn = sorted(CT, key=CT.get); ca_ = np.array([CT[c] for c in cn]); ch = np.zeros((len(v), len(cn)))
            for c in range(len(cn)):
                a0, a1, a2 = ca_[c - 1] - (360 if c == 0 else 0), ca_[c], ca_[(c + 1) % len(cn)] + (360 if c == len(cn) - 1 else 0)
                for o_ in (-360, 0, 360): q = t + o_; ch[:, c] += np.where((q >= a0) & (q <= a1), (q - a0) / (a1 - a0), 0) + np.where((q > a1) & (q <= a2), (a2 - q) / (a2 - a1), 0)
            fi, bi = cn.index('VestF.L'), cn.index('VestF.R'); mid = np.abs(t) < 34      # the front is open: left flap left chain, right flap right chain
            ch[mid & (v[:, 0] > 0)] = np.eye(len(cn))[fi]; ch[mid & (v[:, 0] <= 0)] = np.eye(len(cn))[bi]; ch /= ch.sum(1)[:, None]
            h = ss(1.075, .985, v[:, 2]); q2 = ss(.985, .915, v[:, 2]); w = w * (1 - h[:, None])
            for c, nm in enumerate(cn): pre, s_ = nm.split('.'); w[:, ix[f'{pre}1_{s_}']] += h * ch[:, c] * (1 - q2); w[:, ix[f'{pre}2_{s_}']] += h * ch[:, c] * q2
        if base == 'Trousers': w = smooth(w, ed, 1); h = ss(.93, 1.02, v[:, 2]); w = w * (1 - h[:, None]); w[:, ix['B_Pelvis']] += h; [w.__setitem__((slice(None), ix[f'B_{t}_Calf']), w[:, ix[f'B_{t}_Calf']] + w[:, ix[f'B_{t}_Foot']]) or w.__setitem__((slice(None), ix[f'B_{t}_Foot']), 0) for t in 'LR']
    for t in 'LR':                                         # roll spread along the upper arm and the forearm
        for b, a_, c_, lo, hi, inv in (('UpperArm', 'upperarm01', 'lowerarm01', .05, .75, True), ('Forearm', 'lowerarm01', 'wrist', .10, .90, False)):
            p0, p1 = j(f'{a_}.{t}'), j(f'{c_}.{t}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(lo, hi, u) if inv else ss(lo, hi, u); x = w[:, ix[f'B_{t}_{b}']].copy(); w[:, ix[f'B_{t}_{b}']] = x * (1 - k); w[:, ix[f'B_{t}_{b}Twist']] += x * k
    at = me.attributes.get('inner'); INN += [a.value for a in at.data] if at else [0] * len(v)
    if at:                                                 # both sides of a sheet move together
        i_ = np.array([a.value for a in at.data]); src = np.nonzero(i_ == 0)[0]; w0 = w.copy()
        of_ = [tuple(p.vertices) for p in me.polygons if not i_[list(p.vertices)].any()]; bt_ = BVHTree.FromPolygons(v.tolist(), of_) if of_ else None
        for q in np.nonzero(i_)[0]:
            if base == 'Vest': h_ = bt_.find_nearest(Vector(v[q])); w[q] = np.array(poly_3d_calc([Vector(v[i]) for i in of_[h_[2]]], h_[0])) @ w0[list(of_[h_[2]])]; continue
            dd = np.linalg.norm(v[src] - v[q], axis=1); k_ = np.argsort(dd)[:6]; w[q] = w0[src[k_[0]]] if dd[k_[0]] < .0045 or base == 'Vest' else (w0[src[k_]] / dd[k_][:, None] ** 2).sum(0) / (1 / dd[k_] ** 2).sum()
    top = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, top, 0, 1); w[w < .012] = 0; z_ = w.sum(1) < 1e-6; w[z_, ix['B_Pelvis' if base in ('Vest', 'Trousers', 'End') else 'B_Head' if base == 'Skin' else 'B_Pelvis']] = 1; z_.any() and print('no weight:', n, int(z_.sum()), v[z_][:4].round(3).tolist()); w /= w.sum(1)[:, None]
    b0 = len(V); V += v.tolist(); W += w.tolist(); part += [pi] * len(v)
    for p in me.polygons: Fc.append([b0 + x for x in p.vertices]); mat_.append(mats.index(me.materials[p.material_index].name))
V, W, part, Fc = np.array(V), np.array(W), np.array(part), np.array(Fc); me = bpy.data.meshes.new('Peasant'); me.from_pydata(V.tolist(), [], Fc.tolist()); o = bpy.data.objects.new('Peasant', me)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
sc.collection.objects.link(o); [me.materials.append(bpy.data.materials[m]) for m in mats]; me.polygons.foreach_set('material_index', mat_); me.polygons.foreach_set('use_smooth', [True] * len(Fc)); at = me.attributes.new('part', 'INT', 'POINT'); at.data.foreach_set('value', part); at = me.attributes.new('inner', 'INT', 'POINT'); at.data.foreach_set('value', INN)
for i, n in enumerate(names):
    g = o.vertex_groups.new(name=n)
    for k in np.nonzero(W[:, i])[0]: g.add([int(k)], float(W[k, i]), 'REPLACE')
np.savez_compressed(P / 'work/rig.npz', v=V, f=Fc, w=W, part=part, inner=np.array(INN), parts=np.array(pn), mat=np.array(mat_), mats=np.array(mats), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), donor=np.array([x[4] or '' for x in JT]))
print('RIG', len(V), 'verts', len(Fc), 'tris; influences', np.bincount((W > 0).sum(1)).tolist(), 'det', np.round(np.linalg.det(np.array([x[3] for x in JT])), 2).min()); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/rigged.blend'))
