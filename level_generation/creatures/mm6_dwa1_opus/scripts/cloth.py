"""Step 1b: tunic, skirt, trousers and the skin of arms and hands. The tunic is one grid with real armholes: work/cage.npz holds the coarse one (the game mesh), the detailed one is
the same grid divided four times on the same shape (shape.py) with folds and trim. Writes work/cloth.blend."""
exec(open(__file__.replace('cloth.py', 'helpers.py')).read()); exec(open(__file__.replace('cloth.py', 'shape.py')).read())
def act(o):
    bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
def app(o, kind, **k):
    m = o.modifiers.new('m', kind)
    for a, b in k.items(): setattr(m, a, b)
    act(o); bpy.ops.object.modifier_apply(modifier='m')
# ================================================================ the tunic's coarse grid
NB, NH, NF = 4, 4, 10; NC = 2 * (NB + NF); V, Q, FIX = [], [], []
def add(p, fix=0): V.append(np.asarray(p, float)); FIX.append(fix); return len(V) - 1
IDX = {}                                                   # (row, column) of the trunk
LOOP = {}
for s, k, c0 in (('.L', 1, 0), ('.R', -1, NB + NF)):      # armholes: a plane that leans in at the top, 16 points
    S0, a = ARM[s]; al = math.radians(20); n = np.array([k * math.cos(al), 0, math.sin(al)]); cc = S0 + np.array([-k * .006, .004, -.012]); ey = np.array([0, 1., 0]); ez = np.cross(n, ey) * k; ez = ez * np.sign(ez[2]); M = 2 * (NB + NH); an = np.radians(-135 + np.arange(M) * 360 / M); d = np.outer(np.cos(an), ey) + np.outer(np.sin(an), ez); p = ray(d_tunic, cc, d, .15)
    for j, (y_, z_) in enumerate(((None, .905), (-.040, None), (.012, None), (.068, None), (None, .905))):      # the lower points lie in the crease of the armpit itself: any farther out the sleeve has no underside and its faces fold over
        if y_ is None: p[j] = onto(d_tunic, np.array([[k * .218, p[j][1], z_]]))[0]; continue
        zs_ = np.linspace(.70, 1., 601); lo_ = []
        for x_ in np.arange(.196, .226, .003): dd = d_tunic(np.c_[np.full(601, k * x_), np.full(601, y_), zs_]); lo_.append((zs_[np.argmax(dd < 0)], x_))
        z_, x_ = max(lo_); p[j] = (k * x_, y_, z_)
    ids = [add(q, 1) for q in p]; LOOP[s] = ids      # 0 = lower front corner, then back along the bottom, up the back, forward over the top, down the front
    col = lambda j: (c0 + (j if k > 0 else NB - j)) % NC
    for j in range(NB + 1): IDX[5, col(j)] = ids[j]; IDX[5 + NH, col(j)] = ids[2 * NB + NH - j]
    for i in range(1, NH): IDX[5 + i, col(NB)] = ids[NB + i]; IDX[5 + i, col(0)] = ids[M - i]
ROWS = [.672, .716, .744, .782, .834]; pos = lambda r, c: V[IDX[r, c % NC]]
ph0 = np.array([math.atan2(pos(5, c)[1] - YC, pos(5, c)[0]) if (5, c) in IDX else np.nan for c in range(NC)]); ph0 = np.where(ph0 < math.radians(-60), ph0 + 2 * math.pi, ph0); ph0[0] = math.atan2(pos(5, 0)[1] - YC, pos(5, 0)[0]); ph0 = np.interp(np.arange(NC), np.r_[np.nonzero(~np.isnan(ph0))[0], NC], np.r_[ph0[~np.isnan(ph0)], ph0[0] + 2 * math.pi]); ev = ph0[2] + (np.arange(NC) - 2) * 2 * math.pi / NC
for r, z in enumerate(ROWS):
    for c in range(NC): ph = ev[c] + (ph0[c] - ev[c]) * ss(0, 5, r); IDX[r, c] = add([.19 * math.cos(ph), YC + .16 * math.sin(ph), z], 2 if r == 0 else 0)
for r in range(5, 5 + NH + 1):                             # front and back between the armholes
    for a_, b_, sg in ((NB, NB + NF, 1), (2 * NB + NF, NC, -1)):
        p, q = pos(r, a_), pos(r, b_)
        for c in range(a_ + 1, b_): t = (c - a_) / (b_ - a_); m = p * (1 - t) + q * t; m[1] += sg * .11 * math.sin(math.pi * t); m[2] -= (.050 if r == 5 + NH else 0) * math.sin(math.pi * t) * (1 if sg < 0 else .6); IDX[r, c] = add(m)
R1 = 5 + NH
for r, f in ((R1 + 1, .5), (R1 + 2, 1.)):                  # over the shoulder to the neck
    for c in range(NC): q = pos(R1, c); a_ = math.atan2(q[1] - .012, q[0]); nk = np.array([.100 * math.cos(a_), .012 + .092 * math.sin(a_), 1.050 + .012 * math.sin(a_)]); IDX[r, c] = add(q * (1 - f) + nk * f + np.array([0, 0, .012 * (f == .5)]), 1 if f == 1 else 0)
side = lambda c: c % NC in range(0, NB) or c % NC in range(NB + NF, 2 * NB + NF)
for r in range(R1 + 2):
    for c in range(NC):
        if 5 <= r < R1 and side(c): continue
        Q.append((IDX[r, c], IDX[r, (c + 1) % NC], IDX[r + 1, (c + 1) % NC], IDX[r + 1, c]))
SR = [.40, .74, 1.0]; HEM, SID = {}, {}
for s, k in (('.L', 1), ('.R', -1)):
    S0, a = ARM[s]; H = S0 + a * SLV; ey = un(np.array([0, 1., 0]) - a * a[1]); ez = np.cross(a, ey) * k; ez *= np.sign(ez[2]) or 1; M = len(LOOP[s]); an = tabs(s)[0]; hp = ray(d_tunic, H, np.outer(np.cos(an), ey) + np.outer(np.sin(an), ez), .13); prev = LOOP[s]; SID[s] = list(prev)
    for t in SR:
        ids = [add(V[LOOP[s][i]] * (1 - t) + hp[i] * t, 1 if t == 1 else 0) for i in range(M)]
        for i in range(M): j = (i + 1) % M; f = (prev[i], prev[j], ids[j], ids[i]); Q.append(f if k > 0 else f[::-1])
        prev = ids; SID[s] += ids
    HEM[s] = ids
V = np.array(V); FIX = np.array(FIX); Q = np.array(Q); E = np.unique(np.sort(np.vstack([Q[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0); dg = np.bincount(E.ravel(), minlength=len(V))[:, None]
for it in range(80):
    a = np.zeros_like(V); np.add.at(a, E[:, 0], V[E[:, 1]]); np.add.at(a, E[:, 1], V[E[:, 0]]); m = V * .5 + .5 * a / dg; mv = (FIX == 0); V[mv] = m[mv]; w = FIX == 2; V[w, :2] = m[w, :2]; V[FIX != 1] = onto(d_tunic, V[FIX != 1], 2); V[w, 2] = ROWS[0]
V = onto(d_tunic, V, 4); print('CAGE', len(V), 'points', len(Q), 'quads; worst distance to the shape mm', round(float(np.abs(d_tunic(V)).max() * 1000), 2), 'mirror mm', round(max(float(np.linalg.norm(V[LOOP['.L']] * [-1, 1, 1] - V[LOOP['.R']], axis=1).max()), 0) * 1000, 2))
qn = np.cross(V[Q[:, 2]] - V[Q[:, 0]], V[Q[:, 3]] - V[Q[:, 1]]); fl = (qn * grad(d_tunic, V[Q].mean(1))).sum(1) < 0; print('turned quads', int(fl.sum())); Q[fl] = Q[fl][:, ::-1]
_n = grad(d_tunic, V); _n /= np.linalg.norm(_n, axis=1)[:, None]; _f = np.where(np.isin(np.arange(len(V)), LOOP['.L'] + LOOP['.R'] + HEM['.L'] + HEM['.R']), 0, fold_big(V)); VF = V + _n * _f[:, None]; print('CAGE folds mm', round(float(_f.min()) * 1000, 1), 'to', round(float(_f.max()) * 1000, 1))
np.savez(P / 'work/cage.npz', v=VF, v0=V, q=Q, loopL=LOOP['.L'], loopR=LOOP['.R'], hemL=HEM['.L'], hemR=HEM['.R'], tabsL=np.array(tabs('.L')[1:]), tabsR=np.array(tabs('.R')[1:]), sl=SID['.L'], sr=SID['.R'], neck=[IDX[R1 + 2, c] for c in range(NC)], low=[IDX[0, c] for c in range(NC)])
# ================================================================ detailed tunic
o = obj('Tunic', V, Q, 'cloth'); app(o, 'SUBSURF', levels=5, boundary_smooth='ALL'); v = np.array([x.co[:] for x in o.data.vertices]); v = onto(d_tunic, v, 3); n = grad(d_tunic, v); n /= np.linalg.norm(n, axis=1)[:, None]
ph = np.arctan2(v[:, 1] - YC, v[:, 0]); z = v[:, 2]; d = .0030 * ss(.835, .735, z) * np.sin(15 * ph + 2.2 * np.sin(3 * ph) + 6 * (z - .7)) + .0016 * noise(v[:, 0] * 14 + 3, z * 16, 3, 6, .5, 2) + fold_big(v); d += .0042 * ss(.724, .745, z) * ss(.86, .775, z) * np.abs(np.sin(11 * ph + 1.6 * np.sin(3 * ph) + 26 * (z - .74))) ** 3      # sharp creases between the soft bags over the belt
CUT = []
TR = np.zeros(len(v)); CK = np.zeros(len(v))
def checks(u, h, W, HB_, HW, per, bw):                    # the trim: a woven band on the hem and square tabs above it; u along, h above the hem
    x = u % per; tab = (np.abs(x - per / 2) < bw / 2) & (h < HW); on = (h < HB_) | tab; c = (np.floor(u / W) + np.floor(h / W)) % 2; e = np.minimum(np.minimum(u % W, W - u % W), np.minimum(h % W, W - h % W)) / W; return on, c, on * (.0010 + .0010 * np.clip(e * 4, 0, 1))
for s, k in (('.L', 1), ('.R', -1)):
    S0, a = ARM[s]; q = v - S0; t = q @ a; r = q - np.outer(t, a); rl = np.linalg.norm(r, axis=1); ey = un(np.array([0, 1., 0]) - a * a[1]); ex = np.cross(a, ey); an = np.arctan2(r @ ex, r @ ey); on = (v[:, 0] * k > .19) & (rl < .13) & (t > .0)
    und = np.exp(-((np.abs(np.angle(np.exp(1j * (an - (math.pi if (ex[2] * 1) > 0 else 0) * 0 - math.atan2(-ex[2], -ey[2]))))) / 1.0) ** 2)); soft_ = ss(.190, .222, v[:, 0] * k); d += on * soft_ * .0034 * und * np.sin(t * 150 + 1.5 * np.sin(2 * an)) * ss(.0, .03, t) * ss(.14, .11, t) + on * soft_ * .0022 * np.sin(4 * an + 1 + 20 * t) * ss(.05, .14, t)      # creases under the arm, soft waves at the hem
    q = v - (S0 + a * .02 + np.array([-k * .02, 0, -.075])); u_ = q @ un([-k * .55, 0, -.83]); w_ = q @ un([-k * .83, 0, .55]); f_ = (np.abs(v[:, 0]) < .20) & (v[:, 0] * k > .02); d += f_ * .0026 * np.sin(w_ * 150) * np.exp(-(w_ / .035) ** 2) * ss(-.01, .03, u_) * ss(.13, .04, u_)      # pulls from the armpit
    ez = np.cross(a, ey) * k; ez = ez * (np.sign(ez[2]) or 1); ah = np.arctan2(r @ ez, r @ ey); TA, TL, TN = tabs(s); rel = (ah - TA[0]) % (2 * math.pi); ed_ = np.r_[(TA - TA[0]) % (2 * math.pi), 2 * math.pi]; j_ = np.clip(np.searchsorted(ed_, rel, 'right') - 1, 0, 15); tab = j_ % 2 == 0; bot = np.where(tab, TL[j_ // 2], TN[j_ // 2]); CUT.append((on & (t > .10), a, t, bot))
    h = SLV - t; o_ = on & ((t > bot - .0085) | (tab & (t > SLV - .031))); c_ = (np.floor(ah * .078 / .0062) + np.floor(h / .0062)) % 2; TR[o_] = 1; CK[o_] = c_[o_]; d += o_ * .0016
v = v + n * d[:, None]
for on, a, t, bot in CUT: v[on] -= np.outer(np.maximum(0, t - bot)[on], a)      # square tabs: between them the hem ends higher
o.data.vertices.foreach_set('co', v.ravel()); [o.data.materials.append(mat(x)) for x in ('trimL', 'trimD')]
fv = np.empty(len(o.data.polygons) * 4, 'i4'); o.data.polygons.foreach_get('vertices', fv); fv = fv.reshape(-1, 4); mi = np.where(TR[fv].mean(1) > .5, 1 + (CK[fv].mean(1) > .5), 0); o.data.polygons.foreach_set('material_index', mi.astype('i4')); o.data.polygons.foreach_set('use_smooth', [True] * len(mi))
bm = bmesh.new(); bm.from_mesh(o.data)                     # every opening is turned in
for name, c_, ax_ in [('hem' + s, ARM[s][0] + ARM[s][1] * SLV, ARM[s][1]) for s in ('.L', '.R')]:
    es = [e for e in bm.edges if e.is_boundary and all(abs((np.array(q.co) - c_) @ ax_) < .03 and np.linalg.norm(np.array(q.co) - c_) < .13 for q in e.verts)]
    for dr, da in ((.93, .0010), (.88, -.0045), (.60, -.034)):
        g = bmesh.ops.extrude_edge_only(bm, edges=es); nv = [x for x in g['geom'] if isinstance(x, bmesh.types.BMVert)]; es = [x for x in g['geom'] if isinstance(x, bmesh.types.BMEdge) and x.is_boundary]
        for q in nv: p = np.array(q.co) - c_; t = p @ ax_; r = p - ax_ * t; rl = np.linalg.norm(r); q.co = Vector(c_ + r / rl * (rl - .078 * (.07 if dr > .92 else .05) if dr > .7 else .078 * dr) + ax_ * (t + da if dr > .7 else min(t, 0) + da))
bm.to_mesh(o.data); bm.free(); fix(o)
# lacing: two crosses of dark cord through four pairs of holes
LC = []
for zc, hw, hh in ((.838, .034, .026), (.770, .034, .026)):
    for sg in (1, -1):
        t = np.linspace(-1, 1, 24); p = np.c_[t * hw * sg, 0 * t - .3, zc + t * hh]; p = ray(d_tunic, np.c_[p[:, 0], 0 * t, p[:, 2]], np.tile([0, -1., 0], (24, 1)), .30); p[:, 1] -= fold_big(p) + .0062 + (.0035 if sg > 0 else 0) * np.exp(-(t / .3) ** 2) - .007 * np.abs(t) ** 12; LC.append(tube('r', p, .0038, 'lace', up=(0, -1, 0), S=12, sq=2.0))
join('Lacing', LC)
# ================================================================ the skirt of the tunic
SKZ = [.40, .52, .60, .66, .72]; sk_a = lambda z: np.interp(z, SKZ, [.224, .211, .197, .185, .176]); sk_f = lambda z: np.interp(z, SKZ, [.196, .187, .176, .164, .156]); sk_b = lambda z: np.interp(z, SKZ, [.178, .169, .160, .150, .142])
def ring(z, off, phi):
    a, d = sk_a(z) + off, np.where(np.sin(phi) < 0, sk_f(z), sk_b(z)) + off; c, s = np.cos(phi), np.sin(phi); n = 2.3; r = (np.abs(c / a) ** n + np.abs(s / d) ** n) ** (-1 / n); return np.c_[c * r, YC + s * r, np.broadcast_to(z, c.shape)]
M = 840; NP = 12; ph = np.linspace(0, 2 * math.pi, M, endpoint=False); _r = np.random.default_rng(3); wave = lambda p: .22 + .42 * np.sin(8 * p + .6) + .26 * np.sin(5 * p + 2.1) + .20 * np.sin(13 * p + 1)      # mostly outwards: the thighs need the room
# hem: twelve uneven square tabs, in columns of this grid: from, to, how low; between them the cloth ends higher
_c = (np.arange(NP) + _r.uniform(-.09, .09, NP)) * M / NP + 14; _w = _r.uniform(.44, .60, NP) * M / NP; TE = np.stack([_c, _c + _w], 1).round().astype(int); lo_ = .404 + _r.uniform(0, .010, NP); hi_ = .434 + _r.uniform(-.005, .005, NP); bot = np.zeros(M); inT = np.zeros(M, bool)
for i in range(NP):
    for c_ in range(TE[i, 0], TE[(i + 1) % NP, 0] + (M if i == NP - 1 else 0)): t_ = c_ < TE[i, 1]; bot[c_ % M] = lo_[i] if t_ else hi_[i]; inT[c_ % M] = t_
ts = np.linspace(0, 1, 150); ZT = .690; HL = .404; rows, on = [], []; at_ = lambda t: np.maximum(ZT + (HL - ZT) * t, bot); amp = lambda z: .0160 * np.clip((ZT - z) / (ZT - HL), 0, 1) ** 1.2
for t in ts:
    z0 = ZT + (HL - ZT) * t; z = at_(t); L_ = .213 * ph; o_ = (z0 < bot + .0095) | (inT & (z0 < .452)); c_ = (np.floor(L_ / .0072) + np.floor((z0 - HL) / .0072)) % 2; rows.append(ring(z, amp(z) * wave(ph) + .0016 * o_ + .0020 * np.sin(15 * ph + 2.2 * np.sin(3 * ph)) * ss(.5, .1, t) + .0035 * np.abs(np.sin(9 * ph + 1.4 * np.sin(2 * ph) + 5 * z)) ** 3 * ss(.05, .5, t), ph)); on.append(np.where(o_, 1 + c_, 0))
for t, o_ in ((1.0, -.0050), (.985, -.0060), (.55, -.0125), (.30, -.012)): z = at_(t); rows.append(ring(z, amp(z) * wave(ph) + o_, ph))
rows.append(ring(.615, -.150, ph)); v_, f_ = grid(np.array(rows)); o = obj('Skirt', v_, f_, 'cloth'); o['tabs'] = TE.ravel().tolist(); [o.data.materials.append(mat(x)) for x in ('trimL', 'trimD')]
on = np.array(on, int); mi = np.zeros(len(f_), 'i4'); mi[:149 * M] = on[:149].ravel(); o.data.polygons.foreach_set('material_index', mi); c_ = o.data.polygons[3 * M]
if c_.normal.x * c_.center.x + c_.normal.y * (c_.center.y - YC) < 0: o.data.flip_normals()
# ================================================================ trousers
for s, k in (('.L', 1), ('.R', -1)):
    f = d_leg(s); H, K, A = J['upperleg01' + s][0], J['lowerleg01' + s][0], J['foot' + s][0]; pts = [H + (0, 0, .015), H * .5 + K * .5, K, K + (A - K) * .45]; c = spline(pts, 90); a = np.linspace(0, 2 * math.pi, 72, endpoint=False); rows = []
    for i, q in enumerate(c):
        r = ray(f, q, np.c_[np.cos(a), np.sin(a), 0 * a], .16); d = r - q; l = np.linalg.norm(d, axis=1); z = q[2]; fo = .0038 * np.sin((z - .33) * 95 + 1.3 * np.sin(2 * a + k)) * np.exp(-((z - .355) / .035) ** 2) + .0030 * np.sin((z - .39) * 60 + 2 * np.sin(a + 1)) * np.exp(-((z - .40) / .04) ** 2) + .0014 * noise(a * 2, np.full(72, z * 14), 5, 5, 1, 3); r = q + d * ((l + fo) / l)[:, None]; r[:, 0] = np.where(r[:, 0] * k < .004, k * .004, r[:, 0]); rows.append(r)      # both legs end a little off the middle
    v_, f_ = grid(np.array(rows), cap0=True, cap1=True); fix(obj('Leg' + s, v_, f_, 'hose'))
# ================================================================ skin: arms and hands of the body
def copy(name, m, sub=2):
    o = body.copy(); o.data = body.data.copy(); o.name = name; sc.collection.objects.link(o); o.modifiers.clear(); o.vertex_groups.clear(); o.data.materials.clear(); o.data.materials.append(mat(m)); app(o, 'SUBSURF', levels=sub)
    for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
    return o
def keep(o, f):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[x for x in bm.faces if not f(x.calc_center_median())], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); isl, seen = [], set()
    for x in bm.faces:                                     # one piece only
        if x in seen: continue
        st, c = [x], []; seen.add(x)
        while st:
            y = st.pop(); c.append(y)
            for e in y.edges:
                for z in e.link_faces:
                    if z not in seen: seen.add(z); st.append(z)
        isl.append(c)
    for c in sorted(isl, key=len)[:-1]: bmesh.ops.delete(bm, geom=c, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def bis(o, co, no):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=Vector(co), plane_no=Vector(no)); bm.to_mesh(o.data); bm.free()
def limb(p, a, b): d = b - a; return (np.asarray(p) - a) @ d / (d @ d)
for s, k in (('.L', 1), ('.R', -1)):
    sh, e, w = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]
    o = copy('Arm' + s, 'skin'); c0, c1 = sh + (e - sh) * .50, e + (w - e) * .46; bis(o, c0, e - sh); bis(o, c1, w - e); keep(o, lambda c: c.x * k > .17 and (np.array(c) - c0) @ (e - sh) > 0 and (np.array(c) - c1) @ (w - e) < 0 and c.z > .6)
    v = np.array([x.co[:] for x in o.data.vertices]); t = limb(v, sh, e); q = sh + np.outer(t, e - sh); r = np.linalg.norm(v - q, axis=1); print('ARM', s, 'radius at the sleeve mm', np.round([r[(t > a) & (t < a + .06)].max() * 1000 for a in (.52, .66, .78)]))
    lim = np.interp(t, [.5, .69, .80, .92, 1.0], [.050, .0655, .068, .075, .110]); f = (1 + (r / lim) ** 8) ** (-1 / 8); on = t < 1.0; v[on] = (q + (v - q) * f[:, None])[on]; o.data.vertices.foreach_set('co', v.ravel())      # stays inside the sleeve
    o = copy('Hand' + s, 'skin'); c2 = e + (w - e) * .84; bis(o, c2, w - e); keep(o, lambda c: c.x * k > .25 and (np.array(c) - c2) @ (w - e) > 0)
bpy.data.objects.remove(body)
print('CLOTH', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/cloth.blend'))
