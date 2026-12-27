"""Step 1c: belt, bracers and boots as detailed surfaces. Writes work/parts.blend. Everything is a loft (grid), so low.py can thin it by its own rows."""
exec(open(__file__.replace('parts.py', 'helpers.py')).read()); exec(open(__file__.replace('parts.py', 'shape.py')).read())
rad = math.radians
# ================================================================ belt: broad leather, sewn edges, square brass buckle
S = 200; u = np.linspace(0, 2 * math.pi, S, endpoint=False); WZ, WH = .674, .048; BOF = .0165; rows = []
belt = lambda z, off, ph: trunk(np.full(np.shape(ph), .690 + (z - .674) * .35), off, ph) * [1, 1, 0] + np.outer(np.ones(len(np.atleast_1d(ph))), [0, 0, z])
sag = lambda ph: -.005 * np.maximum(0, -np.sin(ph)) ** 2
for dz, off in [(-.044, .003), (-.0475, .011), (-.0480, .0162), (-.0455, BOF + .0012), (-.0410, BOF + .0012), (-.0395, BOF - .0008), (-.0375, BOF - .0004), (-.02, BOF), (0, BOF + .0004), (.02, BOF), (.0375, BOF - .0004), (.0395, BOF - .0008), (.0410, BOF + .0012), (.0455, BOF + .0012), (.0480, .0150), (.0475, .009), (.044, .003)]: rows.append(belt(WZ + dz, off + (.0008 * noise(np.cos(u) * 9, np.sin(u) * 9 + dz * 40, 7, 6, .5, 3) if abs(dz) < .04 else 0), u) + np.c_[0 * u, 0 * u, sag(u)])
v, f = grid(np.array(rows)); fix(obj('Belt', v, f, 'leather'))
def at(a, z, off): p = belt(z, off, np.radians([a - .5, a, a + .5])); t = p[2] - p[0]; t /= np.linalg.norm(t); return p[1], np.cross(t, (0, 0, 1.)), t
p0, n0, tx = at(-90, WZ, BOF + .008); p0 = p0 - [0, 0, .005]; hw, hh, c_ = .054, .053, .006
def bar(name, lp, w, h, m):                               # square brass bar round a closed line, soft edges
    lp = np.array(lp); n_ = len(lp); rows = []; mid = lp.mean(0); bev = .22
    for i in range(n_):
        a, b, c = lp[i - 1], lp[i], lp[(i + 1) % n_]; t1, t2 = un(b - a), un(c - b); s1, s2 = np.cross(t1, n0), np.cross(t2, n0); m_ = un(s1 + s2); m_ = m_ / (m_ @ s1); m_ = m_ if m_ @ (b - mid) > 0 else -m_
        q = [(-1, -1 + bev), (-1 + bev, -1), (1 - bev, -1), (1, -1 + bev), (1, 1 - bev), (1 - bev, 1), (-1 + bev, 1), (-1, 1 - bev)]; rows.append([b + m_ * x * w + n0 * y * h for x, y in q])
    v, f = grid(np.array(rows), close_v=True); return fix(obj(name, v, f, m))
lp = [(-hw + c_, -hh), (hw - c_, -hh), (hw, -hh + c_), (hw, hh - c_), (hw - c_, hh), (-hw + c_, hh), (-hw, hh - c_), (-hw, -hh + c_)]; bar('Buckle', [p0 + tx * a + np.array([0, 0, b]) for a, b in lp], .0085, .0058, 'gold')
tube('Buckle_pin', [p0 - tx * hw * .98 + n0 * .004, p0 - tx * .02 + n0 * .0065, p0 + tx * hw * .92 + n0 * .006], .0048, 'gold', up=n0, S=10)
# ================================================================ bracers: leather, seam with laces inside, brass rims
def fr(s): e, w = J['lowerarm01' + s][0], J['wrist' + s][0]; d = (w - e) / np.linalg.norm(w - e); x = np.cross(d, (0, -1, 0)); x /= np.linalg.norm(x); return e, w, d, x, np.cross(d, x)
def armr(s, t):
    e, w, d, x, y = fr(s); c = e + (w - e) * t; a = np.linspace(0, 2 * math.pi, 72, endpoint=False); r = []
    for q in a: h = BV.ray_cast(Vector(c), Vector(np.cos(q) * x + np.sin(q) * y)); r.append(h[3] if h[0] else .05)
    return a, np.array(r)
B0, B1 = .36, 1.03
for s, k in (('.L', 1), ('.R', -1)):
    e, w, d, x, y = fr(s); L = np.linalg.norm(w - e); cr = np.linspace(.2, .98, 12); rr = np.array([armr(s, t)[1] for t in cr]); a = np.linspace(0, 2 * math.pi, 72, endpoint=False); print('arm radius', s, rr.mean(1).round(3), 'max', rr.max(1).round(3))
    ov = 1 + .05 * np.cos(2 * a); base = lambda t: np.maximum(np.interp(t, [B0, .5, .75, B1], [.0615, .0570, .0490, .0455]), np.interp(t, cr, rr.max(1)) + .003)
    P_ = lambda t, off: e + d * t * L + np.outer(np.cos(a) * (base(t) * ov + off), x) + np.outer(np.sin(a) * (base(t) * ov + off), y)
    seam = lambda t: -.0022 * np.exp(-(np.abs(np.angle(np.exp(1j * (a - math.pi * .5)))) / .07) ** 2) + .0012 * np.exp(-((np.abs(np.angle(np.exp(1j * (a - math.pi * .5)))) - .20) / .06) ** 2)
    rows = [P_(t, seam(t) + .0011 * noise(a * 2, np.full(72, t * 14), 3, 5, .5, 2)) for t in np.linspace(B0 + .05, B1 - .05, 40)]; arm_ = lambda t: np.maximum(.012, np.array([np.interp(t, cr, rr[:, i]) for i in range(72)]) - .007); shut = lambda t: e + d * t * L + np.outer(np.cos(a) * arm_(t), x) + np.outer(np.sin(a) * arm_(t), y)
    v, f = grid(np.array([shut(B0 + .10), P_(B0 + .02, -.004)] + rows + [P_(B1 - .015, -.004), shut(B1 - .06)])); fix(obj('Bracer' + s, v, f, 'leather'))
    for nm, t0, sg in (('Bracer_top', B0, 1), ('Bracer_low', B1, -1)):
        pr = spline([(q, o_, 0) for q, o_ in [(.050, -.004), (.048, .0045), (.038, .0072), (.016, .0074), (0, .0052), (-.003, .0010), (.004, -.0035), (.030, -.0050)]], 30); v, f = grid(np.array([P_(t0 + sg * q, o_) for q, o_, _ in pr])); fix(obj(nm + s, v, f, 'gold'))
# ================================================================ boots: one soft leather loft from the shaft to the toe, tan cuff, laces, sole
def boot(s):
    k, fw, sd = footframe(s); f = d_boot(s); kn, an = J['lowerleg01' + s][0], J['foot' + s][0]; g = np.array([an[0], an[1], 0.]); up = np.array([0, 0, 1.]); name = 'Boot' + s; S = 96; a = np.linspace(0, 2 * math.pi, S, endpoint=False)
    cz = lambda z: np.array([*(kn + (an - kn) * (kn[2] - z) / (kn[2] - an[2]))[:2], z]) if z > an[2] else np.array([an[0], an[1], z])
    # rings: centre and how far the ring is tipped from level (0) to upright (90 degrees); they fan round the heel
    pr_ = [((.055, .180), (-.060, .170)), ((.057, .155), (-.066, .125)), ((.066, .132), (-.082, .080)), ((.080, .115), (-.078, .035)), ((.097, .104), (-.030, .017)), ((.118, .097), (.030, .017)), ((.142, .090), (.085, .017)), ((.163, .078), (.130, .017)), ((.176, .065), (.158, .022))]      # instep and heel or sole of every ring (forward, height)
    KEY = [(cz(.315), 0), (cz(.27), 0), (cz(.22), 0)] + [(g + fw * (p_[0] + q_[0]) / 2 + up * (p_[1] + q_[1]) / 2, math.degrees(math.atan2(p_[1] - q_[1], p_[0] - q_[0]))) for p_, q_ in pr_]
    N = 150; C = spline([q[0] for q in KEY], N); lq = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array([q[0] for q in KEY]), axis=0), axis=1))]; T = np.interp(np.linspace(0, lq[-1], N), lq, [q[1] for q in KEY]); rows = []; zz = []
    for i in range(N):
        t = rad(T[i]); fr_ = fw * math.cos(t) + up * math.sin(t); r = ray(f, C[i], np.outer(np.cos(a), sd) + np.outer(np.sin(a), fr_), .17); rows.append(r)
    rows = np.array(rows); G = grad(f, rows.reshape(-1, 3)).reshape(rows.shape); G /= np.linalg.norm(G, axis=2)[..., None]; z = rows[..., 2]; y = (rows - g) @ fw; x = (rows - g) @ sd; A = np.broadcast_to(a, z.shape); onfoot = ss(.030, .055, y)
    d = np.zeros(z.shape); w_ = np.exp(-((z - .150) / .040) ** 2) * ss(.075, .035, y); d += w_ * .0046 * np.sin(z * 210 + 2.0 * np.sin(A + .6) + 1.1 * np.sin(2 * A))      # leather gathered round the ankle
    d += .0022 * np.exp(-((y - .085) / .022) ** 2) * ss(.055, .080, z) * np.sin(y * 420 + 6 * np.abs(x))      # creases where the toes bend
    d += .0012 * noise(x * 40, y * 30 + z * 25, 4, 7, .5, 2)
    d -= .012 * ss(.258, .280, z)      # the shaft ends inside the cuff
    ton = np.exp(-(np.abs(x) / .024) ** 6) * ss(.115, .095, y) * (np.sin(A) > 0) * ss(.075, .09, z); edge_ = np.exp(-((np.abs(x) - .026) / .0045) ** 2) * ss(.115, .100, y) * (np.sin(A) > 0) * ss(.075, .09, z); d += -.0026 * ton + .0022 * edge_      # the opening in front and its two hems
    cap = ss(.0, .006, y - (.118 - 6.0 * x * x)) * 1.0; d += .0014 * cap                    # toe cap
    hl = ss(.004, .0, y - (-.018 - .25 * np.maximum(0, z - .05))) * ss(.135, .128, z + .3 * np.abs(x)); d += .0014 * hl      # heel piece
    rows = rows + G * d[..., None]; toe = C[-1] + fw * .030; v, fa = grid(np.concatenate([rows, np.array([C[-1] + (rows[-1] - C[-1]) * q_ + fw * h_ for q_, h_ in ((.93, .012), (.78, .0215), (.52, .0285), (.22, .0315))])]), cap1=True); body_ = fix(obj(name, v, fa, 'boot')); body_['rows'] = N
    BT = BVHTree.FromPolygons([q.co[:] for q in body_.data.vertices], [p.vertices[:] for p in body_.data.polygons]); lc = []
    def front(z_, x_, off):                                # a point on the opening: height for the shaft, along the foot below it
        c = cz(max(z_, .10)) + sd * x_; h = BT.ray_cast(Vector(c + fw * .2 + up * 0), Vector(-fw)); q = np.array(h[0] if h[0] else c + fw * .055); n_ = np.array(h[1]) if h[0] else fw; n_ = n_ if n_ @ fw > 0 else -n_; return q + n_ * off
    zs = [.205, .184, .163, .142, .122]
    for i in range(len(zs) - 1):
        for sg in (1, -1): lc.append(tube('r', [front(zs[i], -.024 * sg, .0005), front((zs[i] * .7 + zs[i + 1] * .3), -.011 * sg, .0042), front((zs[i] + zs[i + 1]) / 2, 0, .0052 + .0025 * (sg > 0)), front((zs[i] * .3 + zs[i + 1] * .7), .011 * sg, .0042), front(zs[i + 1], .024 * sg, .0005)], .0034, 'cuff', up=fw, S=10, sq=1.2))
    lc.append(tube('r', [front(zs[-1], -.024, .0005), front(zs[-1] - .002, 0, .0045), front(zs[-1], .024, .0005)], .0034, 'cuff', up=fw, S=10, sq=1.2)); join('BootLaces' + s, lc)
    # cuff: turned down, wide, uneven lower edge, a small notch in front with a red tongue
    top = .299; b2 = np.linspace(0, 2 * math.pi, 120, endpoint=False); fro = np.angle(np.exp(1j * (b2 - math.pi / 2))); low = .204 + .0055 * np.sin(3 * b2 + 1) + .0035 * np.sin(5 * b2 + 2.2 * k) - .008 * np.exp(-(fro / .35) ** 2); rows = []
    def cuf(t, off): z_ = top + (low - top) * t; w = np.interp(t, [0, .25, .7, 1], [.0790, .0865, .0950, .1010]) + off; c = np.array([cz(q) for q in z_]); return c + np.outer(np.cos(b2) * w, sd) + np.outer(np.sin(b2) * w * 1.03, fw)
    nz = lambda t: .0016 * noise(b2 * 1.0, np.full(120, t * 5), 6, 6, 1, 4) + .0012 * np.sin(5 * b2 + 4 * t)
    for t, o_ in ((.22, -.020), (.05, -.0165), (-.035, -.010), (-.055, -.004), (-.035, .000)): rows.append(cuf(t, o_))
    for t in np.linspace(.0, .95, 26): rows.append(cuf(t, nz(t) + .0016 * ss(.80, .90, t)))
    for t, o_ in ((.985, .0006), (1.0, -.0035), (.985, -.0085), (.70, -.0190), (.60, -.034)): rows.append(cuf(t, o_))
    v, fa = grid(np.array(rows)); fix(obj('BootCuff' + s, v, fa, 'cuff'))
    # sole with a low heel
    q = np.linspace(0, 1, 60); H0, H1 = -.103, .200; wd = np.interp(q, [0, .02, .07, .18, .34, .50, .66, .80, .91, .97, 1], [.018, .036, .049, .054, .051, .055, .062, .062, .050, .032, .012]) + .0015; cx = k * np.interp(q, [0, .3, .6, .8, 1], [0, 0, .002, -.001, -.008]); yy = H0 + (H1 - H0) * q
    lp = np.array([np.array([g + (w_ * g_ + c_) * sd + y_ * fw for w_, c_, y_ in list(zip(wd, cx, yy))[::g_]]) for g_ in (1, -1)]).reshape(-1, 3); m = lp.mean(0); hs_ = np.array([.020, .025, .030, .036]); dr_ = lp - m; dr_[:, 2] = 0; dr_ /= np.linalg.norm(dr_, axis=1)[:, None]; lp = m + dr_ * (np.max([np.linalg.norm(ray(f, np.r_[m[:2], h_], dr_, .24)[:, :2] - m[:2], axis=1) for h_ in hs_], 0) + .0028)[:, None]      # the outline of the boot itself and just under three millimetres more
    for _ in range(2): lp = (np.roll(lp, 1, 0) + np.roll(lp, -1, 0) + 2 * lp) / 4
    fy = (lp - g) @ fw; lift = .009 * ss(.10, .20, fy) + .006 * ss(-.030, -.018, fy) * ss(.075, .035, fy); R_ = lambda s_, z_, li=0.0: np.c_[(m + (lp - m) * s_)[:, :2], z_ + lift * li]
    v, fa = grid(np.array([R_(.970, 0, 1), R_(.992, .0018, 1), R_(1, .005, 1), R_(1, .0165, .4), R_(.985, .0205, .4), R_(.93, .0225, .4), R_(.66, .0240, .3)]), cap0=True); fix(obj('BootSole' + s, v, fa, 'sole'))
for s in ('.L', '.R'): boot(s)
bpy.data.objects.remove(body); print('PARTS', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/parts.blend'))
