"""Step 1e: head and neck, both bare arms with their hands in one piece each, the eyes. Detailed surfaces. Writes work/skin.blend."""
exec(open(__file__.replace('skin.py', 'helpers.py')).read())
EZ = J['eye.L'][0][2]; CAGE = []; HC, PRE = {}, {}; at_ = body.data.attributes.new('bid', 'INT', 'POINT'); at_.data.foreach_set('value', np.arange(len(body.data.vertices)))
def piece(name, keep, lv=2):
    me = body.data.copy(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me)
    if name.startswith('Arm'): [o.vertex_groups.new(name=g.name) for g in body.vertex_groups]      # the closed hand keeps the body's own weights: nearest skin would mix fingers that touch
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free(); bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    if name.startswith('Arm'): HC[name] = me.copy()
    if name == 'Skin': b_ = np.empty(len(me.vertices), int); me.attributes['bid'].data.foreach_get('value', b_); CAGE[:] = [len(me.vertices), [tuple(p.vertices) for p in me.polygons], b_]
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = lv; bpy.ops.object.modifier_apply(modifier='s'); PRE[name] = np.array([x.co[:] for x in o.data.vertices]); o.data.materials.clear(); o.data.materials.append(mat('skin'))
    for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
    return o
NK = J['neck01'][0][2]; skin_ = piece('Skin', lambda c: abs(c.x) < .115 and c.z > NK - .075, 3)
ARMCUT = {}                                                # the arm runs on under the vest: this much inside the armhole
for s, k in (('.L', 1), ('.R', -1)):
    A_, E_ = J['upperarm01' + s][0], J['lowerarm01' + s][0]; n_ = Vector((k * .99, 0, .13)).normalized(); p_ = Vector(A_) - n_ * .036; piece('Arm' + s, lambda c: c.x * k > .12 and (c - p_).dot(n_) > 0 and not (c.x * k < .30 and c.z < 1.12))
exec((P / 'scripts/face_low.py').read_text().split('RIM_U')[0].split('import KDTree\n')[1].split('\n', 1)[1])      # the loops of lids, lips and nostrils (vertex numbers of the MakeHuman body)
# --- a hard, handsome face: calm planes on top of the MakeHuman shape. x is taken as |x|, heights count from the eye joint, h is outwards in mm
me_ = skin_.data; v = np.array([x.co[:] for x in me_.vertices]); n = np.array([x.normal[:] for x in me_.vertices]); B0 = np.array([x.co[:] for x in body.data.vertices]) - [0, 0, EZ]
x, z = np.abs(v[:, 0]), v[:, 2] - EZ; fr = ss(-.070, -.100, v[:, 1]) * (z > -.15) * np.clip((.072 - x) / .006, 0, 1); T3 = lambda k: np.array(J[k][1]) - [0, 0, EZ]
gs = lambda d, s: np.exp(-(d / s) ** 2); mc = B0[7188]; wing = T3('levator06.L'); lip = (B0[468, 2] + B0[494, 2]) / 2; Q1 = B0[R1]; EX, EC = (Q1[:, 0].min() + Q1[:, 0].max()) / 2, (Q1[:, 2].min() + Q1[:, 2].max()) / 2; print('eye centre', EX.round(4), EC.round(4), 'lip', lip.round(4), 'corner', mc.round(4), 'wing', wing.round(4))
def line(pts, s, a=1.0):                                   # groove or ridge along a polyline (x, z), fading at both ends
    p = spline(np.c_[np.array(pts), np.zeros(len(pts))], 40)[:, :2]; d = np.hypot(x[:, None] - p[:, 0], z[:, None] - p[:, 1]); i = d.argmin(1); return a * gs(d.min(1), s) * np.sin(np.pi * np.clip((i + 3) / 45, 0, 1)) ** .5
BO_ = [466, 7222, 7219, 7216, 7211, 11953, 7207, 7173, 7172, 7184, 10404]      # border of the upper lip
e_ = np.array([q.vertices[:] for q in me_.edges]); fw_ = np.clip((.021 - x) / .004, 0, 1) * ss(.0006, .0026, z - np.interp(x, B0[BO_, 0], B0[BO_, 2])) * ss(-.0475, -.0500, z) * (v[:, 1] < -.13); y_ = v[:, 1].copy(); cn_ = np.bincount(e_.ravel(), minlength=len(v))
for _ in range(700): a_ = np.bincount(e_[:, 0], y_[e_[:, 1]], len(v)) + np.bincount(e_[:, 1], y_[e_[:, 0]], len(v)); y_ += fw_ * (a_ / cn_ - y_)
print('upper lip: calmed by mm', round(1000 * float(np.abs(y_ - v[:, 1]).max()), 1), 'height mm', round(1000 * (-.048 - lip), 1)); v[:, 1] = y_
h = np.zeros(len(v))
h += line([(.0060, EC + .010), (.0070, EC + .019), (.0060, EC + .030)], .0022, -.55) + line([(.0125, EC + .013), (.0140, EC + .021), (.0125, EC + .030)], .0050, .6)      # a hint of a frown
h += line([(.014, EC + .0145), (.026, EC + .0165), (.040, EC + .0215), (.052, EC + .0180)], .0045, 1.3)                                    # the ridge under the brow: low inside, rising, falling at the temple
h += line([(EX - .015, EC + .0070), (EX - .004, EC + .0118), (EX + .008, EC + .0115), (EX + .017, EC + .0050)], .0019, -.9)                # fold of the upper lid
h += line([(EX - .012, EC - .0110), (EX, EC - .0150), (EX + .013, EC - .0110)], .0030, -.45)                                                # under the eye
h += line([(wing[0] + .003, wing[2] + .002), ((wing[0] + mc[0]) / 2 + .006, (wing[2] + mc[2]) / 2), (mc[0] + .0065, mc[2] + .004)], .0034, -.6) + line([(wing[0] + .010, wing[2] + .002), ((wing[0] + mc[0]) / 2 + .0135, (wing[2] + mc[2]) / 2 + .001), (mc[0] + .014, mc[2] + .004)], .0060, .35)
h += -1.5 * np.exp(-(((x - .047) * .85 + (z + .062) * .35) / .0110) ** 2 - (((z + .062) * .85 - (x - .047) * .35) / .0200) ** 2) + 1.2 * np.exp(-((x - .046) / .012) ** 2 - ((z + .0270) / .0070) ** 2)      # lean cheek under the cheekbone
h += -.8 * gs(np.hypot(x - mc[0] - .001, z - mc[2]), .0034) - .8 * np.exp(-(x / .016) ** 2 - ((z - lip + .0175) / .0050) ** 2)      # corners of the mouth, under the lower lip, philtrum
h += line([(B0[k_, 0], B0[k_, 2] + .0008) for k_ in BO_[::2]], .0013, .45)                              # border of the upper lip
h += -.25 * np.exp(-((z - EC - .0470 - .10 * x) / .0020) ** 2) * ss(.030, .012, x) - .2 * np.exp(-((z - EC - .0580 - .06 * x) / .0020) ** 2) * ss(.028, .010, x)      # two faint lines on the forehead
h += 1.0 * np.exp(-((x - .058) / .010) ** 2 - ((z + .088) / .012) ** 2) + .45 * np.exp(-(x / .0030) ** 2) * ss(-.038, -.030, z) * ss(-.006, -.014, z)      # corner of the jaw, a crisp ridge of the nose
v += n * (h * fr * .001)[:, None]
a_, b_ = np.array([.058, -.012, -.085]), np.array([.013, -.052, -.205])                                                                    # the neck's long muscle, from behind the ear to the collar bones
q = np.c_[x, v[:, 1], z]; t = np.clip((q - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1); c = a_ + np.outer(t, b_ - a_); d = np.linalg.norm((q - c) * [1, .35, 1], axis=1); v += n * (.0026 * gs(d, .0085) * ss(-.080, -.115, z) * (v[:, 1] < .02))[:, None]
# the lids: a calm look, the upper lid a little lower than on the base mesh; the iris stands in the middle, its top under the lid
HW = np.ptp(Q1[:, 0]) / 2; up_ = Q1[:, 2] > np.interp(Q1[:, 0], [Q1[Q1[:, 0].argmin(), 0], Q1[Q1[:, 0].argmax(), 0]], [Q1[Q1[:, 0].argmin(), 2], Q1[Q1[:, 0].argmax(), 2]]); cv = lambda m: (lambda q: np.interp(x, q[:, 0], q[:, 2]))(Q1[m][np.argsort(Q1[m][:, 0])]); u_ = np.clip(1 - ((x - EX) / HW) ** 2, 0, 1); top_, low_ = cv(up_), cv(~up_); mid_ = (top_ + low_) / 2
fr_ = ss(-.110, -.125, v[:, 1]) * u_; v[:, 2] += np.where(z > mid_, -.0024 * np.exp(-(np.maximum(z - top_, 0) / .0046) ** 2), .0008 * np.exp(-(np.maximum(low_ - z, 0) / .0040) ** 2)) * fr_
IRIS, FRONT = np.array([EX - .0002, 0, EZ + EC + .0012]), Q1[:, 1].min() + .0014
me_.vertices.foreach_set('co', v.ravel()); me_.update()
X_ = B0 + [0, 0, EZ]; X_[CAGE[2]] = v[:CAGE[0]]; np.savez(P / 'work/skin_cage.npz', B=B0, X=X_, F=np.array([[CAGE[2][i] for i in f] + [-1] * (4 - len(f)) for f in CAGE[1]]), EZ=EZ, iris=IRIS, front=FRONT)      # all numbers are the body's own
# round fingertips: the base mesh ends them flat
for s in ('.L', '.R'):
    o = bpy.data.objects['Arm' + s]; k = 1 if s == '.L' else -1; q = np.array([w.co[:] for w in o.data.vertices])
    W3 = {g.index: g.name for g in o.vertex_groups if g.name.startswith('finger') and g.name.endswith('-3' + s)}; own = np.array([max(((e.weight, int(W3[e.group][6])) for e in w.groups if e.group in W3), default=(0, 0)) for w in o.data.vertices])
    for f in range(1, 6):
        a, b = J[f'finger{f}-3' + s]; d = (b - a) / np.linalg.norm(b - a); t = (q - b) @ d; r = q - b - np.outer(t, d); rr = np.linalg.norm(r, axis=1); m = (own[:, 1] == f) & (own[:, 0] > .5) & (t > -.016); mb = m & (np.abs(t - t[m].max() + .013) < .003); R0 = np.percentile(rr[mb], 85); te = t[m].max(); l = 1.15 * R0; u = np.clip((t - te + l) / l, 0, 1); lim = R0 * np.sqrt(np.clip(1 - u ** 2, .0, 1)) + .0006; k = np.where(m & (u > 0), np.minimum(1, lim / np.maximum(rr, 1e-6)), 1); q += r * (k - 1)[:, None]
    nq = np.array([w.normal[:] for w in o.data.vertices]); K_ = {f: [J[f'finger{f}-{i}{s}'][0] for i in (1, 2, 3)] for f in range(2, 6)}; wr = J['wrist' + s][0]; cen = np.mean([K_[f][0] for f in K_], 0); al = cen - wr; al /= np.linalg.norm(al); ac = K_[5][0] - K_[2][0]; ac /= np.linalg.norm(ac); dor = np.cross(al, ac); dor /= np.linalg.norm(dor);
    if dor @ (np.mean([K_[f][1] for f in K_], 0) - cen) > 0: dor = -dor      # fingers curl to the palm: the back of the hand is the other side
    fw = np.zeros((len(q), 6)); gi_ = {g.index: int(g.name[6]) for g in o.vertex_groups if g.name.startswith('finger') and g.name.endswith(s)}
    for i_, w_ in enumerate(o.data.vertices):
        for e_ in w_.groups:
            if e_.group in gi_: fw[i_, gi_[e_.group]] += e_.weight
    q += np.outer(fw[:, 2:] @ np.array([-.0016, -.0005, .0006, .0017]), ac)      # the finger roots stand a little apart
    def bump(c, r, a, face): return a * np.exp(-(np.linalg.norm(q - c, axis=1) / r) ** 2) * ss(-.1, .45, nq @ face)
    hh = np.zeros(len(q)); ks = [K_[f][0] for f in range(2, 6)]
    for f in range(2, 6):
        d1 = K_[f][1] - K_[f][0]; d1 /= np.linalg.norm(d1); fd = dor + al * .45; fd /= np.linalg.norm(fd); hh += bump(K_[f][0] + fd * .009, .0100, .0030 if f < 5 else .0025, fd)
        d2 = K_[f][2] - K_[f][1]; d2 /= np.linalg.norm(d2); o2 = d1 - d2; o2 = o2 / np.linalg.norm(o2) if np.linalg.norm(o2) > .15 else dor; hh += bump(K_[f][1] + o2 * .006, .0068, .0017, o2)
        u_ = np.clip((q - K_[f][0]) @ (wr - K_[f][0]) / ((wr - K_[f][0]) @ (wr - K_[f][0])), 0, .75); hh += .0009 * np.exp(-(np.linalg.norm(q - K_[f][0] - np.outer(u_, wr - K_[f][0]) - dor * .011, axis=1) / .0075) ** 2) * ss(.2, .7, nq @ dor)
    for a, b in zip(ks, ks[1:]): hh += bump((a + b) / 2 + dor * .008 + al * .002, .0056, -.0014, dor)
    k = 1 if s == '.L' else -1
    # the arm's forms: lean and strong. t runs along the bone, an is the angle round it: 0 in front, + outwards, 180 behind
    A_, E_ = J['upperarm01' + s][0], J['lowerarm01' + s][0]; d1, d2 = E_ - A_, wr - E_; L1, L2 = np.linalg.norm(d1), np.linalg.norm(d2); d1, d2 = d1 / L1, d2 / L2; t1, t2 = (q - A_) @ d1 / L1, (q - E_) @ d2 / L2; low_ = t2 > 0
    dr = np.where(low_[:, None], d2, d1); c_ = np.where(low_[:, None], E_ + np.outer(t2 * L2, d2), A_ + np.outer(np.minimum(t1, 1) * L1, d1)); fr_ = np.array([0, -1., 0]) - dr * (dr @ [0, -1., 0])[:, None]; fr_ /= np.linalg.norm(fr_, axis=1)[:, None]; ou = np.cross(dr, fr_) * k; ou *= np.sign(ou[:, :1] * k); r_ = q - c_; an = np.degrees(np.arctan2((r_ * ou).sum(1), (r_ * fr_).sum(1))); da = lambda a: (an - a + 180) % 360 - 180
    U = lambda t0, st, a0, sa, h: h * np.exp(-((t1 - t0) / st) ** 2 - (da(a0) / sa) ** 2) * (t1 < 1.02); F_ = lambda t0, st, a0, sa, h: h * np.exp(-((t2 - t0) / st) ** 2 - (da(a0) / sa) ** 2) * ss(-.12, .02, t2)
    arm = U(.56, .17, 4, 44, 4.2) + U(.44, .17, 150, 42, 3.2) + U(.62, .10, 118, 20, 1.6) + U(.10, .16, 80, 50, 1.5) + U(.62, .20, 72, 13, -2.4) + U(.62, .20, -66, 14, -2.0) + U(.40, .055, 88, 36, -1.7) + U(.80, .08, 178, 26, -1.6)
    arm += F_(.17, .13, 48, 34, 3.6) + F_(.24, .15, -58, 40, 2.8) + F_(.30, .24, 100, 26, 1.4) + F_(.40, .26, 12, 13, -1.6) + F_(.34, .28, 146, 11, -1.3) + F_(.93, .035, 150, 26, 2.2) + F_(.86, .10, -14, 8, .8) + F_(.86, .10, 6, 7, -.6)
    ol = E_ - fr_[np.argmin(np.abs(t2))] * .026 + d2 * .004; de = np.linalg.norm(q - ol, axis=1); arm += 3.2 * np.exp(-(de / .013) ** 2); sidev = np.cross(d1, fr_[np.argmin(np.abs(t2))]); arm += sum(-1.5 * np.exp(-(np.linalg.norm(q - ol - sidev * g_, axis=1) / .009) ** 2) for g_ in (.019, -.019)); arm += -1.3 * np.exp(-(((q - E_) @ d1 - .004) / .0035) ** 2 - (da(0) / 48) ** 2)
    hh += .0016 * arm * ss(1.0, .90, t2)
    q += nq * hh[:, None]; print('hand', s, 'back of the hand looks', dor.round(2))
    o.data.vertices.foreach_set('co', q.ravel()); o.data.update()
    pl = bpy.data.objects.new('Arm' + s + 'Plain', HC['Arm' + s]); sc.collection.objects.link(pl); [pl.vertex_groups.new(name=g.name) for g in body.vertex_groups]; bpy.context.view_layer.objects.active = pl; m_ = pl.modifiers.new('s', 'SUBSURF'); m_.levels = 1; pl.select_set(True); bpy.ops.object.modifier_apply(modifier='s'); pl.select_set(False); m_ = pl.data      # one step of the same smooth surface, moved with the knuckles
    from mathutils.kdtree import KDTree; kd = KDTree(len(q)); [kd.insert(x, i) for i, x in enumerate(PRE['Arm' + s])]; kd.balance(); hit = [kd.find(x.co) for x in m_.vertices]; print('hand twin: points', len(hit), 'off the detailed ones by mm at most', round(1000 * max(x[2] for x in hit), 2)); m_.vertices.foreach_set('co', q[[x[1] for x in hit]].ravel()); m_.materials.clear(); m_.materials.append(mat('skin')); m_.update()
    for p in m_.polygons: p.use_smooth = True; p.material_index = 0
for s, k in (('.L', 1), ('.R', -1)):                       # balls behind the lids; the game mesh builds its own patch (face_low.py)
    r = .0140; th = np.linspace(0, math.pi, 17); a = np.linspace(0, 2 * math.pi, 28, endpoint=False); c0 = np.array([k * IRIS[0], FRONT + r, IRIS[2]])
    v, f = grid(np.array([c0 + np.c_[np.cos(a) * math.sin(t) * r, np.full(28, -math.cos(t) * r), np.sin(a) * math.sin(t) * r] for t in th[1:-1]]), cap0=True, cap1=True); o_ = fix(obj('Eye' + s, v, f, 'eye')); o_.data.materials.append(mat('iris'))
    for p_ in o_.data.polygons: p_.material_index = int(p_.center.y < c0[1] - r * math.cos(math.radians(25)))
print('HEAD', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.data.objects.remove(body); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/skin.blend'))
