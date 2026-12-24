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
    w, e = J['wrist' + s][0], J['lowerarm01' + s][0]; d = Vector((w - e) / np.linalg.norm(w - e)); wv = Vector(w); piece('Hand' + s, lambda c: c.x * k > .27 and c.z > .6 and (c - wv).dot(d) > -.050)
# --- a lean, sharp man of about forty: planes and lines on top of the MakeHuman shape. x is taken as |x|, heights count from the eyes, h is outwards in mm
me_ = skin_.data; v = np.array([x.co[:] for x in me_.vertices]); n = np.array([x.normal[:] for x in me_.vertices]); x, z = np.abs(v[:, 0]), v[:, 2] - EZ; fr = ss(-.075, -.105, v[:, 1]) * (z > -.16) * (EARX := np.clip((.074 - x) / .006, 0, 1)); L3 = lambda k: np.array(J[k][0]) - [0, 0, EZ]; T3 = lambda k: np.array(J[k][1]) - [0, 0, EZ]
gs = lambda d, s: np.exp(-(d / s) ** 2); mc = T3('levator05.L'); wing = T3('levator06.L'); lip = T3('oris01')[2]; ey = L3('eye.L'); br = L3('oculi01.L'); chin = v[(np.abs(v[:, 0]) < .004) & (z > lip - .056) & (z < lip - .030) & (v[:, 1] < -.09)]; CZ = float(chin[chin[:, 1].argmin()][2] - EZ); print('mouth corner', mc.round(4), 'wing', wing.round(4), 'lips', lip.round(4), 'eye', ey.round(4), 'brow', br.round(4), 'chin', round(CZ, 4))
def dist(pts):
    p = spline(np.c_[np.array(pts), np.zeros(len(pts))], 40)[:, :2]; d = np.hypot(x[:, None] - p[:, 0], z[:, None] - p[:, 1]); i = d.argmin(1); return d.min(1), i / 39
def line(pts, s, a=1.0): d, i = dist(pts); return a * gs(d, s) * np.sin(np.pi * np.clip((i * 39 + 3) / 45, 0, 1)) ** .5      # groove or ridge along a polyline (x, z), fading at both ends
h = np.zeros(len(v))
h += line([(.0065, .007), (.0075, .018), (.0066, .030)], .0024, -1.2) + line([(.0135, .010), (.0150, .020), (.0125, .030)], .0045, .9)      # the frown only just marks the brow
h += line([(.009, .0160), (.019, .0185), (.031, .0205), (.043, .0205), (.054, .0155)], .0050, 2.6) + line([(.004, .0230), (.016, .0265), (.030, .0310), (.045, .0330)], .0060, -.8)      # the brow, almost level
h += line([(ey[0] - .015, .0045), (ey[0] - .004, .0095), (ey[0] + .008, .0095), (ey[0] + .018, .0030)], .0021, -1.5)                      # fold of the upper lid
h += line([(ey[0] - .013, -.0125), (ey[0], -.0165), (ey[0] + .014, -.0125)], .0026, -1.0) + line([(ey[0] - .012, -.0215), (ey[0] + .002, -.0255), (ey[0] + .017, -.0215)], .0042, .6)      # tired eyes
h += line([(wing[0] + .003, wing[2] + .002), ((wing[0] + mc[0]) / 2 + .006, (wing[2] + mc[2]) / 2), (mc[0] + .0070, mc[2] + .002)], .0034, -1.5) + line([(wing[0] + .010, wing[2] + .002), ((wing[0] + mc[0]) / 2 + .0135, (wing[2] + mc[2]) / 2 + .001), (mc[0] + .014, mc[2] + .004)], .0062, .9)
h += -3.6 * np.exp(-(((x - .048) * .85 + (z + .060) * .35) / .0110) ** 2 - (((z + .060) * .85 - (x - .048) * .35) / .0210) ** 2) + 2.6 * np.exp(-((x - .047) / .012) ** 2 - ((z + .0235) / .0070) ** 2)      # hollow cheek under a sharp cheekbone
h += -1.2 * gs(np.hypot(x - mc[0] - .001, z - mc[2]), .0036) - 1.5 * np.exp(-(x / .015) ** 2 - ((z - lip + .0185) / .0042) ** 2) - .5 * np.exp(-(x / .0030) ** 2 - ((z - lip - .0165) / .0055) ** 2)
h += line([(.0, lip + .0085), (.0050, lip + .0105), (.0130, lip + .0070), (.0215, lip + .0005)], .0016, .5)                              # border of the upper lip
for z0_, a_h, w_h in ((.0440, -.5, .030), (.0560, -.45, .034)): h += a_h * np.exp(-((z - z0_ - .0011 * np.sin(120 * x + 90 * z0_)) / .0021) ** 2) * ss(w_h + .012, w_h - .010, x)
for a_c in (-.3, .35): h += line([(ey[0] + .0215, .001 + .004 * a_c), (ey[0] + .0275, .001 + .010 * a_c), (ey[0] + .0320, .001 + .017 * a_c)], .0014, -.5)
h += -2.6 * np.exp(-((x - .056) / .013) ** 2 - ((z + .086) / .020) ** 2) + .9 * np.exp(-(x / .0030) ** 2) * ss(-.036, -.028, z) * ss(-.004, -.012, z)      # corner of the jaw, a crisp ridge of the nose
# hair of the face, as relief and as a colour: brows, a thin moustache running down beside the mouth, the tuft under the lip and the short beard on the chin
sx = v[:, 0]; tone = np.zeros(len(v)); q = 41 * sx + 23 * z; HB_ = .5 + .5 * np.sin(np.abs(sx) * 1500 + 900 * z + 2.5 * np.sin(z * 330 + sx * 170))
def patch(pts, w, amp, col=1.0):
    global h, tone
    d, i = dist(pts); ww = np.interp(i, np.linspace(0, 1, len(w)), w); m = ss(1.15, .70, d / np.maximum(ww, 1e-5)) * (fr > .02); h = h + m * amp * (.65 + .7 * HB_); tone = np.maximum(tone, m * col * (.72 + .28 * HB_))
patch([(.0115, .0150), (.020, .0180), (.032, .0205), (.044, .0200), (.055, .0145)], [.0022, .0031, .0030, .0022, .0008], .8)
patch([(.0004, lip + .0150), (.0085, lip + .0140), (.0175, lip + .0095), (mc[0] + .0035, lip - .001), (mc[0] + .0060, lip - .015), (mc[0] + .0035, CZ + .001), (mc[0] - .002, CZ - .010)], [.0024, .0036, .0040, .0034, .0028, .0024, .0008], 1.3)
patch([(0, lip - .0130), (0, lip - .0185)], [.0042, .0026], .8, .85); patch([(0, CZ + .005), (0, CZ - .004), (0, CZ - .014)], [.0040, .0095, .0110], 1.7, .95)
st = np.exp(-((z - CZ + .002) / .016) ** 2) * ss(.036, .018, x) * (z < lip - .012) * fr; tone = np.maximum(tone, .34 * st * (.7 + .3 * HB_)); tone = np.maximum(tone, .16 * ss(-.045, -.070, z) * fr * ss(.075, .055, x))      # stubble on chin and jaw
v += n * (h * fr * .001)[:, None]
at_ = me_.color_attributes.new('Tone', 'FLOAT_COLOR', 'POINT'); lp = ss(.0060, .0035, np.abs(z - lip + .0008 - .0010)) * ss(mc[0] + .001, mc[0] - .005, x) * fr; C0, C1, C2 = (np.array(COL[k]) for k in ('skin', 'hair', 'skin')); C2 = np.array([.36, .115, .085]); red = np.exp(-((x - .040) / .018) ** 2 - ((z + .035) / .018) ** 2) * fr + np.exp(-(x / .014) ** 2 - ((z + .040) / .012) ** 2) * fr
base_ = C0 * (1 + .0 * red[:, None]) * np.array([1, 1, 1]); base_ = base_ * (1 - .16 * red[:, None] * [0, 1, 1]); base_ = base_ * (1 - lp[:, None] * .8) + C2 * lp[:, None] * .8; base_ = base_ * (1 - tone[:, None]) + C1 * tone[:, None]; at_.data.foreach_set('color', np.c_[base_, np.ones(len(base_))].astype('f4').ravel())
bw_ = np.exp(-((z - np.interp(x, [0, .010, .030, .050], [.0105, .0115, .0175, .0225])) / .0085) ** 2) * ss(.062, .046, x) * fr; v[:, 1] -= .0008 * bw_
a_, b_ = np.array([.058, -.012, -.085]), np.array([.013, -.052, -.205])                                                                    # the neck's long muscle, from behind the ear to the collar bones
q = np.c_[x, v[:, 1], z]; t = np.clip((q - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1); c = a_ + np.outer(t, b_ - a_); d = np.linalg.norm((q - c) * [1, .35, 1], axis=1); v += n * (.0036 * gs(d, .0085) * ss(-.080, -.115, z) * (v[:, 1] < .02))[:, None]
# the lids: the opening is a little lower than the base mesh's, a calm look under the frown; the iris stands in its middle
AX, AZ, HW = .0302, -.0027, .0140; u_ = np.clip(1 - ((x - AX) / HW) ** 2, 0, 1); xs_ = [q_ + .0007 for q_ in [.0156, .0175, .0215, .0248, .0285, .0323, .0361, .0395, .0418, .0433]]; top_ = np.interp(x, xs_, np.array([-3.4, -1.4, .9, 2.0, 2.5, 2.5, 1.8, .7, -.4, -2.4]) * .001); low_ = np.interp(x - .0007, [.0156, .0182, .0221, .0252, .0291, .0334, .0372, .0401, .0416, .0433], np.array([-3.4, -5.3, -6.7, -7.4, -7.8, -7.9, -7.4, -6.4, -5.3, -2.4]) * .001)
fr_ = ss(-.108, -.123, v[:, 1]) * u_; v[:, 2] += np.where(z > AZ, -(.0011 - .0005 * np.clip((x - AX) / HW, -1, 1)) * np.exp(-(np.maximum(z - top_, 0) / .0045) ** 2), .0007 * np.exp(-(np.maximum(low_ - z, 0) / .0040) ** 2)) * fr_
IRIS, FRONT = np.array([.0303, 0, EZ - .0022]), -.1443
me_.vertices.foreach_set('co', v.ravel()); me_.update()
np.savez(P / 'work/skin_cage.npz', X=v[:CAGE[0]], F=np.array([list(f) + [-1] * (4 - len(f)) for f in CAGE[1]]), EZ=EZ, iris=IRIS, front=FRONT, chin=CZ, beard=np.array([(.0010, lip + .0150), (.0085, lip + .0140), (.0175, lip + .0095), (mc[0] + .0035, lip - .001), (mc[0] + .0060, lip - .015), (mc[0] + .0035, CZ + .001), (mc[0] - .002, CZ - .010)]) + [0, EZ])      # the subdivision keeps the base mesh's own vertices first
# round fingertips: the base mesh ends them flat
for s in ('.L', '.R'):
    o = bpy.data.objects['Hand' + s]; q = np.array([w.co[:] for w in o.data.vertices])
    W3 = {g.index: g.name for g in o.vertex_groups if g.name.startswith('finger') and g.name.endswith('-3' + s)}; own = np.array([max(((e.weight, int(W3[e.group][6])) for e in w.groups if e.group in W3), default=(0, 0)) for w in o.data.vertices])
    for f in range(1, 6):
        a, b = J[f'finger{f}-3' + s]; d = (b - a) / np.linalg.norm(b - a); t = (q - b) @ d; r = q - b - np.outer(t, d); rr = np.linalg.norm(r, axis=1); m = (own[:, 1] == f) & (own[:, 0] > .5) & (t > -.016); mb = m & (np.abs(t - t[m].max() + .013) < .003); mb = mb if mb.any() else m & (np.abs(t - t[m].max() + .012) < .008); R0 = np.percentile(rr[mb], 85); te = t[m].max(); l = 1.15 * R0; u = np.clip((t - te + l) / l, 0, 1); lim = R0 * np.sqrt(np.clip(1 - u ** 2, .0, 1)) + .0006; k = np.where(m & (u > 0), np.minimum(1, lim / np.maximum(rr, 1e-6)), 1); q += r * (k - 1)[:, None]
    o.data.vertices.foreach_set('co', q.ravel()); o.data.update()
for s, k in (('.L', 1), ('.R', -1)):                       # balls behind the lids; the game mesh builds its own patch (face_low.py)
    r = .0140; th = np.linspace(0, math.pi, 17); a = np.linspace(0, 2 * math.pi, 28, endpoint=False); c0 = np.array([k * IRIS[0], FRONT + r, IRIS[2]])
    v, f = grid(np.array([c0 + np.c_[np.cos(a) * math.sin(t) * r, np.full(28, -math.cos(t) * r), np.sin(a) * math.sin(t) * r] for t in th[1:-1]]), cap0=True, cap1=True); o_ = fix(obj('Eye' + s, v, f, 'eye')); o_.data.materials.append(mat('iris')); o_.data.materials.append(mat('black'))
    for p_ in o_.data.polygons: p_.material_index = int(p_.center.y < c0[1] - r * math.cos(math.radians(25))) + int(p_.center.y < c0[1] - r * math.cos(math.radians(10.5)))
print('HEAD', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.data.objects.remove(body); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/head.blend'))
