"""Step 2c: one mesh with skin weights. Body weights come from the MakeHuman body under the clothes; stiff parts and hanging cloth get their own
joints: skirt 10 x 3, banners 2 x 3 x 3, sleeves 2 x 2, crescent, rods, hair, pendant. Writes work/rigged.blend and work/rig.npz."""
import bpy, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import skel; from skel import bone, un, X, Y, Z
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/low.blend')); sc = bpy.context.scene
with bpy.data.libraries.load(str(P / 'work/body.blend')) as (a, b): b.objects = ['Body']
body = b.objects[0]; J, JT, add = skel.body(); j = lambda n: J[n][0]; O = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and o is not body}; VV = {n: np.array([v.co[:] for v in o.data.vertices]) for n, o in O.items()}
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def chain(pre, parent, pts, back=Y):
    for i in range(len(pts) - 1): add(f'{pre}{i + 1}', parent if i == 0 else f'{pre}{i}', pts[i], bone(np.asarray(pts[i + 1]) - pts[i], np.asarray(back, float)))
    TIP[f'{pre}{len(pts) - 1}'] = np.asarray(pts[-1], float); return np.asarray(pts)
TIP = {}
add('Crescent', 'B_Spine1', (0, .150, 1.52), np.c_[-Z, X, -Y]); 
for s, k in (('L', 1), ('R', -1)): add('Rod_' + s, 'Crescent', (k * .082, .172, 1.555), np.c_[-Z, X, -Y])
TIP['Pendant'] = np.array([0, VV['Pendant_ball'][:, 1].mean(), VV['Pendant_ball'][:, 2].min()]); add('Pendant', 'B_Spine1', (0, VV['Pendant'][:, 1].min() + .01, VV['Pendant'][:, 2].max()), np.c_[Z, X, Y]); chain('Hair', 'B_Head', [(0, .055, 1.735), (0, .072, 1.650), (0, .078, 1.565)])
NS, ZS = 10, [.960, .680, .370, .021]; sk = VV['Skirt']; ths = np.radians(270 + np.arange(NS) * 36.0); ang = np.arctan2(sk[:, 1], sk[:, 0]); SK = []
for c, a in enumerate(ths):                               # on the mean surface of the cloth
    d = np.array([math.cos(a), math.sin(a), 0]); pts = []
    for z in ZS: m = (np.abs((ang - a + math.pi) % (2 * math.pi) - math.pi) < .33) & (np.abs(sk[:, 2] - z) < .09); pts.append(d * np.hypot(sk[m, 0], sk[m, 1]).mean() + [0, 0, z])
    SK.append(chain(f'Skirt{c}_', 'B_Pelvis', pts, -d))
BN = {}
for s, k in (('L', 1), ('R', -1)):
    v = VV['Banner.' + s]; x0, x1 = np.abs(v[:, 0]).min(), np.abs(v[:, 0]).max(); BN[s] = []
    for c, q in enumerate((.10, .5, .90)):
        x = x0 + (x1 - x0) * q; m = np.abs(np.abs(v[:, 0]) - x) < .055; zt, zb = v[m][:, 2].max() - .02, v[m][:, 2].min(); pts = [np.array([k * x, v[m & (np.abs(v[:, 2] - z) < .14)][:, 1].mean(), z]) for z in np.linspace(zt, zb, 4)]; BN[s].append(chain(f'Banner{s}{c}_', 'Rod_' + s, pts, -Y))
SL = {}
for s, k in (('L', 1), ('R', -1)):
    e, w = j('lowerarm01.' + s), j('wrist.' + s); d = un(w - e); pr = lambda q: un(q - d * (q @ d)); ul = un(.25 * pr(Y) + .90 * pr(-Z)); v = VV['Tunic']; m = v[:, 0] * k > .30; t = (v - e) @ d; tipi = np.nonzero(m)[0][np.argmax((t + 1.2 * ((v - e) @ ul))[m])]; tip = v[tipi]; a0 = e + d * .10 + ul * .045; SL[s] = (chain(f'Sleeve{s}', f'B_{s}_ForearmTwist' if False else f'B_{s}_Forearm', [a0, a0 * .5 + tip * .5, tip], -ul), d, ul, e, np.linalg.norm(w - e)); print('sleeve', s, 'tip', tip.round(3))
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); print('joints', NJ)
def to(g):
    s = g[-1] if g[-2:] in ('.L', '.R') else ''; b = g[:-2] if s else g
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b in ('spine04', 'spine03'): return 'B_Spine'
    if b in ('spine02', 'spine01', 'breast'): return 'B_Spine1'
    if b.startswith('neck'): return 'B_Neck'
    if b.startswith('finger') and s: f, k = int(b[6]), int(b[8]); return f'B_{s}_Hand' if f == 1 and k == 1 else f'B_{s}_Finger{f}{min(2, k - 1 if f == 1 else k)}'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p): return f'B_{s}_{t}' if s else None
    return 'B_Head' if g in J else None
gm = {g.index: to(g.name) for g in body.vertex_groups}; bw = np.zeros((len(body.data.vertices), NJ))
for v in body.data.vertices:
    for e in v.groups:
        if gm.get(e.group): bw[v.index, ix[gm[e.group]]] += e.weight
bw /= np.maximum(bw.sum(1), 1e-9)[:, None]; bco = [v.co[:] for v in body.data.vertices]; bf = [p.vertices[:] for p in body.data.polygons]; BV = BVHTree.FromPolygons(bco, bf)
def sample(p): h, n, f, d = BV.find_nearest(Vector(p)); w = poly_3d_calc([Vector(bco[i]) for i in bf[f]], h); return np.array(w) @ bw[list(bf[f])]
def smooth(w, ed, it):
    n = np.bincount(ed.ravel(), minlength=len(w))[:, None]
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]]); np.add.at(a, ed[:, 1], w[ed[:, 0]]); w = .5 * w + .5 * a / np.maximum(n, 1)
    return w
def depth(w, x, pre, par, nb, scale=1.0):
    """Spread weight `scale` along a chain at depth x (0 = root, in bone units; bone i covers i..i+1)."""
    for vi, q in enumerate(np.clip(x - .5, -.5, nb - 1)):
        lo = math.floor(q); fr = q - lo; sc_ = scale if np.isscalar(scale) else scale[vi]
        for b, a_ in ((lo, 1 - fr), (lo + 1, fr)): w[vi, ix[par] if b < 0 else ix[f'{pre}{min(b, nb - 1) + 1}']] += a_ * sc_
def skirtw(v):
    w = np.zeros((len(v), NJ)); a = np.arctan2(v[:, 1], v[:, 0]); u = ((a - ths[0]) / (2 * math.pi) * NS) % NS; c0 = np.floor(u).astype(int); fr = u - c0; x = np.interp(-v[:, 2], [-z for z in ZS], range(4))
    for c in range(NS): depth(w, x, f'Skirt{c}_', 'B_Pelvis', 3, np.where(c0 % NS == c, 1 - fr, 0) + np.where((c0 + 1) % NS == c, fr, 0))
    k = ss(.935, .985, v[:, 2])[:, None]; w *= 1 - k; w[:, ix['B_Pelvis']] += k[:, 0]; return w
part_of = {}; V, Fc, part, mat_, W = [], [], [], [], []; pn = sorted(O); mats = sorted({m.name for o in O.values() for m in o.data.materials if m}); sktree = BVHTree.FromPolygons(sk.tolist(), [p.vertices[:] for p in O['Skirt'].data.polygons]); BELT = 1.020
for pi, n in enumerate(pn):
    o = O[n]; me = o.data; v = VV[n]; ed = np.array(me.edge_keys); w = np.zeros((len(v), NJ)); base = ''.join(x for x in n.split('.')[0] if not x.isdigit()); s = n.split('.')[1][0] if '.' in n else ''; one = lambda b: w.__setitem__((slice(None), ix[b]), 1)
    if base in ('Band', 'Cap', 'Stem', 'Moon', 'Moon_knop', 'Eye'): one('B_Head')
    elif base in ('Belt', 'Knot'): one('B_Pelvis')
    elif base in ('Crescent', 'Plate'): one('Crescent')
    elif base in ('Rod', 'Tassel', 'TasselCap'): one('Rod_' + s)
    elif base in ('Pendant', 'Pendant_ball'): one('Pendant')
    elif base == 'Shin': one(f'B_{s}_Calf')
    elif base == 'Shoe': t = ss(-.10, -.15, v[:, 1]); w[:, ix[f'B_{s}_Foot']] = 1 - t; w[:, ix[f'B_{s}_Toe0']] = t
    elif base == 'Nail': one(f'B_{s}_Finger{n[4]}2')
    elif base == 'Hair':
        a = np.abs(np.arctan2(v[:, 0], v[:, 1] + .053)); bk = ss(1.50, .80, a); x = np.interp(-v[:, 2], [-1.735, -1.650, -1.565], [0, 1, 2]); depth(w, x, 'Hair', 'B_Head', 2, bk); w[:, ix['B_Head']] += 1 - bk
    elif base == 'Skirt': w = skirtw(v)
    elif base == 'Rope_end':                               # lies on the robe and moves with it
        q = np.array([sktree.find_nearest(Vector(p))[0][:] for p in v]); q[:, 2] = v[:, 2]; c = np.array([v[np.abs(v[:, 2] - z) < .012].mean(0) for z in v[:, 2]]); w = skirtw(np.c_[c[:, :2], v[:, 2]]); k = ss(.955, 1.0, v[:, 2])[:, None]; w *= 1 - k; w[:, ix['B_Pelvis']] += k[:, 0]
    elif base == 'Banner':
        x = np.abs(v[:, 0]); C = [np.abs(c[:, 0]).mean() for c in BN[s]]; u = np.interp(x, C, range(3))
        for c in range(3): z = BN[s][c][:, 2]; depth(w, np.interp(-v[:, 2], -z, range(4)), f'Banner{s}{c}_', 'Rod_' + s, 3, np.clip(1 - np.abs(u - c), 0, 1))
    else:
        w = np.array([sample(p) for p in v])
        if base == 'Hand': w = smooth(w, ed, 1)
        if base == 'Skin': hd = np.maximum(ss(1.625, 1.655, v[:, 2]) * ss(-.055, -.085, v[:, 1]), ss(1.665, 1.71, v[:, 2])); w = smooth(w, ed, 4); w = w * (1 - hd[:, None]); w[:, ix['B_Head']] += hd
        if base in ('Tunic', 'Collar', 'Neck_ring'):       # cloth does not follow neck, hand or thigh
            for a_, b_ in [('B_Neck', 'B_Spine1'), ('B_Head', 'B_Spine1')] + [(x, f'B_{x[2]}_Forearm') for x in names if '_Hand' in x or '_Finger' in x] + [(f'B_{t}_Thigh', 'B_Pelvis') for t in 'LR']: w[:, ix[b_]] += w[:, ix[a_]]; w[:, ix[a_]] = 0
            w = smooth(w, ed, 5 if base == 'Tunic' else 10)
        if base in ('Collar', 'Neck_ring'): k = ss(1.60, 1.50, v[:, 2]) if base == 'Collar' else np.zeros(len(v)); w *= k[:, None]; w[:, ix['B_Spine1']] += 1 - w.sum(1)
        if base == 'Tunic':
            q = part_of['Collar']; a = np.linalg.norm(v[:, None] - q[0][None], axis=2); k = (ss(.055, .018, a.min(1)) * (v[:, 2] > 1.38))[:, None]; g_ = np.exp(-(a / .03) ** 2) + 1e-12; w = w * (1 - k) + k * (g_ @ q[1]) / g_.sum(1)[:, None]      # the cloth under the collar moves with it
            h = ss(BELT + .10, BELT + .012, v[:, 2]) * (np.abs(v[:, 0]) < .28); w = w * (1 - h[:, None]); w[:, ix['B_Pelvis']] += h
    for t in 'LR' if base[0] != 'Z' else '':              # roll is spread along the upper arm and the forearm
        for b, a_, c_, lo, hi, inv in (('UpperArm', 'upperarm01', 'lowerarm01', .05, .75, True), ('Forearm', 'lowerarm01', 'wrist', .10, .85, False)):
            p0, p1 = j(f'{a_}.{t}'), j(f'{c_}.{t}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(lo, hi, u) if inv else ss(lo, hi, u); k = k * (.35 if base == 'Tunic' and not inv else 1); x = w[:, ix[f'B_{t}_{b}']].copy(); w[:, ix[f'B_{t}_{b}']] = x * (1 - k); w[:, ix[f'B_{t}_{b}Twist']] += x * k
    if base == 'ZCap': one('B_Head')
    elif base[0] == 'Z':                                     # linings move exactly as the cloth they line
        q = part_of[{'ZSleeve': 'Tunic', 'ZBanner': 'Banner', 'ZHem': 'Skirt', 'ZHair': 'Hair', 'ZCollar': 'Collar'}[base] + ('.' + s if base == 'ZBanner' else '')]; a = np.linalg.norm(v[:, None] - q[0][None], axis=2); w = q[1][a.argmin(1)].copy(); c = a.min(1) > .03
        if base == 'ZHem': w[c] = q[1][np.abs(q[0][:, 2] - .34) < .10].mean(0)
        if base == 'ZCollar': w[c] = 0; w[c, ix['B_Spine1']] = 1
        if base == 'ZSleeve': w[c] = 0; w[c, ix[f'B_{s}_Forearm']] = 1
    if base == 'Tunic':                                    # the hanging bell of the sleeve
        for t, k_ in (('L', 1), ('R', -1)):
            c, d, ul, e, L = SL[t]; q = v - e; tt = q @ d / L; r = q - np.outer(q @ d, d); co = (r @ ul) / np.maximum(np.linalg.norm(r, axis=1), 1e-6); m = (v[:, 0] * k_ > .29) * ss(.12, .58, tt) * ss(-.65, .75, co); x = np.zeros((len(v), NJ)); cd = un(c[2] - c[0]); depth(x, np.clip((v - c[0]) @ cd / np.linalg.norm(c[2] - c[0]), 0, 1) * 2 + .5, f'Sleeve{t}', f'B_{t}_Forearm', 2); w = w * (1 - m[:, None]) + x * m[:, None]
    top = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, top, 0, 1); w[w < .01] = 0; w /= w.sum(1)[:, None]; part_of[n] = (v, w); base_i = len(V); V += v.tolist(); W += w.tolist(); part += [pi] * len(v)
    for p in me.polygons: Fc.append([base_i + x for x in p.vertices]); mat_.append(mats.index(me.materials[p.material_index].name))
V, W, part, Fc = np.array(V), np.array(W), np.array(part), np.array(Fc); me = bpy.data.meshes.new('M170'); me.from_pydata(V.tolist(), [], Fc.tolist()); o = bpy.data.objects.new('M170', me)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
sc.collection.objects.link(o)
for m in mats: me.materials.append(bpy.data.materials[m])
me.polygons.foreach_set('material_index', mat_); me.polygons.foreach_set('use_smooth', [True] * len(Fc)); at = me.attributes.new('part', 'INT', 'POINT'); at.data.foreach_set('value', part)
for i, n in enumerate(names):
    g = o.vertex_groups.new(name=n)
    for k in np.nonzero(W[:, i])[0]: g.add([int(k)], float(W[k, i]), 'REPLACE')
np.savez_compressed(P / 'work/rig.npz', v=V, f=Fc, w=W, part=part, parts=np.array(pn), mat=np.array(mat_), mats=np.array(mats), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), donor=np.array([x[4] or '' for x in JT]), tip_names=np.array(list(TIP)), tips=np.array(list(TIP.values())))
print('RIG', len(V), 'verts', len(Fc), 'tris; influences', np.bincount((W > 0).sum(1)).tolist()); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/rigged.blend'))
