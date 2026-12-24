"""Step 1b: head, neck and chest skin, both clawed hands with nails, eyes, teeth and mouth cavity. Detailed surfaces. Writes work/head.blend,
work/skin_cage.npz (the sculpted base-mesh cage that face_low.py turns into the game face) and work/head.npz."""
exec(open(__file__.replace('head.py', 'helpers.py')).read())
ID = json.loads((P / 'scripts/face_ids.json').read_text()); EZ = J['eye.L'][0][2]; CAGE = {}
def piece(name, keep, lv=2):
    me = body.data.copy(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me); lay = bm.verts.layers.int.new('base')
    for v in bm.verts: v[lay] = v.index
    [o.vertex_groups.new(name=g.name) for g in body.vertex_groups]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    if name == 'Skin': bm.verts.ensure_lookup_table(); CAGE['ids'] = np.array([v[lay] for v in bm.verts]); bm.verts.index_update(); CAGE['F'] = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.to_mesh(me); bm.free(); bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = lv; bpy.ops.object.modifier_apply(modifier='s'); o.data.materials.clear(); o.data.materials.append(mat('skin'))
    for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
    return o
NZ = J['neck01'][0][2]; skin_ = piece('Skin', lambda c: abs(c.x) < .14 and c.z > NZ - .145 and (c.z > NZ + .03 or (c.y < 0 and abs(c.x) < .085) or (c.z > NZ - .012 and abs(c.x) < .115)), 3)
for s, k in (('.L', 1), ('.R', -1)):
    w, e = J['wrist' + s][0], J['lowerarm01' + s][0]; d = Vector((w - e) / np.linalg.norm(w - e)); wv = Vector(w); piece('Hand' + s, lambda c: c.x * k > .3 and c.z > .5 and (c - wv).dot(d) > -.055)
# --- the face: planes and lines on top of the MakeHuman shape. x is taken as |x|, heights count from the eyes, h is outwards in mm
me_ = skin_.data; v = coords(skin_); n = np.array([x.normal[:] for x in me_.vertices]); x, z = np.abs(v[:, 0]), v[:, 2] - EZ; fr = ss(-.045, -.100, v[:, 1]) * (z > -.18) * ss(.082, .060, x); L3 = lambda k: np.array(J[k][0]) - [0, 0, EZ]; T3 = lambda k: np.array(J[k][1]) - [0, 0, EZ]
gs = lambda d, s: np.exp(-(d / s) ** 2); nc = len(CAGE['ids']); base = {int(b): i for i, b in enumerate(CAGE['ids'])}; W = {k: [base[i] for i in ID[k]] for k in ID}; lp_ = v[W['half']] - [0, 0, EZ]; mc = lp_[lp_[:, 0].argmax()]; print('mouth: corner', (1000 * mc).round(1), 'upper middle', (1000 * lp_[0]).round(1), 'lower middle', (1000 * lp_[-1]).round(1)); wing = T3('levator06.L'); ex = .0290
def line(pts, s, a=1.0):                                   # groove or ridge along a polyline (x, z), fading at both ends
    p = spline(np.c_[np.array(pts), np.zeros(len(pts))], 40)[:, :2]; d = np.hypot(x[:, None] - p[:, 0], z[:, None] - p[:, 1]); i = d.argmin(1); return a * gs(d.min(1), s) * np.sin(np.pi * np.clip((i + 3) / 45, 0, 1)) ** .5
h = np.zeros(len(v))
h += line([(.0060, .008), (.0072, .020), (.0050, .036)], .0024, -1.3) + line([(.0130, .012), (.0150, .022), (.0125, .034)], .0050, .8)      # two frown furrows with the bunched flesh beside them
h += line([(.0, .0010), (.006, .0020), (.011, .001)], .0020, -1.1)                                                                          # crease over the root of the nose
h += line([(.010, .0085), (.022, .0150), (.038, .0250), (.054, .0240)], .0066, 2.0) + line([(.009, .0100), (.017, .0125), (.026, .0175)], .0055, .9)                                                        # slanting brow: low inside, rising outwards
h += line([(ex - .016, .0040), (ex - .005, .0085), (ex + .007, .0088), (ex + .016, .0030)], .0020, -1.4)                                  # fold of the upper lid
h += line([(ex - .015, -.0125), (ex, -.0180), (ex + .016, -.0130)], .0028, -1.0)                                                            # hollow under the eye
h += line([(wing[0] + .004, wing[2] + .003), ((wing[0] + mc[0]) / 2 + .0075, (wing[2] + mc[2]) / 2 + .002), (mc[0] + .0085, mc[2] + .004), (mc[0] + .0075, mc[2] - .012)], .0042, -1.2) + line([(wing[0] + .012, wing[2] + .002), ((wing[0] + mc[0]) / 2 + .0150, (wing[2] + mc[2]) / 2 + .003), (mc[0] + .0165, mc[2] + .004)], .0085, .7)      # the snarl's fold from nose to mouth
h += line([(.0050, -.018), (.0095, -.022), (.0125, -.029)], .0020, -.7) + line([(.0045, -.012), (.0090, -.015), (.0135, -.021)], .0018, -.5)     # the side of the nose wrinkles
h += -1.7 * np.exp(-(((x - .050) * .85 + (z + .058) * .45) / .0170) ** 2 - (((z + .058) * .85 - (x - .050) * .45) / .0270) ** 2) + 1.6 * np.exp(-((x - .050) / .017) ** 2 - ((z + .0240) / .0095) ** 2)      # hollow cheek under a sharp cheekbone
h += -1.0 * gs(np.hypot(x - mc[0] - .003, z - mc[2]), .0034) - 1.4 * np.exp(-(x / .016) ** 2 - ((z + .1010) / .0040) ** 2)               # corners of the mouth, dent under the lower lip
h += -.6 * np.exp(-((z - .0460 - .10 * x) / .0020) ** 2) * ss(.034, .012, x) - .45 * np.exp(-((z - .0580 - .06 * x) / .0020) ** 2) * ss(.030, .010, x)      # two lines on the forehead
h += .8 * np.exp(-((x - .055) / .018) ** 2 - ((z + .095) / .020) ** 2) + .8 * np.exp(-(x / .0030) ** 2) * ss(-.040, -.032, z) * ss(-.004, -.012, z)      # corner of the jaw, a crisp ridge of the nose
v += n * (h * fr * .001)[:, None]
a_, b_ = np.array([.056, -.012, -.088]), np.array([.013, -.055, -.200]); q = np.c_[x, v[:, 1], z]; t = np.clip((q - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1); c = a_ + np.outer(t, b_ - a_); d = np.linalg.norm((q - c) * [1, .35, 1], axis=1); v += n * (.0038 * gs(d, .0080) * ss(-.082, -.115, z) * (v[:, 1] < .02))[:, None]      # the neck's long muscle
# the lids: a hard look, the upper lid lowered over the iris and slanting down to the nose, the lower one raised a little
u_ = np.sqrt(np.clip(1 - ((x - ex) / .0142) ** 2, 0, 1)); fe = ss(-.112, -.128, v[:, 1]) * u_; top_ = .0029; low_ = -.0087; v[:, 2] += np.where(z > -.003, -(.0028 - .035 * (x - ex)) * np.exp(-(np.maximum(z - top_, 0) / .0062) ** 2) * ss(-.0045, -.001, z), .0011 * np.exp(-(np.maximum(low_ - z, 0) / .0045) ** 2)) * fe
SE, EC = 1.18, np.array([ex + .0008, -.0036]); dq = np.hypot((x - EC[0]) / .0165, (z - EC[1]) / .0095); we = np.exp(-(np.maximum(dq - 1, 0) / .75) ** 2) * ss(-.095, -.120, v[:, 1]) * ss(.006, .013, x); v[:, 2] += (z - EC[1]) * (SE - 1) * we; v[:, 0] += np.sign(v[:, 0]) * ((x - EC[0]) * (SE - 1) + .0008) * we      # the whole eye with its lids a fifth larger
IRIS, FRONT, ER = np.array([ex + .0010, 0, EZ - .0030]), -.1449, .0150
X = v[:nc].copy()
R1 = X[W['R1']]; print('lid front, y', R1[:, 1].min().round(4), R1[:, 1].max().round(4), 'x', (1000 * R1[:, [0]].min()).round(1), (1000 * R1[:, 0].max()).round(1), 'z', (1000 * (R1[:, 2] - EZ)).min().round(1), (1000 * (R1[:, 2] - EZ)).max().round(1))
setco(skin_, v)
np.savez(P / 'work/skin_cage.npz', X=X, F=np.array([list(f) + [-1] * (4 - len(f)) for f in CAGE['F']]), EZ=EZ, iris=IRIS, front=FRONT, er=ER, ids=CAGE['ids'])      # the subdivision keeps the base mesh's own vertices first
# the detailed skin loses its own eye sockets and mouth bag: eyes, teeth and cavity are own parts
half = X[W['half']]; ring = np.vstack([half, (half * [-1, 1, 1])[-2:0:-1]]); np.savez(P / 'work/mouth_ring.npz', ring=ring)
# hands: round tips, then a nail that grows out of each finger's back, long and bent
NAIL = {'len': .0150, 'over': .0085}
for s, k in (('.L', 1), ('.R', -1)):
    o = bpy.data.objects['Hand' + s]; q = coords(o); W3 = {g.index: g.name for g in o.vertex_groups if g.name.startswith('finger') and g.name.endswith('-3' + s)}; own = np.array([max(((e.weight, int(W3[e.group][6])) for e in w.groups if e.group in W3), default=(0, 0)) for w in o.data.vertices]); w0 = J['wrist' + s][0]; kn = np.array([J[f'finger{f}-1' + s][0] for f in range(2, 6)]); nails = []
    al = kn.mean(0) - w0; al /= np.linalg.norm(al); pal = np.cross(al, kn[0] - kn[3]); pal *= np.sign(pal @ (J['finger1-3' + s][1] - w0)); pal /= np.linalg.norm(pal)
    for f in range(1, 6):
        a, b = J[f'finger{f}-3' + s]; d = (b - a) / np.linalg.norm(b - a); t = (q - b) @ d; r = q - b - np.outer(t, d); rr = np.linalg.norm(r, axis=1); m = (own[:, 1] == f) & (own[:, 0] > .5) & (t > -.016); mb = m & (np.abs(t - t[m].max() + .013) < .003); R0 = np.percentile(rr[mb], 85); te = t[m].max(); l = 1.3 * R0; u = np.clip((t - te + l) / l, 0, 1); lim = R0 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) * .94 + .0006; kk = np.where(m & (u > 0), np.minimum(1, lim / np.maximum(rr, 1e-6)), 1); q += r * (kk - 1)[:, None]
        c0, c1 = J[f'finger{f}-2' + s]; e_ = (c1 - c0) / np.linalg.norm(c1 - c0); up = e_ - d * (e_ @ d); up = -np.cross(np.cross(e_, d), d); up = up - d * (up @ d)
        if np.linalg.norm(up) < 1e-3 or f == 1: up = -pal if f > 1 else np.cross(d, np.cross(-pal, d)); up = up - d * (up @ d)
        up /= np.linalg.norm(up); up *= np.sign(up @ -pal) if f > 1 else 1; sd = np.cross(d, up); tip = b + d * te; rows = []; HB = BVHTree.FromPolygons([Vector(x) for x in q], [p_.vertices[:] for p_ in o.data.polygons]); hs = []
        for y_ in (-.0085, -.0065, -.0045, -.0028): h_ = HB.ray_cast(Vector(tip + d * y_ + up * .025), Vector(-up), .05); hs.append((np.array(h_[0]) - tip) @ up)      # the nail bed's real height over the finger's axis
        slope, h0 = np.polyfit([-.0085, -.0065, -.0045, -.0028], hs, 1); slope = np.clip(slope, -.75, .2); h0 = np.mean(hs) + slope * .0056
        for i, g in enumerate(np.linspace(0, 1, 8)):           # a half pipe that narrows to a point and bends down
            y_ = -.0085 + g * (.0085 + NAIL['len']); wd = R0 * (.60 if f == 1 else .74) * (1 - ss(.45, 1.02, g) * .97); ce = tip + d * y_ + up * (h0 + slope * min(y_, .004) - wd * .55 * (1 - .30 * ss(.0, .3, g)) + .0006 - .0105 * max(0, g - .3) ** 1.7); an = np.linspace(-1.25, 1.25, 7)
            top = [ce + sd * np.sin(a_) * wd + up * (np.cos(a_) * wd * .55 + .0004) for a_ in an]; bot = [ce + sd * np.sin(a_) * wd * .8 + up * (np.cos(a_) * wd * .55 * .2 - .0012 * (1 - g)) for a_ in an[::-1]]; rows.append(top + bot)
        vv, ff = grid(np.array(rows), cap0=True, cap1=True); nails.append(fix(obj(f'n{f}{s}', vv, ff, 'nail'))); print('nail', f, s, 'finger radius mm', (1000 * R0).round(1), 'up', up.round(2)) if s == '.L' else None
    setco(o, q); nl = join(nails, 'Nails' + s)
# eyes: balls behind the lids (the game mesh builds its own patch on the lid margin)
for s, k in (('.L', 1), ('.R', -1)):
    r = ER; th = np.linspace(0, math.pi, 33); a = np.linspace(0, 2 * math.pi, 40, endpoint=False); c0 = np.array([k * IRIS[0], FRONT + r, IRIS[2]]); vv, f = grid(np.array([c0 + np.c_[np.cos(a) * math.sin(t) * r, np.full(40, -math.cos(t) * r), np.sin(a) * math.sin(t) * r] for t in th[1:-1]]), cap0=True, cap1=True); o_ = fix(obj('Eye' + s, vv, f, 'eye')); o_.data.materials.append(mat('iris')); o_.data.materials.append(mat('pupil'))
    for p_ in o_.data.polygons: cy = (c0[1] - p_.center.y) / r; p_.material_index = 2 if cy > math.cos(math.radians(10)) else 1 if cy > math.cos(math.radians(26)) else 0
# teeth on two arches, two long fangs above and two short ones below; the bag behind them is dark
def arch(xa, off): return -.1545 + off + 30. * xa ** 2 + 2.0e4 * xa ** 4
def tooth(xc, w_, z0, z1, off, lean, point, dep=.0050):
    y0 = arch(xc, off); tx = np.array([1, (arch(xc + .001, off) - arch(xc - .001, off)) / .002, 0]); tx /= np.linalg.norm(tx); ny = np.array([tx[1], -tx[0], 0]); rows = []
    for g in np.linspace(0, 1, 7):
        wd = w_ / 2 * ((1 - g ** 1.5 * .93) if point else (1.0 - .12 * (1 - g) - .25 * max(0, g - .85) / .15)); dp = dep / 2 * ((1 - g ** 1.6 * .9) if point else 1 - .62 * g); c_ = np.array([xc, y0, z0 + (z1 - z0) * g]) + ny * (lean * g - .0013 * g * g * point) - ny * dep / 2; a = np.linspace(0, 2 * math.pi, 10, endpoint=False); sg_ = lambda q_: np.sign(q_) * np.abs(q_) ** .7; rows.append(c_ + np.outer(sg_(np.cos(a)) * wd, tx) + np.outer(sg_(np.sin(a)) * dp, ny))
    vv, f = grid(np.array(rows), cap0=True, cap1=True); return fix(obj('t', vv, f, 'tooth'))
TT = []
for k in (1, -1):
    for xc, w_, zt, pt in ((.0040, .0080, -.0776, 0), (.0109, .0062, -.0770, 0), (.0163, .0070, -.0816, 1), (.0212, .0060, -.0770, 0)): TT.append(tooth(k * xc, w_, EZ - .0680, EZ + zt, .0036 if pt else .0060, .0008, pt))
    for xc, w_, zt, pt in ((.0028, .0054, -.0834, 0), (.0082, .0052, -.0832, 0), (.0132, .0052, -.0815, 1), (.0180, .0056, -.0832, 0)): TT.append(tooth(k * xc, w_, EZ - .0960, EZ + zt, .0075, 0, pt))
join(TT, 'Teeth')
c_ = ring.mean(0); rows = []
for g, sx, sz, dy in ((0, 1.0, 1.0, .0002), (.1, 1.0, 1.12, .0030), (.25, 1.02, 1.6, .008), (.5, 1.0, 1.9, .018), (.75, .85, 1.7, .030), (1, .5, 1.0, .040)):
    q = (ring - c_) * [sx, 1, sz] + c_; q[:, 1] = ring[:, 1] * (1 - g) + (c_[1] + .030) * g + dy * .4; rows.append(q)
vv, f = grid(np.array(rows), cap1=True); cav = obj('Cavity', vv, f, 'mouth'); me = cav.data; me.update(); nn = np.array([p.normal[:] for p in me.polygons]); ce = np.array([p.center[:] for p in me.polygons]); 
if ((ce - vv.mean(0)) * nn).sum() > 0: me.flip_normals()
print('HEAD', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); save('head', [o.name for o in bpy.data.objects if o is not body])
