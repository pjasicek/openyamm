"""Step 3a: one mesh with skin weights on his own skeleton (B_* joints, all with identity axes in the bind pose = the pose of the masters).
Writes work/rigged.blend and work/rig.npz."""
exec(open(__file__.replace('rig.py', 'helpers.py')).read()); bpy.ops.wm.open_mainfile(filepath=str(P / 'work/low.blend')); O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; J = {k: np.array(v) for k, v in json.loads((P / 'work/body_joints.json').read_text()).items()}; DG = json.loads((P / 'work/digits.json').read_text())
from mathutils.interpolate import poly_3d_calc
Yp = lambda px: -.2 + (np.asarray(px, float) - 30) * 4.4e-4
Zp = lambda py: 1.615 - (np.asarray(py, float) - 290) * 4.4e-4
JT = []; add = lambda n, p, x: JT.append((n, p, np.array(x, float)))
add('B_Root', None, [0, 0, 0]); add('B_Pelvis', 'B_Root', J['spine05']); add('B_Spine', 'B_Pelvis', J['spine04'] + [0, 0, .03]); add('B_Spine1', 'B_Spine', J['spine02'] + [0, 0, .02]); add('B_Neck', 'B_Spine1', J['neck01']); add('B_Head', 'B_Neck', J['head']); CORN = np.array([0, float(Yp(500)), float(Zp(572))]); add('B_Jaw', 'B_Head', CORN)
sys.path.insert(0, str(Path(__file__).parent)); from hip import slim
fin = np.load(P / 'work/fin.npz'); mem = fin['mem']; r0, r1 = mem[:, 0].mean(0), mem[:, 20].mean(0); BELT = 1.028; PAN = [('SkirtF', 30), ('SkirtS', 90), ('SkirtB', 150)]; sk = verts(O['Skirt'])
for s, k in (('L', 1), ('R', -1)):
    M = np.array([k, 1, 1]); q = f'B_{s}_'; j = lambda n: J[f'{n}.{s}']
    add(f'B_{s}_Fin1', 'B_Head', r0 * M); add(f'B_{s}_Fin2', f'B_{s}_Fin1', r1 * M)
    add(q + 'Clavicle', 'B_Spine1', j('clavicle')); add(q + 'UpperArm', q + 'Clavicle', j('upperarm01')); add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01')); add(q + 'Forearm', q + 'UpperArm', j('lowerarm01')); add(q + 'ForearmTwist', q + 'Forearm', (j('lowerarm01') + j('wrist')) / 2); add(q + 'Hand', q + 'Forearm', j('wrist'))
    for f in ('Thumb', 'Finger1', 'Finger2', 'Finger3'): d = DG[f'{f}_{s}']; add(f'{q}{f}1', q + 'Hand', d[0] if f != 'Thumb' else d[0]); add(f'{q}{f}2', f'{q}{f}1', d[1])
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01')); add(q + 'Calf', q + 'Thigh', j('lowerleg01')); add(q + 'Foot', q + 'Calf', j('foot')); add(q + 'Toe0', q + 'Foot', np.mean([DG[f'Toe{i}_{s}'][0] for i in (1, 2, 3, 4)], 0))
    for n, a in PAN: d = np.array([math.sin(math.radians(a)) * k, -math.cos(math.radians(a))]); u = sk[(sk[:, 2] > BELT - .03) & ((sk[:, :2] - [0, .035]) @ d > .97 * np.linalg.norm(sk[:, :2] - [0, .035], axis=1))]; r = np.linalg.norm(u[:, :2] - [0, .035], axis=1).mean() if len(u) else .11; add(f'{n}_{s}', 'B_Pelvis', [d[0] * r, .035 + d[1] * r, BELT - .010])
ap = verts(O['Apron']); yz = lambda z: ap[np.abs(ap[:, 2] - z) < .03][:, 1].mean(); add('Apron1', 'B_Pelvis', [0, yz(1.0), 1.005]); add('Apron2', 'Apron1', [0, yz(.875), .875]); add('Apron3', 'Apron2', [0, yz(.745), .745])
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); pos = np.array([x[2] for x in JT])
with bpy.data.libraries.load(str(P / 'work/body.blend')) as (a, b): b.objects = ['Body']
body = b.objects[0]; gm = {g.index: g.name for g in body.vertex_groups}; bw = np.zeros((len(body.data.vertices), NJ)); un = set()
for v in body.data.vertices:
    for e in v.groups:
        n = 'B_' + gm[e.group]
        if n in ix: bw[v.index, ix[n]] += e.weight
        else: un.add(n)
print('groups without a joint', un); bco = [v.co[:] for v in body.data.vertices]; bf = [p.vertices[:] for p in body.data.polygons]; 
# holes: take the nearest weighted vertex
z = bw.sum(1) < 1e-6; kd = KDTree(int((~z).sum())); [kd.insert(bco[i], int(i)) for i in np.flatnonzero(~z)]; kd.balance()
for i in np.flatnonzero(z): bw[i] = bw[kd.find(bco[i])[1]]
bw /= bw.sum(1)[:, None]
def sampler(co, fa, w):
    t = BVHTree.FromPolygons(co, fa)
    def s(p): h, n, f, d = t.find_nearest(Vector(p)); q = poly_3d_calc([Vector(co[i]) for i in fa[f]], h); return np.array(q) @ w[list(fa[f])]
    return s
SB = sampler(bco, bf, bw)
def smooth(w, ed, it):
    n = np.bincount(ed.ravel(), minlength=len(w))[:, None]
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]]); np.add.at(a, ed[:, 1], w[ed[:, 0]]); w = .5 * w + .5 * a / np.maximum(n, 1)
    return w
def lim(w): t = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, t, 0, 1); w[w < .01] = 0; return w / w.sum(1)[:, None]
def seg_u(v, pts):                                         # nearest point on a polyline: distance, arc length from the start
    pts = np.array(pts); best = np.full(len(v), 9.); at = np.zeros(len(v)); L = 0
    for a, b in zip(pts[:-1], pts[1:]): d = b - a; l = np.linalg.norm(d); t = np.clip((v - a) @ d / l ** 2, 0, 1); q = np.linalg.norm(v - (a + t[:, None] * d), axis=1); m = q < best; best[m] = q[m]; at[m] = (L + t * l)[m]; L += l
    return best, at
def roll(w, v):
    for t in 'LR':
        for b, a_, c_, lo, hi, inv in (('UpperArm', 'upperarm01', 'lowerarm01', .05, .75, True), ('Forearm', 'lowerarm01', 'wrist', .15, .9, False)): p0, p1 = J[f'{a_}.{t}'], J[f'{c_}.{t}']; u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(lo, hi, u) if inv else ss(lo, hi, u); x = w[:, ix[f'B_{t}_{b}']].copy(); w[:, ix[f'B_{t}_{b}']] = x * (1 - k); w[:, ix[f'B_{t}_{b}Twist']] += x * k
    return w
def body_w(v, ed, it=2):
    w = np.array([SB(p) for p in v]); w = smooth(w, ed, it)
    for s, k in (('L', 1), ('R', -1)):
        side = v[:, 0] * k > 0; wr, el = J[f'wrist.{s}'], J[f'lowerarm01.{s}']; F = unit(wr - el); u = (v - wr) @ F; h = ss(-.018, .022, u) * side * (v[:, 2] < 1.0) * (np.abs(v[:, 0]) > .30); w *= (1 - h)[:, None]; w[:, ix[f'B_{s}_Hand']] += h
        for f in ('Thumb', 'Finger1', 'Finger2', 'Finger3'):
            d = DG[f'{f}_{s}']; dist, at = seg_u(v, d); others = np.min([seg_u(v, DG[f'{g}_{s}'])[0] for g in ('Thumb', 'Finger1', 'Finger2', 'Finger3') if g != f], 0); l1 = np.linalg.norm(np.array(d[1]) - d[0]); near = (dist < others) & (dist < .024) & side; a = ss(.004, .022, at) * near * h; b = ss(l1 - .009, l1 + .009, at) * a; hw = w[:, ix[f'B_{s}_Hand']].copy(); w[:, ix[f'B_{s}_Hand']] = hw * (1 - a); w[:, ix[f'B_{s}_{f}1']] += hw * (a - b); w[:, ix[f'B_{s}_{f}2']] += hw * b
        an = J[f'foot.{s}']; f = ss(an[2] + .055, an[2] - .035, v[:, 2]) * side; w *= (1 - f)[:, None]; toe = pos[ix[f'B_{s}_Toe0']]; fw = unit((toe - an) * [1, 1, 0]); t = ss(-.012, .016, (v - toe) @ fw) * f; w[:, ix[f'B_{s}_Foot']] += f - t; w[:, ix[f'B_{s}_Toe0']] += t
    return w
V, Fc, part, mat_, W = [], [], [], [], []; order = sorted(O, key=lambda n: (n != 'Tunic', n != 'Skirt', n)); WSK = None; mats = sorted({m.name for o in O.values() for m in o.data.materials if m}); ST = None
from numpy import interp
MM = np.array([[32, 590], [38, 597], [62, 601], [115, 598], [185, 590], [250, 581], [318, 572], [385, 565], [445, 563], [492, 568]]); my, mz = Yp(MM[:, 0]), Zp(MM[:, 1])
for pi, n in enumerate(order):
    o = O[n]; me = o.data; v = verts(o); ed = neigh(o); w = np.zeros((len(v), NJ)); b = n.split('.')[0].split('_')[0]; s = 'L' if n.endswith(('.L', '_L')) else 'R'; one = lambda x: w.__setitem__((slice(None), ix[x]), 1.)
    if n == 'Skin': w = roll(body_w(v, ed), v); v = slim(v)
    elif n == 'Tunic':
        w = np.array([SB(p) for p in v]); 
        for t in 'LR': w[:, ix['B_Pelvis']] += w[:, ix[f'B_{t}_Thigh']]; w[:, ix[f'B_{t}_Thigh']] = 0
        w = smooth(w, ed, 6); h = ss(BELT + .10, BELT + .03, v[:, 2]); w *= (1 - h)[:, None]; w[:, ix['B_Pelvis']] += h; w = roll(w, v); ST = sampler(v.tolist(), [tuple(p.vertices) for p in me.polygons], lim(w.copy()))
    elif b in ('Bind', 'Gorget', 'Plug'):
        w = np.array([ST(p) for p in v])
        if b == 'Gorget':                                  # each feather bends as one piece
            fid = np.empty(len(v), 'i4'); me.attributes['fid'].data.foreach_get('value', fid)
            for f in np.unique(fid): m = fid == f; u = ss(v[m][:, 2].max(), v[m][:, 2].min(), v[m][:, 2])[:, None]; tp, bt = w[m][np.argmax(v[m][:, 2])], w[m][np.argmin(v[m][:, 2])]; w[m] = tp * (1 - u) + bt * u
    elif b == 'Scarf': u = .55 * ss(1.385, 1.445, v[:, 2]); w[:, ix['B_Neck']] = u; w[:, ix['B_Spine1']] = 1 - u
    elif b == 'Belt': one('B_Pelvis')
    elif b == 'PlugSkirt':                                 # the cap hangs on the lining's top edge
        one('B_Pelvis'); vs = verts(O['Skirt']); rim_ = v[:, 2] > 0
        r_ = np.linalg.norm(v[:, :2] - [0, .035], axis=1); n_ = len(v) // 2
        for i in range(n_): w[i] = WSK[np.linalg.norm(vs - v[i], axis=1).argmin()]
    elif b in ('Rings', 'Ruff'): one(f'B_{s}_UpperArm')
    elif b in ('Cord', 'Fringe'): one(f'B_{s}_Calf')
    elif b == 'Claw': f = n.split('_')[1]; one(f'B_{s}_Toe0' if f.startswith('Toe') else f'B_{s}_{f}2')
    elif b in ('Fin', 'FinSpine', 'FinRib'):
        A, B = pos[ix[f'B_{s}_Fin1']], pos[ix[f'B_{s}_Fin2']]; u = (v - A) @ unit(B - A) / np.linalg.norm(B - A); h = ss(-.25, .15, u); t = ss(.65, 1.35, u); w[:, ix['B_Head']] = 1 - h; w[:, ix[f'B_{s}_Fin1']] = h - t * h; w[:, ix[f'B_{s}_Fin2']] = t * h
    elif b == 'Skirt':
        a = np.arctan2(v[:, 0], -(v[:, 1] - .035)); h = ss(BELT - .014, BELT - .055, v[:, 2]); aa = np.degrees(a); w[:, ix['B_Pelvis']] = 1 - h; q = {}
        for t, k in (('L', 1), ('R', -1)):
            for p_, c in PAN: d = np.abs((aa - c * k + 180) % 360 - 180); q[f'{p_}_{t}'] = np.maximum(0, 1 - d / 60)
        S = sum(q.values())
        for k_, x in q.items(): w[:, ix[k_]] = h * x / S
        WSK = lim(w.copy())
    elif b == 'Apron': h = ss(1.005, .955, v[:, 2]); t = ss(.91, .84, v[:, 2]); t3 = ss(.78, .71, v[:, 2]); w[:, ix['B_Pelvis']] = 1 - h; w[:, ix['Apron1']] = h - t; w[:, ix['Apron2']] = t - t3; w[:, ix['Apron3']] = t3
    elif b == 'Head':
        A, B = J['neck01'], J['head']; ax_ = unit(B - A); u = (v - A) @ ax_ / np.linalg.norm(B - A); h = ss(.45, 1.25, u + .35 * ss(.02, -.06, v[:, 1])); sp = ss(.25, -.25, u); w[:, ix['B_Head']] = h; w[:, ix['B_Neck']] = (1 - h) * (1 - sp); w[:, ix['B_Spine1']] = (1 - h) * sp; w = smooth(w, ed, 3)
        fz = np.zeros(len(v)); fn = np.zeros(len(v))
        for p in me.polygons:
            c = v[list(p.vertices)].mean(0)
            for i in p.vertices: fz[i] += c[2] - interp(c[1], my, mz); fn[i] += 1
        low = (fz / np.maximum(fn, 1) < 0) & (v[:, 2] < interp(v[:, 1], my, mz) + .0015); jw = low * ss(CORN[1] + .004, CORN[1] - .050, v[:, 1]) * ss(1.425, 1.462, v[:, 2] - .4 * np.minimum(0, v[:, 1] + .06)); w *= (1 - jw)[:, None]; w[:, ix['B_Jaw']] += jw; print('jaw verts', int((jw > .5).sum()))
    else: one('B_Head')
    w = lim(w); base = len(V); V += v.tolist(); W += w.tolist(); part += [pi] * len(v)
    for p in me.polygons: Fc.append([base + x for x in p.vertices]); mat_.append(mats.index(me.materials[p.material_index].name))
V, W, part, Fc = np.array(V), np.array(W), np.array(part), np.array(Fc); me = bpy.data.meshes.new('Lizardman'); me.from_pydata(V.tolist(), [], Fc.tolist()); o = bpy.data.objects.new('Lizardman', me)
for x in list(bpy.data.objects): bpy.data.objects.remove(x) if x is not o else None
bpy.context.scene.collection.objects.link(o); [me.materials.append(mat(m)) for m in mats]; me.polygons.foreach_set('material_index', mat_); me.polygons.foreach_set('use_smooth', [True] * len(Fc)); at = me.attributes.new('part', 'INT', 'POINT'); at.data.foreach_set('value', part)
for i, n in enumerate(names):
    g = o.vertex_groups.new(name=n)
    for k in np.nonzero(W[:, i])[0]: g.add([int(k)], float(W[k, i]), 'REPLACE')
np.savez_compressed(P / 'work/rig.npz', v=V, f=Fc, w=W, part=part, parts=np.array(order), mat=np.array(mat_), mats=np.array(mats), pal=np.array([COL[m] for m in mats]), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=pos)
print('RIG', NJ, 'joints', len(V), 'verts', len(Fc), 'tris; influences', np.bincount((W > 0).sum(1)).tolist(), 'unused joints', [n for i, n in enumerate(names) if W[:, i].sum() == 0]); save('rigged')
