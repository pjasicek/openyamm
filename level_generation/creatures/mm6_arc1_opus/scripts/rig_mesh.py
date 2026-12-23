"""Step 2c: one mesh with skin weights on our skeleton (B_ names, twist joints, three joints per finger on both hands, two hair joints, the bow with
its string joints, the arrow, the release socket). Weights come from the MakeHuman body under the clothes; rigid parts get their own.
Writes work/rigged.blend and work/rig.npz."""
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
X, Y, Z = np.eye(3)
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]        # x back along the bone, y the hinge
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
import sys; sys.path.insert(0, str(P / 'scripts')); from warp import warp; J0 = J; J = {k: (warp(x), warp(y)) for k, (x, y) in J.items()}      # joints in her final proportions; the weights below are taken in the plain build
j = lambda n: J[n][0]; JT = []                             # name, parent, position, axes
def add(n, p, pos, R): JT.append((n, p, np.asarray(pos, float), R))
up = np.c_[-Z, X, -Y]
add('B_Pelvis', None, j('spine05'), up); add('B_Spine', 'B_Pelvis', j('spine04') * [1, .7, 1], up); add('B_Spine1', 'B_Spine', j('spine02') * [1, .9, 1], up)
add('B_Neck', 'B_Spine1', j('neck01'), bone(j('head') - j('neck01'), -Y)); add('B_Head', 'B_Neck', j('head'), up)
for s, k in (('L', 1), ('R', -1)): add(f'Hair_{s}', 'B_Head', warp([k * .098, -.045, 1.590]), up)
GR = {}
for s, k in (('L', 1), ('R', -1)):
    m = '.' + s; q = f'B_{s}_'
    add(q + 'Clavicle', 'B_Spine1', j('clavicle' + m), bone(j('upperarm01' + m) - j('clavicle' + m), Y)); add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), limb(j('lowerarm01' + m) - j('upperarm01' + m), X)); add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), JT[-1][3])
    add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), limb(j('wrist' + m) - j('lowerarm01' + m), X)); add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, JT[-1][3])
    w = j('wrist' + m); F = un(j('finger3-1' + m) - w); A = j('finger2-1' + m) - j('finger5-1' + m); A = un(A - F * (A @ F)); N = np.cross(F, A) * k; add(q + 'Hand', q + 'Forearm', w, np.c_[-F, A, np.cross(-F, A)]); GR[s] = (w, F, A, N)      # F along the hand, A towards the thumb, N out of the palm
    for f in range(1, 6):
        J3 = [j(f'finger{f}-{i}{m}') for i in (1, 2, 3)]; tip = J[f'finger{f}-3{m}'][1]; par = q + 'Hand'
        for i in range(3):
            d = (J3[i + 1] if i < 2 else tip) - J3[i]; h = np.cross(un(d), N) if f > 1 else np.cross(un(d), un(N * .55 - A * .6 + F * .1)); n = f'{q}Finger{f - 1}{i if i else ""}'; add(n, par, J3[i], limb(d, h)); par = n          # +angle about y closes the finger
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X)); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X))
    fw = un((j('toe2-1' + m) - j('foot' + m)) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw]); add(q + 'Toe0', q + 'Foot', (j('toe2-1' + m) * [1, 1, 0]) + [0, 0, .020], np.c_[-fw, np.cross(fw, Z), Z])
# the bow in her left fist: z up the limb towards the thumb, y towards the string and the wrist
w, F, A, N = GR['L']; GP = json.loads((P / 'scripts/grip.json').read_text()); FAN = np.c_[F, A, N]; BR = np.c_[tuple(FAN @ np.array(x) for x in GP['axes'])]; bow0 = w + FAN @ np.array(GP['origin'])      # solved by grip.py
add('Bow', 'B_L_Hand', bow0, BR); NZ = .074; tip, bot, nock = [0, .187, .545], [0, .187, -.545], [0, .187, NZ]
for n, q in (('BowTop', tip), ('BowBottom', bot), ('BowNock', nock)): add(n, 'Bow', bow0 + BR @ q, BR)
add('Arrow', 'B_Pelvis', bow0 + BR @ [.0155, -.1, NZ], np.c_[BR[:, 0], BR[:, 2], -BR[:, 1]]); add('Socket_Arrow_Release', 'B_Pelvis', bow0 + BR @ [.0155, -.1, NZ], np.c_[BR[:, 0], BR[:, 2], -BR[:, 1]])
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
bco = [v.co[:] for v in body.data.vertices]; bf = [p.vertices[:] for p in body.data.polygons]; BV = BVHTree.FromPolygons(bco, bf)
def sample(p): h, n, f, d = BV.find_nearest(Vector(p)); w = poly_3d_calc([Vector(bco[i]) for i in bf[f]], h); return np.array(w) @ bw[list(bf[f])]
def smooth(w, ed, it):
    n = np.bincount(ed.ravel(), minlength=len(w))[:, None]
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]]); np.add.at(a, ed[:, 1], w[ed[:, 0]]); w = .5 * w + .5 * a / np.maximum(n, 1)
    return w
def move(w, a, b, k=1.0):                                  # weight of joint a goes to b
    x = w[:, ix[a]] * k; w[:, ix[a]] -= x; w[:, ix[b]] += x
# the string: a thin tube with a knee at the nock, in the body mesh so that every level has it
ring = np.array([[math.cos(a), math.sin(a)] for a in (0, 2.094, 4.189)]) * .0016; sv = [bow0 + BR @ [x, .187 + y, z] for z in (-.545, NZ, .545) for x, y in ring]; sf = [(r * 3 + i, r * 3 + (i + 1) % 3, r * 3 + 3 + (i + 1) % 3, r * 3 + 3 + i) for r in range(2) for i in range(3)]
me = bpy.data.meshes.new('String'); me.from_pydata([tuple(q) for q in sv], [], sf); me.materials.append(bpy.data.materials['trim']); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); sc.collection.objects.link(bpy.data.objects.new('String', me))
JF, J = J, J0; O = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and o is not body}; V, Fc, part, mat_, W = [], [], [], [], []; pn = sorted(O); mats = sorted({m.name for o in O.values() for m in o.data.materials if m}); BW = None
CAPF = .6                                                  # the front of the right leather cap goes this much more with the arm, else the sleeve comes through it at the draw
order = sorted(pn, key=lambda n: (n != 'Bodice', n.startswith('Cap'), n.startswith('Choker'))); res = {}; CLOTH = {}; GZ = np.load(P / 'work/gusset.npz'); GZ = {k: GZ[k] for k in 'vb'}; SOLVED = np.load(P / 'work/cloth_m.npz') if (P / 'work/cloth_m.npz').exists() else None
for n in order:
    o = O[n]; me = o.data; v = np.array([x.co[:] for x in me.vertices]); ed = np.array(me.edge_keys); w = np.zeros((len(v), NJ)); base = n.split('.')[0].split('_')[0]; s = 'L' if '.L' in n else 'R'; one = lambda b: w.__setitem__((slice(None), ix[b]), 1)
    if base == 'Eye': one('B_Head')
    elif base == 'Hair':
        r = ss(1.585, 1.475, v[:, 2])
        for t, k in (('L', 1), ('R', -1)): w[:, ix[f'Hair_{t}']] = r * ss(.030, .085, v[:, 0] * k) * .9
        w[:, ix['B_Head']] = 1 - w.sum(1)
    elif base in ('Quiver', 'Shaft', 'Nock', 'Vane'): one('B_Spine1')
    elif base == 'String':
        for i, b in enumerate(('BowBottom', 'BowNock', 'BowTop')): w[i * 3:i * 3 + 3, ix[b]] = 1
    elif base in ('Strap', 'Buckle', 'Trim'):
        bv, bwt = BW
        for i, p in enumerate(v): d = np.linalg.norm(bv - p, axis=1); q = np.argsort(d)[:6]; k = 1 / (d[q] + .004); w[i] = bwt[q[0]] if d[q[0]] < 1e-4 else (k[:, None] * bwt[q]).sum(0) / k.sum()
        if base == 'Buckle': w[:] = w.mean(0)
        elif base == 'Strap': w = smooth(w, ed, 3)
    else:
        w = np.array([sample(p) for p in v])
        if base == 'Skin': hd = np.maximum(ss(1.485, 1.520, v[:, 2]) * ss(-.050, -.085, v[:, 1]), ss(1.545, 1.60, v[:, 2])); w = smooth(w, ed, 3); w = w * (1 - hd[:, None]); w[:, ix['B_Head']] += hd
        if base == 'Choker':                              # the choker takes the weights of the neck under it, height by height and side by side, so that the neck cannot come through
            sv, swt = res['Skin']
            for i, p in enumerate(v): d = np.linalg.norm(sv - p, axis=1); q = np.argsort(d)[:5]; k = 1 / (d[q] + .003); w[i] = (k[:, None] * swt[q]).sum(0) / k.sum()
        if base in ('Bodice', 'Trousers'):
            for t in 'LR':
                for q in [x for x in names if x.startswith(f'B_{t}_') and ('Arm' in x or 'Forearm' in x or 'Hand' in x or 'Finger' in x)]: move(w, q, f'B_{t}_Clavicle')
        if base == 'Bodice':
            move(w, 'B_Neck', 'B_Spine1'); move(w, 'B_Head', 'B_Spine1')
            for t in 'LR': move(w, f'B_{t}_Thigh', 'B_Pelvis'); move(w, f'B_{t}_Clavicle', 'B_Spine1', .35)
            w = smooth(w, ed, 6); BW = (v, w.copy())
        if base == 'Trousers': w = smooth(w, ed, 8); h = ss(.90, .97, v[:, 2]); w = w * (1 - h[:, None]); w[:, ix['B_Pelvis']] += h
        if base in ('Sleeve', 'Frill', 'Cap', 'Shirt'):
            for q in ('B_Spine1', 'B_Neck', 'B_Spine', 'B_Head'): move(w, q, f'B_{s}_Clavicle')
            for q in [x for x in names if x.startswith(f'B_{s}_Finger')] + [f'B_{s}_Forearm', f'B_{s}_Hand']: move(w, q, f'B_{s}_UpperArm')
            p0, p1 = j(f'upperarm01.{s}'), j(f'lowerarm01.{s}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); w[:] = 0; a_ = ss(-.22, .30, u); w[:, ix[f'B_{s}_UpperArm']] = a_; w[:, ix[f'B_{s}_Clavicle']] = 1 - a_
            if base != 'Frill':                             # from the bodice's movement at the armhole to the sleeve's (share m of the arm: by length of cloth, or as cloth.py solved it); the leather cap moves with the cloth under it
                bv, bwt = BW; wb = np.zeros_like(w); m = np.ones(len(v)); wa = w.copy()
                for i, p in enumerate(v): d = np.linalg.norm(bv - p, axis=1); q_ = np.argsort(d)[:6]; k_ = 1 / (d[q_] + .004); wb[i] = (k_[:, None] * bwt[q_]).sum(0) / k_.sum()
                if base == 'Cap': cv, cm = (np.concatenate([CLOTH[f'{x}.{s}'][i_] for x in ('Shirt', 'Sleeve')]) for i_ in (0, 1)); e_ = np.linalg.norm(cv[None] - v[:, None], axis=2); g_ = np.exp(-((e_ - e_.min(1)[:, None]) / .010) ** 2); m = (g_ * cm).sum(1) / g_.sum(1); m = np.clip(m + CAPF * ss(-.045, -.085, v[:, 1]) * (s == 'R'), 0, 1)
                else:
                    e_ = np.array([np.linalg.norm(GZ['v'] - p, axis=1) for p in v]); m = np.where(e_.min(1) < .003, GZ['b'][e_.argmin(1)], 1.)
                if SOLVED is not None and n in SOLVED and len(SOLVED[n]) == len(v): m = SOLVED[n].astype(float)
                CLOTH[n] = (v, m, wa, wb, np.array(o.data.edge_keys))
                w = wa * m[:, None] + wb * (1 - m[:, None])
        if base == 'Boot':
            other = 'R' if s == 'L' else 'L'; [move(w, f'B_{other}_{q}', f'B_{s}_{q}') for q in ('Thigh', 'Calf', 'Foot', 'Toe0')]; move(w, 'B_Pelvis', f'B_{s}_Thigh'); w = smooth(w, ed, 4)
            ank = j('foot.' + s); fw = un((j('toe2-1.' + s) - ank) * [1, 1, 0]); f = ss(.150, .090, v[:, 2]); u = (v - ank) @ fw; t0 = (j('toe2-1.' + s) - ank) @ fw; t = ss(t0 - .014, t0 + .022, u) * ss(.10, .08, v[:, 2]) * f; w = w * (1 - f[:, None]); w[:, ix[f'B_{s}_Foot']] += f - t; w[:, ix[f'B_{s}_Toe0']] += t
    for t in 'LR':                                         # roll is spread along the upper arm and the forearm
        for b, a_, c_, lo, hi, inv in (('UpperArm', 'upperarm01', 'lowerarm01', .05, .75, True), ('Forearm', 'lowerarm01', 'wrist', .15, .85, False)):
            p0, p1 = j(f'{a_}.{t}'), j(f'{c_}.{t}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(lo, hi, u) if inv else ss(lo, hi, u); x = w[:, ix[f'B_{t}_{b}']].copy(); w[:, ix[f'B_{t}_{b}']] = x * (1 - k); w[:, ix[f'B_{t}_{b}Twist']] += x * k
    top = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, top, 0, 1); w[w < .01] = 0; w /= w.sum(1)[:, None]; res[n] = (v, w)
def detailed_normals(n, v, me):
    """Shading normals of the skin come from the detailed surface, so that the thinned triangles leave no creases; turned with the warp."""
    own = np.array([x.normal[:] for x in me.vertices])
    if n.split('.')[0] in ('Skin', 'Arm'):
        with bpy.data.libraries.load(str(P / 'work/high.blend')) as (a, b): b.objects = [n]
        h = b.objects[0].data; hv = np.array([x.co[:] for x in h.vertices]); hn = np.array([x.normal[:] for x in h.vertices]); t = BVHTree.FromPolygons(hv.tolist(), [p.vertices[:] for p in h.polygons])
        for i, q in enumerate(v):
            r = t.find_nearest(Vector(q)); k = list(h.polygons[r[2]].vertices); u = 1 / (np.linalg.norm(hv[k] - np.array(r[0]), axis=1) + 1e-6); m = un(u @ hn[k])
            lip = np.linalg.norm((q - LIP) / [.034, .03, .016]) < 1
            if m @ own[i] > (.9 if lip else .55) and r[3] < .004: own[i] = m
        if n == 'Skin':                                     # the seam round the lids: its slivers point anywhere, so the detailed surface is averaged over 3.5 mm there, 5 mm at the corners; the lids keep their own
            L_ = json.loads((P / 'work/lids.json').read_text()); k_ = 0
            for s in 'LR':
                rim = np.array([x for r in ('17', '18', '19') for x in L_[s][r]]); mid = np.array(L_[s]['18']).mean(0); r18 = np.array(L_[s]['18']); co = r18[[r18[:, 0].argmin(), r18[:, 0].argmax()]]; r17 = np.array(L_[s]['17'])
                for i, q in enumerate(v):
                    if np.linalg.norm((q - mid) / [.032, .03, .024]) > 1 or np.linalg.norm(r17 - q, axis=1).min() < .0004: continue
                    cn = np.linalg.norm(co - q, axis=1).min() < .0035
                    if not cn and np.linalg.norm(rim - q, axis=1).min() < .0012: continue
                    d = np.linalg.norm(hv - q, axis=1); w = np.maximum(1 - d / (.005 if cn else .0035), 0) * (hn[:, 1] < -.1)
                    if w.sum() > 0: own[i] = un(w @ hn); k_ += 1
            print('seam normals round the eyes', k_)
        bpy.data.objects.remove(b.objects[0])
    if n == 'String': return own
    e = 1e-4; JJ = np.stack([(warp(v + d) - warp(v - d)) / (2 * e) for d in np.eye(3) * e], 2); q = np.einsum('nji,nj->ni', np.linalg.inv(JJ), own); return q / np.linalg.norm(q, axis=1)[:, None]
NRM = []; LIP = np.array([0, -.145, J['eye.L'][0][2] - .070])
for pi, n in enumerate(pn):
    v, w = res[n]; NRM += detailed_normals(n, v, O[n].data).tolist(); v = v if n == 'String' else warp(v); me = O[n].data; b0 = len(V); V += v.tolist(); W += w.tolist(); part += [pi] * len(v)
    for p in me.polygons: Fc.append([b0 + x for x in p.vertices]); mat_.append(mats.index(me.materials[p.material_index].name))
kd_ = __import__('mathutils').kdtree.KDTree(len(V)); [kd_.insert(q, i) for i, q in enumerate(V)]; kd_.balance(); sl_ = {i for i, n in enumerate(pn) if n.startswith(('Shirt', 'Sleeve'))}; wd = 0
for i, q in enumerate(V):                                  # gusset and sleeve share a ring: one normal there
    if part[i] in sl_:
        g_ = [x[1] for x in kd_.find_range(q, 2e-5) if part[x[1]] in sl_]
        if len(g_) > 1: m = un(np.sum([NRM[x] for x in g_], axis=0)).tolist(); wd += 1; [NRM.__setitem__(x, m) for x in g_]; [W.__setitem__(x, W[g_[0]]) for x in g_]
print('welded', wd)
V, W, part, Fc = np.array(V), np.array(W), np.array(part), np.array(Fc); me = bpy.data.meshes.new('Archer'); me.from_pydata(V.tolist(), [], Fc.tolist()); o = bpy.data.objects.new('Archer', me)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
sc.collection.objects.link(o)
for m in mats: me.materials.append(bpy.data.materials[m])
me.polygons.foreach_set('material_index', mat_); me.polygons.foreach_set('use_smooth', [True] * len(Fc)); at = me.attributes.new('part', 'INT', 'POINT'); at.data.foreach_set('value', part); me.normals_split_custom_set_from_vertices(NRM)
for i, n in enumerate(names):
    g = o.vertex_groups.new(name=n)
    for k in np.nonzero(W[:, i])[0]: g.add([int(k)], float(W[k, i]), 'REPLACE')
tips = {s: np.array([JF[f'finger{f}-3.{s}'][1] for f in range(1, 6)]) for s in 'LR'}
np.savez_compressed(P / 'work/cloth.npz', **{f'{k}|{x}': c[i] for k, c in CLOTH.items() for i, x in enumerate(('v', 'm', 'wa', 'wb', 'e'))})
np.savez_compressed(P / 'work/rig.npz', v=V, n=np.array(NRM), f=Fc, w=W, part=part, parts=np.array(pn), mat=np.array(mat_), mats=np.array(mats), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), handL=np.array(GR['L']), handR=np.array(GR['R']), tipsL=tips['L'], tipsR=tips['R'], nockz=NZ)
print('RIG', len(V), 'verts', len(Fc), 'tris; influences', np.bincount((W > 0).sum(1)).tolist()); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/rigged.blend'))
