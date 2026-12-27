"""Step 1b: all bare skin as one welded surface (head, neck, chest, arms up to under the cuffs), the hands from under the cuffs, the feet, the eyes. Muscles, collar bones and the face's planes are
put on top of the base mesh. Writes work/skin.blend, work/skin_cage.npz (head, in the numbering of face_low.py) and work/trunk_cage.npz (neck, chest, arms: base mesh numbers)."""
exec(open(__file__.replace('skin.py', 'helpers.py')).read())
EZ = J['eye.L'][0][2]; WAIST = 1.085; B0 = coords(body); FB_ = [tuple(p.vertices) for p in body.data.polygons]; CEN = np.array([B0[list(f)].mean(0) for f in FB_]); WR = {}
for s, k in (('.L', 1), ('.R', -1)): w, e = J['wrist' + s][0], J['lowerarm01' + s][0]; WR[s] = (w, (w - e) / np.linalg.norm(w - e), k)
def past(c):                                               # metres beyond the wrist along the forearm, for the nearer arm
    s = '.L' if c[0] > 0 else '.R'; w, d, k = WR[s]; return (c - w) @ d if abs(c[0]) > .27 and c[2] > .6 else -9
headset = set(np.load(P / 'scripts/skin_faces.npy').tolist()); PAST = np.array([past(c) for c in CEN])
trunk = [i for i, c in enumerate(CEN) if (c[2] > (1.088 if c[1] < -.08 and abs(c[0]) < .06 else 1.108) or abs(c[0]) > .24) and c[2] > .60 and PAST[i] < -.055]
# connected piece that holds the nose (drops eyeballs, teeth and other loose helpers)
def islands(ids):
    E = {}; par = {i: i for i in ids}
    def fi(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for i in ids:
        for v in FB_[i]:
            if v in E: par[fi(i)] = fi(E[v])
            else: E[v] = i
    g = {}; [g.setdefault(fi(i), []).append(i) for i in ids]; return sorted(g.values(), key=len, reverse=True)
G_ = islands(trunk); print('islands of the trunk', [len(g) for g in G_][:8], 'head faces inside', len(headset & set(G_[0])), 'of', len(headset)); trunk = set(G_[0]) | headset
def piece(name, keep, lv=2, m='skin'):
    me = body.data.copy(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); at = me.attributes.new('bid', 'INT', 'POINT'); at.data.foreach_set('value', range(len(me.vertices))); bm = bmesh.new(); bm.from_mesh(me); [o.vertex_groups.new(name=g.name) for g in body.vertex_groups]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free(); bpy.context.view_layer.objects.active = o
    bid = np.empty(len(me.vertices), int); me.attributes['bid'].data.foreach_get('value', bid); q = o.modifiers.new('s', 'SUBSURF'); q.levels = lv; [x.select_set(x is o) for x in bpy.data.objects]; bpy.ops.object.modifier_apply(modifier='s'); o.data.materials.clear(); o.data.materials.append(mat(m))
    for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
    return o, bid
skin_, BID = piece('Skin', trunk, 3); hands = {s: piece('Hand' + s, set(np.flatnonzero((PAST > -.092) & ((CEN[:, 0] > 0) == (k > 0))).tolist())) for s, (_, _, k) in WR.items()}
feet = {s: piece('Foot' + s, set(np.flatnonzero((CEN[:, 2] < .47) & ((CEN[:, 0] > 0) == (k > 0))).tolist())) for s, (_, _, k) in WR.items()}
gs = lambda d, s: np.exp(-(d / s) ** 2)
# ---------------------------------------------------------------- face: a severe, handsome man of about thirty-five. |x|, heights from the eyes, h outwards in mm
me_ = skin_.data; v = coords(skin_); n = normals(skin_); x, z = np.abs(v[:, 0]), v[:, 2] - EZ; fr = ss(-.075, -.105, v[:, 1]) * (z > -.16) * np.clip((.074 - x) / .006, 0, 1); L3 = lambda k: np.array(J[k][0]) - [0, 0, EZ]; T3 = lambda k: np.array(J[k][1]) - [0, 0, EZ]
mc = T3('levator05.L'); wing = T3('levator06.L'); lip = T3('oris01')[2]; ey = L3('eye.L'); print('corner of the mouth', mc.round(4), 'wing', wing.round(4), 'lips', round(lip, 4), 'eye', ey.round(4))
def line(pts, s, a=1.0):                                   # groove or ridge along a polyline (x, z), fading at both ends
    p = spline(np.c_[np.array(pts), np.zeros(len(pts))], 40)[:, :2]; m = fr > 0; o_ = np.zeros(len(v)); d = np.hypot(x[m][:, None] - p[:, 0], z[m][:, None] - p[:, 1]); i = d.argmin(1); o_[m] = a * gs(d.min(1), s) * np.sin(np.pi * np.clip((i + 3) / 45, 0, 1)) ** .5; return o_
h = np.zeros(len(v))
h += line([(.0065, .008), (.0074, .018), (.0066, .030)], .0026, -.35)                                                                      # a trace of a frown
h += line([(.006, .0115), (.016, .0140), (.029, .0190), (.043, .0235), (.055, .0205)], .0066, 1.3) + line([(.004, .0225), (.016, .0250), (.030, .0305), (.045, .0350)], .0072, -.5)      # the brow: a straight ridge, low at the nose
h += .5 * np.exp(-((x - .0095) / .0050) ** 2 - ((z - .0135) / .0060) ** 2) - .3 * np.exp(-(x / .0036) ** 2 - ((z - .0130) / .0085) ** 2)
h += line([(ey[0] - .015, .0065), (ey[0] - .004, .0118), (ey[0] + .008, .0116), (ey[0] + .018, .0045)], .0019, -1.2)                      # fold of the upper lid
h += line([(ey[0] - .013, -.0125), (ey[0], -.0165), (ey[0] + .014, -.0125)], .0028, -.7)                                                    # under the eye
h += line([(wing[0] + .003, wing[2] + .002), ((wing[0] + mc[0]) / 2 + .006, (wing[2] + mc[2]) / 2), (mc[0] + .0075, mc[2] + .003)], .0050, -.8) + line([(wing[0] + .010, wing[2] + .002), ((wing[0] + mc[0]) / 2 + .0135, (wing[2] + mc[2]) / 2 + .001), (mc[0] + .014, mc[2] + .004)], .0085, .4)
h += -1.5 * np.exp(-(((x - .047) * .85 + (z + .058) * .35) / .0110) ** 2 - (((z + .058) * .85 - (x - .047) * .35) / .0200) ** 2) + 1.3 * np.exp(-((x - .046) / .012) ** 2 - ((z + .0225) / .0070) ** 2)      # lean cheek under the cheekbone
h += -1.0 * gs(np.hypot(x - mc[0] - .001, z - mc[2]), .0036) - 1.3 * np.exp(-(x / .015) ** 2 - ((z - lip + .0190) / .0045) ** 2) - .5 * np.exp(-(x / .0030) ** 2 - ((z - lip - .0165) / .0055) ** 2) + .3 * np.exp(-((x - .0050) / .0020) ** 2 - ((z - lip - .0155) / .0055) ** 2)      # corners of the mouth, under the lower lip, philtrum
h += 1.5 * np.exp(-(x / .0165) ** 2 - ((z - lip + .0330) / .0105) ** 2) - .7 * np.exp(-(x / .0024) ** 2 - ((z - lip + .036) / .007) ** 2)      # strong chin with a slight cleft
h += -.4 * np.exp(-((x - ey[0] + .001) / .0185) ** 2 - ((z + .001) / .0105) ** 2) - 1.0 * np.exp(-((x - .0135) / .0055) ** 2 - ((z - .001) / .0075) ** 2)      # the eyes lie under the ridge
h += line([(.0, lip + .0095), (.0050, lip + .0115), (.0130, lip + .0078), (.0225, lip + .0005)], .0016, .55) + line([(.0, lip - .0100), (.010, lip - .0088), (.0200, lip - .003)], .0022, .5)      # borders of the lips
h += .9 * np.exp(-((x - .058) / .012) ** 2 - ((z + .092) / .012) ** 2) + .7 * np.exp(-(x / .0030) ** 2) * ss(-.040, -.030, z) * ss(-.004, -.012, z)      # corner of the jaw, a crisp straight ridge of the nose
v += n * (h * fr * .001)[:, None]
bw_ = np.exp(-((z - np.interp(x, [0, .010, .030, .050], [.0115, .0125, .0180, .0220])) / .0085) ** 2) * ss(.062, .046, x) * fr; v[:, 2] -= .0010 * bw_ * ss(.052, .012, x); v[:, 1] -= .0004 * bw_
a_, b_ = np.array([.058, -.012, -.085]), np.array([.013, -.052, -.205])                                                                    # the neck's long muscle, from behind the ear to the collar bones
q = np.c_[x, v[:, 1], z]; t = np.clip((q - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1); c = a_ + np.outer(t, b_ - a_); d = np.linalg.norm((q - c) * [1, .35, 1], axis=1); v += n * (.0036 * gs(d, .0090) * ss(-.080, -.115, z) * (v[:, 1] < .02) * (x < .10))[:, None]
v += n * (.0022 * np.exp(-(x / .0075) ** 2 - ((z + .131) / .010) ** 2) * (v[:, 1] < -.03))[:, None]                                      # Adam's apple
# ---------------------------------------------------------------- body. |x| and heights in metres
setco(skin_, v); n = normals(skin_); y, zz = v[:, 1], v[:, 2]; ym = -.010; f_ = ss(ym + .01, ym - .05, y) * (x < .22) * ss(1.46, 1.44, zz); h = np.zeros(len(v)); CLV = J['clavicle.L'][0]; SH = J['upperarm01.L'][0]
def dome(cx, cz, rx, up, dn, amp, p=2.6, e0=.6, e1=1.):   # a round muscle: superellipse outline, full middle; e0 / e1: how soft the lower and upper border are
    w = zz - cz; e = (np.abs((x - cx) / rx) ** p + np.abs(w / np.where(w > 0, up, dn)) ** p) ** (1 / p); return amp * np.clip(1 - e * e, 0, 1) ** (e0 + (e1 - e0) * ss(-.02, .05, w))
def seg(pts, w, a, end=.12):
    p = spline(np.c_[np.array(pts, float), np.zeros(len(pts))], 40)[:, :2]; d = np.hypot(x[:, None] - p[:, 0], zz[:, None] - p[:, 1]); i = d.argmin(1) / 39; return a * gs(d.min(1), w) * ss(0, end, i + .02) * ss(1, 1 - end, i - .02)
h += dome(.077, 1.300, .070, .100, .062, 8.0, 2.2, 1.1, 2.0)                                                                               # chest muscles
h -= 2.4 * gs(x, .0090) * ss(1.17, 1.21, zz) * ss(1.42, 1.38, zz) + 1.4 * gs(x, .0070) * ss(1.04, 1.08, zz) * ss(1.24, 1.20, zz)            # breast bone, white line
h -= seg([(.012, 1.247), (.050, 1.236), (.095, 1.246), (.128, 1.280)],   .0070, 1.8)                                                          # the crisp lower border of the chest
h += seg([(.016, 1.419), (.060, 1.427), (.105, 1.436), (.150, 1.446), (.185, 1.440)], .0100, 5.0) - seg([(.030, 1.402), (.080, 1.408), (.130, 1.416)], .0140, 2.4) - seg([(.045, 1.447), (.080, 1.452), (.120, 1.455)], .0130, 2.4)      # collar bones with their hollows
h -= 3.2 * np.exp(-(x / .012) ** 2 - ((zz - 1.420) / .012) ** 2)                                                                             # the notch between them
for cz_, hh in ((1.198, .0215), (1.150, .0235), (1.099, .0245)): h += dome(.0335, cz_, .0300, hh, hh, 3.6, 2.3, 1.1, 1.1)                      # belly
h -= seg([(.069, 1.215), (.071, 1.15), (.066, 1.08)], .0070, 2.0)
for xa, za, xb, zb in ((.078, 1.228, .128, 1.262), (.082, 1.200, .132, 1.232), (.084, 1.170, .134, 1.202), (.086, 1.140, .132, 1.170)): h += seg([(xa, za), ((xa + xb) / 2, (za + zb) / 2 + .002), (xb, zb)], .0100, 1.8)      # ribs
nip = 1.1 * np.exp(-((x - .098) ** 2 + (zz - 1.283) ** 2) / .0052 ** 2) + .9 * np.exp(-((x - .098) ** 2 + (zz - 1.283) ** 2) / .0024 ** 2)      # nipple
h *= f_; nip = nip * f_; hb = ss(ym + .02, ym + .06, y) * (x < .2) * ss(1.50, 1.46, zz); h += hb * (-3.5 * gs(x, .009) * ss(1.06, 1.12, zz) + dome(.095, 1.330, .060, .075, .080, 4.5, 2.1, 1.6, 1.8))
VN = np.zeros(len(v))
for s, (w, d, k) in WR.items():                            # arms: shoulder, biceps and triceps, the forearm's long muscles, a few veins
    A, E = J['upperarm01' + s][0], J['lowerarm01' + s][0]; side = v[:, 0] * k > .16; a1 = (E - A) / np.linalg.norm(E - A); L1 = np.linalg.norm(E - A); L2 = np.linalg.norm(w - E); fw = (d - a1 * (d @ a1)); fw /= np.linalg.norm(fw); out = np.cross(a1, fw) * k; out *= np.sign(out[0] * k) or 1
    t = (v - A) @ a1 / L1; r = v - A - np.outer((v - A) @ a1, a1); th = np.arctan2(r @ out, r @ fw); m = side & (t > -.3) & (t < 1.1) & (np.linalg.norm(r, axis=1) < .10); u2 = (v - E) @ d / L2; r2 = v - E - np.outer((v - E) @ d, d); m2 = side & (u2 > -.05) & (np.linalg.norm(r2, axis=1) < .08); h_ = np.zeros(len(v)); ang = lambda a, c, w_: np.exp(-(((a - c + np.pi) % (2 * np.pi) - np.pi) / w_) ** 2)
    h_ += m * (3.4 * ang(th, 0, .75) * np.exp(-((t - .60) / .20) ** 2) + 2.8 * ang(th, np.pi, .8) * np.exp(-((t - .48) / .22) ** 2) - 2.4 * (ang(th, 1.45, .30) + .8 * ang(th, -1.45, .30)) * ss(.30, .45, t) * ss(.95, .80, t) - 2.0 * np.exp(-((t - .36 + .10 * np.abs(np.sin(th))) / .045) ** 2) * ang(th, .7, 1.1))
    up_ = np.array([0, 0, 1.]) - d * d[2]; up_ /= np.linalg.norm(up_); sd_ = np.cross(d, up_); t2 = np.arctan2(r2 @ sd_, r2 @ up_)
    h_ += m2 * (2.6 * ang(t2, .4 * k, .7) * np.exp(-((u2 - .24) / .17) ** 2) + 1.8 * ang(t2, 2.6 * k, .7) * np.exp(-((u2 - .30) / .18) ** 2) - 1.4 * ang(t2, 1.35 * k, .25) * ss(.05, .2, u2) * ss(.75, .55, u2))
    VN += .75 * m2 * (ang(t2, .9 * k + 1.0 * u2 + .25 * np.sin(9 * u2), .075) + ang(t2, -.5 * k - .5 * u2 + .2 * np.sin(11 * u2 + 1), .07)) * ss(.1, .25, u2) + .7 * m * ang(th, .30 + .12 * np.sin(8 * t), .06) * ss(.45, .6, t) * ss(1., .9, t)
    h += h_
ED = np.empty(len(me_.edges) * 2, 'i4'); me_.edges.foreach_get('vertices', ED); ED = ED.reshape(-1, 2); dg_ = np.bincount(ED.ravel(), minlength=len(v)); veins = VN; body_ = (z < -.16) | (x > .1)
for _ in range(10): a_ = np.bincount(ED[:, 0], h[ED[:, 1]], len(v)) + np.bincount(ED[:, 1], h[ED[:, 0]], len(v)); h = np.where(body_, h * .4 + .6 * a_ / dg_, h)      # muscles have no sharp borders
v += n * ((h + veins + nip) * .001)[:, None]; setco(skin_, v)
# ---------------------------------------------------------------- lids and iris
CAGE = sorted({i for f in headset for i in FB_[f]}); pos = {int(b): i for i, b in enumerate(BID)}; H = np.array([pos[i] for i in CAGE]); num = {b: i for i, b in enumerate(CAGE)}      # the subdivision keeps the base mesh's own vertices first
RING = [int(q) for q in __import__('re').search(r'R1 = \[(.*?)\]', (P / 'scripts/face_low.py').read_text()).group(1).split(',')]; LIDS = (-.0026, -.0007); p0 = v[H[RING]].copy(); cx = (p0[:, 0].min() + p0[:, 0].max()) / 2
zl = np.interp(x, [p0[:, 0].min(), p0[:, 0].max()], [p0[p0[:, 0].argmin(), 2] - EZ, p0[p0[:, 0].argmax(), 2] - EZ]); HW = (p0[:, 0].max() - p0[:, 0].min()) / 2; u_ = np.clip(1 - ((x - cx) / HW) ** 2, 0, 1); yl = np.median(p0[:, 1]); z = v[:, 2] - EZ
fr_ = np.exp(-((z - zl) / .0075) ** 2) * ss(yl + .012, yl + .004, v[:, 1]) * u_; v[:, 2] += np.where(z > zl, -LIDS[0], LIDS[1]) * fr_; p0 = v[H[RING]]
IRIS = np.array([cx + .0002, 0, (p0[:, 2].max() + p0[:, 2].min()) / 2 + .0006]); r = .0140; FRONT = float(np.percentile(p0[:, 1] - r + np.sqrt(np.maximum(r * r - (p0[:, 0] - IRIS[0]) ** 2 - (p0[:, 2] - IRIS[2]) ** 2, 0)), 55)) + .0004; print('IRIS', IRIS.round(4), 'FRONT', round(FRONT, 4), 'opening mm', (1000 * np.ptp(p0, 0)).round(1)); setco(skin_, v)
F4 = lambda fs, ix: np.array([[ix[i] for i in FB_[f]] + [-1] * (4 - len(FB_[f])) for f in sorted(fs)])
NECK = lambda c: c[2] - 1.488 - .40 * max(0, abs(c[0]) - .055) - .55 * (c[1] + .02) * (c[1] > -.02) - .10 * (c[1] + .02) * (c[1] <= -.02)      # above it a face belongs to the head's mesh, below to the trunk's
X_ = v[H]; hf = sorted(headset); M_ = np.load(P / 'scripts/skin_mirror.npy').astype(int); XS = (X_ + X_[M_] * [-1, 1, 1]) / 2; up_f = np.array([NECK(XS[[num[i] for i in FB_[f]]].mean(0)) > 0 for f in hf]); UP = {f for f, u in zip(hf, up_f) if u}; np.savez(P / 'work/skin_cage.npz', X=X_, F=F4(headset, num), EZ=EZ, iris=IRIS, front=FRONT, up=up_f, bid=np.array(CAGE))
rest = [f for f in trunk if f not in UP]; us = sorted({i for f in rest for i in FB_[f]}); near_ = {i for f in UP for i in FB_[f]}; dj = max(np.linalg.norm(XS[num[i]] - X_[num[i]]) for i in us if i in near_); print('neck line: moved for symmetry mm', round(dj * 1000, 2)); ix = {b: i for i, b in enumerate(us)}; np.savez(P / 'work/trunk_cage.npz', X=v[[pos[i] for i in us]], F=F4(rest, ix), bid=np.array(us)); print('cages: head faces', int(up_f.sum()), 'trunk faces', len(rest))
# ---------------------------------------------------------------- hands: round fingertips, knuckles, tendons, nails
for s, (o, _) in hands.items():
    q = coords(o); W3 = {g.index: g.name for g in o.vertex_groups if g.name.startswith('finger') and g.name.endswith('-3' + s)}; own = np.array([max(((e.weight, int(W3[e.group][6])) for e in w.groups if e.group in W3), default=(0, 0)) for w in o.data.vertices])
    for f in range(1, 6):
        a, b = J[f'finger{f}-3' + s]; d = (b - a) / np.linalg.norm(b - a); t = (q - b) @ d; r = q - b - np.outer(t, d); rr = np.linalg.norm(r, axis=1); m = (own[:, 1] == f) & (own[:, 0] > .5) & (t > -.016); mb = m & (np.abs(t - t[m].max() + .013) < .003); R0 = np.percentile(rr[mb], 85); te = t[m].max(); l = 1.15 * R0; u = np.clip((t - te + l) / l, 0, 1); lim = R0 * np.sqrt(np.clip(1 - u ** 2, .0, 1)) + .0006; k_ = np.where(m & (u > 0), np.minimum(1, lim / np.maximum(rr, 1e-6)), 1); q += r * (k_ - 1)[:, None]
    k_ = 1 if s == '.L' else -1; kn = [J[f'finger{i}-1' + s][0] for i in (2, 3, 4, 5)]; wr = J['wrist' + s][0]; F_ = np.mean(kn, 0) - wr; HL = np.linalg.norm(F_); F_ = F_ / HL; T_ = kn[0] - kn[3]; T_ = T_ - F_ * (T_ @ F_); T_ /= np.linalg.norm(T_); D_ = -np.cross(F_, T_) * k_
    setco(o, q); nn = normals(o); best = np.full(len(q), 9.); bump = np.zeros(len(q)); nail = np.zeros(len(q)); al = (q - wr) @ F_ / HL
    for f in range(1, 6):
        for i in (1, 2, 3):
            a, b = J[f'finger{f}-{i}' + s]; d = (b - a) / np.linalg.norm(b - a)
            if f > 1 or i > 1: dq = np.linalg.norm(q - a, axis=1); bump = np.maximum(bump, np.exp(-(dq / (.0115 if i == 1 else .0085)) ** 2) * (.0016 if i == 1 else .0009))
            if i == 3:                                     # the nail lies on the back of the last joint: away from the side the finger bends to
                a0, b0 = J[f'finger{f}-2' + s]; e0 = (b0 - a0) / np.linalg.norm(b0 - a0); bk = e0 - d * (e0 @ d); bk = bk / np.linalg.norm(bk) if f > 1 and np.linalg.norm(bk) > .08 else D_ - d * (D_ @ d); bk /= np.linalg.norm(bk); u_ = (q - b) @ d; c_ = np.cross(d, bk); w_ = np.abs((q - b) @ c_); up_ = (q - b) @ bk; NL = ss(-.0160, -.0145, u_) * ss(.0050, .0040, w_) * ss(.25, .45, nn @ bk) * (np.linalg.norm(q - b, axis=1) < .02) * (own[:, 1] == f) * (own[:, 0] > .4); nail = np.maximum(nail, NL)
    ten = np.zeros(len(q))
    for j, off in enumerate((.009, .003, -.003, -.009)): a = wr + T_ * off; b = kn[j]; d = (b - a) / np.linalg.norm(b - a); la = np.abs((q - a - np.outer((q - a) @ d, d)) @ T_); ten = np.maximum(ten, np.exp(-(la / .0034) ** 2))
    dor = np.clip(nn @ D_, 0, 1); env = ss(.02, .30, al) * ss(1.10, .90, al) * dor; q = q + np.outer(env * (.0014 * ten - .0006), D_) + nn * (bump * (nn @ D_ > -.2) + nail * .0005)[:, None]; setco(o, q); o.data.materials.append(mat('nail'))
    vn = nail > .5
    for p in o.data.polygons: p.material_index = int(all(vn[i] for i in p.vertices))
for s, (o, _) in feet.items():                             # feet: tendons, ankle, toenails
    q = coords(o); nn = normals(o); W3 = {g.index: g.name for g in o.vertex_groups if g.name.startswith('toe') and g.name[3:4].isdigit() and g.name.endswith(s)}; own = np.array([max(((e.weight, int(W3[e.group][3])) for e in w.groups if e.group in W3), default=(0, 0)) for w in o.data.vertices]); nail = np.zeros(len(q)); A = J['foot' + s][0]; h = np.zeros(len(q))
    for f in range(1, 6):
        j_ = max(i for i in (1, 2, 3) if f'toe{f}-{i}' + s in J); b = J[f'toe{f}-{j_}' + s][1]; a = J[f'toe{f}-1' + s][0]; m = (own[:, 1] == f) & (own[:, 0] > .5); tip = q[m][:, 1].min(); xc = np.median(q[m & (q[:, 1] < tip + .012)][:, 0]); wd = np.ptp(q[m & (q[:, 1] < tip + .012)][:, 0]); nail = np.maximum(nail, m * ss(.36, .30, np.abs(q[:, 0] - xc) / wd) * ss(.35, .55, nn[:, 2]) * ss(tip + (.018 if f == 1 else .012), tip + (.015 if f == 1 else .010), q[:, 1]) * (q[:, 1] > tip + .001))
        d = a - A; d /= np.linalg.norm(d); w_ = np.linalg.norm(np.cross(q - A, d)[:, 2:], axis=1); h = np.maximum(h, .0016 * np.exp(-(w_ / .0045) ** 2) * ss(.3, .7, nn[:, 2]) * ss(A[1] - .03, A[1] - .06, q[:, 1]) * (q[:, 1] > a[1] - .01))
    setco(o, q + nn * (h + nail * .0006)[:, None]); o.data.materials.append(mat('nail')); vn = nail > .5; print('FOOT', s, 'toes reach y', q[:, 1].min().round(3), 'nail points', int(vn.sum()))
    for p in o.data.polygons: p.material_index = int(all(vn[i] for i in p.vertices))
for s, k in (('.L', 1), ('.R', -1)):                       # balls behind the lids; the game mesh builds its own patch (face_low.py)
    r = .0140; th = np.linspace(0, math.pi, 17); a = np.linspace(0, 2 * math.pi, 28, endpoint=False); c0 = np.array([k * IRIS[0], FRONT + r + .0012, IRIS[2]])
    vv, f = grid(np.array([c0 + np.c_[np.cos(a) * math.sin(t) * r, np.full(28, -math.cos(t) * r), np.sin(a) * math.sin(t) * r] for t in th[1:-1]]), cap0=True, cap1=True); fix(obj('Eye' + s, vv, f, 'eye'))
print('SKIN', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.data.objects.remove(body); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/skin.blend'))
