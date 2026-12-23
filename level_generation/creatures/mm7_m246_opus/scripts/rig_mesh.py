"""Step 2b: one mesh with skin weights on the donor's skeleton (3ds Biped axes: x back along the bone, y the hinge). Weights come from
the MakeHuman body under the clothes, mapped to our joints; armour is rigid. Writes work/rigged.blend and work/rig.npz."""
exec(open(__file__.replace('rig_mesh.py', 'helpers.py')).read())
from mathutils.interpolate import poly_3d_calc
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/low.blend')); sc = bpy.context.scene
with bpy.data.libraries.load(str(P / 'work/body.blend')) as (a, b): b.objects = ['Body']
body = b.objects[0]; GR = json.loads((P / 'work/grip.json').read_text()); un = lambda v: np.asarray(v, float) / np.linalg.norm(v); X, Y, Z = np.eye(3); j = lambda n: J[n][0]
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
JT = []                                                    # name, parent, position, axes, donor joint
def add(n, p, pos, R, d=None): JT.append((n, p, np.asarray(pos, float), R, d))
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and o is not body}
up = np.c_[-Z, X, -Y]
add('B_Pelvis', None, j('spine05'), up, 'Pelvis'); add('B_Spine', 'B_Pelvis', j('spine04') * [1, .6, 1], up, 'Spine1'); add('B_Spine1', 'B_Spine', j('spine02') * [1, .8, 1], up, 'Spine2')
add('B_Neck', 'B_Spine1', j('neck01'), bone(j('head') - j('neck01'), -Y), 'Neck'); add('B_Head', 'B_Neck', j('head'), up, 'Head')
for s, k in (('L', 1), ('R', -1)):
    m = '.' + s; q = f'B_{s}_'; D = f'{s} '
    add(q + 'Clavicle', 'B_Spine1', j('clavicle' + m), bone((k * .95, 0, -.22), Y), D + 'Clavicle'); add(q + 'UpperArm', q + 'Clavicle', j('upperarm01' + m), limb(j('lowerarm01' + m) - j('upperarm01' + m), X), D + 'UpperArm')
    add(q + 'UpperArmTwist', q + 'UpperArm', j('upperarm01' + m), JT[-1][3]); add(q + 'Forearm', q + 'UpperArm', j('lowerarm01' + m), limb(j('wrist' + m) - j('lowerarm01' + m), X), D + 'Forearm'); add(q + 'ForearmTwist', q + 'Forearm', j('lowerarm01' + m) * .5 + j('wrist' + m) * .5, JT[-1][3])
    if s == 'R': F = un(GR['along']); T = un(GR['axis'] - F * (np.array(GR['axis']) @ F)); H = np.c_[-F, T, np.cross(T, F)]; assert H[:, 2] @ np.array(GR['palm']) > .9
    else: F = un(GR['left']['along']); N = np.array(GR['left']['palm']); N = un(N - F * (N @ F)); H = np.c_[-F, np.cross(N, -F), N]
    add(q + 'Hand', q + 'Forearm', j('wrist' + m), H, D + 'Hand'); hand = j('wrist' + m)
    if s == 'R': add('Sword', q + 'Hand', GR['centre'], np.c_[F, T, np.cross(F, T)])                               # +y up the blade, +x its edge, like the attachment
    for f in range(1, 6):
        for i in (1, 2, 3): a, b = J[f'finger{f}-{i}{m}']; add(f'{q}F{f}{i}', q + 'Hand' if i == 1 else f'{q}F{f}{i - 1}', a, bone(b - a, H[:, 2]))
    add(q + 'Thigh', 'B_Pelvis', j('upperleg01' + m), limb(j('lowerleg01' + m) - j('upperleg01' + m), -X), D + 'Thigh'); add(q + 'Calf', q + 'Thigh', j('lowerleg01' + m), limb(j('foot' + m) - j('lowerleg01' + m), -X), D + 'Calf')
    fw = un((j('toe2-1' + m) - j('foot' + m)) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', j('foot' + m), np.c_[Z, np.cross(fw, Z), fw], D + 'Foot'); add(q + 'Toe0', q + 'Foot', (j('toe2-1' + m) * [1, 1, 0]) + [0, 0, .022], np.c_[-fw, np.cross(fw, Z), Z])
add('Pauldron', 'B_L_Clavicle', j('upperarm01.L'), dict((x[0], x[3]) for x in JT)['B_L_UpperArm'])
pp = np.load(P / 'work/plume_path.npy'); PU = [0, .20, .42, .66]; pi_ = [round(u * (len(pp) - 1)) for u in PU] + [len(pp) - 1]
for i in range(4): add(f'Plume{i + 1}', 'B_Head' if i == 0 else f'Plume{i}', pp[pi_[i]], bone(pp[pi_[i + 1]] - pp[pi_[i]], X))
hv = arr(O['Hair']); HZ = [j('neck01')[2] + .075, j('neck01')[2] + .005]; hc = [np.array([0, hv[np.abs(hv[:, 2] - z) < .02][:, 1].max() - .02, z]) for z in HZ + [hv[:, 2].min()]]
for i in range(2): add(f'Hair{i + 1}', 'B_Head' if i == 0 else 'Hair1', hc[i], bone(hc[i + 1] - hc[i], X))
sv = arr(O['Scabbard']); c = sv.mean(0); d = np.linalg.svd(sv - c)[2][0]; d = d if d[2] < 0 else -d; h0 = c + d * ((sv - c) @ d).min(); add('Scabbard', 'B_Pelvis', h0, bone(d, X))
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); print('joints', NJ)
def to(g):
    s = g[-1] if g[-2:] in ('.L', '.R') else ''; b = g[:-2] if s else g
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b in ('spine04', 'spine03'): return 'B_Spine'
    if b in ('spine02', 'spine01', 'breast'): return 'B_Spine1'
    if b.startswith('neck'): return 'B_Neck'
    if b.startswith('finger') and s: return f'B_{s}_F{b[6]}{b[8]}'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p): return f'B_{s}_{t}' if s else None
    return 'B_Head' if g in J else None
gm = {g.index: to(g.name) for g in body.vertex_groups}; bw = np.zeros((len(body.data.vertices), NJ))
for v in body.data.vertices:
    for e in v.groups:
        if gm.get(e.group): bw[v.index, ix[gm[e.group]]] += e.weight
none = bw.sum(1) < 1e-6; print('body verts without weights', none.sum()); bw /= np.maximum(bw.sum(1), 1e-9)[:, None]; bco = [v.co[:] for v in body.data.vertices]; bf = [p.vertices[:] for p in body.data.polygons]; BV = BVHTree.FromPolygons(bco, bf)
def sample(p, n=None):
    h, nn, f, d = BV.find_nearest(Vector(p))
    if n is not None and nn.dot(Vector(n)) < 0:            # between fingers the nearest skin can be the neighbour's: take the nearest that faces the same way
        c = [x for x in BV.find_nearest_range(Vector(p), .012) if x[1].dot(Vector(n)) > .2]
        if c: h, nn, f, d = min(c, key=lambda x: x[3])
    w = poly_3d_calc([Vector(bco[i]) for i in bf[f]], h); return np.array(w) @ bw[list(bf[f])]
def smooth(w, ed, it):
    n = np.bincount(ed.ravel(), minlength=len(w))[:, None]
    for _ in range(it): a = np.zeros_like(w); np.add.at(a, ed[:, 0], w[ed[:, 1]]); np.add.at(a, ed[:, 1], w[ed[:, 0]]); w = .5 * w + .5 * a / np.maximum(n, 1)
    return w
V, Fc, part, mat_, W, CN = [], [], [], [], [], []; pn = sorted(O, key=lambda n: (n.startswith('Trim'), n)); VW = None; mats = sorted({m.name.split('.')[0] for o in O.values() for m in o.data.materials if m}); ank = j('foot.L')[2]; finger = [i for i, n in enumerate(names) if n[:2] == 'B_' and n[3:5] in ('_F',) and n[5:].isdigit()]
def torso(w, v, lo=1.060, hi=1.135):                       # what lies over the trunk does not follow neck, head, thigh or hand; the waist belongs to the belt
    for a_, b_ in (('B_Neck', 'B_Spine1'), ('B_Head', 'B_Spine1'), ('B_L_Thigh', 'B_Pelvis'), ('B_R_Thigh', 'B_Pelvis')): w[:, ix[b_]] += w[:, ix[a_]]; w[:, ix[a_]] = 0
    h = ss(hi, lo, v[:, 2]); w = w * (1 - h[:, None]); w[:, ix['B_Pelvis']] += h; return w
for pi, n in enumerate(pn):
    o = O[n]; me = o.data; v = arr(o); nn = nrm(o); ed = np.array(me.edge_keys); w = np.zeros((len(v), NJ)); base = n.split('.')[0]; s = 'L' if n.endswith('.L') else 'R'; one = lambda b: w.__setitem__((slice(None), ix[b]), 1)
    if base in ('Helmet', 'Helmet_spikes', 'Brow_jewel', 'Cheek', 'Knob', 'Goatee', 'Tusk', 'Eye'): one('B_Head')
    elif base == 'Plume':
        u = np.array([np.argmin(((pp - p) ** 2).sum(1)) for p in v]) / (len(pp) - 1); x = np.interp(u, [0, .10, .20, .42, .66, 1], [-1, -.35, .5, 1.5, 2.5, 3]); lo = np.floor(x).astype(int); fr = x - lo
        for i in range(len(v)):
            for b_, a_ in ((lo[i], 1 - fr[i]), (lo[i] + 1, fr[i])): w[i, ix['B_Head'] if b_ < 0 else ix[f'Plume{min(b_, 3) + 1}']] += a_
    elif base == 'Hair': h1 = ss(HZ[0] + .035, HZ[0] - .030, v[:, 2]); h2 = ss(HZ[1] + .030, HZ[1] - .035, v[:, 2]); w[:, ix['B_Head']] = 1 - h1; w[:, ix['Hair1']] = h1 - h2; w[:, ix['Hair2']] = h2; k = .5 * ss(1.640, 1.548, v[:, 2]); w *= (1 - k)[:, None]; w[:, ix['B_Neck']] += k      # the ends lie on his back and stay there when the head moves
    elif base in ('Belt', 'Buckle'): one('B_Pelvis')
    elif base.startswith('Scabbard'): one('Scabbard')
    elif base == 'Frog': k = ss(h0[2] + .02, h0[2] - .02, v[:, 2]); w[:, ix['Scabbard']] = k; w[:, ix['B_Pelvis']] = 1 - k
    elif base in ('Greave', 'Greave_spikes', 'Boot_rim'): one(f'B_{s}_Calf')
    elif n in ('Bracer.R', 'Bracer_rim_low.R', 'Bracer_rim_up.R'): one('B_R_ForearmTwist')
    elif n == 'Bracer_rim_low.L' or base in ('Vambrace', 'Vambrace_spikes'): one('B_L_Forearm')
    elif base.startswith('Lame'): one('B_L_UpperArm')
    elif base.startswith('Pauldron'): one('Pauldron')
    elif base in ('Boot', 'Sole'):
        f = ss(ank + .070, ank + .012, v[:, 2]); t = ss(j('toe2-1.L')[1] + .022, j('toe2-1.L')[1] - .018, v[:, 1]) * f; w[:, ix[f'B_{s}_Calf']] = 1 - f; w[:, ix[f'B_{s}_Foot']] = f - t; w[:, ix[f'B_{s}_Toe0']] = t
    else:
        w = np.array([sample(p, q) for p, q in zip(v, nn)])
        if base in ('Skin', 'Hand'):
            hd = np.maximum(ss(1.560, 1.590, v[:, 2]) * ss(-.050, -.085, v[:, 1]), ss(1.625, 1.670, v[:, 2])); w = smooth(w, ed, 2) if base == 'Skin' else w; w = w * (1 - hd[:, None]); w[:, ix['B_Head']] += hd
        if base in ('Vest', 'Trim_neck', 'Trim_arm', 'Baldric', 'Baldric_buckle'): w = smooth(torso(w, v), ed, 3); w = torso(w, v)
        if base == 'Baldric_buckle': w[:] = w.mean(0)
        if base == 'Trousers':
            w = smooth(w, ed, 3); h = ss(.915, .985, v[:, 2]); w = w * (1 - h[:, None]); w[:, ix['B_Pelvis']] += h
            for t in 'LR': w[:, ix[f'B_{t}_Calf']] += w[:, ix[f'B_{t}_Foot']]; w[:, ix[f'B_{t}_Foot']] = 0
        if base == 'Sleeve': w[:, ix['B_L_Forearm']] += w[:, ix['B_L_Hand']]; w[:, ix['B_L_Hand']] = 0; w = smooth(w, ed, 2)
    if base.startswith('Trim'):                            # an edge moves exactly like the cloth under it
        for i, q in enumerate(v):
            h = VW[0].find_nearest(Vector(q)); t3 = VW[2][h[2]]; tri3 = VW[1][t3]; e0, e1, e2 = tri3[1] - tri3[0], tri3[2] - tri3[0], np.array(h[0]) - tri3[0]; d00, d01, d11, d20, d21 = e0 @ e0, e0 @ e1, e1 @ e1, e2 @ e0, e2 @ e1; dn = d00 * d11 - d01 * d01 + 1e-18; b1, b2 = (d11 * d20 - d01 * d21) / dn, (d00 * d21 - d01 * d20) / dn; bb = np.clip([1 - b1 - b2, b1, b2], 0, 1); w[i] = bb @ VW[3][t3] / bb.sum()
    for t in 'LR' if not base.startswith('Trim') else '':  # roll is spread along the upper arm and the forearm
        if base in ('Pauldron', 'Vambrace', 'Vambrace_spikes', 'Bracer', 'Bracer_rim_low', 'Bracer_rim_up') or base.startswith('Lame'): continue
        for b, a_, c_, lo, hi, inv in (('UpperArm', 'upperarm01', 'lowerarm01', .05, .75, True), ('Forearm', 'lowerarm01', 'wrist', .15, .85, False)):
            p0, p1 = j(f'{a_}.{t}'), j(f'{c_}.{t}'); u = (v - p0) @ (p1 - p0) / ((p1 - p0) @ (p1 - p0)); k = 1 - ss(lo, hi, u) if inv else ss(lo, hi, u); x = w[:, ix[f'B_{t}_{b}']].copy(); w[:, ix[f'B_{t}_{b}']] = x * (1 - k); w[:, ix[f'B_{t}_{b}Twist']] += x * k
    top = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, top, 0, 1); w[w < .01] = 0; w /= np.maximum(w.sum(1), 1e-9)[:, None]; assert (w.sum(1) > .99).all(), n
    if n == 'Vest': VW = (bvh_of(o), v, np.array([p.vertices[:] for p in me.polygons]), w.copy())
    bi = len(V); V += v.tolist(); W += w.tolist(); part += [pi] * len(v)
    CN += [[me.corner_normals[l].vector[:] for l in p.loop_indices] for p in me.polygons]
    for p in me.polygons: Fc.append([bi + x for x in p.vertices]); mat_.append(mats.index(me.materials[p.material_index].name.split('.')[0]))
V, W, part, Fc = np.array(V), np.array(W), np.array(part), np.array(Fc)
# the hair's ends are laid on the vest, its rims and the strap instead of into the collar (same vertices; the bake keeps the old place)
np.save(P / 'work/v_bake.npy', V); hi = np.flatnonzero(part == pn.index('Hair')); hf = Fc[part[Fc[:, 0]] == pn.index('Hair')]; on = [i for i, n in enumerate(pn) if n in ('Vest', 'Trim_neck', 'Trim_arm.R', 'Trim_arm.L') or n.startswith('Baldric')]; ct = BVHTree.FromPolygons(V.tolist(), Fc[np.isin(part[Fc[:, 0]], on)].tolist()); x = V[hi].copy(); lk = {a: b for b, a in enumerate(hi)}; e_ = np.array(sorted({tuple(sorted((lk[t[a]], lk[t[a - 1]]))) for t in hf for a in range(3)})); deg = np.bincount(e_.ravel(), minlength=len(hi))[:, None]
cen = np.array([0, x[:, 1].mean() - .06, 0]); fn = np.zeros_like(x)
for t in hf: q = [lk[a] for a in t]; m = np.cross(x[q[1]] - x[q[0]], x[q[2]] - x[q[0]]); fn[q] += m
outer = ((x - cen) * [1, 1, 0] * fn).sum(1) > 0; x0 = x.copy()
for it in range(14):
    mv = np.zeros_like(x)
    for i in range(len(x)):
        h = ct.find_nearest(Vector(x[i]), .07)
        if h[0] is None or x[i, 2] > 1.63: continue
        d = (x[i] - np.array(h[0])) @ np.array(h[1]); want = .010 if outer[i] else .003
        if d < want: mv[i] = np.array(h[1]) * (want - d) * .6
    x += mv; m = x - x0; a = np.zeros_like(m); np.add.at(a, e_[:, 0], m[e_[:, 1]]); np.add.at(a, e_[:, 1], m[e_[:, 0]]); x = x0 + np.where((np.linalg.norm(mv, axis=1) > 0)[:, None], m, .5 * m + .5 * a / deg)
print('hair laid on the back, largest move mm', round(np.linalg.norm(x - x0, axis=1).max() * 1000)); V[hi] = x; me = bpy.data.meshes.new('M246'); me.from_pydata(V.tolist(), [], Fc.tolist()); o = bpy.data.objects.new('M246', me)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
sc.collection.objects.link(o)
for m in mats: me.materials.append(mat(m))
me.polygons.foreach_set('material_index', mat_); me.polygons.foreach_set('use_smooth', [True] * len(Fc)); at = me.attributes.new('part', 'INT', 'POINT'); at.data.foreach_set('value', part)
for i, n in enumerate(names):
    g = o.vertex_groups.new(name=n)
    for k in np.nonzero(W[:, i])[0]: g.add([int(k)], float(W[k, i]), 'REPLACE')
with bpy.data.libraries.load(str(P / 'work/sword.blend')) as (a, b): b.objects = ['SwordLow']
so = b.objects[0]; svs = arr(so); sfs = np.array([p.vertices[:] for p in so.data.polygons]); smt = np.array([list(COL).index(so.data.materials[p.material_index].name.split('.')[0]) for p in so.data.polygons]); col = np.array([COL[m] if m in COL else (.5, .5, .5) for m in mats]); scol = np.array([list(COL.values())[i] for i in smt])
np.savez_compressed(P / 'work/rig.npz', cn=np.array(CN, 'f4'), sw_n=np.array([[so.data.corner_normals[l].vector[:] for l in p.loop_indices] for p in so.data.polygons], 'f4'), v=V, f=Fc, w=W, part=part, parts=np.array(pn), mat=np.array(mat_), mats=np.array(mats), col=col[np.array(mat_)], names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), donor=np.array([x[4] or '' for x in JT]), sv=svs, sf=sfs, scol=scol)
print('RIG', len(V), 'verts', len(Fc), 'tris; influences', np.bincount((W > 0).sum(1)).tolist()); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/rigged.blend'))
