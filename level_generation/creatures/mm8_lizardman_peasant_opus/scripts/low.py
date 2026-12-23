"""Step 2: collects all parts in work/high.blend (detailed) and builds the game mesh work/low.blend: skin, head and tunic thinned with more triangles at joints, face and hands,
sheets, tubes and claws from their own rows, hidden skin removed."""
exec(open(__file__.replace('low.py', 'helpers.py')).read()); bpy.ops.wm.read_factory_settings(use_empty=True); J = {k: np.array(v) for k, v in json.loads((P / 'work/body_joints.json').read_text()).items()}; DG = json.loads((P / 'work/digits.json').read_text()); A_ = dict(x.split('=') for x in ARG); LO = '_lo'
def load(f, pre=None):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if pre is None or n.startswith(pre)]
    for o in b.objects:
        bpy.context.scene.collection.objects.link(o)
        for i, m in enumerate(o.data.materials): o.data.materials[i] = mat(m.name.split('.')[0])
    return b.objects
for f in ('head', 'skin', 'tunic', 'garments'): load(f)
HG = bpy.data.objects['HeadGame']; bpy.context.scene.collection.objects.unlink(HG)
lows = {o.name[:-3]: o for o in bpy.data.objects if o.name.endswith(LO)}; hidden = [o for o in lows.values()] + [bpy.data.objects[n] for n in ('SkinPlain', 'HeadPlain')]
for o in hidden: o.hide_render = True
O = dict(lows); D = bpy.data.objects
def tree(o): return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
def cut(o, drop):
    bm = bmesh.new(); bm.from_mesh(o.data); f = [f for f in bm.faces if drop(np.array(f.calc_center_median()), f.normal)]; bmesh.ops.delete(bm, geom=f, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
for o in (): pass
BT, BS_, BG, BK = tree(D['Tunic']), tree(D['Scarf']), tree(D['Skirt']), tree(D['Belt'])
bm = bmesh.new(); bm.from_mesh(D['Tunic'].data); rim = np.array([((e.verts[0].co + e.verts[1].co) / 2)[:] for e in bm.edges if e.is_boundary]); bm.free(); rim = rim[rim[:, 2] > 1.08]
def in_tunic(c, n):
    if c[2] > 1.45 or c[2] < 1.0 or abs(c[0]) > .19: return False
    return BT.ray_cast(Vector(c) + n * .0004, n, .09)[0] is not None and np.linalg.norm(rim - c, axis=1).min() > .048
top = 1.36
for sk_ in ('SkinPlain', 'Skin'): cut(D[sk_], lambda c, n: in_tunic(c, n) or (.935 < c[2] < 1.09 and abs(c[0]) < .20) or (c[2] > top and abs(c[0]) < .075) or (c[2] > 1.33 and abs(c[0]) < .06 and c[1] > .06))
zs = 0
for hd_ in ('HeadPlain', 'Head', 'HeadGame'): cut(D[hd_], lambda c, n: c[2] < 1.280 + .110 * ss(-.02, .08, c[1]))
HG.use_fake_user = True; save('high'); bpy.context.scene.collection.objects.link(HG)
for n, s in (('Skin', 'SkinPlain'), ('Head', 'HeadPlain')): bpy.data.objects.remove(D[n]); O[n] = D[s]
O['Tunic'] = D['Tunic']; bpy.data.objects.remove(D['HeadPlain']); O['Head'] = HG
# the pocket of the mouth keeps only what the open jaw shows
def collapse(o, n, dens=None, fac=.0003):
    bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); have = len(bm.faces); bm.free()
    if have <= n: return
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True
    if dens:
        g = o.vertex_groups.new(name='dens'); d = dens(verts(o))
        for i, x in enumerate(d): g.add([i], float(np.clip(1 - x, 0, 1)), 'REPLACE')
        m.vertex_group = 'dens'; m.vertex_group_factor = fac
    bpy.ops.object.modifier_apply(modifier='d'); o.vertex_groups.clear()
ax = lambda v: np.abs(v[:, 0]); g3 = lambda v, p, r: np.exp(-(np.linalg.norm(np.c_[ax(v), v[:, 1:]] - np.abs(p) * [1, np.sign(p[1]), 1], axis=1) / r) ** 2)
eye = verts(D['Eye.L']).mean(0); W_, E_, K_, S_, F_ = (J[k + '.L'] for k in ('wrist', 'lowerarm01', 'lowerleg01', 'upperarm01', 'foot'))
TIPS = np.array([p[3] for k, p in DG.items()]); TIP = lambda v: np.max([np.exp(-(np.linalg.norm(v - q, axis=1) / .016) ** 4) for q in TIPS], 0)
collapse(O['Skin'], int(A_.get('skin', 2950)), lambda v: .17 + .56 * (ax(v) > .335) * (v[:, 2] < .93) + .45 * g3(v, E_, .07) + .45 * g3(v, K_, .10) + .40 * g3(v, S_, .08) + .42 * (v[:, 2] < .11) + .2 * g3(v, W_, .05) + .16 * TIP(v))
collapse(O['Tunic'], int(A_.get('tunic', 1050)), lambda v: .25 + .4 * (v[:, 2] < 1.16) + .3 * (ax(v) > .11))
def thin(n, S, rows, cols, name=None):                     # a lofted tube with its two cap points: keep some rows and columns
    o = D[n]; v = verts(o); R = (len(v) - 2) // S; g = v[:R * S].reshape(R, S, 3)[np.array(rows) % R][:, ::S // cols]; c0 = rows[0] == 0 and 0; vv, f = grid(g); tip = g[-1].mean(0); m = o.data.materials[0].name; k = len(vv); vv = np.vstack([vv, tip]); q = (len(rows) - 1) * cols; f = list(f) + [(k, q + (s + 1) % cols, q + s) for s in range(cols)]; bpy.data.objects.remove(o); O[n] = obj(n, vv, f, m); O[n].name = n
for n in [o.name for o in bpy.data.objects if o.name.startswith('Claw_')]: thin(n, 12, [0, 6, -1], 6 if 'Toe' in n else 4)
for s in 'LR':
    for i in (0, 1): thin(f'Fang{i}.{s}', 12, [0, 4, 8, -1], 6)
    for i in range(4): thin(f'Tooth{i}.{s}', 8, [0, -1], 4)
    thin(f'FinSpine.{s}', 16, [0, 22, 48, 80, 112, 144, 176, 200, 219], 8)
    for i in range(1, 5): bpy.data.objects.remove(D[f'FinRib{i}.{s}'])
    d = np.load(P / 'work/fin.npz'); mem, nm, NV = d['mem'], d['nm'], int(d['nv']); ri = [b * NV + j for b in range(5) for j in (0, 3, 7, 10)] + [5 * NV]; ci = [0, 10, 20, 30, 39]; M = np.array([1 if s == 'L' else -1, 1, 1])
    rv, rf = [], []
    for i in range(1, 5):                                  # four ribs that carry the outline
        c = d['ribs'][i][[0, 10, 20, 30, 39]]; t_ = unit(np.gradient(c, axis=0)); n_ = nm[i * NV][[0, 10, 20, 30, 39]]; b_ = np.cross(t_, n_); rr_ = .0072 * (1 - np.array([0, .25, .5, .75, 1])) ** .6; k0 = len(rv); rv += [c[q] + (n_[q] * math.cos(a) + b_[q] * math.sin(a)) * rr_[q] for q in range(4) for a in np.arange(4) * math.pi / 2] + [c[4] + t_[4] * .004]; rf += [(k0 + 4 * q + a, k0 + 4 * q + (a + 1) % 4, k0 + 4 * q + 4 + (a + 1) % 4, k0 + 4 * q + 4 + a) for q in range(3) for a in range(4)] + [(k0 + 12 + a, k0 + 12 + (a + 1) % 4, k0 + 16) for a in range(4)]
    O[f'FinRib.{s}'] = o = obj('z', np.array(rv) * M, rf, 'skin'); o.name = f'FinRib.{s}'
    lift = np.array([.0004 for r in ri])[:, None, None] * np.array([1, .9, .7, .5, .2])[None, :, None]; A = ((mem + nm * .0012)[ri][:, ci] + nm[ri][:, ci] * lift) * M; B = ((mem - nm * .0012)[ri][:, ci] - nm[ri][:, ci] * lift) * M; B[:, -1] = A[:, -1] - nm[ri][:, ci][:, -1] * M * 2.5e-5; R, C = A.shape[:2]; vv = np.concatenate([A.reshape(-1, 3), B.reshape(-1, 3)]); q = R * C; f = []
    ed = lambda r, c: r * C + c
    for r in range(R - 1):
        for c in range(C - 1): f.append((ed(r, c), ed(r, c + 1), ed(r + 1, c + 1), ed(r + 1, c))); b = [q + ed(r + 1, c), q + ed(r + 1, c + 1), q + ed(r, c + 1), q + ed(r, c)]; f.append(b)
    f += [(ed(R - 1, c), ed(R - 1, c + 1), q + ed(R - 1, c + 1), q + ed(R - 1, c)) for c in range(C - 1)]; nf = nm[ri][:, ci].reshape(-1, 3) * M; NN = np.concatenate([nf, -nf])
    for i, x in enumerate(f):
        a = vv[list(x)]; w_ = np.cross(a[2] - a[0], a[3] - a[1]); top = i < 2 * (R - 1) * (C - 1)
        if top and w_ @ (NN[x[0]] if i % 2 == 0 else NN[q]) * 1.0 < 0 and i % 2 == 0: f[i] = x[::-1]
        elif top and i % 2 == 1 and w_ @ (-nf[x[0] % q]) < 0: f[i] = x[::-1]
    mid = A.reshape(-1, 3).mean(0); rimq = [(ed(r, 0), ed(r + 1, 0), q + ed(r + 1, 0), q + ed(r, 0)) for r in range(R - 1)] + [(ed(0, c), ed(0, c + 1), q + ed(0, c + 1), q + ed(0, c)) for c in range(C - 1)]      # the root and the edge under the spine are closed too
    f, last_ = f[:-(C - 1)], f[-(C - 1):]; vv = list(vv)      # every rim strip has points of its own, so the two sheets keep clean normals
    for strip in (rimq[:R - 1], rimq[R - 1:], last_):         # 0.03 mm off the sheets: the UV tool welds what coincides
        a = np.array([vv[i] for i in strip[0]]); w_ = np.cross(a[2] - a[0], a[3] - a[1]); w_ /= np.linalg.norm(w_) + 1e-12; back_ = w_ @ (a.mean(0) - mid) < 0; own_ = {}
        for x in strip:
            for i in x:
                if i not in own_: own_[i] = len(vv); vv.append(np.array(vv[i]) + unit(np.array(vv[i]) - mid) * 3e-5)
            q_ = tuple(own_[i] for i in x); f.append(q_[::-1] if back_ else q_)
    vv = np.array(vv)
    bpy.data.objects.remove(D[f'Fin.{s}']); O[f'Fin.{s}'] = o = obj('x', vv, f, 'membrane', fix=False); o.name = f'Fin.{s}'
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bm.to_mesh(o.data); bm.free()
    e = D[f'Eye.{s}']; v = verts(e); S = 48; g = v[:28 * S].reshape(28, S, 3)[[4, 10, 18]][:, ::6]; vv, f = grid(g, cap0=True); bpy.data.objects.remove(e); O[f'Eye.{s}'] = o = obj('y', vv, f, 'eye'); o.name = f'Eye.{s}'
keep = {o.name for o in O.values()}
for o in list(bpy.data.objects):
    if o.name not in keep: bpy.data.objects.remove(o)
def unfold(o):
    me = o.data; first = None
    for it in range(12):
        bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bad = set()
        for f in bm.faces:
            m = Vector((0, 0, 0))
            for v in f.verts:
                for q in v.link_faces:
                    if q is not f: m += q.normal * q.calc_area()
            if m.length and f.normal.dot(m.normalized()) < .10: bad |= {v for v in f.verts if not v.is_boundary}
        first = len(bad) if first is None else first
        for v in bad: v.co = v.co * .4 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .6
        bm.to_mesh(me); bm.free()
        if not bad: break
    print('unfold', o.name, first, '->', len(bad))
for n in ('Skin', 'Tunic'): unfold(O[n])
o = O['Skin']; v = verts(o); RE = dict(Finger1=.0100, Finger2=.0104, Finger3=.0094, Thumb=.0105, Toe1=.0159, Toe2=.0172, Toe3=.0168, Toe4=.0150); nt = 0      # the last ring of every finger and toe runs into its claw
for k, p in DG.items():
    p = np.array(p); e = unit(p[3] - p[2]); r = RE[k.split('_')[0]]; q = v - p[3]; u = q @ e; rad = q - np.outer(u, e); l = np.linalg.norm(rad, axis=1); m = (np.linalg.norm(q, axis=1) < 1.9 * r) & (u > -1.0 * r); lim_ = r * np.interp(u[m] / r, [-1.0, -.4, .1], [1.0, .84, .62]); v[m] = p[3] + np.outer(np.minimum(u[m], .12 * r), e) + rad[m] * np.minimum(1, lim_ / np.maximum(l[m], 1e-6))[:, None]; nt += m.sum()
setv(o, v); print('digit ends tapered', nt, 'points')
o = O['Tunic']; v = verts(o); d_ = np.array([np.linalg.norm(rim - x, axis=1).min() for x in v]); setv(o, v - norms(o) * (.0048 * (1 - ss(.020, .036, d_)))[:, None])      # the cloth stays under its binding
cnt = {}
for n, o in sorted(O.items()):
    o.name = n; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.hide_render = False; cnt[n] = len(o.data.polygons)
    for p in o.data.polygons: p.use_smooth = True
g = {}
for n, c in cnt.items(): k = n.split('.')[0].rstrip('0123456789').split('_')[0]; g[k] = g.get(k, 0) + c
print('LOW', sum(cnt.values()), g); save('low')
