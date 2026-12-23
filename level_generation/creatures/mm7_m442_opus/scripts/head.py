"""Step 1f: head, neck and the skin in the open blouse, eyes, hair drawn back into a pony tail, front locks, red ribbon.
Writes work/head.blend."""
exec(open(__file__.replace('head.py', 'helpers.py')).read())
eL, eR = J['eye.L'][0], J['eye.R'][0]; EZ = eL[2]; co = np.array([v.co[:] for v in body.data.vertices]); EM = np.load(P / 'work/ear_mask.npy')
FA = [p.vertices[:] for p in body.data.polygons]; BS = BVHTree.FromPolygons(co.tolist(), [f for f in FA if max(EM[i] for i in f) < .02])      # head without ears
sk = co[(co[:, 2] > EZ + .02) & (EM < .02)]; C = np.array([0, (sk[:, 1].min() + sk[:, 1].max()) / 2, EZ + .018]); crown = sk[:, 2].max(); ear = co[EM > .5]; print('C', C.round(3), 'crown', crown, 'skull y', sk[:, 1].min().round(3), sk[:, 1].max().round(3), 'ear y', ear[:, 1].min().round(3), ear[:, 1].max().round(3), 'z', ear[:, 2].min().round(3), ear[:, 2].max().round(3))
def out(d, c=C, R=.30):
    d = np.asarray(d, float) / np.linalg.norm(d); h = BS.ray_cast(Vector(c + d * R), Vector(-d)); r = R - h[3] if h[0] else np.nan; return r if .05 < r < .118 else np.nan      # shoulders and the holes left by the ears do not count
def face(x, z, off=0.0):
    h = BV.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0))); n = np.array(h[1]); return np.array([x, -.5 + h[3], z]) + n * off, n
# ---- skin
me = body.data.copy(); o = bpy.data.objects.new('Skin', me); sc.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me)
def keep(c): return (abs(c.x) < .125 and c.z > 1.29) or (c.y < .0 and abs(c.x) < .088 and c.z > 1.05)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free(); bpy.context.view_layer.objects.active = o
for x in bpy.data.objects: x.select_set(x is o)
m = o.modifiers.new('s', 'SUBSURF'); m.levels = 2; bpy.ops.object.modifier_apply(modifier='s'); me = o.data; me.materials.clear(); me.materials.append(mat('skin'))
for p in me.polygons: p.use_smooth = True; p.material_index = 0
v = np.array([p.co[:] for p in me.vertices]); n = np.array([p.normal[:] for p in me.vertices])
# eyes: the ball first, then lids that lie on it: the upper one lowered onto the iris, with a fold above it
RB = .0139; IR = .0058; ball = {}
for s, e in (('.L', eL), ('.R', eR)):
    lid = [face(e[0] + dx, EZ + dz)[0][1] for dx, dz in ((0, .0085), (0, -.0085), (.012, 0), (-.012, 0))]; ball[s] = np.array([e[0], np.mean(lid[:2]) + RB + .0002, EZ - .0004]); print('eye', s, 'lids', np.round(lid, 4), 'front of ball', round(ball[s][1] - RB, 4))
for s, e in (('.L', eL), ('.R', eR)):
    k = 1 if s == '.L' else -1; c = ball[s]; dx = (v[:, 0] - c[0]) * k; dz = v[:, 2] - c[2]; near_ = (np.abs(dx) < .022) & (np.abs(dz) < .024) & (v[:, 1] < c[1] - .004); ar = np.clip(1 - ((dx - .001) / .0165) ** 2, 0, 1)
    up_ = near_ * ar ** .7 * ss(-.001, .0035, dz) * ss(.0165, .0070, dz); v[:, 2] -= .0007 * up_; lo_ = near_ * ar * ss(.001, -.0035, dz) * ss(-.0150, -.0060, dz); v[:, 2] += .0002 * lo_; dz = v[:, 2] - c[2]
    rr2 = RB ** 2 - (dx ** 2 + dz ** 2); sk_y = c[1] - np.sqrt(np.maximum(rr2, 0)) - .0015; on_ = near_ * (rr2 > 0) * ss(.0118, .0095, np.hypot(dx, dz * 1.05)); v[:, 1] = np.where(on_ > 0, v[:, 1] * (1 - on_) + np.minimum(v[:, 1], sk_y) * on_, v[:, 1])      # lids clear the ball
    cz = .0092 - .0030 * (dx / .014) ** 2 + .0010 * dx / .014; v[:, 1] += near_ * ar ** .5 * (.0016 * np.exp(-((dz - cz) / .0011) ** 2) - .0010 * np.exp(-((dz - cz - .0032) / .0020) ** 2)); bg = -.0098 + .0016 * (dx / .014) ** 2; v[:, 1] += near_ * ar ** .5 * .0005 * np.exp(-((dz - bg) / .0012) ** 2)      # fold of the upper lid, a hint of a bag below
# brows drawn into a frown, two short creases between them, a soft line from the nose to the mouth
ax = np.abs(v[:, 0]); brow_ = lambda v, ax: np.exp(-((v[:, 2] - EZ - np.interp(ax, [.009, .017, .027, .037, .045, .053], [.0148, .0178, .0222, .0243, .0232, .0186])) / np.interp(ax, [.009, .020, .036, .053], [.0025, .0027, .0020, .0009])) ** 4) * ss(.0070, .0100, ax) * ss(.055, .050, ax) * (v[:, 1] < -.07); brow = brow_(v, ax); v += n * (brow * .0010 + .0013 * np.exp(-((v[:, 2] - EZ - np.interp(ax, [.006, .018, .034, .050], [.0135, .0170, .0225, .0190])) / .0058) ** 2) * ss(.056, .040, ax) * (v[:, 1] < -.07))[:, None]
fr_ = np.exp(-((ax - .0052 - .10 * (v[:, 2] - EZ - .020)) / .0012) ** 2) * ss(.010, .015, v[:, 2] - EZ) * ss(.034, .024, v[:, 2] - EZ) * (v[:, 1] < -.07); v += n * (-.0007 * fr_ + .0004 * np.exp(-((ax - .0088) / .0022) ** 2) * ss(.010, .015, v[:, 2] - EZ) * ss(.030, .022, v[:, 2] - EZ) * (v[:, 1] < -.07))[:, None]
me.vertices.foreach_set('co', v.ravel()); me.update(); bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); drop = []
for s in ('.L', '.R'):                                     # the inside of the lids goes; the open edge becomes one even line with a small rim that runs back onto the ball
    c = Vector(ball[s]); drop += [f for f in bm.faces if abs((q := f.calc_center_median() - c).x) < .0195 and abs(q.z) < .0135 and q.y < .004 and q.length < RB + .0045 and f.normal.dot(q.normalized()) < (.30 if q.z > -.0035 else -.05)]
bmesh.ops.delete(bm, geom=drop, context='FACES')
RIMS = {}
def GAPS(bm, mz):                                          # how far the lips stand apart at the middle and half way to the corner
    t = BVHTree.FromBMesh(bm); o_ = []
    for x in (0, .009, .016):
        y0 = t.ray_cast(Vector((x, -.3, mz + .006)), Vector((0, 1, 0)))[0].y; z = [z for z in np.arange(mz - .012, mz + .012, .0003) if (lambda h: h is None or h.y > y0 + .0045)(t.ray_cast(Vector((x, -.3, z)), Vector((0, 1, 0)))[0])]; o_.append(len(z) * .0003)
    return o_
left = set(bm.faces); best = []                            # scraps left behind
while left:
    st = [left.pop()]; comp = [st[0]]
    while st:
        for e in st.pop().edges:
            for q in e.link_faces:
                if q in left: left.discard(q); st.append(q); comp.append(q)
    best.append(comp)
best.sort(key=len); print('lid scraps', len(drop), [len(x) for x in best]); bmesh.ops.delete(bm, geom=[f for x in best[:-1] for f in x if min((f.calc_center_median() - Vector(ball[s])).length for s in ball) < .03], context='FACES'); bmesh.ops.delete(bm, geom=[v_ for v_ in bm.verts if not v_.link_faces], context='VERTS')
for s in ('.L', '.R'):
    c = Vector(ball[s]); vs = [x for x in bm.verts if x.is_boundary and (x.co - c).length < .030]; nb = {x: [e.other_vert(x) for e in x.link_edges if e.is_boundary] for x in vs}
    for _ in range(14):
        new = {x: x.co * .5 + (nb[x][0].co + nb[x][1].co) * .25 for x in vs if len(nb[x]) == 2}
        for x, q in new.items(): x.co = q
    for x in vs: q = x.co - c; x.co = c + q.normalized() * max(q.length, RB + .0014)
    RIMS[s] = [x.co.copy() for x in vs]; es = [e for e in bm.edges if e.is_boundary and all((x.co - c).length < .030 for x in e.verts)]; r = bmesh.ops.extrude_edge_only(bm, edges=es); nv = [x for x in r['geom'] if isinstance(x, bmesh.types.BMVert)]
    for x in nv: q = x.co - c; q.x *= .97; q.z *= .93; x.co = c + q.normalized() * (RB - .0010)
    print('eye rim', s, len(vs), 'opening mm', round(1000 * (max(x.co.x for x in vs) - min(x.co.x for x in vs)), 1), round(1000 * (max(x.co.z for x in vs) - min(x.co.z for x in vs)), 1))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); lay_ = bm.verts.layers.deform.active; gi = o.vertex_groups['lips'].index; L_ = np.array([x.co[:] for x in bm.verts if x[lay_].get(gi, 0) > .5]); MX = np.linspace(0, .034, 18); MY = np.array([min([q[1] for q in L_ if abs(abs(q[0]) - x) < .003], default=np.nan) for x in MX]); ok_ = np.isfinite(MY); MY = np.interp(MX, MX[ok_], MY[ok_]); fr_ = L_[np.abs(L_[:, 0]) < .004]; MZ = float(np.median(fr_[:, 2])); print('mouth', round(MZ - EZ, 4), 'front', MY.round(3)[::4])
t_ = BVHTree.FromBMesh(bm); deep_ = lambda c: abs(c.x) < .045 and c.y < -.045 and abs(c.z - MZ) < .040 and c.y > np.interp(abs(c.x), MX, MY) + .0095 and t_.ray_cast(c - Vector((0, .0008, 0)), Vector((0, -1, 0)), .06)[0] is not None; st = [f for f in bm.faces if abs((c := f.calc_center_median()).x) < .018 and abs(c.z - MZ) < .008 and deep_(c) and t_.ray_cast(Vector((c.x, -.3, c.z)), Vector((0, 1, 0)))[0].y < c.y - .004]; got = set(st)
while st:
    for e in st.pop().edges:
        for q in e.link_faces:
            if q not in got and deep_(q.calc_center_median()): got.add(q); st.append(q)
drop = list(got); bmesh.ops.delete(bm, geom=drop, context='FACES')      # a shallow mouth with a back wall
es = [e for e in bm.edges if e.is_boundary and all(abs(x.co.x) < .036 and abs(x.co.z - MZ) < .031 and x.co.y < -.09 for x in e.verts)]; print('mouth bag', len(drop), 'rim', len(es), 'opening mm', [round(1000 * w, 1) for w in GAPS(bm, MZ)])
if es:
    r = bmesh.ops.triangle_fill(bm, edges=es, use_beauty=True); bm.normal_update(); [f.normal_flip() for f in r['geom'] if isinstance(f, bmesh.types.BMFace) and f.normal.y > 0]; bm.normal_update()
bm.to_mesh(me); bm.free(); me.update(); v = np.array([p.co[:] for p in me.vertices]); ax = np.abs(v[:, 0]); brow = brow_(v, ax); lash = np.zeros(len(v))      # masks for the paint, shown in the head pictures (heads.py): brows, lid line, lips, the dark between them
tv_ = BVHTree.FromPolygons(v.tolist(), [p.vertices[:] for p in me.polygons])
for s in ('.L', '.R'):                                     # the opening as seen from the front, its upper and lower edge for every x
    X_ = np.arange(-.021, .0211, .0005); U_, W_ = np.full(len(X_), np.nan), np.full(len(X_), np.nan)
    for i, x in enumerate(X_):
        op_ = []
        for z in np.arange(-.012, .012, .00025):
            r2 = RB ** 2 - x * x - z * z
            if r2 <= 0: continue
            h = tv_.ray_cast(Vector((ball[s][0] + x, -.3, ball[s][2] + z)), Vector((0, 1, 0)))
            if h[0] is None or h[0].y > ball[s][1] - math.sqrt(r2) + .0002: op_.append(z)
        if op_: U_[i], W_[i] = max(op_), min(op_)
    ok_ = np.isfinite(U_); lo_, hi_ = X_[ok_].min(), X_[ok_].max(); q = v - ball[s]; xx = np.clip(q[:, 0], lo_, hi_); out_ = np.abs(q[:, 0] - xx); du_ = q[:, 2] - np.interp(xx, X_[ok_], U_[ok_]); dl_ = np.interp(xx, X_[ok_], W_[ok_]) - q[:, 2]; fr_ = (np.abs(q[:, 0]) < .024) & (np.abs(q[:, 2]) < .016) & (q[:, 1] < .004)
    wing_ = ss(.0045, .0005, out_); lash = np.maximum(lash, fr_ * wing_ * np.maximum(ss(.0027, .0021, du_) * ss(-.0022, -.0012, du_), .55 * ss(.0012, .0008, dl_) * ss(-.0010, -.0004, dl_))); print('lid line', s, 'opening', round(1000 * (hi_ - lo_), 1), round(1000 * np.nanmax(U_ - W_), 1))
for s in ():
    q = v - ball[s]; r_ = np.linalg.norm(q, axis=1); near_ = (np.abs(q[:, 0]) < .021) & (np.abs(q[:, 2]) < .016) & (q[:, 1] < .004); rim = np.array([x[:] for x in RIMS[s]]); d_ = np.full(len(v), 1.); i_ = np.nonzero(near_)[0]; dd_ = np.linalg.norm(v[i_][:, None] - rim[None], axis=2); d_[i_] = dd_.min(1); up_ = rim[dd_.argmin(1), 2] - ball[s][2]; lash[i_] = ss(.0021, .0013, d_[i_]) * np.where(up_ > .0005, 1, .35)
gi = o.vertex_groups['lips'].index; lip = np.array([next((g.weight for g in x.groups if g.group == gi), 0) for x in me.vertices]); t_ = BVHTree.FromPolygons(v.tolist(), [p.vertices[:] for p in me.polygons]); in_ = ss(.0022, .0045, v[:, 1] - np.interp(ax, MX, MY)) * (np.abs(v[:, 2] - MZ) < .0125) * (ax < .029); in_ *= np.array([1. if q <= 0 else float(t_.ray_cast(Vector(p) - Vector((0, .0012, 0)), Vector((0, -1, 0)), .04)[0] is not None or q > .9 and abs(p[2] - MZ) < .0045) for p, q in zip(v, in_)])
for nm, q in (('brow', np.maximum(brow, lash)), ('lip', lip), ('mouth', in_)): at_ = me.attributes.new(nm, 'FLOAT', 'POINT'); at_.data.foreach_set('value', q.astype('f4'))
o['mouth'] = [MZ, float(MY[0])]; o['mouth_y'] = [float(np.interp(x, MX, MY)) for x in (0, .009, .018, .025)]
# ---- eyes
for s, e in (('.L', eL), ('.R', eR)):
    r = RB; c0 = ball[s]; gz = np.array([-.0006 * (1 if s == '.L' else -1), 0, -.0008]); ax_ = np.array([gz[0], -r, gz[2]]); ax_ /= np.linalg.norm(ax_); u1 = np.cross((0, 0, 1.), ax_); u1 /= np.linalg.norm(u1); u2 = np.cross(ax_, u1)
    for nm, S_, T_ in (('Eye', 40, [.06, .12, .186, .187, .27, .36, .455, .468, .56, .70, .90, 1.15, 1.45, 1.6]), ('EyeLow', 12, [.187, .468, .90, 1.50])):      # rings at pupil and iris in both
        a = np.linspace(0, 2 * math.pi, S_, endpoint=False); rows = [c0 + (0, .0005 if nm == 'EyeLow' else 0, 0) + ax_ * math.cos(t) * r * (1 + .035 * ss(.60, .25, t)) + np.outer(np.cos(a) * math.sin(t) * r, u1) + np.outer(np.sin(a) * math.sin(t) * r, u2) for t in T_]
        vv, f = grid(np.array(rows), cap0=True); q = obj(nm + s, vv, f, 'eye'); q.data.materials.append(mat('iris')); q.data.materials.append(mat('hair')); me_ = q.data
        if me_.polygons[len(me_.polygons) - 1].normal.y > 0: me_.flip_normals()
        for p in me_.polygons: d = math.asin(min(1, np.linalg.norm(np.cross(np.array(p.center) - c0, ax_)) / r)); p.material_index = 2 if d < .186 else 1 if d < .462 else 0
# ---- hair cap: rays that run from the tie over the skull to the hairline, so every strand flows into the tail
kd = np.array([-.10, .52, .85]); kd /= np.linalg.norm(kd); e1 = np.array([1., 0, 0]) - kd * kd[0]; e1 /= np.linalg.norm(e1); e2 = np.cross(kd, e1); T = 72
# one closed mass combed back: six shallow points on the forehead, one lock before each ear down to the jaw. The hairline is a line of nodes (azimuth, height over the eyes, 1 = end of a strand, -1 = groove);
# every column of the cap runs from the tie to its place on that line, the locks by way of the temple.
base_ = lambda az: np.interp(abs(az), [0, 20, 35, 44, 50], [.0620, .0590, .0490, .0390, .0250])
fr_n = [(-50, .025, -1), (-42, base_(42) - .0050, 1), (-35, base_(35), -1), (-27, base_(27) - .0070, 1), (-19, base_(19), -1), (-11, base_(11) - .0040, 1), (-3, base_(3), -1), (6, base_(6) - .0058, 1), (14, base_(14), -1), (22, base_(22) - .0042, 1), (30, base_(30), -1), (39, base_(39) - .0066, 1)]
sd_n = [(50, .025, -1), (55.5, -.020, 0), (62, -.060, 0), (66.5, -.088, 1), (70.5, -.060, 0), (75.5, -.020, 0), (79.5, .010, -1), (88, .027, 0), (99, .037, 1), (110, .014, -1), (121, -.024, 1), (134, -.052, -1), (148, -.068, 1), (164, -.075, -1)]
ND = fr_n + sd_n + [(180, -.078, 1)] + [(-a_, z_, k_) for a_, z_, k_ in sd_n[:0:-1]]; ln_ = np.array([math.hypot((((ND[(i + 1) % len(ND)][0] - n_[0]) + 180) % 360 - 180) * .00145, (ND[(i + 1) % len(ND)][1] - n_[1]) * .8) for i, n_ in enumerate(ND)]); cnt_ = np.maximum(4, np.round(ln_ / ln_.sum() * 216)).astype(int); AZ, HZ, ST, NODE = [], [], [], []
for i, (a_, z_, k_) in enumerate(ND):
    b_ = ND[(i + 1) % len(ND)]; NODE.append(len(AZ)); u_ = np.arange(cnt_[i]) / cnt_[i]; uz_ = u_ if not (k_ and b_[2]) or abs(a_) > 60 else (u_ ** 1.7 if k_ < 0 else 1 - (1 - u_) ** 1.7); AZ += (a_ + (((b_[0] - a_) + 180) % 360 - 180) * u_).tolist(); HZ += (z_ + (b_[1] - z_) * uz_).tolist()
sg = [(NODE[i], n_[2]) for i, n_ in enumerate(ND) if n_[2]]; A = len(AZ); AZ, HZ = np.array(AZ), np.array(HZ); AZ = (AZ + 180) % 360 - 180; ST = np.empty(A)
for (a_, x_), (b_, y_) in zip(sg, sg[1:] + [(sg[0][0] + A, sg[0][1])]): t = np.arange(a_, b_ + 1); ST[t % A] = x_ + (y_ - x_) * (.5 - .5 * np.cos(math.pi * (t - a_) / (b_ - a_)))
def onskin(az, dz):                                        # point of the skull at this azimuth and height
    a_ = math.radians(az); d = np.array([math.sin(a_), -math.cos(a_), 0]); c0 = np.array([0, C[1], EZ + dz]); h = BS.ray_cast(Vector(c0 + d * .13), Vector(-d), .13); h = h if h[0] is not None else BV.ray_cast(Vector(c0 + d * .13), Vector(-d), .13); assert h[0] is not None, (az, dz, C); return np.array(h[0])
def far_out(d): h = BS.ray_cast(Vector(C + d * .30), Vector(-d)); r = .30 - h[3] if h[0] else np.nan; return r if .05 < r < .150 else np.nan
un_ = lambda v_: v_ / np.linalg.norm(v_, axis=-1, keepdims=True); E_ = un_(np.array([onskin(a_, z_) for a_, z_ in zip(AZ, HZ)]) - C); lk = ss(48, 57, np.abs(AZ)) * ss(82, 74, np.abs(AZ))      # weight of the side locks
VI = np.array([un_(onskin(math.copysign(1, a_) * (52 + (abs(a_) - 50) * .55), .034) - C) for a_ in AZ]); mid_ = un_(E_ + kd); CT_ = un_(mid_ * (1 - lk[:, None]) + VI * lk[:, None]); wp = np.unwrap(np.radians(AZ)) * 1.0; wp = wp + .10 * np.sin(3 * wp + 1)
q = np.linspace(0, 1, T); rows = []; fr = np.exp(-(AZ / 58) ** 4); X_ = np.r_[.03 + .97 * q, 1.010]; D3 = np.empty((T + 1, A, 3)); RR = np.empty((T + 1, A))
for j, x in enumerate(X_): g_ = lk * .30; w1 = 2 * x * (1 - x) * (1 + g_); D3[j] = un_((1 - x) ** 2 * kd + w1[:, None] * CT_ + x * x * E_); RR[j] = [far_out(d) for d in D3[j]]
for i in range(A): ok = np.isfinite(RR[:, i]); RR[:, i] = np.interp(np.arange(T + 1), np.nonzero(ok)[0], RR[ok, i])
for _ in range(8): m_ = .5 * RR + .25 * (np.roll(RR, 1, 1) + np.roll(RR, -1, 1)); m_ = np.maximum(m_, RR); w_ = lk * ss(50, 66, np.arange(T + 1))[:, None]; RR = RR + (m_ - RR) * w_      # the ends of the locks bridge the hollow under the cheek
for _ in range(3): RR[:-6] = .5 * RR[:-6] + .25 * (np.roll(RR[:-6], 1, 1) + np.roll(RR[:-6], -1, 1)); RR[1:-6] = .5 * RR[1:-6] + .25 * (RR[:-7] + RR[2:-5])
for j, x in enumerate(q):
    t = np.arccos(np.clip(D3[j] @ kd, -1, 1)); sc_ = np.clip(np.sin(t) * 1.25, .12, 1); end_ = ss(1.0, .86, x)
    vol = (.0095 + fr * .0030 * np.exp(-((x - .60) / .18) ** 2) - .0040 * lk * ss(.45, .75, x) - .0030 * (1 - lk) * ss(.72, .97, x)) * end_ ** .6 + .0085 * ss(.30, .04, x)
    br = np.sign(ST) * np.abs(ST) ** .8; cl_ = np.sin(29 * wp + 2.0 * x) * .55 + np.sin(43 * wp - 3 * x + 1) * .45; fi = np.sin(71 * wp + 4 * x) * .5 + np.sin(109 * wp - 2 * x) * .5
    h = .0018 + vol + sc_ * end_ * (.0040 * br * (1 - .65 * lk * ss(.55, .85, x)) + (.0013 * cl_ + .0006 * fi) * (1 - .8 * lk * ss(.6, .85, x))); rows.append(C + D3[j] * (RR[j] + h)[:, None])
rows.append(C + D3[T] * (RR[T] - .005)[:, None])
vv, f = grid(np.array(rows), cap0=True); hair_ = fix(obj('Hair', vv, f, 'hair')); hair_['nodes'] = NODE; print('hair', A, 'columns', len(NODE), 'nodes, lock tips', np.round(rows[-2][[NODE[k] for k, n_ in enumerate(ND) if abs(n_[0]) == 66.5]] - [0, 0, EZ], 3).tolist()); K = C + kd * (np.nanmean(RR[0]) + .016); print('tie at', K.round(3))
# ---- locks
def around(az, dz, off, k=1):
    a = math.radians(az); d = np.array([math.sin(a) * k, -math.cos(a), 0]); c0 = np.array([0, C[1], EZ + dz]); return c0 + d * (np.nan_to_num(out(d, c=c0), nan=.075) + off)
def dome(az, el, off, k=1): a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e) * k, -math.cos(a) * math.cos(e), math.sin(e)]); return C + d * (np.nan_to_num(out(d), nan=.09) + off)
un = lambda v_: np.asarray(v_, float) / np.linalg.norm(v_)
def lock(name, pts, width, thick, nrm, S=26, rid=.10, seed=0, m='hair'):
    c = spline(pts, 46); u = np.linspace(0, 1, 46); w = np.interp(u, *zip(*width)); th = np.interp(u, *zip(*thick)); a = np.linspace(0, 2 * math.pi, S, endpoint=False); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nn = np.array([nrm(p) for p in c]) if callable(nrm) else np.tile(nrm, (46, 1)); nn = nn - t * (nn * t).sum(1)[:, None]; nn /= np.linalg.norm(nn, axis=1)[:, None]; b = np.cross(t, nn); rows = []
    for i in range(46): st = 1 + rid * np.sin(5 * a + seed + 3 * u[i]) + rid * .6 * np.sin(9 * a - 2 * seed - 4 * u[i]); rows.append(c[i] + np.outer(np.cos(a) * w[i] * .5 * st, b[i]) + np.outer(np.sin(a) * th[i] * .5 * st, nn[i]))
    vv, f = grid(np.array(rows), cap0=True, cap1=True); return fix(obj(name, vv, f, m))
# ---- pony tail: one full body, thickest a hand below the tie, rounded and tapering to one end
tl = [K - kd * .012, K + kd * .016, K + (-.006, .044, .030), K + (-.012, .083, .014), K + (-.016, .106, -.040), K + (-.018, .110, -.110), K + (-.018, .101, -.180), K + (-.016, .088, -.250)]
c = spline(tl, 90); u = np.linspace(0, 1, 90); t, nn, b = frames(c, (1, 0, 0)); a0 = np.linspace(0, 2 * math.pi, 108, endpoint=False); w = np.interp(u, [0, .07, .12, .20, .32, .50, .66, .80, .90, .96, 1], [.0150, .0150, .0185, .0300, .0390, .0432, .0415, .0350, .0265, .0185, .0100]); w = np.convolve(np.r_[[w[0]] * 3, w, [w[-1]] * 3], np.ones(7) / 7, 'valid'); w[-1] = .004; rows = []
for i in range(90):
    a = a0 - 1.35 * u[i]; ks_ = np.floor(6 * a0 / (2 * math.pi)).astype(int) % 6; end_ = np.array([.99, .70, .86, .97, .62, .80])[ks_]; big_ = np.array([.10, -.06, .12, -.08, .11, -.03])[ks_]; g_ = (6 * a0 / (2 * math.pi) + .5) % 1 - .5; st = (1 - .42 * ss(-.035, .025, u[i] - end_)) * (1 + big_ * ss(.12, .3, u[i])) + ss(.05, .2, u[i]) * (.110 - .430 * np.exp(-(g_ / .17) ** 2) + .024 * np.sin(15 * a - 5 * u[i]) + .016 * np.sin(29 * a + 3 * u[i]) + .011 * np.sin(47 * a - 5 * u[i])); rows.append(c[i] + np.outer(np.cos(a) * w[i] * st, nn[i]) + np.outer(np.sin(a) * w[i] * .86 * st, b[i]))
vv, f = grid(np.array(rows), cap0=True, cap1=True); fix(obj('Tail', vv, f, 'hair'))
# ---- ribbon: three turns round the tie, a small knot, two leaves up, one long end down
k1 = kd; x1 = np.cross(k1, (0, 0, 1)); x1 /= np.linalg.norm(x1); y1 = np.cross(k1, x1); a = np.linspace(0, 2 * math.pi, 72, endpoint=False); rows = []; c0 = K + kd * .004
for q_ in np.linspace(0, 1, 40):
    h = (q_ - .5) * .027; r = .0185 + .0026 * math.sqrt(max(0, 1 - (2 * q_ - 1) ** 6)) + .0016 * np.sin(q_ * 19 + .7 * np.sin(a) + a * .0) + .0007 * np.sin(5 * a + q_ * 6) - (.004 if q_ in (0, 1) else 0); rows.append(c0 + np.outer(np.full(72, h) + .0035 * np.sin(a + 1), k1) + np.outer(np.cos(a) * r, x1) + np.outer(np.sin(a) * r, y1))
vv, f = grid(np.array(rows)); fix(obj('Ribbon_wrap', vv, f, 'ribbon'))
kn = c0 + np.array([.017, -.012, .010]); a = np.linspace(0, 2 * math.pi, 40, endpoint=False); ax_ = np.array([.75, .1, .65]); ax_ /= np.linalg.norm(ax_); p1 = np.cross(ax_, (0, 1, 0)); p1 /= np.linalg.norm(p1); p2 = np.cross(ax_, p1)
vv, f = grid(np.array([kn + ax_ * x * .012 + np.outer(np.cos(a) * w_ * (1 + .10 * np.sin(5 * a + 3 * x)), p1) + np.outer(np.sin(a) * w_ * (1 + .10 * np.sin(5 * a + 3 * x)), p2) for x in np.linspace(-1, 1, 20)[1:-1] for w_ in [.0098 * math.sqrt(1 - abs(x) ** 2.5)]]), cap0=True, cap1=True); fix(obj('Ribbon_knot', vv, f, 'ribbon'))
def ribbon(name, pts, width, nrm0, nrm1, cup, seed):
    c = spline(pts, 60); u = np.linspace(0, 1, 60); w = np.interp(u, *zip(*width)); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n0_, n1_ = np.array(nrm0, float), np.array(nrm1, float); x = np.linspace(-1, 1, 21); rows = []
    for i in range(60):
        nn = n0_ * (1 - u[i]) + n1_ * u[i]; nn -= t[i] * (nn @ t[i]); nn /= np.linalg.norm(nn); b = np.cross(t[i], nn); z = cup * w[i] * (x ** 2 - .4) + .0014 * np.sin(4 * x + 6 * u[i] + seed) * ss(0, .3, u[i]) + .0030 * ss(.25, 0, u[i]) * np.sin(7 * x); e = .0011 * np.sqrt(np.clip(1 - np.abs(x) ** 10, 0, 1)) + .0002; p = c[i] + np.outer(x * w[i], b) + np.outer(z, nn); rows.append(np.vstack([p + np.outer(e, nn), (p - np.outer(e, nn))[::-1]]))
    vv, f = grid(np.array(rows), cap0=True, cap1=True); return fix(obj(name, vv, f, 'ribbon'))
top = 1.700 - kn[2]
ribbon('Ribbon_up', [kn, kn + (.022, .008, .034), kn + (.040, .018, .072), kn + (.066, .026, top)], [(0, .005), (.18, .012), (.5, .0255), (.75, .0215), (.92, .009), (1, .0010)], (-.45, -.8, .35), (-.75, -.35, .5), .34, 1)
ribbon('Ribbon_side', [kn, kn + (.026, .010, .012), kn + (.062, .030, .026), kn + (.092, .056, .044)], [(0, .005), (.2, .012), (.5, .0205), (.8, .015), (1, .0010)], (-.2, -.85, .45), (-.35, -.75, .55), .30, 2)
ks = c0 + np.array([-.018, .006, -.006]); ribbon('Ribbon_end', [ks, ks + (-.018, .012, -.020), ks + (-.046, .040, -.066), ks + (-.078, .066, -.122), ks + (-.108, .080, -.180)], [(0, .005), (.12, .0105), (.55, .0145), (.85, .0115), (1, .0010)], (-.45, -.80, .30), (-.50, -.80, .20), .22, 4)
np.savez(P / 'work/head_frame.npz', tail=np.array(tl), ribbon=np.array([ks, ks + (-.046, .040, -.066), ks + (-.108, .080, -.180)]), K=K, C=C, EZ=EZ)
save('head')
