"""Step 1e: black hair combed back from the forehead and the temples into a tie, the ponytail that stands off the neck, the lock over the forehead.
The cap is a polar map about the tie: psi runs round the head (0 over the crown to the forehead, 180 to the nape), s from the hairline (0) to the tie (1).
One surface function gives the detailed and the game mesh (names with 'Plain'). Writes work/hair.blend and work/tail.json (the bone chain)."""
exec(open(__file__.replace('hair.py', 'helpers.py')).read())
sys.path.insert(0, str(P / 'scripts')); from face_ears import skull                               # the head's surface without the ears
pi = math.pi; EZ = J['eye.L'][0][2]; S, HU, CY, hd = skull(body, EZ); TIE = np.array([0, hd[:, 1].max() + .004, EZ + .006]); C = np.array([0, CY + .004, EZ + .018]); t0 = TIE - C; t0 /= np.linalg.norm(t0); e1 = np.array([0, 0, 1.]) - t0 * t0[2]; e1 /= np.linalg.norm(e1); e2 = np.array([1., 0, 0]); print('centre', C.round(3), 'tie', TIE.round(3))
AZ = ([0, 8, 18, 28, 38, 48, 56, 62, 67, 72, 80, 88, 98, 108, 116, 126, 140, 180], [.049, .053, .064, .063, .052, .036, .022, .012, .006, .004, .014, .021, .021, .006, -.020, -.040, -.052, -.056])
def hz(p): return EZ + np.interp(np.degrees(np.arctan2(abs(p[0]), -(p[1] - CY))), *AZ)
def ray(psi, al, w=0.0):
    d = t0 * math.cos(al) + (e1 * math.cos(psi) + e2 * math.sin(psi)) * math.sin(al); o_ = Vector(C + d * .3); q = HU.ray_cast(o_, Vector(-d))[3]; h = S.ray_cast(o_, Vector(-d))[3]; q = h if q is None else q; h = q if h is None or h > q + .010 else h; return C + d * (.3 - h * (1 - w) - q * w)
NP = 180; NA = 90; psi = np.arange(NP) * 2 * pi / NP; A0 = .20; am = np.empty(NP)
for i, p in enumerate(psi):
    am[i] = next((a for a in np.radians(np.arange(16, 175, .5)) if (lambda q: q[2] < hz(q))(ray(p, a))), math.radians(170))
am = (am + am[(-np.arange(NP)) % NP]) / 2
for _ in range(5): am = (np.roll(am, 1) + 2 * am + np.roll(am, -1)) / 4
print('hairline angle from 70 to 110', np.degrees(am[35:56]).round().astype(int).tolist())
G = np.array([[ray(p, am[i] * (1 - s) + A0 * s, float(ss(0, .3, s))) for s in np.linspace(0, 1, NA)] for i, p in enumerate(psi)])
for _ in range(12): G[:, 1:-1] = (np.roll(G, 1, 0)[:, 1:-1] + np.roll(G, -1, 0)[:, 1:-1] + G[:, :-2] + G[:, 2:]) / 4
N_ = np.cross(np.roll(G, -1, 0) - np.roll(G, 1, 0), np.gradient(G, axis=1)); N_ /= np.linalg.norm(N_, axis=2)[..., None] + 1e-12; N_ *= np.sign((N_ * (G - C)).sum())
for _ in range(6): N_[:, 1:-1] = (np.roll(N_, 1, 0)[:, 1:-1] + np.roll(N_, -1, 0)[:, 1:-1] + N_[:, :-2] + N_[:, 2:]) / 4
def look(A, p, s):
    x = (p % (2 * pi)) / (2 * pi) * NP; y = np.clip(s, 0, 1) * (NA - 1.001); i, j = x.astype(int) % NP, y.astype(int); u, v = (x - x.astype(int))[..., None], (y - j)[..., None]; k = (i + 1) % NP; return A[i, j] * (1 - u) * (1 - v) + A[k, j] * u * (1 - v) + A[i, j + 1] * (1 - u) * v + A[k, j + 1] * u * v
K = 13; B_ = np.r_[0, np.cumsum([1.15, .9, 1.05, .85, 1.1, 1.2, 1.25, 1.2, 1.1, .9, 1.0, .95, 1.1])]; B_ = B_ / B_[-1] * 2 * pi - .23; g = np.random.default_rng(226); HT = g.uniform(.75, 1.15, K); PH = g.uniform(0, 6.28, (6, 2))
def cap(p, s, fine):
    """Outside at psi p and s: thirteen locks, each lying over its neighbour's edge, lines running into the tie."""
    q = p + (.10 * np.sin(2 * p + 1) + .06 * np.sin(3 * p - .5)) * np.sin(pi * s) * .8; x = (q - B_[0]) % (2 * pi) + B_[0]; k = np.clip(np.searchsorted(B_, x, 'right') - 1, 0, K - 1); t = (x - B_[k]) / (B_[k + 1] - B_[k]); up = np.where(np.sin(x) >= 0, t, 1 - t)
    pr = np.clip(up / .22, 0, 1) ** .7 * np.clip((1.25 - up) / 1.0, 0, 1) ** .55 * np.clip((1 - up) / .05, 0, 1) ** .7; front = .5 + .5 * np.cos(p); lift = ss(0, .16, s) * (1 - .45 * ss(.45, .95, s)); h = (.0045 + .0065 * front) * lift + (.0052 * HT[k] * pr if fine else .0026) * ss(0, .14, s) * (1 - .45 * ss(.7, 1, s))
    if fine: h = h + sum(a * np.sin(f * x + PH[i, 0] + 1.6 * np.sin(2.2 * s + PH[i, 1] + 2 * p)) for i, (f, a) in enumerate(((23, .0010), (41, .0008), (67, .0006), (103, .0004), (151, .0003), (211, .0002)))) * ss(0, .06, s)
    h = np.maximum(h, -.0028 + .0050 * ss(0, .05, s)); h = np.where(s < 1e-6, -.0030, h); P0, n = look(G, p, s), look(N_, p, s); n /= np.linalg.norm(n, axis=-1)[..., None]; o_ = P0 + n * h[..., None]
    w = ss(.80, 1.0, s)[..., None]; ring = TIE + (e1 * np.cos(p)[..., None] * .0165 + e2 * np.sin(p)[..., None] * .0185) + t0 * .010; return o_ * (1 - w) + ring * w
PLAIN = [0, 11, 22, 33, 44, 55, 66, 76, 82, 86, 90, 94, 99, 106, 118, 130, 142, 154, 167, 180]      # columns of the game mesh over his left half: even over the crown, close at the sideburn
def sheet_(name, pp, ss_, fine):
    s, p = np.meshgrid(ss_, pp, indexing='ij'); v, f = grid(cap(p, s, fine), cap1=True); o = fix(obj(name, v, f, 'hair')); bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); q = sum(x.normal.dot(x.calc_center_median() - Vector(C)) * x.calc_area() for x in bm.faces)
    if q < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); return o
sheet_('Hair', np.linspace(0, 2 * pi, 1040, endpoint=False), np.r_[np.linspace(0, .12, 40)[:-1], np.linspace(.12, 1, 170)], True)
sheet_('HairPlain', np.radians(PLAIN + [360 - x for x in PLAIN[-2:0:-1]]), np.array([0, .035, .13, .27, .43, .61, .80, 1.0]), False)
# ---------------------------------------------------------------- short sideburns before the ears (from the tie they lie behind the ear, so they are sheets of their own)
def burn(name, nz, ny, fine):
    rows = []
    for t in np.linspace(0, 1, nz):
        z = EZ + .043 - .064 * t; y0, y1 = -.0665 + np.interp(t, [0, .3, .5, 1], [.024, .012, .001, -.001]), -.0665 - np.interp(t, [0, .3, .6, .9, 1], [.034, .0255, .0205, .0180, .0165]); r = []
        for u in np.linspace(0, 1, ny): y = y0 + (y1 - y0) * u; h = S.ray_cast(Vector((.2, y, z)), Vector((-1, 0, 0)), .125); h = h if h[0] else HU.ray_cast(Vector((.2, y, z)), Vector((-1, 0, 0)), .3); q, m = np.array(h[0]), np.array(h[1]); e = min(u, 1 - u, (1 - t) * 2.2); r.append(q + m * (np.interp(e, [0, .10, .3], [-.0022, .0006, .0021]) + (.0005 * math.sin(60 * u + 9 * t) + .0004 * math.sin(97 * u - 14 * t) if fine else 0)))
        rows.append(r)
    for sg, n_ in ((1, 'L'), (-1, 'R')):
        v, f = grid(np.array(rows) * [sg, 1, 1], close_u=False); o = obj(f'HairBurn.{n_}' + ('' if fine else 'Plain'), v, f, 'hair')
        if np.mean([q.normal.x * sg for q in o.data.polygons]) < 0: o.data.flip_normals()
burn('burn', 60, 50, True); burn('burn', 5, 4, False)
# ---------------------------------------------------------------- tie, ponytail
a = np.linspace(0, 2 * pi, 48, endpoint=False)
def ringed(name, n, S_):
    b = np.linspace(0, 2 * pi, n, endpoint=False); tube(name, np.array([TIE + t0 * .0105 + e1 * math.cos(x) * .0185 + e2 * math.sin(x) * .0205 for x in b]), .0062, 'cord', up=t0, S=S_, closed=True, sq=.75)
ringed('Tie', 48, 12); ringed('TiePlain', 10, 4)
PATH = TIE + np.array([(0, .004, 0), (0, .034, .008), (0, .066, -.010), (0, .096, -.048), (0, .120, -.100), (0, .138, -.160), (0, .149, -.222), (0, .154, -.280)]); TP = spline(PATH, 200); (P / 'work/tail.json').write_text(json.dumps({'path': TP.tolist()}))
T_, NN, BB = frames(TP, (0, 0, 1)); LEN = [1.0, .90, .95]; OF = [(0, .0055), (.0130, -.0040), (-.0130, -.0045)]; PT = g.uniform(0, 6.28, (3, 6))
def tuft(k, a, s, fine):
    """One of three masses of the ponytail: angle a round it, s along it. They cross over each other a little and end in points."""
    q = np.clip(s * LEN[k], 0, 1) * 199; i = np.clip(q.astype(int), 0, 198); f = (q - i)[..., None]; c, n, b = (X[i] * (1 - f) + X[i + 1] * f for X in (TP, NN, BB)); u = s
    w = np.interp(u, [0, .05, .18, .45, .72, .90, 1], [.0140, .0175, .0270, .0320, .0260, .0125, .0008]); th = w * np.interp(u, [0, .1, .5, 1], [1.0, .85, .66, .58]); tw = .75 * np.sin(2.6 * u + k * 2.1); ox = OF[k][0] * np.interp(u, [0, .15, .5, 1], [.55, 1, 1.15, 1.5]) + .006 * np.sin(5 * u + 2 * k) * u; oy = OF[k][1] * np.interp(u, [0, .15, 1], [.6, 1.4, 1.2])
    r = 1 + (0 if not fine else sum(A_ * np.sin(f_ * a + PT[k, j] + 1.5 * np.sin(4 * u + j)) for j, (f_, A_) in enumerate(((5, .06), (9, .05), (15, .035), (23, .02), (31, .015))))) * (1 - ss(.9, 1, u)); x = np.cos(a) * w * r; y = np.sin(a) * th * r
    return c + b * (x * np.cos(tw * .5) - y * np.sin(tw * .5) + ox)[..., None] + n * (x * np.sin(tw * .5) + y * np.cos(tw * .5) + oy)[..., None]
for k in range(3):
    for nm, S_, R_, fine in ((f'Tail{k}', 96, np.linspace(0, 1, 170), True), (f'Tail{k}Plain', 7, np.array([0, .10, .24, .40, .56, .72, .87, 1.0]), False)):
        s, aa = np.meshgrid(R_, np.linspace(0, 2 * pi, S_, endpoint=False), indexing='ij'); v, f = grid(tuft(k, aa, s, fine), cap1=True); fix(obj(nm, v, f, 'hair'))
# ---------------------------------------------------------------- the lock over the forehead: out of the hairline left of the middle, forward, down towards the bridge of the nose
def skin(x, z): h = S.ray_cast(Vector((x, -.4, z)), Vector((0, 1, 0)), .5); return np.array(h[0])
def lock(tag, pts, w, plain):
    c = np.array([skin(x, EZ + z) + [0, -o_, 0] for x, z, o_ in pts]); cs_ = spline(c, 90); t, n, b = frames(cs_, (0, -1, 0))
    for nm, S_, ri in ((f'Lock{tag}', 40, np.arange(90)), (f'Lock{tag}Plain', plain, np.linspace(0, 89, 8).round().astype(int))):
        a = np.linspace(0, 2 * pi, S_, endpoint=False); rows = []
        for i in ri: q = i / 89; ww = np.interp(q, *w); r = 1 + (.07 * np.sin(6 * a + 3 * q) + .05 * np.sin(11 * a - 4 * q) if 'Plain' not in nm else 0); rows.append(cs_[i] + np.outer(np.cos(a) * ww * r, b[i]) + np.outer(np.sin(a) * ww * .48 * r + .10 * ww * np.cos(a), n[i]))
        v, f = grid(np.array(rows), cap0=True, cap1=True); fix(obj(nm, v, f, 'hair'))
lock('0', [(.004, .072, -.002), (.011, .066, .009), (.0215, .052, .0165), (.0265, .034, .0155), (.0235, .016, .0120), (.0145, .002, .0085), (.0060, -.0075, .0060)], ([0, .15, .45, .75, .93, 1], [.0085, .0092, .0072, .0046, .0018, .0003]), 6)
lock('1', [(.012, .072, -.002), (.020, .066, .008), (.0315, .054, .0135), (.0375, .038, .0125), (.0365, .024, .0095), (.0310, .0125, .0070)], ([0, .2, .6, .9, 1], [.0055, .0058, .0036, .0012, .0002]), 5)
bpy.data.objects.remove(body); print('HAIR', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/hair.blend'))
