"""Step 1b2: the simulated tunic without its small ripples, with the broad folds of a heavy robe: swags across the chest, blousing over the belt,
folds around the elbow and along the hanging bell. work/cloth_tunic.blend -> work/drape_tunic.blend."""
exec(open(__file__.replace('drape.py', 'helpers.py')).read())
with bpy.data.libraries.load(str(P / 'work/cloth_tunic.blend')) as (a, b): b.objects = ['Tunic']
o = b.objects[0]; sc.collection.objects.link(o); me = o.data; v = np.array([x.co[:] for x in me.vertices]); e = np.array(me.edge_keys); ec = {}
for p in me.polygons:
    for k in p.edge_keys: ec[k] = ec.get(k, 0) + 1
be = np.array([k for k, c in ec.items() if c == 1]); bnd = np.zeros(len(v), bool); bnd[be.ravel()] = True; e_in = e[~(bnd[e[:, 0]] & bnd[e[:, 1]])]
def lap(v, ed, mask): m = np.zeros_like(v); c = np.zeros(len(v)); [np.add.at(m, ed[:, i], v[ed[:, 1 - i]]) for i in (0, 1)]; [np.add.at(c, ed[:, i], 1) for i in (0, 1)]; k = mask & (c > 0); r = np.zeros_like(v); r[k] = m[k] / c[k][:, None] - v[k]; return r
for it in range(34):
    for lam in (.5, -.515): v = v + lam * lap(v, e_in, ~bnd)
tm = (np.abs(v[:, 0]) < .24) & ~bnd & (v[:, 2] > 1.09)
for it in range(18): v = v + .5 * lap(v, e_in, tm)
me.vertices.foreach_set('co', v.ravel()); me.update()
# the bell of the sleeve is lofted from a ring below the elbow: the simulated one curls at the hem
bm = bmesh.new(); bm.from_mesh(me); tl = bm.verts.layers.float['trim']; T0 = .045
for s, k in (('.L', 1), ('.R', -1)):
    b, w = J['lowerarm01' + s][0], J['wrist' + s][0]; d2 = (w - b) / np.linalg.norm(w - b); LW = np.linalg.norm(w - b); pl = Vector(b + d2 * T0); far = lambda f: f.calc_center_median().x * k > .24 and (f.calc_center_median() - pl).dot(Vector(d2)) > -.06
    fs = [f for f in bm.faces if far(f)]; gs = set(fs)
    for f in fs: gs.update(f.verts); gs.update(f.edges)
    bmesh.ops.bisect_plane(bm, geom=list(gs), dist=1e-6, plane_co=pl, plane_no=Vector(d2)); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x * k > .24 and (f.calc_center_median() - pl).dot(Vector(d2)) > 0], context='FACES')
    on_ = lambda q: q.is_boundary and all(abs((x.co - pl).dot(Vector(d2))) < 2e-4 and x.co.x * k > .24 for x in q.verts); bmesh.ops.subdivide_edges(bm, edges=[q for q in bm.edges if on_(q)], cuts=1)
    ring = [q for q in bm.edges if q.is_boundary and all(abs((x.co - pl).dot(Vector(d2))) < 2e-4 and x.co.x * k > .24 for x in q.verts)]; nx = {}
    for q in ring: a_, b_ = q.verts; nx.setdefault(a_, []).append(b_); nx.setdefault(b_, []).append(a_)
    loop = [ring[0].verts[0]]; pv = None
    while True:
        c = next((x for x in nx[loop[-1]] if x is not pv), None); pv = loop[-1]
        if c is None or c is loop[0]: break
        loop.append(c)
    print('sleeve ring', s, len(loop), 'of', len(nx)); bk_ = np.array([0, 1., 0]); bk_ -= d2 * (bk_ @ d2); bk_ /= np.linalg.norm(bk_); dn = np.array([0, 0, -1.]); dn -= d2 * (dn @ d2); dn /= np.linalg.norm(dn); bd = .75 * bk_ + .66 * dn; bd /= np.linalg.norm(bd); cr = np.cross(d2, bd); r0 = np.array([x.co[:] for x in loop]) - np.array(pl); phi = np.arctan2(r0 @ cr, r0 @ bd); RW = 26; prev = loop
    th = LW * .90 + .135 * ((1 + np.cos(phi)) / 2) ** 1.6; r1 = np.outer(.050 + .112 * np.cos(phi), bd) + np.outer(.082 * np.sin(phi), cr)
    for i_ in range(1, RW + 1):
        u = i_ / RW; m = u ** 1.25; t = T0 + (th - T0) * u; sag = -bd * 0; c = np.array(b) + np.outer(t, d2) + r0 * (1 - m) + r1 * m; new = [bm.verts.new(x) for x in c]
        for x, dd in zip(new, (th - T0) * (1 - u)): x[tl] = float(ss(.0235, .0205, dd))
        for a_ in range(len(loop)): c_ = (a_ + 1) % len(loop); bm.faces.new((prev[a_], prev[c_], new[c_], new[a_]))
        prev = new
bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); v = np.array([x.co[:] for x in me.vertices]); e = np.array(me.edge_keys)
for it in range(6):                                        # the seam
    for lam in (.5, -.515): kk = (np.abs(v[:, 0]) > .30); L_ = np.zeros_like(v); c = np.zeros(len(v)); [np.add.at(L_, e[:, a_], v[e[:, 1 - a_]]) for a_ in (0, 1)]; [np.add.at(c, e[:, a_], 1) for a_ in (0, 1)]; t_ = np.minimum(np.linalg.norm(v - (J['lowerarm01.L'][0] + (J['wrist.L'][0] - J['lowerarm01.L'][0]) * .17), axis=1), np.linalg.norm(v - (J['lowerarm01.R'][0] + (J['wrist.R'][0] - J['lowerarm01.R'][0]) * .17), axis=1)); w_ = ss(.115, .08, t_); v = v + (lam * w_)[:, None] * (L_ / c[:, None] - v)
me.vertices.foreach_set('co', v.ravel()); me.update(); n = np.array([x.normal[:] for x in me.vertices]); x, y, z = v.T; h = np.zeros(len(v))
if len(n) and float((n * (v - v.mean(0)))[np.abs(v[:, 0]) < .2].sum()) < 0: raise SystemExit('normals point in')
fold = lambda ph: (1 - np.abs(np.sin(ph))) ** 1.7 - .30     # narrow ridge, wide valley
tor = ss(.27, .20, np.abs(x)); fr = ss(.25, -.35, n[:, 1]); bk = ss(-.25, .35, n[:, 1]); ns = noise(x * 9, z * 9, 4)
n2 = noise(x * 5 + 2, z * 4, 9); u = z - (2.1 + 1.2 * n2) * x ** 2 - (.02 + .10 * ns) * x; h += .0085 * (.65 + .7 * n2) * fold(u / .078 * math.pi + 1.6 * ns + .4) * tor * fr * ss(1.12, 1.19, z) * ss(1.47, 1.40, z) * (.55 + .45 * np.cos(x * 7 + .4))
u = z - 1.2 * x ** 2 + .05 * x; h += .0065 * fold(u / .088 * math.pi + 1.1 * ns) * tor * bk * ss(1.12, 1.2, z) * ss(1.45, 1.36, z)
h += .016 * np.exp(-((z - 1.150) / .036) ** 2) * ss(.3, .22, np.abs(x)) * (.8 + .35 * np.sin(np.arctan2(y, x) * 9 + 2 * ns)); at = np.arctan2(y + .02, x); h += .005 * np.sin(at * 23 + 2.5 * ns) * ss(1.17, 1.105, z) * ss(1.075, 1.10, z) * (np.abs(x) < .28)
for s, k in (('.L', 1), ('.R', -1)):
    a, b, w = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]; m = ss(.20, .26, x * k)
    d1 = (b - a) / np.linalg.norm(b - a); d2 = (w - b) / np.linalg.norm(w - b); t1 = (v - a) @ d1; t2 = (v - b) @ d2; ax = np.where((t2 > 0)[:, None], b + np.outer(t2, d2), a + np.outer(t1, d1)); r = v - ax; r /= np.linalg.norm(r, axis=1)[:, None]; inn = np.array([-k, 0, 0.]); inn -= d1 * (inn @ d1); inn /= np.linalg.norm(inn); f1 = r @ np.array([0, -1., 0]); an = np.arctan2(r @ inn, f1)
    t = np.where(t2 > 0, t2, t1 - np.linalg.norm(b - a)); h += m * .0068 * fold(t / .050 * math.pi + .9 * np.sin(an + 1) + .8 * ns) * ss(.105, .03, np.abs(t + .01)) * (.45 + .55 * ss(-.4, .8, f1))
    h += m * .0052 * fold((t1 - .03 * np.cos(an)) / .060 * math.pi + ns) * ss(.04, .09, t1) * ss(.20, .15, t1) * (.4 + .6 * ss(-.2, .8, np.abs(np.sin(an))))
    fo = lambda a: 1.5 * np.abs(np.sin(a / 2)) ** 1.4 - .75; h += m * ss(.06, .24, t2) * (.0095 * fo(an * 5 + 7 * t2 + .6 * k + 1.2 * ns) + .0045 * np.sin(an * 3 - 4 * t2 + 2))
v = v + n * h[:, None]
for p in me.polygons: p.use_smooth = True
for i, p in enumerate(v):
    q = BV.find_nearest(Vector(p)); dd = (p - np.array(q[0])) @ np.array(q[1])
    if dd < .009 and np.linalg.norm(p - np.array(q[0])) < .05: v[i] = p + np.array(q[1]) * (.009 - dd)
me.vertices.foreach_set('co', v.ravel()); me.update(); print('DRAPE', v.min(0).round(3), v.max(0).round(3))
bpy.data.objects.remove(body); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/drape_tunic.blend'))
