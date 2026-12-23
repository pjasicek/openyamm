"""Step 1e: bodice, chemise, straps, arm bands, flounces, lacing, belt, buckle, scabbard, shoes and legs: detailed surfaces.
Writes work/dress.blend."""
exec(open(__file__.replace('dress.py', 'helpers.py')).read()); exec(open(__file__.replace('dress.py', 'trunk.py')).read())
F = -math.pi / 2; T = json.loads((P / 'scripts/tune.json').read_text())['dress']
# ---- bodice: open in front, laced; top edge scooped from the lacing up to the straps, lower under the arms
ZB = WAIST - .012; GAP = lambda z: np.interp(z, [ZB, 1.20, T['front']], T['gap'])
SX = T['strap']                                            # straps stand at this x
def top(a):
    x = np.abs(np.cos(a)); s = np.sin(a); f = np.interp(x, [0, .34, .62, .80, .93, 1], [T['front'], T['front'], T['strap_z'], T['strap_z'] - .012, T['side'] + .012, T['side']]); b = np.interp(x, [0, .40, .62, .82, .93, 1], [T['back'], T['back'], T['strap_z'] - .010, T['strap_z'] - .014, T['side'] + .02, T['side']]); return np.where(s < 0, f, b)
S, R = 220, 70; s = np.linspace(0, 1, S); rr = np.linspace(0, 1, R); rows = np.zeros((R, S, 3)); base = F + s * 2 * math.pi
tp = gaussian_filter1d(np.array([top(F + .30 + q * (2 * math.pi - .60)) for q in s]), 4, mode='nearest')
for i, r in enumerate(rr):
    z = ZB + (tp - ZB) * r; r0 = trunk(np.full(S, F), z); a0 = np.arcsin(np.clip(GAP(z) / r0, 0, .9)); a = F + a0 + s * (2 * math.pi - 2 * a0)
    seam = sum(-.0012 * np.exp(-((np.cos(a) - c) / .02) ** 2) for c in (-.62, .62)) ; pull = .0016 * np.sin(z * 210 + 3 * np.cos(a)) * ss(1.19, 1.13, z) * ss(.2, .6, np.abs(np.cos(a)))
    edge = np.minimum(np.minimum(s, 1 - s) * 1.0, 1); off = .0085 + seam + pull; rows[i] = pt(a, z, off)
ret = rows[-1].copy(); c_ = np.array([0, CY, 0]); d_ = ret - c_; d_[:, 2] = 0; d_ /= np.linalg.norm(d_, axis=1)[:, None]; lip = rows[-1] + d_ * -.002 + [0, 0, .0022]; ret = rows[-1] - d_ * .0085 + [0, 0, -.001]
v, f = grid(np.concatenate([rows, [lip, ret]]), close_u=False); fix(obj('Bodice', v, f, 'dress'))
for k_, (i0, sg) in enumerate(((0, -1), (S - 1, 1))):       # welt along the lacing edge
    p = rows[:, i0]; t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; tube('Welt' + ('.L', '.R')[k_], p + np.array([0, -.0005, 0]), .0032, 'dress', up=(0, -1, 0), S=8)
# ---- chemise: a ring under the bodice, square neckline with small gathers
S, R = 240, 60; a = np.linspace(0, 2 * math.pi, S, endpoint=False); x = np.abs(np.cos(a)); tz = np.where(np.sin(a) < 0, np.interp(x, [0, .60, .74, .90, 1], [T['neck'], T['neck'] + .004, T['neck'] + .004, T['side'] + .022, T['side'] + .014]), np.interp(x, [0, .40, .62, .82, .94, 1], [T['back'] + .012, T['back'] + .012, T['strap_z'] + .001, T['strap_z'] - .004, T['side'] + .028, T['side'] + .014])); tz = gaussian_filter1d(tz, 3, mode='wrap'); rows = []
for r in np.linspace(0, 1, R):
    z = ZB + .01 + (tz - ZB - .01) * r; g = ss(.45, .85, r); rows.append(pt(a, z, .0030 + g * (.0012 + .0011 * np.sin(46 * a + 2 * np.sin(5 * a) + 3 * r))))
e = rows[-1]; c_ = e - [0, CY, 0]; c_[:, 2] = 0; c_ /= np.linalg.norm(c_, axis=1)[:, None]; rows += [e - c_ * .0018 + [0, 0, .0018], e - c_ * .0055]
v, f = grid(np.array(rows)); fix(obj('Chemise', v, f, 'chemise'))
# ---- straps over the shoulders, each with a brass slide in front
def on_body(p, d): h = BV.ray_cast(Vector(p) + Vector(d) * .2, -Vector(d), .4); return np.array(h[0]), np.array(h[1])
for sfx, k in (('.L', 1), ('.R', -1)):
    c = []
    for g in np.linspace(-1, 1, 41):                       # around the shoulder in the plane x = +-SX: front to back
        th = math.radians(np.interp(g, [-1, 1], T['strap_arc'])); d = np.array([0, -math.cos(th), math.sin(th)]); q = np.array([k * (SX + .012 * (1 - g * g)), -.02, 1.36]); c.append(on_body(q, d)[0])
    af = angle_of(k * SX, T['strap_z']); ab = angle_of(k * SX, T['strap_z'], True); c = [pt(af, T['strap_z'] - .016, .010), *c, pt(ab, T['strap_z'] - .024, .010)]
    c = spline(np.array(c)[[0, 1, 5, 9, 13, 17, 21, 25, 29, 33, 37, 41, 42]], 70); up = c - np.array([k * SX, -.02, 1.36]); up[:, 0] = 0; n = up / np.linalg.norm(up, axis=1)[:, None]; tt = np.gradient(c, axis=0); tt /= np.linalg.norm(tt, axis=1)[:, None]; n -= tt * (n * tt).sum(1)[:, None]; n /= np.linalg.norm(n, axis=1)[:, None]; b = np.cross(tt, n); rows = []
    for i in range(70):
        w = .0135; prof = [(-w, .0005), (-w * .98, .0045), (-w * .8, .0062), (-w * .3, .0066), (w * .3, .0066), (w * .8, .0062), (w * .98, .0045), (w, .0005)]
        e_ = [BV.find_nearest(Vector(c[i] + b[i] * x_)) for x_, _ in prof]; rows.append([np.array(q[0]) + n[i] * y_ if (Vector(c[i]) - q[0]).length < .03 and 2 < i < 67 else c[i] + b[i] * x_ + n[i] * y_ for q, (x_, y_) in zip(e_, prof)])
    rows = gaussian_filter1d(np.array(rows), 1.2, axis=0); v, f = grid(rows, close_u=False); fix(obj('Strap' + sfx, v, f, 'dress'))
    m = np.array(rows[3]).mean(0); bx = b[3]; tube('Slide' + sfx, [m - bx * .0165 + n[3] * .002, m + n[3] * .0038, m + bx * .0165 + n[3] * .002], .0032, 'brass', up=n[3], S=8)
# ---- lacing: eyelets along both edges and crossed cords
zs = np.linspace(ZB + .040, T['front'] - .022, T['holes'])
def hole(z, k, off): x_ = GAP(z) + .0105; q = angle_of(k * x_, z); return pt(q, z, off), np.array([math.cos(q), math.sin(q), 0])
for i, z in enumerate(zs):
    for sfx, k in (('.L', 1), ('.R', -1)):
        p, n = hole(z, k, .0100); tx = np.cross((0, 0, 1), n); q = np.linspace(0, 2 * math.pi, 20, endpoint=False); tube(f'Eyelet_{i}{sfx}', p + np.outer(np.cos(q) * .0062, tx) + np.outer(np.sin(q) * .0062, (0, 0, 1)), .0026, 'brass', up=n, S=10, closed=True)
    if i + 1 < len(zs):
        for j, k in enumerate((1, -1)):
            p0, n0 = hole(z, k, .0120); p1, n1 = hole(zs[i + 1], -k, .0120); mid = (p0 + p1) / 2 + np.array([0, -.0035 - .0025 * j, 0]); mz = pt(F, (z + zs[i + 1]) / 2, .0050); mid[1] = min(mid[1], mz[1] - .002 - .0025 * j); tube(f'Lace_{i}_{j}', spline([p0, mid, p1], 16), .0022, 'lace', up=(0, -1, 0), S=8)
p0, _ = hole(zs[0], 1, .0125); p1, _ = hole(zs[0], -1, .0125); tube('Lace_base', spline([p0, pt(F, zs[0], .0135), p1], 14), .0022, 'lace', up=(0, -1, 0), S=8)
# ---- belt, buckle and the strap end behind it
tl = lambda a: .008 * np.cos(a) * 0 - .006 * np.sin(a) * -1; S = 200; a = np.linspace(0, 2 * math.pi, S, endpoint=False); rows = []
for dz, off in [(-.0215, .010), (-.0225, .0165), (-.0190, .0195), (-.006, .0202), (.006, .0202), (.0190, .0195), (.0225, .0165), (.0215, .010)]: rows.append(pt(a, WAIST + dz + tl(a), off))
v, f = grid(np.array(rows)); fix(obj('Belt', v, f, 'belt'))
rows = []                                                  # the loose end lies over the belt to her left
for g in np.linspace(0, 1, 30):
    a_ = F + .10 + g * 1.05; h = .0205 * min(1, math.sqrt(max(0, (1 - g) / .10))) + .0004; rows.append([pt(a_, WAIST + tl(a_) - .010 * g + q * h, o_) for q, o_ in ((-1, .0200), (-.96, .0238), (.96, .0238), (1, .0200))])
v, f = grid(np.array(rows), close_u=False); fix(obj('Belt_end', v, f, 'belt'))
p0 = pt(F, WAIST + tl(F), .0245); n0 = np.array([0, -1., 0]); tx = np.array([1., 0, 0]); loop = [p0 + tx * a_ + np.array([0, 0, b]) for a_, b in [(-.026, -.030), (.026, -.030), (.0305, -.0255), (.0305, .0255), (.026, .030), (-.026, .030), (-.0305, .0255), (-.0305, -.0255)]]
tube('Buckle', loop, .0044, 'brass', up=n0, S=12, closed=True); tube('Buckle_pin', [p0 - tx * .029 + n0 * .002, p0 + n0 * .0060, p0 + tx * .010 + n0 * .0015], .0030, 'brass', up=n0, S=8)
# ---- arm bands and flounces
exec('\n'.join(l for l in open(P / 'scripts/sleeve.py').read().split('\nfor s in ')[0].split('\n')[4:]))
with bpy.data.libraries.load(str(P / 'work/sleeve.blend')) as (a_, b_): b_.objects = ['Sleeve.L', 'Sleeve.R']
SL = {o.name: BVHTree.FromPolygons([x.co[:] for x in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for o in b_.objects}; ST = json.loads((P / 'scripts/tune.json').read_text())['sleeve']
for s in ('.L', '.R'):
    at, L1, L2, k = arm(s); S = 120; u = np.linspace(0, 2 * math.pi, S, endpoint=False)
    def ring(x):
        c, n = at(x); f = np.array([0, -1., 0]); f -= n * (f @ n); f /= np.linalg.norm(f); b = np.cross(n, f); return c, n, np.outer(np.cos(u), f) + np.outer(np.sin(u), b), b
    R = 46; O = np.zeros((R, S)); C = []; D = []; upw = None; X0, X1 = T['band']
    for i, q in enumerate(np.linspace(0, 1, R)):
        c, n, dr, b = ring(X0 + (X1 - X0) * q); o_ = -np.sign((b @ np.array([k, 0, 0]))) * -1; lat = np.sin(u) * np.sign(b @ np.array([k * 1., 0, .3])); O[i] = [(lambda h: h[3] if h[0] else .06)(SL['Sleeve' + s].ray_cast(Vector(c), Vector(g), .2)) for g in dr]; C.append((c, n, lat)); D.append(dr)
    H = np.array([np.fft.irfft(np.r_[np.fft.rfft(x)[:5], np.zeros(S // 2 + 1 - 5)], S) for x in O]); H = np.maximum(H, O + .001); H = gaussian_filter1d(H, 2.5, axis=0); rows = []
    for i, q in enumerate(np.linspace(0, 1, R)):
        c, n, lat = C[i]; fold = .0026 * np.sin(q * 7 + 2.6 * np.cos(u - .4) + 1.2 * np.sin(2 * u)) + .0014 * np.sin(15 * q - 3 * np.cos(u + 1)); off = np.maximum(H[i] * (1 - .05 * math.sin(math.pi * q)) + .0042 + .0035 * q + .0065 * ss(.6, 1, q) + fold * ss(0, .2, q) * ss(1, .85, q), O[i] + .0032); drop = (.034 * lat * ss(.25, 1, q) + .010 * np.sin(u * 1 + .6)); hem = .0010 * (ss(.055, .03, q) + ss(.93, .955, q)) - .0009 * (np.exp(-((q - .075) / .012) ** 2) + np.exp(-((q - .915) / .012) ** 2)); rows.append(c + D[i] * (off + hem)[:, None] + np.outer(drop + .016 * lat * (1 - q), n))      # one cloth: close above, standing off a little below, folded edges
    rows = gaussian_filter1d(np.array(rows), 1.0, axis=1, mode='wrap'); inn = rows[-1] - D[-1] * .0026 - C[-1][1] * .0008; inn2 = rows[-8] - D[-8] * .0045; t0 = rows[0] - D[0] * .0028
    v, f = grid(np.concatenate([[rows[0] - D[0] * .024 + C[0][1] * .008, t0], rows, [inn, inn2, rows[-8] - D[-8] * .024]])); fix(obj('Armband' + s, v, f, 'dress'))
    # flounce: band, then a frill that opens towards the hand, with its own inside
    S = 112; u = np.linspace(0, 2 * math.pi, S, endpoint=False); rows = []; E0 = L1 + ST['end']; prof = [(-.010, .0), (-.006, .0045), (0, .0060), (.006, .0045), (.010, .002), (.016, .006), (.028, .014), (.042, .023), (.056, .030), (.066, .034), (.067, .032), (.056, .026), (.040, .016), (.022, .006), (.016, -.006), (.014, -.016)]
    for x, o_ in spline([(a_, b_, 0) for a_, b_ in prof], 60)[:, :2]:
        c, n, dr, b = ring(E0 + x); r = np.array([(lambda h: h[3] if h[0] else .035)(BV.ray_cast(Vector(c), Vector(g), .1)) for g in dr]); r = np.fft.irfft(np.r_[np.fft.rfft(np.minimum(r, .055))[:4], np.zeros(S // 2 + 1 - 4)], S); w = float(ss(.010, .066, x)); wv = np.sin(7 * u + math.pi / 4); fr = w * (.0105 + .002 * np.sin(2 * u + k)) * wv + .0011 * np.sin(21 * u) * (1 - w) * ss(-.012, 0, x)
        rows.append(c + dr * (r + .007 + o_ + fr)[:, None] + np.outer(.0018 * w * np.sin(7 * u + math.pi / 4 + 1.2) - w * .012 * dr[:, 2], n))
    v, f = grid(np.array(rows)); o_ = fix(obj('Flounce' + s, v, f, 'chemise')); q_ = spline([(a_, b_, 0) for a_, b_ in prof], 60)[:, 0]; ri = int(q_.argmax()); near_ = lambda x, a_, b_: a_ + int(np.argmin(abs(q_[a_:b_] - x))); o_['rows'] = [near_(-.004, 0, ri), near_(.012, 0, ri), near_(.040, 0, ri), ri, near_(.042, ri, 60), 59]; print('flounce rows', o_['rows'][:])
# ---- shoes and the legs under the skirt
for s, k in (('.L', 1), ('.R', -1)):
    kn, an = J['lowerleg01' + s][0], J['foot' + s][0]; yaw = math.atan2(k * .17, 1.0); fw = np.array([math.sin(yaw), -math.cos(yaw), 0.]); sd = np.array([math.cos(yaw), math.sin(yaw), 0.]); S = 40; u = np.linspace(0, 2 * math.pi, S, endpoint=False); rows = []
    for z in np.linspace(.50, .085, 34):
        t = (kn[2] - z) / (kn[2] - an[2]); c = kn + (an - kn) * t; h = [BV.ray_cast(Vector((c[0], c[1], z)), Vector((math.cos(q), math.sin(q), 0)), .12) for q in u]; r = np.array([x[3] if x[0] else .05 for x in h]); rows.append(np.c_[c[0] + np.cos(u) * (r + .002), c[1] + np.sin(u) * (r + .002), np.full(S, z)])
    v, f = grid(np.array(rows)[::-1], cap1=True); fix(obj('Leg' + s, v, f, 'hose'))
    L = .176; heel = -.066; secs = []
    for x in np.linspace(0, 1, 44):
        y = heel + (L - heel) * x; hw = np.interp(x, [0, .03, .12, .30, .50, .68, .82, .92, .98, 1], [.012, .027, .036, .036, .035, .042, .042, .035, .023, .010]); tp_ = np.interp(x, [0, .03, .10, .24, .36, .48, .62, .78, .92, .98, 1], [.075, .118, .135, .136, .108, .086, .076, .074, .066, .054, .036]); bt = .018 + .012 * float(ss(.34, .10, x)) ; ca, sa = np.cos(u), np.sin(u); h = (tp_ - bt) / 2; pz = bt + h + np.sign(sa) * np.abs(sa) ** np.where(sa < 0, .45, 1.0) * h; cr = .0016 * np.exp(-((x - .60) / .09) ** 2) * np.sin((x - .5) * 160) * np.clip(sa, 0, 1)
        secs.append(np.array([an[0], an[1], 0]) + np.outer(np.sign(ca) * np.abs(ca) ** .78 * hw - .008 * math.sin(math.pi * x) * k, sd) + np.outer(np.full(S, y), fw) + np.outer(pz + cr, (0, 0, 1)))
    v, f = grid(np.array(secs), cap0=True, cap1=True); fix(obj('Shoe' + s, v, f, 'shoe'))
    pts = [(heel - .003 + (L - heel + .006) * x, np.interp(x, [0, .02, .10, .30, .50, .68, .82, .92, .98, 1], [.012, .026, .036, .034, .034, .043, .042, .031, .017, .004]), -.008 * math.sin(math.pi * x) * k) for x in np.linspace(0, 1, 40)]
    def slab(nm, z0, z1, a_, b_, ins=0.0):
        r = [q for i, q in enumerate(pts) if a_ <= i / 39 <= b_]; lp = np.array([np.array([an[0], an[1], 0]) + (h - ins + c) * sd + y * fw for y, h, c in r] + [np.array([an[0], an[1], 0]) + (-h + ins + c) * sd + y * fw for y, h, c in r[::-1]]); n = len(lp); zz = lambda z: lp + [0, 0, z]; up = np.array([z1(0) if callable(z1) else z1] * n)
        rows = np.array([zz(z0), lp + np.outer(up, (0, 0, 1))]); v = rows.reshape(-1, 3); f = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)] + [tuple(range(n))[::-1], tuple(n + j for j in range(n))]; fix(obj(nm + s, v, f, 'shoe', smooth=False))
    slab('Sole', .006, .024, .34, 1); slab('Heel', 0, .036, 0, .30)
# ---- scabbard on her left hip, hung from the belt and pointing back
h0 = pt(math.radians(T['scab_a']), WAIST - .012, .030); dr = np.array(T['scab_d'], float); dr /= np.linalg.norm(dr); sidev = np.cross(dr, [0, 0, 1.]); sidev /= np.linalg.norm(sidev); LEN = .345; rows = []; u = np.linspace(0, 2 * math.pi, 28, endpoint=False)
nout = np.array([math.cos(math.radians(T['scab_a'])), math.sin(math.radians(T['scab_a'])), 0]); nout -= dr * (nout @ dr); nout /= np.linalg.norm(nout); wv = np.cross(dr, nout)
for x in np.linspace(0, 1, 50): w = np.interp(x, [0, .8, .95, 1], [.0195, .0145, .0100, .004]); rows.append(h0 + dr * LEN * x + np.outer(np.cos(u) * w, wv) + np.outer(np.sin(u) * w * .55, nout))
v, f = grid(np.array(rows), cap0=True, cap1=True); fix(obj('Scabbard', v, f, 'belt'))
def fitting(nm, x0, x1, g):
    rows = []
    for x, e in [(x0, .0), (x0, .0030), ((x0 + x1) / 2, .0038), (x1, .0030), (x1, .0)]: w = np.interp(x, [0, .8, .95, 1, 1.03], [.0195, .0145, .0105, .007, .004]) + e; rows.append(h0 + dr * LEN * x + np.outer(np.cos(u) * w, wv) + np.outer(np.sin(u) * (w * .55 + e * .5), nout))
    v, f = grid(np.array(rows), cap0=True, cap1=True); fix(obj(nm, v, f, 'brass'))
fitting('Scab_mouth', -.02, .10, 0); fitting('Scab_tip', .84, 1.03, 0)
p0 = h0 + nout * .002 + dr * .03; q0 = pt(math.radians(T['scab_a']), WAIST, .024); tube('Scab_loop', [q0 - wv * .012 + [0, 0, .010], p0 - wv * .004 + nout * .012, p0 + dr * .02 + nout * .011], .0060, 'belt', up=nout, S=10, sq=2.0)
print('DRESS', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.data.objects.remove(body)
for o in list(bpy.data.objects):
    if o.name.startswith('Sleeve'): bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/dress.blend'))
