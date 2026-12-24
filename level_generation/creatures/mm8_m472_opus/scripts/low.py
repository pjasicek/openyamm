"""Step 2a: the game mesh. Grids (skirt, sleeves, cords, rims) are thinned by their own rows and columns, the face by its loops (face_low.py), the rest by quadric collapse. What other parts always hide is
removed; every opening one can look into (arm holes, neck, waist, bells, hem) has a dark lining or funnel, because the game draws front faces only. Writes work/game.blend and work/low.npz."""
exec(open(__file__.replace('low.py', 'helpers.py')).read())
from mathutils.kdtree import KDTree
for x in list(bpy.data.objects): bpy.data.objects.remove(x)
O = {}; [O.update(take(f)) for f in ('cuirass', 'robe', 'head', 'hair')]
for o in O.values():
    for sl in o.material_slots:
        n = sl.material.name
        if n[-4:-3] == '.' and bpy.data.materials.get(n[:-4]): sl.material = bpy.data.materials[n[:-4]]
CL = np.load(P / 'work/cuirass_lines.npz'); EZ = J['eye.L'][0][2]
def bvh(n): return BVHTree.FromPolygons(coords(O[n]).tolist(), [p.vertices[:] for p in O[n].data.polygons])
HI = {n: bvh(n) for n in ('Hair', 'Cuirass')}
def cut(o, drop):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if drop(f.calc_center_median(), f.normal)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
# ---- grids
def thin(name, ri, ci, tri=True, open_at=None):
    """Keeps rows ri and columns ci of a grid part; orientation and material from the detailed faces. open_at: no faces between these two neighbouring columns (inner side of a rim)."""
    o = O[name]; R, S, cu, cv, c0, c1 = o['grid']; v = coords(o); q = v[:R * S].reshape(R, S, 3)[np.ix_(ri, ci)]; r_, s_ = len(ri), len(ci); F, M = [], []; hp = o.data.polygons; HM = np.empty(len(hp), int); hp.foreach_get('material_index', HM); HN = np.array([p.normal[:] for p in hp]); q_ = q.reshape(-1, 3); nq = (R if cv else R - 1); wc = (S if cu else S - 1); vote = 0
    for r in range(r_ if cv else r_ - 1):
        for s in range(s_ if cu else s_ - 1):
            if open_at is not None and s == open_at: continue
            f = (r * s_ + s, r * s_ + (s + 1) % s_, (r + 1) % r_ * s_ + (s + 1) % s_, (r + 1) % r_ * s_ + s); hr = (ri[(r + 1) % r_] - 1) % nq; hs = ci[s]; k = hr * wc + hs; F.append(f); M.append(int(HM[min(k, len(HM) - 1)])); vote += np.sign(np.cross(q_[f[2]] - q_[f[0]], q_[f[3]] - q_[f[1]]) @ HN[min(k, len(HM) - 1)])
    V_ = q_.tolist()
    for cap, base in ((c0 and ri[0] == 0, 0), (c1 and ri[-1] == R - 1, r_ - 1)):
        if cap:
            V_.append(q[base].mean(0)); c = len(V_) - 1
            for s in range(s_): a, b = base * s_ + s, base * s_ + (s + 1) % s_; F.append((c, b, a) if base == 0 else (c, a, b)); M.append(int(HM[-1]) if base else int(HM[0]))
    if vote < 0: F = [f[::-1] for f in F]
    me = bpy.data.meshes.new(name + '_low'); me.from_pydata(V_, [], F); [me.materials.append(m) for m in o.data.materials]; me.polygons.foreach_set('material_index', M)
    if vote < 0: pass
    o.data = me; o['rows'] = [int(x) for x in ri]; o['cols'] = [int(x) for x in ci]; return q
def pick(v, n, k=.5, more=None):
    """Columns where the sheet bends most, over the given rows."""
    d = np.linalg.norm(np.roll(v, -1, 1) - v, axis=2).mean(0); t = np.roll(v, -1, 1) - v; t /= np.linalg.norm(t, axis=2)[..., None] + 1e-12; b = np.linalg.norm(t - np.roll(t, 1, 1), axis=2).mean(0); w = b / b.sum() * k + d / d.sum() * (1 - k); w = w if more is None else w * more / (w * more).sum(); c = np.cumsum(w) - w[0]; return np.unique([np.argmin(abs(c - q)) for q in np.arange(n) / n])
even = lambda n, k: np.unique((np.arange(k) * n / k).round().astype(int))
sk = coords(O['Skirt']); R, S = O['Skirt']['grid'][:2]; G = sk[:R * S].reshape(R, S, 3); prof = np.linalg.norm(G[95, :, :2] - G[95, :, :2].mean(0), axis=1); prof = prof - np.interp(np.arange(S), np.arange(S), np.convolve(np.pad(prof, 45, mode='wrap'), np.ones(91) / 91, 'valid')); ext = [i for i in range(S) if (prof[i] >= max(prof[(i + k) % S] for k in range(-7, 8))) or (prof[i] <= min(prof[(i + k) % S] for k in range(-7, 8)))]; ci = sorted(ext)
while True:                                                # between crest and trough one column on the flank, none closer than 5
    gaps = [((b - a) % S, a) for a, b in zip(ci, ci[1:] + ci[:1])]; g, a = max(gaps)
    if len(ci) >= 50 or g < 8: break
    ci = sorted(ci + [(a + g // 2) % S])
ri = np.r_[0, 6, 9, 14, 21, 30, 41, 54, 68, 82, 96, 108, R - 1]; SK = thin('Skirt', ri, np.array(ci)); print('skirt columns', len(ci), 'folds', len(ext))
def nrm(G):
    a = np.roll(G, -1, 1) - np.roll(G, 1, 1); b = np.gradient(G, axis=0); m = np.cross(a, b); m /= np.linalg.norm(m, axis=2)[..., None] + 1e-12; return m * np.sign(((G - G.mean(1, keepdims=True)) * m).sum(2).mean())
def raw(name, V_, F, m): o = obj(name, V_, F, m); O[name] = o; return o
# skirt lining: from the hem to the shin exactly the outer cloth's own points turned inside out, so no fold can cut through it; a black ceiling closes it above the boots
lr = [9, 10, 11, 12]; q = SK[lr]; C2 = SK.shape[1]; V_ = [x for r in q for x in r] + [q[0].mean(0) + [0, 0, .03]]; c = len(V_) - 1; F = [[i * C2 + a, i * C2 + (a + 1) % C2, (i + 1) * C2 + (a + 1) % C2, (i + 1) * C2 + a] for i in range(len(lr) - 1) for a in range(C2)] + [[(a + 1) % C2, a, c] for a in range(C2)]
ref = np.array(V_); f = F[3]; nn = np.cross(ref[f[1]] - ref[f[0]], ref[f[2]] - ref[f[0]]); F = F if nn @ (ref[f[0]] - ref.mean(0)) < 0 else [x[::-1] for x in F]; raw('SkirtIn', V_, F, 'lining')
SI = {}
for s in ('.L', '.R'):
    n = O['Sleeve' + s]['nouter']; Sv = np.array(O['Sleeve' + s]['S']); R, S = O['Sleeve' + s]['grid'][:2]; G = coords(O['Sleeve' + s])[:R * S].reshape(R, S, 3); at = lambda x: int(np.abs(Sv - x).argmin()); ri = [0, at(.09), at(.18), at(.30), at(.45), at(.62), at(.80), at(.92), at(1.02), at(1.16), at(1.34), at(1.54), at(1.74), int(np.searchsorted(Sv, 1.905)), n - 1]; top_ = G[n - 1][:, 2].max(); dz_ = top_ - G[n - 1][:, 2]; ci = pick(G[[at(1.75), n - 1]], 22, .60, 1 + 4.5 * np.exp(-((dz_ - .105) / .040) ** 2)); print('sleeve columns below the wrist top mm', (1000 * dz_[ci]).round().tolist()); Li = list(range(n - 1, int(np.searchsorted(Sv, 1.10)) - 1, -3)); near = lambda x: n + 1 + int(np.abs(Sv[Li] - x).argmin()); inner = [n, near(1.74), near(1.34), R - 1]; thin('Sleeve' + s, np.array(ri + inner), ci); SI[s] = len(ri)
for nme in ('RimArm.L', 'RimArm.R'): thin(nme, even(160, 24), np.array([12, 14, 2, 4]))      # closed: with a raised arm one sees its inner side
for nme in ('RimArm2.L', 'RimArm2.R'): thin(nme, even(160, 24), np.array([12, 0, 4]), open_at=2)
thin('RimNeck', even(160, 24), np.array([12, 14, 2, 4]))
for nme in ('RimWaist1', 'RimWaist2'): thin(nme, even(200, 28), np.array([12, 14, 2, 4]) if nme == 'RimWaist1' else np.array([10, 13, 0, 3, 5])[:4], open_at=3 if nme == 'RimWaist1' else None)
thin('CordRing', even(420, 20), np.array([0, 5, 10, 15])); [thin(k, even(60, 9), np.array([0, 5, 10, 15])) for k in ('Knot0', 'Knot1')]
for k, m in (('CordR', 7), ('CordL', 9)): thin(k, np.unique(np.linspace(0, 199, m).round().astype(int)), np.array([0, 5, 10, 15]))
# ---- funnels: from the rims inwards, rigid with the plate
def funnel(name, L, inward, m=24, scale=.55, depth=.030):
    q = np.asarray(L)[even(len(L), m)]; c = q.mean(0); d = np.asarray(inward, float); a = q; b = c + (q - c) * scale + d * depth; V_ = np.vstack([a, b]); F = [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]; nn = np.cross(V_[F[0][1]] - V_[F[0][0]], V_[F[0][2]] - V_[F[0][0]])
    if nn @ -d < 0: F = [f[::-1] for f in F]                 # it faces out of the opening
    raw(name, V_, F, 'lining')
for s, k in (('.L', 1), ('.R', -1)): funnel('PlugArm' + s, CL['RimArm' + s], (-k, 0, 0), scale=.62, depth=.045)
funnel('PlugWaist', CL['RimWaist2'] - [0, 0, .004], (0, 0, 1), m=28, scale=.80, depth=.018)
# ---- rolls and cord sit on the metal and the robe all round: every cross-section moves in to the surface behind it, no slit to look through
def seat(name, on, sink):
    v = coords(O[name]); q = v.reshape(-1, 4, 3); c = q.mean(1); o = np.c_[c[:, :2] - [0, -.037], 0 * c[:, 0]]; o /= np.linalg.norm(o, axis=1)[:, None]; rad = np.abs(((q - c[:, None]) * o[:, None]).sum(2)).max(1); T_ = [BVHTree.FromObject(O[k], bpy.context.evaluated_depsgraph_get()) for k in on]; mv = np.zeros(len(c))
    for i in range(len(c)):
        h = [t.ray_cast(Vector(c[i] + o[i] * .06), Vector(-o[i])) for t in T_]; d = [x[3] for x in h if x[0] is not None]
        if d: mv[i] = max(0, min(d) - .06 - rad[i] * sink)
    print(name, 'moved in by mm', (mv * 1000).round(1).tolist()); mv = np.maximum(mv, (np.roll(mv, 1) + 2 * mv + np.roll(mv, -1)) / 4); setco(O[name], (q - (o * mv[:, None])[:, None]).reshape(-1, 3)); return c - o * mv[:, None]
bpy.context.view_layer.update(); seat('RimWaist1', ('Cuirass',), .45); w2 = seat('RimWaist2', ('Cuirass', 'Skirt'), .15); seat('CordRing', ('Skirt',), -.05)
v = coords(O['PlugWaist']); an = np.arctan2(w2[:, 0], w2[:, 1] + .037); k = np.argsort(an); rr = np.hypot(w2[:, 0], w2[:, 1] + .037); a = np.arctan2(v[:, 0], v[:, 1] + .037); r_ = np.hypot(v[:, 0], v[:, 1] + .037); g_ = np.minimum(1, np.interp(a, an[k], rr[k], period=2 * np.pi) / np.maximum(r_, 1e-6)); v[:, 0] *= g_; v[:, 1] = -.037 + (v[:, 1] + .037) * g_; setco(O['PlugWaist'], v)
# ---- the robe's collar closes the neck opening: from under the rim up to the skin of the neck, its upper edge 2.5 mm inside the skin
SKB = bvh('Skin'); q = CL['RimNeck'][even(160, 24)]; ctr = np.array([0, -.020, 0]); rows_ = [q - [0, 0, .003]]
for f_, dz in ((.50, .013), (1., .020)):
    r_ = []
    for p_ in q:
        z_ = p_[2] + dz + .010 * (p_[1] > 0); d_ = Vector(((p_ - ctr) * [1, 1, 0]).tolist()).normalized(); h_ = SKB.ray_cast(Vector((0, -.020, z_)) + d_ * .16, -d_); n_ = np.array(h_[0]) - np.array(d_) * .0025; r_.append([*(p_[:2] * (1 - f_) + n_[:2] * f_), z_])
    r_ = np.array(r_); r_ = (np.roll(r_, 1, 0) + 4 * r_ + np.roll(r_, -1, 0)) / 6 if f_ < 1 else r_; rows_.append(r_)
V_ = np.vstack(rows_); F = [(b * 24 + i, b * 24 + (i + 1) % 24, (b + 1) * 24 + (i + 1) % 24, (b + 1) * 24 + i) for b in (0, 1) for i in range(24)]; nn = np.cross(V_[F[0][1]] - V_[F[0][0]], V_[F[0][2]] - V_[F[0][0]]); F = F if nn[2] > 0 else [f[::-1] for f in F]; raw('Collar', V_, F, 'robe'); print('collar: gap rim to neck mm', (1000 * np.linalg.norm(rows_[0] - rows_[2], axis=1)).round().tolist())
# ---- face
NZ = CL['RimNeck'].mean(0); exec(open(P / 'scripts/face_low.py').read()); cage(O['Skin'])
def hidden(c, n):
    if c.z < NZ[2] - .045 and True: return True
    if math.hypot(c.x - NZ[0], c.y - NZ[1]) > .066 and c.z < NZ[2] + .006: return True
    a = abs(c.x)
    if c.z > EZ + .062 and c.y > -.092 or (c.y > -.030 and c.z > EZ - .050) or (a > .0755 and c.z > EZ - .070 and c.y > -.062): return True
    return False
cut(O['Skin'], hidden); eye = np.array([.0296, -.139, EZ])
def face_d(c):
    c = np.array(c); a_ = c * [np.sign(c[0]) or 1, 1, 1]; d = .22 + .45 * (c[2] > EZ - .13) * (c[1] < -.08) + .45 * math.exp(-(np.linalg.norm(a_ - eye) / .022) ** 2) + .40 * math.exp(-(np.linalg.norm(c - [0, -.15, EZ - .07]) / .030) ** 2) + .30 * math.exp(-(np.linalg.norm((a_ - [.010, -.150, EZ + .020]) / [1, 1.6, 1]) / .018) ** 2); return min(d, .97) if c[2] > EZ - .14 else .1
simplify(O['Skin'], 1540, face_d)
v = coords(O['Skin']); nn = normals(O['Skin']); under = np.array([v_[2] > EZ + .045 and HI['Hair'].ray_cast(Vector(v_ - n_ * .010), Vector(n_), .030)[0] is not None for v_, n_ in zip(v, nn)]); v[under] -= nn[under] * .005; lobe = (np.abs(v[:, 0]) > .077) & (v[:, 2] > EZ - .095) & (v[:, 2] < EZ); v[lobe, 0] = np.sign(v[lobe, 0]) * (.077 + (np.abs(v[lobe, 0]) - .077) * .2);      # the stubs of the covered ears lie flat
setco(O["Skin"], v); print('scalp tucked under the hair', int(under.sum()))      # no skin shows through the locks
# ---- collapse
def collapse(name, n, dens=None, fac=.0003):
    o = O[name]; bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); have = len(bm.faces); bm.free()
    if have <= n: return
    for step in (24000, 7000):
        if have > step * 1.2 and step > n * 1.5: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = step / have; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d'); have = len(o.data.polygons)
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True
    if dens: g = o.vertex_groups.new(name='dens'); [g.add([i], float(np.clip(1 - dens(v), 0, 1)), 'REPLACE') for i, v in enumerate(coords(o))]; m.vertex_group = 'dens'; m.vertex_group_factor = fac
    bpy.ops.object.modifier_apply(modifier='d'); o.vertex_groups.clear()
def soften(n, tips):
    me = O[n].data; bm = bmesh.new(); bm.from_mesh(me); vs = [v for v in bm.verts if min(np.linalg.norm(np.array(v.co) - t) for t in tips) < .012]
    for _ in range(8):
        new = [v.co * .4 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .6 for v in vs]
        for v, c in zip(vs, new): v.co = c
    bm.to_mesh(me); bm.free()
for s in ('.L', '.R'):
    w, e = J['wrist' + s][0], J['lowerarm01' + s][0]; ax = (w - e) / np.linalg.norm(w - e); L_ = np.linalg.norm(w - e); cut(O['Hand' + s], lambda c, n: (np.array(c) - w) @ ax < -.190); tips = [J[f'finger{f}-3' + s][1] for f in range(1, 6)]; kn = [J[f'finger{f}-{j}' + s][0] for f in range(1, 6) for j in (1, 2, 3)]; soften('Hand' + s, tips)
    collapse('Hand' + s, 654, lambda c: .20 + .62 * math.exp(-(min(np.linalg.norm(c - t) for t in tips) / .012) ** 2) + .55 * math.exp(-(min(np.linalg.norm(c - t) for t in kn) / .013) ** 2) - .1 * ((c - w) @ ax < -.02))
def inner(c, n):                                            # the side of the hair that faces the scalp is never seen
    if c.z < EZ + .050 or c.y < -.066: return False      # lower down one can look in under the hair
    return BV.ray_cast(c + n * .002, n, .030)[0] is not None
O['Hair'].modifiers.clear(); apply(O['Hair'], 'REMESH', mode='VOXEL', voxel_size=.0028); apply(O['Hair'], 'SMOOTH', factor=.5, iterations=4); cut(O['Hair'], inner); collapse('Cuirass', 1770, lambda c: .18 + .70 * (c[1] < -.03) * (abs(c[0]) < .135) * (c[2] < 1.41)); collapse('Hair', 1480, lambda c: .33 + .12 * (abs(c[0]) < .022) * (c[2] > EZ + .05) + .30 * (c[1] < -.085) * (c[2] > EZ + .05) + .27 * (c[1] < -.02) * (c[2] > EZ - .02) * (abs(c[0]) >= .022) + .3 * (c[2] < 1.44))
v = coords(O['Hair'])                                       # the two front locks end in a point again (the remesh had cut them square)
for k in (1, -1):
    m = (v[:, 0] * k > .045) & (v[:, 0] * k < .100) & (v[:, 1] < -.030); z0 = v[m][:, 2].min(); m &= v[:, 2] < z0 + .034; low = m & (v[:, 2] < z0 + .010); c = v[low].mean(0); s_ = np.clip((v[m][:, 2] - z0) / .034, 0, 1)[:, None]; v[m] = c + (v[m] - c) * np.c_[.22 + .78 * s_, .22 + .78 * s_, np.ones_like(s_)]; print('front lock', k, 'tip z', z0.round(3), int(m.sum()), 'vertices')
setco(O['Hair'], v)
for s in ('.L', '.R'):                                     # both rims of an arm hole are one part
    a, b = O['RimArm' + s], O.pop('RimArm2' + s); V_ = [*coords(a), *coords(b)]; k = len(a.data.vertices); raw('RimArm' + s, V_, [p.vertices[:] for p in a.data.polygons] + [tuple(k + i for i in p.vertices) for p in b.data.polygons], 'rim'); [bpy.data.objects.remove(x) for x in (a, b)]
for s in ('.L', '.R'): thin('Brow' + s, np.array([0, 6, 13, 20, 27, 33, 39]), np.array([0, 4, 8, 12])); cut(O['Shoe' + s], lambda c, n: c.z > .350); collapse('Shoe' + s, 120, lambda c: .3 + .5 * (c[2] < .09))
for s in 'LR': collapse('Skull' + s, 140, lambda c: .3 + .6 * (c[1] < J['neck01'][0][1] - .15))
eyes(O['Skin'], O)
def unfold(name):
    me = O[name].data
    for it in range(30):
        bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bad = set()
        for f in bm.faces:
            m = Vector((0, 0, 0))
            for v in f.verts:
                for q in v.link_faces:
                    if q is not f: m += q.normal * q.calc_area()
            if m.length and f.normal.dot(m.normalized()) < .10: bad |= {v for v in f.verts if not v.is_boundary}
        if it == 0: n0 = len(bad)
        for v in bad: v.co = v.co * .5 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .5
        left = len(bad); bm.to_mesh(me); bm.free()
        if not left: break
    print('unfold', name, n0, '->', left)
for n in ('Hand.L', 'Hand.R', 'Cuirass', 'Hair'): unfold(n)
tot = 0; D = {}; HARD = ('Cuirass', 'Rim')
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); me = o.data; tot += len(me.polygons)
    for p in me.polygons: p.use_smooth = True
    if n.startswith('Cuirass'): me.set_sharp_from_angle(angle=math.radians(48))
    f = np.array([p.vertices[:] for p in me.polygons]); D[n + '|v'] = coords(o); D[n + '|f'] = f; D[n + '|m'] = np.array([me.materials[p.material_index].name for p in me.polygons]); c = np.array([m.diffuse_color[:3] for m in me.materials]); D[n + '|c'] = c[[p.material_index for p in me.polygons]]
np.savez(P / 'work/low.npz', **D); print('LOW', tot, {n: len(o.data.polygons) for n, o in sorted(O.items())}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/game.blend'))
