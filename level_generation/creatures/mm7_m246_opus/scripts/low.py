"""Step 2a: the game mesh. Every part of high.blend is thinned (sheets and tubes by their own rows, the rest by quadric collapse),
spikes are rebuilt from a few triangles, small relief is left to the bake, what other parts always hide goes. Writes work/low.blend."""
exec(open(__file__.replace('low.py', 'helpers.py')).read()); exec(open(__file__.replace('low.py', 'sculpt.py')).read())
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); sc = bpy.context.scene
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; EZ = J['eye.L'][0][2]; WZ = 1.030
BAKED = [n for n in O if n.startswith(('Stripe', 'Cord', 'Sword_')) or n in ('Belt_studs', 'Helmet_studs', 'Bracer_studs.R', 'Scabbard_ring', 'Belt_rim_up', 'Belt_rim_low')]
BV_ = {n: bvh_of(O[n]) for n in ('Vest', 'Trousers', 'Helmet', 'Hair', 'Boot.L', 'Boot.R', 'Greave.L', 'Greave.R', 'Bracer.R', 'Skin', 'Sleeve', 'Pauldron')}
for n in BAKED: bpy.data.objects.remove(O.pop(n))
for n in [n for n in O if n.startswith('LOW_')]:          # built directly as game parts (locks, scabbard)
    o = O.pop(n); n = n[4:]; bpy.data.objects.remove(O.pop(n)); o.name = n; O[n] = o
def cut(n, drop):
    o = O[n]; bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); f = [f for f in bm.faces if drop(np.array(f.calc_center_median()), np.array(f.normal), f.index)]; bmesh.ops.delete(bm, geom=f, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
    if 'grid' in o: del o['grid']
def covered(names, c, n, lim): return any(BV_[x].ray_cast(Vector(c + n * .0005), Vector(n), lim)[0] is not None for x in names)
def rows(name, R2, si_=None, S2=None):
    """Thin a grid by rows and columns; columns are chosen where the section bends."""
    o = O[name]; R, S, cu, cv, c0, c1 = o['grid']; v = arr(o)[:R * S].reshape(R, S, 3)
    if hasattr(R2, '__len__'): ri = np.array(R2)
    else:
        c = v.mean(1); d = np.linalg.norm(np.roll(c, -1, 0) - c, axis=1); d = d if cv else d[:-1]; ri = np.unique(np.linspace(0, R if cv else R - 1, R2 + (1 if cv else 0)).round().astype(int)); ri = ri[ri < R]
    si = np.array(si_) if si_ is not None else np.unique(np.linspace(0, S if cu else S - 1, S2 + (1 if cu else 0)).round().astype(int)); si = si[si < S]; q = v[ri][:, si]; R, S = q.shape[:2]; vv = q.reshape(-1, 3).tolist(); f = []
    for r in range(R if cv else R - 1):
        for s in range(S if cu else S - 1): f.append((r * S + s, r * S + (s + 1) % S, (r + 1) % R * S + (s + 1) % S, (r + 1) % R * S + s))
    if c0: f.append(tuple(range(S))[::-1])
    if c1: f.append(tuple((R - 1) * S + s for s in range(S)))
    old = bvh_of(o); me = bpy.data.meshes.new(name + '_low'); me.from_pydata(vv, [], f); me.materials.append(o.data.materials[0]); o.data = me; me.update(); fl = 0
    for p in me.polygons: h = old.find_nearest(p.center); fl += 1 if h[1].dot(p.normal) > 0 else -1
    if fl < 0: me.flip_normals()
def collapse(name, n, dens=None, fac=.0004):
    o = O[name]; bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); have = len(bm.faces); bm.free()
    if have <= n: return
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True
    if dens:
        g = o.vertex_groups.new(name='dens')
        for v in o.data.vertices: g.add([v.index], float(np.clip(1 - dens(np.array(v.co)), 0, 1)), 'REPLACE')
        m.vertex_group = 'dens'; m.vertex_group_factor = fac; m.invert_vertex_group = False
    bpy.ops.object.modifier_apply(modifier='d')
    if dens: o.vertex_groups.clear()
def plate(name, hid):
    """Drop the inner side of a plate where nobody can look in. The first half of its faces is the outside, the second the inside."""
    R, S = O[name]['grid'][:2]; k = (R - 1) * (S - 1); cut(name, lambda c, n, i: k <= i < 2 * k and hid(c, n))
A = dict(x.split('=') for x in sys.argv[sys.argv.index('--') + 1:] if '=' in x); FAC = float(A.get('fac', .0009)); q = float(A.get('q', 1))
HI = {}
for n in ('Skin', 'Hand.L', 'Trousers', 'Sleeve', 'Vest', 'Pauldron', 'Vambrace', 'Helmet', 'Greave.L', 'Greave.R', 'Lame1', 'Lame2', 'Lame3', 'Boot.L', 'Boot.R'): me = O[n].data; HI[n] = (bvh_of(O[n]), arr(O[n]), nrm(O[n]), [tuple(p.vertices) for p in me.polygons])      # for the normals at the end
# ---- hidden surface
cut('Vest', lambda c, n, i: c[2] < WZ - .012); cut('Trousers', lambda c, n, i: c[2] > WZ + .012 or c[2] < .418)
cut('Skin', lambda c, n, i: (c[2] > EZ + .02 and abs(c[0]) < .092 and covered(['Helmet'], c, n, .05) and (c[2] > EZ + .080 or covered(['Helmet'], c, np.array([n[0], n[1], 0]) + 1e-6, .05) and c[2] > EZ + .072)))      # the neck behind the hair stays: without it one looks into the head from the side
WR = J['wrist.R'][0]; dr = WR - J['lowerarm01.R'][0]; Lr = np.linalg.norm(dr); dr /= Lr; cut('Skin', lambda c, n, i: c[0] < -.4 and -.148 < (c - WR) @ dr < -.024)
WL = J['wrist.L'][0]; dl = WL - J['lowerarm01.L'][0]; dl /= np.linalg.norm(dl); cut('Hand.L', lambda c, n, i: (c - WL) @ dl < -.022)
for s in 'LR':
    b = 'Greave.' + s; cut('Boot.' + s, lambda c, n, i, b=b: c[2] > .449 or (.19 < c[2] < .425 and covered([b], c, n, .035) and covered([b], c + np.array([.012, 0, 0]), n, .04) and covered([b], c - np.array([.012, 0, 0]), n, .04))); plate(b, lambda c, n: c[2] < .455)
def unseen(name, rays=40):                                 # mouth cavity, nostrils, lid folds: no ray gets out
    o = O[name]; t = bvh_of(o); g = np.arange(rays) + .5; ph = np.arccos(1 - 2 * g / rays); th = math.pi * (1 + 5 ** .5) * g; D_ = [Vector(x) for x in np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]]
    def hid(c, n):
        k = 0
        for d in D_:
            if d.dot(n) > .1 and t.ray_cast(c + n * 2e-4, d, .25)[0] is None:
                k += 1
                if k > 1: return False
        return True
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); H = {f.index for f in bm.faces if f.calc_center_median().z > EZ - .13 and f.calc_center_median().y < -.05 and hid(f.calc_center_median(), f.normal)}; drop = []
    while H:
        st = [H.pop()]; comp = []
        while st:
            i = st.pop(); comp.append(i)
            for e in bm.faces[i].edges:
                for w in e.link_faces:
                    if w.index in H: H.discard(w.index); st.append(w.index)
        if len(comp) > 150: drop += comp
    print('cavity faces', len(drop)); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
unseen('Skin')
HR = np.load(P / 'work/hidden_ref.npz'); HB = BVHTree.FromPolygons(HR['v'].tolist(), HR['f'].tolist()); cut('Skin', lambda c, n, i: (lambda h: h[2] is not None and bool(HR['drop'][h[2]]))(HB.find_nearest(Vector(c), .03)))      # under the vest and the helmet, never seen in any clip (hidden.py)
plate('Pauldron', lambda c, n: covered(['Skin', 'Vest', 'Sleeve'], c, n, .035))
for x in ('Lame1', 'Lame2', 'Lame3'): plate(x, lambda c, n: True)
plate('Vambrace', lambda c, n: (c - J['lowerarm01.L'][0]) @ dl > .01)
# ---- thinning
eyes = [J['eye.L'][0], J['eye.R'][0]]; WRa = np.linalg.norm
def skin_d(c):
    if c[0] < -.55 and WRa(c - WR) < .22 and (c - WR) @ dr > -.01: k_ = min(WRa(c - (J[f'finger{q}-1.R'][0] + dr * .010)) for q in range(2, 6)); return .93 if k_ < .022 else .87 if (c - WR) @ dr > .052 else .52                                # sword hand
    if c[2] > EZ - .14 and abs(c[0]) < .16:
        f = c[1] < eyes[0][1] + .045
        if abs(c[0]) > .082 and c[2] > EZ - .075: return .70                                                       # ears
        if not f: return .30
        ax, u = np.array([abs(c[0])]), np.array([c[2] - EZ]); g = lambda x: float(np.exp(-np.asarray(x) ** 2).max())      # edges the game mesh must keep: brow, lids, wings of the nose, fold, lips
        return min(.89, .56 + .30 * max(g(WRa(c - e) / .022) for e in eyes) + .24 * g((u - brow(ax)) / .009) * (ax[0] < .066) + .22 * g((np.hypot(ax - WING[0], u - WING[1]) - .009) / .008) + .16 * g(poly_d(ax, u, FOLD)[0] / .006) + .26 * g((u + .082) / .013) * (ax[0] < .046))
    e = J['lowerarm01.R'][0]
    if c[0] > -.15: return .16 if c[2] > 1.50 else .02
    return .22 + .30 * math.exp(-(WRa(c - e) / .06) ** 2) + .22 * math.exp(-(WRa(c - J['upperarm01.R'][0]) / .09) ** 2)
collapse('Skin', round(2880 * q), skin_d, FAC); cs = [np.array(p_.center) for p_ in O['Skin'].data.polygons]; reg = ['hand' if c[0] < -.55 else 'arm' if c[0] < -.2 else 'ear' if c[2] > EZ - .075 and abs(c[0]) > .082 else 'face' if c[2] > EZ - .14 and c[1] < eyes[0][1] + .045 and abs(c[0]) < .16 else 'head' if c[2] > EZ - .14 else 'trunk' for c in cs]; print('SKIN', {r: reg.count(r) for r in sorted(set(reg))}); collapse('Hand.L', round(640 * q))
collapse('Trousers', round(900 * q), lambda c: .3 + .55 * math.exp(-((c[2] - .555) / .07) ** 2) + .35 * math.exp(-((c[2] - .92) / .07) ** 2)); el, sl = J['lowerarm01.L'][0], J['upperarm01.L'][0]
collapse('Sleeve', round(400 * q), lambda c: .25 + .6 * math.exp(-(WRa(c - el) / .06) ** 2) + .2 * math.exp(-(WRa(c - sl) / .09) ** 2)); collapse('Vest', round(520 * q), lambda c: .3 + .4 * (c[2] > 1.3) * (abs(c[0]) > .11))
for t, m in (('Trim_neck', 24), ('Trim_arm.L', 22), ('Trim_arm.R', 22)): rows(t, m, [0, 3, 6, 9])
for s in 'LR':
    collapse('Boot.' + s, round(340 * q), lambda c: .3 + .4 * (c[2] < .2)); collapse('Sole.' + s, 84); rows('Boot_rim.' + s, [0, 2, 4, 6], S2=14); collapse('Greave.' + s, round(240 * q))
rows('Bracer.R', [0, 2, 5, 6], S2=12); rows('Bracer_rim_low.R', [0, 2, 4, 6], S2=12); rows('Bracer_rim_up.R', [0, 2, 4, 6], S2=12); rows('Bracer_rim_low.L', [0, 2, 4, 6], S2=12)
o = O['Belt']; S = o['grid'][1]; o2 = arr(o)[:4 * S].reshape(4, S, 3); c = o2.mean((0, 1)); si = np.linspace(0, S, 25).round().astype(int)[:-1]; Rr = lambda i, off, dz: (lambda p: np.c_[c[:2] + (p[:, :2] - c[:2]) * (1 + off / np.linalg.norm(p[:, :2] - c[:2], axis=1))[:, None], p[:, 2] + dz])(o2[i][si])
v, f = grid(np.array([Rr(0, 0, -.0055), Rr(1, .0050, -.0050), Rr(2, .0050, .0050), Rr(3, 0, .0055)])); m = o.data.materials[0]; bpy.data.objects.remove(o); O['Belt'] = o = fix(obj('Belt', v, f, 'belt'))
o = O['Baldric']; R_, S_ = o['grid'][:2]; bc = arr(o)[:R_ * S_].reshape(R_, S_, 3).mean(1); dw = np.linalg.norm(np.roll(bc, -1, 0) - bc, axis=1) * (.8 + 2.4 * ss(1.33, 1.42, bc[:, 2])); cw = np.r_[0, np.cumsum(dw)[:-1]]; rows('Baldric', np.unique([int(np.argmin(np.abs(cw - x))) for x in np.linspace(0, dw.sum(), 35)[:-1]]), [0, 2, 7, 9]); cut('Baldric', lambda c, n, i: c[2] < 1.040); rows('Baldric_buckle', 8, S2=4) if O['Baldric_buckle']['grid'][0] >= 8 else None; collapse('Frog', 40)
collapse('Pauldron', round(350 * q)); collapse('Vambrace', round(190 * q)); [collapse(f'Lame{i}', round(92 * q)) for i in (1, 2, 3)]
collapse('Helmet', round(400 * q)); [collapse('Cheek.' + s, 64) for s in 'LR']; rows('Knob', [0, 1, 3, 4, 7, 9, 11, 14], S2=8)
rows('Hair', [2, 7, 8, 14, 22, 32, 41, 47], [i for i in range(113) if i % 14 in (0, 5, 9)]); [collapse('Tusk.' + s, 18) for s in 'LR']

for n in [n for n in O if n.endswith('_spikes') or '_spikes.' in n]:
    o = O[n]; sp = np.array(o['spikes']).reshape(-1, 8); lo = []
    for b in sp:
        d = b[3:6]; x = np.cross(d, (0, 0, 1)); x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-3 else np.array([1., 0, 0]); y = np.cross(d, x); k = 6; a = np.arange(k) * 2 * math.pi / k + .3; ring = b[:3] - d * .003 + np.outer(np.cos(a) * b[6] * 1.10, x) + np.outer(np.sin(a) * b[6] * 1.10, y); lo.append((np.vstack([ring, b[:3] + d * b[7]]), [(i, (i + 1) % k, k) for i in range(k)]))
    vv = np.vstack([l[0] for l in lo]); ff = [tuple(i + 7 * j for i in f) for j, l in enumerate(lo) for f in l[1]]; m = o.data.materials[0]; me = bpy.data.meshes.new(n + '_low'); me.from_pydata(vv.tolist(), [], ff); me.materials.append(m); o.data = me; me.update(); p0 = me.polygons[0]
    if p0.normal.dot(p0.center - Vector(sp[0][:3] + sp[0][3:6] * sp[0][7] * .3)) < 0: me.flip_normals()
def unfold(name):                                          # triangles that the thinning turned over in a fold: relax them
    me = O[name].data
    for it in range(12):
        bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bad = set()
        for f in bm.faces:
            m = Vector((0, 0, 0))
            for v in f.verts:
                for w in v.link_faces:
                    if w is not f: m += w.normal * w.calc_area()
            if m.length and f.normal.dot(m.normalized()) < (.15 if name in ('Vest', 'Trousers', 'Sleeve') else -.2): bad |= {v for v in f.verts if not v.is_boundary}
        for v in sorted(bad, key=lambda q: q.index): v.co = v.co * .4 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .6
        left = len(bad); bm.to_mesh(me); bm.free()
        if not left: break
    if left: print('unfold', name, 'left', left)
for n in ('Vest', 'Trousers', 'Sleeve', 'Skin', 'Hand.L'): unfold(n)
tot = 0
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    if n.split('.')[0] in ('Scabbard', 'Buckle', 'Brow_jewel', 'Sole', 'Baldric_buckle', 'Belt'):      # hard edges
        bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); [setattr(e, 'smooth', not (e.is_manifold and e.calc_face_angle(0) > .7)) for e in bm.edges]; bm.to_mesh(o.data); bm.free()
    tot += len(o.data.polygons)
for n, (t_, hv, hn, hp) in HI.items():                     # shading of the soft parts comes from the detailed surface
    o = O[n]; own = nrm(o); out = own.copy(); v = arr(o)
    for i in range(len(v)):
        h = t_.find_nearest(Vector(v[i]), .02)
        if h[0] is None: continue
        q_ = list(hp[h[2]]); w_ = 1 / (np.linalg.norm(hv[q_] - np.array(h[0]), axis=1) + 1e-5); m_ = (hn[q_] * w_[:, None]).sum(0); m_ /= np.linalg.norm(m_) + 1e-9; k_ = m_ @ own[i]
        if k_ > .35: out[i] = m_
    o.data.normals_split_custom_set_from_vertices(out.tolist())
print('LOW', tot, {n: len(o.data.polygons) for n, o in sorted(O.items())}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/low.blend'))
