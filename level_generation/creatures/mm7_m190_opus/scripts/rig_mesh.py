"""Step 2c: one mesh with skin weights on our skeleton (75 joints, the donor's axis conventions). Weights come from the MakeHuman body under the
clothes; plates, beard, plaits, hair and skirt get their own. Writes work/rigged.blend and work/rig.npz."""
import bpy, json, math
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
up = np.c_[-Z, X, -Y]; PC = np.array([.217, .012, .940]); PRAD = np.array([.114, .126, .102]); PAXS = np.array([.42, 0, .907]) / math.hypot(.42, .907)
add('B_Pelvis', None, (0, .005, .641), up, 'Bip01 Spine'); add('B_Spine', 'B_Pelvis', (0, .008, .735), up); add('B_Spine1', 'B_Spine', (0, .015, .825), up, 'Bip01 Spine1')
add('B_Neck', 'B_Spine1', j('neck01'), up, 'Bip01 Neck'); add('B_Head', 'B_Neck', j('head'), up, 'Bip01 Head')
for s, k in (('L', 1), ('R', -1)):
    m = '.' + s; q = f'B_{s}_'; D = f'Bip01 {s} '
    add(q + 'Clavicle', 'B_Spine1', np.array([k * .055, .015, .985]), bone((k * .95, 0, -.10), Y)); add(q + 'Pauldron', q + 'Clavicle', j('upperarm01' + m), limb(j('lowerarm01' + m) - j('upperarm01' + m), X))
    add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), limb(j('lowerarm01' + m) - j('upperarm01' + m), X), D + 'UpperArm')
    add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), JT[-1][3])
    add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), limb(j('wrist' + m) - j('lowerarm01' + m), X), D + 'Forearm')
    add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, JT[-1][3])
    if s == 'R':
        F = un(GR['along']); T = un(GR['axis'] - F * (GR['axis'] @ F)); N = np.cross(T, F); assert N @ un(GR['palm']) > .9; H = np.c_[-F, T, N]
        G = un(GR['axis']); E = un(F - G * (F @ G)); add(q + 'Hand', q + 'Forearm', j('wrist' + m), H, D + 'Hand'); add('Sword', q + 'Hand', GR['centre'], np.c_[E, G, np.cross(E, G)])      # y along the haft, x the edge: straight on from the forearm
    else:
        F = un(GR['L_along']); T = un(GR['L_thumbward'] - F * (un(GR['L_thumbward']) @ F) * np.linalg.norm(GR['L_thumbward'])); add(q + 'Hand', q + 'Forearm', j('wrist' + m), np.c_[-F, -T, np.cross(F, T)], D + 'Hand')
        for i in range(1, 6):
            for t in range(1, 4): a_, b_ = J[f'finger{i}-{t}.L']; add(f'B_L_Finger{i}{t}', q + 'Hand' if t == 1 else f'B_L_Finger{i}{t - 1}', a_, limb(b_ - a_, un(GR['L_thumbward'])))
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X), D + 'Calf')
    fw = np.array([math.sin(k * math.radians(16)), -math.cos(math.radians(16)), 0]); an = j('foot' + m)
    add(q + 'Foot', q + 'Calf', an, np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', an * [1, 1, 0] + fw * .095 + [0, 0, .030], np.c_[-fw, np.cross(fw, Z), Z], D + 'Toe0')
def chain(pre, parent, pts, back=Y):
    for i in range(len(pts) - 1): add(f'{pre}{i + 1}', parent if i == 0 else f'{pre}{i}', pts[i], bone(pts[i + 1] - pts[i], np.asarray(back, float)))
    return pts
# beard and plaits hang from the neck: when the engine turns the head (half on the neck, half on the head) they take half the turn and stay off the breastplate
BE = chain('Beard', 'B_Neck', np.array([[0, -.135, 1.070], [0, -.184, 1.000], [0, -.222, .920], [0, -.243, .845], [0, -.250, .762]]))
BR_ = {s: chain('Braid' + s, 'B_Neck', np.array([[.0905, -.096, 1.165], [.1015, -.140, 1.052], [.1050, -.208, .960], [.1000, -.243, .800]]) * [k, 1, 1]) for s, k in (('L', 1), ('R', -1))}
HB = chain('HairBack', 'B_Head', np.array([[0, .075, 1.115], [0, .128, 1.045], [0, .160, .960]]), -Y)
NS = 10; SA = np.radians(-90 + np.arange(NS) * 360 / NS); YC = -.030
sk_a = lambda z: np.interp(z, [.41, .52, .60, .69, .72], [.262, .232, .206, .176, .166]); sk_f = lambda z: np.interp(z, [.41, .52, .60, .69, .72], [.232, .212, .194, .170, .160]); sk_b = lambda z: np.interp(z, [.41, .52, .60, .69, .72], [.205, .186, .168, .146, .136])
def ring(z, ph): a, d = sk_a(z), sk_f(z) if math.sin(ph) < 0 else sk_b(z); c, s = math.cos(ph), math.sin(ph); r = (abs(c / a) ** 2.25 + abs(s / d) ** 2.25) ** (-1 / 2.25); return np.array([c * r, YC + s * r, z])
SK = [chain(f'Skirt{i}_', 'B_Pelvis', np.array([ring(z, p) for z in (.690, .565, .435)]), (-math.cos(p), -math.sin(p), 0)) for i, p in enumerate(SA)]
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and o is not body}
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); print('joints', NJ)
# --- body weights
def to(g):
    s = g[-1] if g[-2:] in ('.L', '.R') else ''; b = g[:-2] if s else g
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b in ('spine04', 'spine03'): return 'B_Spine'
    if b in ('spine02', 'spine01', 'breast'): return 'B_Spine1'
    if b.startswith('neck'): return 'B_Neck'
    if s == 'L' and b.startswith('finger'): return f'B_L_Finger{b[6]}{b[8]}'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('finger', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p): return f'B_{s}_{t}' if s else None
    return 'B_Head' if g in J else None
gm = {g.index: to(g.name) for g in body.vertex_groups}; bw = np.zeros((len(body.data.vertices), NJ))
for v in body.data.vertices:
    for e in v.groups:
        if gm.get(e.group): bw[v.index, ix[gm[e.group]]] += e.weight
none = bw.sum(1) < 1e-6; print('body verts without weights', none.sum()); bw /= np.maximum(bw.sum(1), 1e-9)[:, None]
bco = [v.co[:] for v in body.data.vertices]; bf = [p.vertices[:] for p in body.data.polygons]; BV = BVHTree.FromPolygons(bco, bf)
def sample(p): h, n, f, d = BV.find_nearest(Vector(p)); w = poly_3d_calc([Vector(bco[i]) for i in bf[f]], h); return np.array(w) @ bw[list(bf[f])]
FN = []; V, Fc, part, mat_, W, SH = [], [], [], [], [], []; pn = sorted(O); mats = sorted({m.name for o in O.values() for m in o.data.materials if m})
def smooth(w, ed, it):
    n = np.bincount(ed.ravel(), minlength=len(w))[:, None]
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]]); np.add.at(a, ed[:, 1], w[ed[:, 0]]); w = .5 * w + .5 * a / np.maximum(n, 1)
    return w
def along(w, v, pre, par, c, soft=.5):                     # hanging strip: blended between the bones above and below each joint
    k = len(c) - 1; u = np.interp(-v[:, 2], -c[:, 2], np.arange(k + 1)); q = np.clip(u - soft, -soft, k - 1)
    for i, x in enumerate(q):
        lo = math.floor(x); fr = ss(0, 1, x - lo)
        for b, a_ in ((lo, 1 - fr), (lo + 1, fr)): w[i, ix[par] if b < 0 else ix[f'{pre}{min(b, k - 1) + 1}']] += a_
def trunk_w(w, z): p = 1 - ss(.700, .742, z); s1 = ss(.755, .850, z); w[:, ix['B_Pelvis']] = p; w[:, ix['B_Spine1']] = s1 * (1 - p); w[:, ix['B_Spine']] = (1 - s1) * (1 - p)
def sleeve_share():
    """How much of the mail goes with the arm: 1 at the sleeve hems, 0 at every edge under the plates and the belt, harmonic over the cloth between."""
    me = O['Mail'].data; v = np.array([x.co[:] for x in me.vertices]); _, a, b = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True); b = b.ravel(); p = v[a]; cnt = {}
    for f in me.polygons:
        q = [int(b[i]) for i in f.vertices]
        for k in range(len(q)): e = tuple(sorted((q[k], q[k - 1]))); cnt[e] = cnt.get(e, 0) + 1
    E = np.array([e for e in cnt if e[0] != e[1]]); rim = np.zeros(len(p), bool); rim[[i for e, c in cnt.items() if c == 1 for i in e]] = True; ax = np.abs(p[:, 0]); hem = np.zeros(len(p), bool); of = np.arange(len(p))
    for _ in range(80):                                   # the closed borders: those wholly on one side are the sleeve hems
        for e, c in cnt.items():
            if c == 1: of[list(e)] = of[list(e)].min()
    for q in np.unique(of[rim]): m_ = (of == q) & rim; hem[m_] = (ax[m_] > .17).all()
    fix = hem | (rim & ~hem) | (ax < .120)
    c = 1 / np.maximum(np.linalg.norm(p[E[:, 0]] - p[E[:, 1]], axis=1), 1e-3); s = np.bincount(E.ravel(), np.repeat(c, 2), len(p)); u = np.where(hem, 1., 0.); start = u.copy()
    for _ in range(6000): n = (np.bincount(E[:, 0], c * u[E[:, 1]], len(p)) + np.bincount(E[:, 1], c * u[E[:, 0]], len(p))) / np.maximum(s, 1e-9); u = np.where(fix, start, n)
    print('RIG sleeve: hem', hem.sum(), 'fixed', fix.sum(), 'of', len(p)); return p, u
def armpit(w, v):
    """Under the arm the mail, and the skin inside it, share one spread between ribs and sleeve."""
    d = np.linalg.norm(v[:, None] - SP[None], axis=2); k_ = np.argsort(d, 1)[:, :3]; g = 1 / (np.take_along_axis(d, k_, 1) + 1e-5); share = (SU[k_] * g).sum(1) / g.sum(1)
    for t, k in (('L', 1), ('R', -1)): m_ = ss(.985, .935, v[:, 2]) * ss(.120, .150, v[:, 0] * k); q = np.zeros_like(w); trunk_w(q, v[:, 2]); q = q * (1 - share)[:, None]; q[:, ix[f'B_{t}_UpperArm']] += share; w = w * (1 - m_[:, None]) + q * m_[:, None]
    return w
def collar_w(w, v, cl=.35, rise=(.985, 1.075), side=(.130, .050)):
    z = v[:, 2]
    q = ss(.10, .20, np.abs(v[:, 0])) * cl; w[:, ix['B_Spine1']] = 1 - q
    for t, k in (('L', 1), ('R', -1)): w[:, ix[f'B_{t}_Clavicle']] += q * (v[:, 0] * k > 0)
    up_ = ss(1.045, 1.085, z) * .45; w *= 1 - up_[:, None]; w[:, ix['B_Neck']] += up_
    up_ = ss(*rise, z) * ss(*side, np.abs(v[:, 0])) * ss(.020, -.085, v[:, 1]) * .85; w *= 1 - up_[:, None]; w[:, ix['B_Head']] += up_      # the throat piece stays behind the chin when he nods
    return w
SP, SU = sleeve_share()
HEAD = ('Helm', 'Helm_rim', 'Spike', 'Spike_ring', 'Horn', 'Horn_ring', 'Moustache', 'Eye')
for pi, n in enumerate(pn):
    o = O[n]; me = o.data; v = np.array([x.co[:] for x in me.vertices]); ed = np.array(me.edge_keys); w = np.zeros((len(v), NJ)); base = n.split('.')[0]; s = 'L' if '.L' in n else 'R'; one = lambda b: w.__setitem__((slice(None), ix[b]), 1); z = v[:, 2]
    if base == 'Moustache': along(w, v, 'Beard', 'B_Head', BE); t = ss(1.075, 1.118, z)[:, None]; w[:] *= 1 - t; w[:, ix['B_Head']] += t[:, 0]      # its ends lie on the beard and go with it
    elif base in HEAD: one('B_Head')
    elif base in ('Belt', 'Buckle', 'Buckle_pin', 'Belt_loop'): one('B_Pelvis')
    elif base in ('Plate_front', 'Plate_back', 'Strap0', 'Strap1'): trunk_w(w, z)
    elif base in ('Pauldron', 'Lame'): one(f'B_{s}_Pauldron')
    elif base.startswith('Bracer'): one(f'B_{s}_ForearmTwist')
    elif base == 'Beard': along(w, v, 'Beard', 'B_Head', BE); t = (.5 * ss(.050, .080, np.abs(v[:, 0])) * ss(-.150, -.112, v[:, 1]) * ss(.955, 1.000, z) * ss(1.110, 1.050, z))[:, None]; w[:] = w * (1 - t) + collar_w(np.zeros_like(w), v, .55, (.925, 1.060), (.170, .050)) * t      # its back edges beside the throat lie on the collar
    elif base in ('Braid', 'Bead', 'Tuft'):
        along(w, v, 'Braid' + s, 'B_Head', BR_[s])
        if base != 'Braid': w[:] = w.mean(0)               # the brass bead does not bend
        if base == 'Tuft': w[:] = 0; one('Braid' + s + '3')
        if base == 'Bead': w[:] = 0; one('Braid' + s + '3')
        if base == 'Braid': e = ss(.93, .905, z); w *= 1 - e[:, None]; w[:, ix[f'Braid{s}3']] += e
    elif base == 'Hair': along(w, v, 'HairBack', 'B_Head', HB); t = .85 * ss(1.135, 1.040, z)[:, None]; w[:] = w * (1 - t) + collar_w(np.zeros_like(w), v) * t      # the nape hair lies on the collar and goes with it
    elif base in ('Mailskirt', 'Rags'):
        a = (np.arctan2(v[:, 1] - YC, v[:, 0]) - SA[0]) / (2 * math.pi) * NS; lo = np.floor(a).astype(int); fr = a - lo; low = ss(.605, .535, z); pel = ss(.664, .689, z)
        for i in range(len(v)):
            for c_, q in ((lo[i] % NS, 1 - fr[i]), ((lo[i] + 1) % NS, fr[i])): w[i, ix[f'Skirt{c_}_1']] += q * (1 - low[i]) * (1 - pel[i]); w[i, ix[f'Skirt{c_}_2']] += q * low[i]
            w[i, ix['B_Pelvis']] += pel[i]
        if base == 'Rags': q = z > .612; w[q] = 0; w[q, ix['B_Pelvis']] = 1      # the closing ring stays with the hips
    elif base == 'Boot':
        tag = n.split('_')[1] if '_' in n else ''; an = j('foot.' + s); k = 1 if s == 'L' else -1; fw = np.array([math.sin(k * math.radians(16)), -math.cos(math.radians(16)), 0]); y = (v - an) @ fw; f = ss(.150, .085, z); t = ss(.070, .125, y) * f
        if tag == 'rim': f = f * 0; t = t * 0
        if tag == '': f = .5 * ss(.170, .085, z); t = t * 0      # the greave is steel: only its lower edge gives with the ankle
        if tag in ('sole', 'foot'): f = f * 0 + 1; t = ss(.070, .125, y)
        w[:, ix[f'B_{s}_Calf']] = 1 - f; w[:, ix[f'B_{s}_Foot']] = f - t; w[:, ix[f'B_{s}_Toe0']] = t
    elif base == 'Collar':
        collar_w(w, v)
        for t, k in (('L', 1), ('R', -1)): u = (.75 * ss(.150, .205, v[:, 0] * k))[:, None]; w[:] *= 1 - u; w[:, ix[f'B_{t}_Pauldron']] += u[:, 0]      # the cloth on the shoulder plate goes with it
    else:
        w = np.array([sample(p) for p in v])
        if base == 'Skin': h = 1 - (1 - np.clip((z - 1.035) / .072, 0, 1)) * (1 - np.clip((-.028 - v[:, 1]) / .062, 0, 1)); w[:] = 0; w[:, ix['B_Head']] = h; w[:, ix['B_Neck']] = 1 - h
        if base == 'Mail':
            for t in 'LR':
                w[:, ix[f'B_{t}_UpperArm']] += w[:, ix[f'B_{t}_Forearm']]; w[:, ix[f'B_{t}_Forearm']] = 0; w[:, ix['B_Pelvis']] += w[:, ix[f'B_{t}_Thigh']]; w[:, ix[f'B_{t}_Thigh']] = 0
            w[:, ix['B_Spine1']] += w[:, ix['B_Neck']] + w[:, ix['B_Head']]; w[:, ix['B_Neck']] = w[:, ix['B_Head']] = 0; w = smooth(w, ed, 6); h = ss(.215, .180, np.abs(v[:, 0])); q = np.zeros_like(w); trunk_w(q, z); w = w * (1 - h[:, None]) + q * h[:, None]
            w = armpit(w, v)
            for t, k in (('L', 1), ('R', -1)):             # what lies under the shoulder plate moves with it
                d = (v - PC * [k, 1, 1]) / PRAD; cz = (d @ (PAXS * [k, 1, 1])) / np.maximum(np.linalg.norm(d, axis=1), 1e-6); u = .9 * ss(-.16, .30, cz) * ss(.115, .165, v[:, 0] * k); w = w * (1 - u[:, None]); w[:, ix[f'B_{t}_Pauldron']] += u
        if base == 'Arm': q = np.array([m not in (f'B_{s}_Forearm', f'B_{s}_Hand') for m in names]); e = w[:, q].sum(1); w[:, q] = 0; w[:, ix[f'B_{s}_UpperArm']] = e      # sleeve hem and arm move as one
        if base == 'Breeches': w = smooth(w, ed, 8); h = ss(.540, .615, z); w = w * (1 - h[:, None]); w[:, ix['B_Pelvis']] += h
        if base == 'Legs': w = smooth(w, ed, 2); h = ss(.375, .350, z); w *= 1 - h[:, None]; w[:, [ix['B_L_Calf']]] += (h * (v[:, 0] > 0))[:, None]; w[:, [ix['B_R_Calf']]] += (h * (v[:, 0] < 0))[:, None]
        if base == 'Hand' and s == 'R': e = w[:, ix['B_R_Forearm']].copy(); w[:] = 0; w[:, ix['B_R_Forearm']] = e; w[:, ix['B_R_Hand']] = 1 - e
    # roll is spread along the upper arm and the forearm
    if base in ('Mail', 'Arm', 'Hand'):
        for t in 'LR':
            for b, a_, c_, lo, hi, inv in (('UpperArm', 'upperarm01', 'lowerarm01', .05, .75, True), ('Forearm', 'lowerarm01', 'wrist', .15, .70, False)):
                p0, p1 = j(f'{a_}.{t}'), j(f'{c_}.{t}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(lo, hi, u) if inv else ss(lo, hi, u); x = w[:, ix[f'B_{t}_{b}']].copy(); w[:, ix[f'B_{t}_{b}']] = x * (1 - k); w[:, ix[f'B_{t}_{b}Twist']] += x * k
    top = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, top, 0, 1); w[w < .01] = 0; assert w.sum(1).min() > .3, n; w /= w.sum(1)[:, None]
    q_ = np.zeros((len(v), 3), 'f4')
    if 'face_n' in me.attributes: a_n = np.empty(len(v) * 3, 'f4'); me.attributes['face_n'].data.foreach_get('vector', a_n); q_ = a_n.reshape(-1, 3)
    FN += q_.tolist(); base_i = len(V); V += v.tolist(); W += w.tolist(); part += [pi] * len(v); se = {e.key for e in me.edges if e.use_edge_sharp}; SH += [(a_ + base_i, b_ + base_i) for a_, b_ in se]
    for p in me.polygons: Fc.append([base_i + x for x in p.vertices]); mat_.append(mats.index(me.materials[p.material_index].name))
V, W, part = np.array(V), np.array(W), np.array(part); Fc = np.array(Fc)
me = bpy.data.meshes.new('Dwarf'); me.from_pydata(V.tolist(), [], Fc.tolist()); o = bpy.data.objects.new('Dwarf', me)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
sc.collection.objects.link(o)
for m in mats: me.materials.append(bpy.data.materials[m])
me.polygons.foreach_set('material_index', mat_); me.polygons.foreach_set('use_smooth', [True] * len(Fc)); at = me.attributes.new('part', 'INT', 'POINT'); at.data.foreach_set('value', part); SH = set(SH)
for e in me.edges: e.use_edge_sharp = e.key in SH
me.normals_split_custom_set_from_vertices(FN); CNR = np.empty(len(me.loops) * 3, 'f4'); me.corner_normals.foreach_get('vector', CNR); CNR = CNR.reshape(-1, 3, 3)      # soft normals on the face, automatic ones elsewhere (0, 0, 0)
for i, n in enumerate(names):
    g = o.vertex_groups.new(name=n)
    for k in np.nonzero(W[:, i])[0]: g.add([int(k)], float(W[k, i]), 'REPLACE')
np.savez_compressed(P / 'work/rig.npz', cn=CNR, v=V, f=Fc, w=W, part=part, parts=np.array(pn), mat=np.array(mat_), mats=np.array(mats), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), donor=np.array([x[4] or '' for x in JT]))
print('RIG', len(V), 'verts', len(Fc), 'tris; influences', np.bincount((W > 0).sum(1)).tolist(), 'det', np.linalg.det(np.array([x[3] for x in JT])).round(3).min()); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/rigged.blend'))
