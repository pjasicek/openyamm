"""Step 1e: head, neck and chest skin, both hands, the eyes. Detailed surfaces. Writes work/head.blend."""
exec(open(__file__.replace('head.py', 'helpers.py')).read())
EZ = J['eye.L'][0][2]; CAGE = []
def piece(name, keep, lv=2):
    me = body.data.copy(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me)
    if name.startswith('Hand'): [o.vertex_groups.new(name=g.name) for g in body.vertex_groups]      # the closed hand keeps the body's own weights: nearest skin would mix fingers that touch
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (f.index in keep if isinstance(keep, set) else keep(f.calc_center_median()))], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free(); bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    if name == 'Skin': CAGE[:] = [len(me.vertices), [tuple(p.vertices) for p in me.polygons]]
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = lv; bpy.ops.object.modifier_apply(modifier='s'); o.data.materials.clear(); o.data.materials.append(mat('skin'))
    for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
    return o
skin_ = piece('Skin', set(np.load(P / 'scripts/skin_faces.npy').tolist()), 3)
for s, k in (('.L', 1), ('.R', -1)):
    w, e = J['wrist' + s][0], J['lowerarm01' + s][0]; d = Vector((w - e) / np.linalg.norm(w - e)); wv = Vector(w); piece('Hand' + s, lambda c: c.x * k > .25 and c.z > .6 and (c - wv).dot(d) >-.188 and (c - wv).length < .30)
LIDS = (-.0008, -.0005)
# --- a weathered, stern old man: planes and lines on top of the MakeHuman shape. x is taken as |x|, heights count from the eyes, h is outwards in mm
me_ = skin_.data; v = np.array([x.co[:] for x in me_.vertices]); n = np.array([x.normal[:] for x in me_.vertices]); x, z = np.abs(v[:, 0]), v[:, 2] - EZ; fr = ss(-.075, -.105, v[:, 1]) * (z > -.16) * (EARX := np.clip((.074 - x) / .006, 0, 1)); L3 = lambda k: np.array(J[k][0]) - [0, 0, EZ]; T3 = lambda k: np.array(J[k][1]) - [0, 0, EZ]
gs = lambda d, s: np.exp(-(d / s) ** 2); mc = T3('levator05.L'); wing = T3('levator06.L'); lip = T3('oris01')[2]; ey = L3('eye.L'); br = L3('oculi01.L')      # corner of the mouth, wing of the nose, line of the lips, eye, brow
def line(pts, s, a=1.0):                                   # groove or ridge along a polyline (x, z), fading at both ends
    p = spline(np.c_[np.array(pts), np.zeros(len(pts))], 40)[:, :2]; d = np.hypot(x[:, None] - p[:, 0], z[:, None] - p[:, 1]); i = d.argmin(1); return a * gs(d.min(1), s) * np.sin(np.pi * np.clip((i + 3) / 45, 0, 1)) ** .5
h = np.zeros(len(v))
h += line([(.0065, .006), (.0078, .019), (.0066, .037)], .0024, -3.0) + line([(.0135, .010), (.0150, .020), (.0125, .032)], .0045, 2.0)      # two frown furrows, the flesh of the brow bunches beside them
h += line([(.0, .0035), (.006, .0045), (.010, .003)], .0020, -1.1)                                                                          # crease over the root of the nose
h += line([(.006, .0105), (.016, .0125), (.029, .0180), (.043, .0240), (.055, .0215)], .0056, 3.1) + line([(.004, .0200), (.016, .0225), (.030, .0290), (.045, .0350)], .0060, -1.5)      # the brow: a heavy ridge, low at the nose and rising outwards, with a dip above it
h += 2.6 * np.exp(-((x - .0095) / .0050) ** 2 - ((z - .0125) / .0060) ** 2) - 1.9 * np.exp(-(x / .0026) ** 2 - ((z - .0130) / .0085) ** 2)      # knots of the frown and the fold between them
h += line([(ey[0] - .015, .0045), (ey[0] - .004, .0105), (ey[0] + .008, .0105), (ey[0] + .018, .0030)], .0021, -1.7)                      # fold of the upper lid
h += line([(ey[0] - .013, -.0125), (ey[0], -.0170), (ey[0] + .014, -.0125)], .0026, -1.8) + line([(ey[0] - .012, -.0215), (ey[0] + .002, -.0265), (ey[0] + .017, -.0215)], .0042, 1.7) + line([(ey[0] - .010, -.0270), (ey[0] + .003, -.0320), (ey[0] + .019, -.0275)], .0026, -.9)      # bags under the eye
h += line([(wing[0] + .003, wing[2] + .002), ((wing[0] + mc[0]) / 2 + .006, (wing[2] + mc[2]) / 2), (mc[0] + .0065, mc[2] + .004)], .0036, -3.5) + line([(wing[0] + .010, wing[2] + .002), ((wing[0] + mc[0]) / 2 + .0135, (wing[2] + mc[2]) / 2 + .001), (mc[0] + .014, mc[2] + .004)], .0062, 2.6)
h += -4.4 * np.exp(-(((x - .047) * .85 + (z + .058) * .35) / .0100) ** 2 - (((z + .058) * .85 - (x - .047) * .35) / .0190) ** 2) + 2.0 * np.exp(-((x - .046) / .012) ** 2 - ((z + .0225) / .0065) ** 2)      # hollow cheek under a sharp cheekbone
h += -1.4 * gs(np.hypot(x - mc[0] - .001, z - mc[2]), .0036) - 1.7 * np.exp(-(x / .015) ** 2 - ((z - lip + .0185) / .0042) ** 2) - .5 * np.exp(-(x / .0030) ** 2 - ((z - lip - .0165) / .0055) ** 2) + .3 * np.exp(-((x - .0050) / .0020) ** 2 - ((z - lip - .0155) / .0055) ** 2)      # corners of the mouth, under the lower lip, philtrum
h += 1.5 * np.exp(-((np.hypot(x / .027, (z - lip + .004) / .0215) - 1) / .24) ** 2) * ss(-.050, -.056, z) + 2.4 * np.exp(-(x / .0145) ** 2 - ((z - lip + .0315) / .0095) ** 2) - 1.0 * np.exp(-(x / .0022) ** 2 - ((z - lip + .034) / .007) ** 2)      # the fleshy ring round the mouth (pale in the sprite), a strong cleft chin
h += -2.6 * np.exp(-((x - ey[0] + .001) / .0185) ** 2 - ((z + .001) / .0105) ** 2) - 1.6 * np.exp(-((x - .0135) / .0055) ** 2 - ((z - .001) / .0075) ** 2)      # the eyes lie deep under the ridge
h += line([(.0, lip + .0085), (.0050, lip + .0105), (.0130, lip + .0070), (.0215, lip + .0005)], .0016, .6)                              # border of the upper lip
for z0_, a_h, sl, w_h in ((.0430, -1.0, .16, .034), (.0545, -1.1, .08, .038), (.0665, -.8, .02, .034)): wv = .0011 * np.sin(120 * x + 90 * z0_); h += a_h * np.exp(-((z - z0_ - sl * x * (x < .03) - .0048 * (x >= .03) * sl / .16 - wv) / .0021) ** 2) * ss(w_h + .012, w_h - .010, x) - a_h * .45 * np.exp(-((z - z0_ - .0055 - sl * x * (x < .03) - .0048 * (x >= .03) * sl / .16 - wv) / .0036) ** 2) * ss(w_h + .012, w_h - .010, x)      # three lines on the forehead
for a_c in (-.35, .05, .45): h += line([(ey[0] + .0215, .001 + .004 * a_c), (ey[0] + .0275, .001 + .010 * a_c), (ey[0] + .0330, .001 + .019 * a_c)], .0014, -.7)      # crow's feet
h += 1.6 * np.exp(-((x - .058) / .010) ** 2 - ((z + .092) / .012) ** 2) + .8 * np.exp(-(x / .0030) ** 2) * ss(-.036, -.028, z) * ss(-.004, -.012, z)      # corner of the jaw, a crisp ridge of the nose
v += n * (h * fr * .001)[:, None]
bw_ = np.exp(-((z - np.interp(x, [0, .010, .030, .050], [.0105, .0115, .0175, .0225])) / .0085) ** 2) * ss(.062, .046, x) * fr; v[:, 2] -= .0036 * bw_ * ss(.052, .012, x); v[:, 1] -= .0012 * bw_      # the frown pulls the brows down and together, over the inner half of the eyes
a_, b_ = np.array([.058, -.012, -.085]), np.array([.013, -.052, -.205])                                                                    # the neck's long muscle, from behind the ear to the collar bones
q = np.c_[x, v[:, 1], z]; t = np.clip((q - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1); c = a_ + np.outer(t, b_ - a_); d = np.linalg.norm((q - c) * [1, .35, 1], axis=1); v += n * (.0036 * gs(d, .0085) * ss(-.080, -.115, z) * (v[:, 1] < .02))[:, None]
# the lids: the opening is a little lower than the base mesh's, a calm look under the frown; the iris stands in its middle
RING = [int(q) for q in __import__('re').search(r'R1 = \[(.*?)\]', (P / 'scripts/face_low.py').read_text()).group(1).split(',')]; p0 = v[RING].copy(); cx = (p0[:, 0].min() + p0[:, 0].max()) / 2; print('LID ring (x, y, z-EZ) mm', [tuple((1000 * (q - [0, 0, EZ])).round(1)) for q in p0])
zl = np.interp(x, [p0[:, 0].min(), p0[:, 0].max()], [p0[p0[:, 0].argmin(), 2] - EZ, p0[p0[:, 0].argmax(), 2] - EZ]); HW = (p0[:, 0].max() - p0[:, 0].min()) / 2; u_ = np.clip(1 - ((x - cx) / HW) ** 2, 0, 1); yl = np.median(p0[:, 1])
fr_ = np.exp(-((z - zl) / .0075) ** 2) * ss(yl + .012, yl + .004, v[:, 1]) * u_; v[:, 2] += np.where(z > zl, -LIDS[0], LIDS[1]) * fr_      # heavy lids: the opening is a narrow bar, as in the sprite
p0 = v[RING]; IRIS = np.array([cx + .0002, 0, (p0[:, 2].max() + p0[:, 2].min()) / 2 + .0006]); r = .0140; FRONT = float(np.percentile(p0[:, 1] - r + np.sqrt(np.maximum(r * r - (p0[:, 0] - IRIS[0]) ** 2 - (p0[:, 2] - IRIS[2]) ** 2, 0)), 55)) + .0004; print('IRIS', IRIS.round(4), 'FRONT', round(FRONT, 4), 'opening mm', (1000 * np.ptp(p0, 0)).round(1))
me_.vertices.foreach_set('co', v.ravel()); me_.update()
np.savez(P / 'work/skin_cage.npz', X=v[:CAGE[0]], F=np.array([list(f) + [-1] * (4 - len(f)) for f in CAGE[1]]), EZ=EZ, iris=IRIS, front=FRONT)      # the subdivision keeps the base mesh's own vertices first
# round fingertips: the base mesh ends them flat
for s in ('.L', '.R'):
    o = bpy.data.objects['Hand' + s]; q = np.array([w.co[:] for w in o.data.vertices])
    W3 = {g.index: g.name for g in o.vertex_groups if g.name.startswith('finger') and g.name.endswith('-3' + s)}; own = np.array([max(((e.weight, int(W3[e.group][6])) for e in w.groups if e.group in W3), default=(0, 0)) for w in o.data.vertices])
    for f in range(1, 6):
        a, b = J[f'finger{f}-3' + s]; d = (b - a) / np.linalg.norm(b - a); t = (q - b) @ d; r = q - b - np.outer(t, d); rr = np.linalg.norm(r, axis=1); m = (own[:, 1] == f) & (own[:, 0] > .5) & (t > -.016); mb = m & (np.abs(t - t[m].max() + .013) < .003); R0 = np.percentile(rr[mb], 85); te = t[m].max(); l = 1.15 * R0; u = np.clip((t - te + l) / l, 0, 1); lim = R0 * np.sqrt(np.clip(1 - u ** 2, .0, 1)) + .0006; k = np.where(m & (u > 0), np.minimum(1, lim / np.maximum(rr, 1e-6)), 1); q += r * (k - 1)[:, None]
    # an old man's hand: thin between the joints, thick at them, tendons on the back with hollows between, nails
    k_ = 1 if s == '.L' else -1; kn = [J[f'finger{i}-1' + s][0] for i in (2, 3, 4, 5)]; wr = J['wrist' + s][0]; F_ = np.mean(kn, 0) - wr; HL = np.linalg.norm(F_); F_ = F_ / HL; T_ = kn[0] - kn[3]; T_ = T_ - F_ * (T_ @ F_); T_ /= np.linalg.norm(T_); D_ = -np.cross(F_, T_) * k_      # out of the back of the hand
    me = o.data; me.vertices.foreach_set('co', q.ravel()); me.update(); nn = np.array([w.normal[:] for w in me.vertices]); dor = np.clip(nn @ D_, 0, 1); best = np.full(len(q), 9.); sc_ = np.zeros(len(q)); bump = np.zeros(len(q)); nail = np.zeros(len(q))
    for f in range(1, 6):
        for i in (1, 2, 3):
            a, b = J[f'finger{f}-{i}' + s]; L_ = np.linalg.norm(b - a); d = (b - a) / L_; t = (q - a) @ d / L_; r = np.linalg.norm(q - a - np.outer((q - a) @ d, d), axis=1); m = (t > -.05) & (t < 1.05) & (r < .014) & (r < best); best[m] = r[m]; sc_[m] = -.15 * np.sin(np.pi * np.clip(t[m], 0, 1)) ** 2 * (.7 if i == 3 else 1) * (1 if i > 1 or f == 1 else ss(.12, .4, t[m]))
            if f > 1 or i > 1: bump = np.maximum(bump, np.exp(-(np.linalg.norm(q - a, axis=1) / (.0125 if i == 1 else .0095)) ** 2 * 1.0) * (.0024 if i == 1 else .0013))
            if i == 3: u_ = (q - b) @ d; c_ = np.cross(d, D_); c_ /= np.linalg.norm(c_); w_ = np.abs((q - b) @ c_); nail = np.maximum(nail, ss(-.0165, -.0150, u_) * ss(.0052, .0042, w_) * (dor > .35) * (r < .012))
    ax_ = [(a, J[f'finger{f}-1' + s][0], d) for f, a, d in ((2, wr + T_ * .009, 1), (3, wr + T_ * .003, 1), (4, wr - T_ * .003, 1), (5, wr - T_ * .009, 1))]; ten = np.zeros(len(q)); al = (q - wr) @ F_ / HL
    for a, b, _ in ax_: d = (b - a) / np.linalg.norm(b - a); w_ = np.linalg.norm(np.cross(q - a, d) - 0, axis=1); la = np.abs((q - a - np.outer((q - a) @ d, d)) @ T_); ten = np.maximum(ten, np.exp(-(la / .0034) ** 2))
    env = ss(.02, .30, al) * ss(1.12, .92, al) * dor; q = q + np.outer(env * (.0030 * ten - .0016) + bump * dor + nail * .0006, D_)
    for f in range(1, 6):
        for i in (1, 2, 3): a, b = J[f'finger{f}-{i}' + s]; d = (b - a) / np.linalg.norm(b - a); r = q - a - np.outer((q - a) @ d, d); t = (q - a) @ d / np.linalg.norm(b - a); m = (np.abs(np.linalg.norm(r, axis=1) - best) < .004) & (t > 0) & (t <= 1) & (np.linalg.norm(r, axis=1) < .0135); q[m] += r[m] * sc_[m][:, None]; sc_[m] = 0
    o.data.vertices.foreach_set('co', q.ravel()); o.data.update()
for s, k in (('.L', 1), ('.R', -1)):                       # balls behind the lids; the game mesh builds its own patch (face_low.py)
    r = .0140; th = np.linspace(0, math.pi, 17); a = np.linspace(0, 2 * math.pi, 28, endpoint=False); c0 = np.array([k * IRIS[0], FRONT + r, IRIS[2]])
    v, f = grid(np.array([c0 + np.c_[np.cos(a) * math.sin(t) * r, np.full(28, -math.cos(t) * r), np.sin(a) * math.sin(t) * r] for t in th[1:-1]]), cap0=True, cap1=True); o_ = fix(obj('Eye' + s, v, f, 'eye')); o_.data.materials.append(mat('iris'))
    for p_ in o_.data.polygons: p_.material_index = int(p_.center.y < c0[1] - r * math.cos(math.radians(25)))
print('HEAD', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.data.objects.remove(body); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/head.blend'))
