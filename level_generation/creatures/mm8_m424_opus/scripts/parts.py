"""Step 1d: boots with turned cuffs and back lacing, corset belt, pleated vest skirt with its white band, striped shoulder caps, sleeve cuffs, thigh
pocket: smooth detailed surfaces (high). Needs the simulated cloth. Writes work/parts.blend."""
exec(open(__file__.replace('parts.py', 'helpers.py')).read())
KN = J['lowerleg01.L'][0][2]
def cloth(n):
    with bpy.data.libraries.load(str(P / f'work/cloth_{n}.blend')) as (a, b): b.objects = [n]
    o = b.objects[0]; return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
CS, CV_, CT = cloth('shirt'), cloth('vest'), cloth('trousers')
def sheet(name, rows, th, m, inner=None):
    """A closed thin panel: rows (R,S,3) on the outside, the inside th below along the normals."""
    rows = np.asarray(rows); du = np.gradient(rows, axis=0); dv = np.gradient(rows, axis=1); n = np.cross(dv, du); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-12
    c = rows.reshape(-1, 3).mean(0) if inner is None else inner
    if ((rows - c) * n).sum() < 0: n = -n
    S = rows.shape[1]; t = np.broadcast_to(np.asarray(th), rows.shape[:2])[..., None]; full = np.concatenate([rows, (rows - n * t)[:, ::-1]], 1); v, f = grid(full, cap0=True, cap1=True); return fix(obj(name, v, f, m))
# ---------------------------------------------------------------- boots
def boot(s, k):
    kn, an = J['lowerleg01' + s][0], J['foot' + s][0]; name = 'Boot' + s; S = 72; u = np.linspace(0, 2 * math.pi, S, endpoint=False); yaw = math.atan2(k * .17, 1.0); T_ = KN - .035
    fw = np.array([math.sin(yaw), -math.cos(yaw), 0.]); sd = np.array([math.cos(yaw), math.sin(yaw), 0.]); rows = []
    ctr = lambda z: kn + (an - kn) * min(1, (kn[2] - z) / (kn[2] - an[2])) + [0, .016 if z < .2 else .012 + .004 * (.45 - z) / .25, 0]
    for z in np.linspace(T_, .115, 60):
        c = ctr(z); c[2] = z; w = float(np.interp(z, [.11, .14, .19, .26, .33, .40, T_], [.050, .0465, .048, .057, .0645, .066, .0655])); dp = w * float(np.interp(z, [.11, .2, .34, .45], [1.22, 1.12, 1.12, 1.04])); calf = .006 * np.exp(-((z - .34) / .07) ** 2) * np.clip(-np.sin(u), 0, 1)
        sl = ss(.27, .20, z) * ss(.11, .15, z); ph = 2 * math.pi * (z - .1) / .040; f = sl * (.0036 * np.sin(ph + .9 * np.cos(u - .6 * k) + .35 * np.sin(2 * u + 1)) + .0018 * np.sin(ph * 1.7 + 2 * np.cos(u) + k)) + .0009 * noise(u, np.full(S, z * 60), 4 + k, 5, 1, 3)
        rows.append(c + np.outer(np.cos(u) * (w + f), sd) + np.outer(np.sin(u) * (dp + f + calf), fw))
    v, f = grid(np.array(rows)[::-1], cap0=True, cap1=True); shaft = fix(obj(name + '_shaft', v, f, 'boot')); shaft_rows = np.array(rows)
    L = .192; heel = -.074; secs = []
    for x in np.linspace(0, 1, 44):                            # the foot: slim, a softly pointed toe
        y = heel + (L - heel + .02) * x; hw = np.interp(x, [0, .03, .12, .30, .50, .68, .82, .92, .98, 1], [.013, .029, .040, .042, .041, .0465, .044, .033, .016, .003]); top = np.interp(x, [0, .03, .10, .25, .40, .52, .66, .80, .92, .98, 1], [.070, .118, .145, .152, .122, .092, .071, .061, .050, .037, .027]); bot = .021
        a = np.linspace(0, 2 * math.pi, 44, endpoint=False); ca, sa = np.cos(a), np.sin(a); px = np.sign(ca) * np.abs(ca) ** .74 * hw; h = (top - bot) / 2; pz = bot + h + np.sign(sa) * np.abs(sa) ** np.where(sa < 0, .45, .95) * h
        cr = .0019 * np.exp(-((x - .60) / .10) ** 2) * np.sin((x - .5) * 150) * np.clip(sa, 0, 1); secs.append(np.array([an[0], an[1], 0]) + np.outer(px - .009 * math.sin(math.pi * x) * k, sd) + np.outer(np.full(44, y), fw) + np.outer(pz + cr, (0, 0, 1)))
    v, f = grid(np.array(secs), cap0=True, cap1=True); foot = fix(obj(name + '_foot', v, f, 'boot'))
    bpy.ops.object.select_all(action='DESELECT'); foot.select_set(True); shaft.select_set(True); bpy.context.view_layer.objects.active = shaft; bpy.ops.object.join(); o = shaft; o.name = name; del o['grid']
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .003; bpy.ops.object.modifier_apply(modifier='r'); m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 7; bpy.ops.object.modifier_apply(modifier='s')
    for p in o.data.polygons: p.use_smooth = True
    out = [(heel - .004 + (L - heel + .029) * x, np.interp(x, [0, .02, .10, .30, .50, .68, .82, .92, .98, 1], [.013, .028, .039, .038, .041, .050, .048, .037, .019, .005]), -.009 * math.sin(math.pi * x) * k) for x in np.linspace(0, 1, 44)]
    def slab(nm, z0, z1, sel, ins=0.0):
        r = [q for i, q in enumerate(out) if sel(i / 43)]; loop = [(q[1] - ins + q[2], q[0]) for q in r] + [(-q[1] + ins + q[2], q[0]) for q in r[::-1]]; lp = np.array([np.array([an[0], an[1], 0]) + a * sd + b * fw for a, b in loop])
        rows = np.array([lp + (0, 0, z0), lp + (0, 0, z0 + .002), lp + (0, 0, z1 - .002), lp + (0, 0, z1)]); c = lp.mean(0); rows[0] = c + (rows[0] - c) * .985; rows[-1] = c + (rows[-1] - c) * .985; rows[0][:, 2] = z0; rows[-1][:, 2] = z1
        n = len(lp); v = rows.reshape(-1, 3); f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(3) for j in range(n)] + [tuple(range(n))[::-1], tuple(3 * n + j for j in range(n))]; return fix(obj(name + nm, v, f, 'sole'))
    slab('_sole', .012, .024, lambda x: True); slab('_heel', 0, .013, lambda x: x < .30, .002); slab('_ball', .002, .013, lambda x: x > .42, .003)
    # turned-down top: a band just under the knee
    prof = [(T_ - .016, .062, 0), (T_ + .004, .066, .1), (T_ + .010, .071, .2), (T_ + .006, .0755, .3), (T_ - .020, .0765, .5), (T_ - .048, .0785, .8), (T_ - .070, .0805, 1), (T_ - .0745, .079, 1), (T_ - .071, .0755, 1), (T_ - .045, .072, .8), (T_ - .020, .068, .3)]; rows = []
    for z, w, fl in spline(prof, 48):
        c = ctr(z); wav = fl * (.0022 * np.sin(3 * u + k) + .0014 * np.sin(5 * u + 2 * k + 1)); dz = fl * (.004 * np.cos(u + 2.2) + .002 * np.sin(3 * u + 1 + k)); rows.append(np.array([c[0], c[1], 0]) + np.outer(np.cos(u) * (w + wav), sd) + np.outer(np.sin(u) * (w * 1.08 + wav), fw) + np.outer(z + dz, (0, 0, 1)))
    v, f = grid(np.array(rows)); fix(obj(name + '_cuff', v, f, 'boot'))
    # lacing up the back: only on the detailed surface, it is baked into the relief
    BT = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); bk = lambda x, z, off: (lambda c: (lambda h: np.array(h[0]) + np.array(h[1]) * off)(BT.ray_cast(Vector(c + sd * x - fw * .3), Vector(fw))))(np.array([*ctr(z)[:2], z])); zz = np.linspace(.155, T_ - .085, 12)
    for i in range(11):
        for sg in (1, -1): tube(f'{name}_lace{i}{"ab"[sg > 0]}', spline([bk(sg * .013, zz[i], .001), bk(sg * .005, zz[i] * .7 + zz[i + 1] * .3, .0032 + .001 * (sg > 0)), bk(-sg * .005, zz[i] * .3 + zz[i + 1] * .7, .0032 - .001 * (sg < 0)), bk(-sg * .013, zz[i + 1], .001)], 14), .0018, 'cord', up=-fw, S=8)
    for x in (.0175, -.0175): tube(f'{name}_lace_edge{"ab"[x > 0]}', np.array([bk(x, z, .0002) for z in np.linspace(.145, T_ - .078, 40)]), .0022, 'boot', up=-fw, S=8)
for s, k in (('.L', 1), ('.R', -1)): boot(s, k)
# ---------------------------------------------------------------- waist
S = 192; u = np.linspace(0, 2 * math.pi, S, endpoint=False); BZ = 1.112; AX = np.array([0, -.022])
def waist(z, off=0.0, src=(BV,), n=7):
    r = np.empty(S); c = Vector((*AX, z))
    for i, a in enumerate(u):
        d = Vector((math.cos(a), math.sin(a), 0)); r[i] = max([.27 - h[3] for h in (b.ray_cast(c + d * .27, -d) for b in src) if h[0]] or [np.nan])
    r = np.where(np.isnan(r), np.nanmean(r), r); F = np.fft.rfft(r); F[n:] = 0; return np.fft.irfft(F, S) + off
def at(r, z): return np.c_[AX[0] + np.cos(u) * r, AX[1] + np.sin(u) * r, np.broadcast_to(z, S)]
da = np.abs((u - 1.5 * math.pi + math.pi) % (2 * math.pi) - math.pi)    # angle from the front
bk_ = ss(1.7, 2.6, da); up_ = .034 - .008 * bk_ + .007 * np.exp(-(da / .5) ** 2); lo_ = .034 - .008 * bk_ + .024 * np.clip(1 - da / .85, 0, 1) ** 1.15; base = np.maximum(waist(BZ, src=(CV_, BV)), waist(BZ + .02, src=(CV_, BV)) - .003); base = np.maximum(base, waist(BZ - .02, src=(CV_, BV)) - .003); base = base + .0085 * np.exp(-(da / .26) ** 2); slope = (waist(BZ + .035) - waist(BZ - .045)) / .08; rows = []
for q, off in spline([(-1, .003, 0), (-1.02, .0085, 0), (-.97, .0108, 0), (-.88, .0108, 0), (-.84, .0090, 0), (0, .0100, 0), (.84, .0090, 0), (.88, .0108, 0), (.97, .0108, 0), (1.02, .0085, 0), (1, .003, 0)], 50)[:, :2]:
    dz = q * np.where(q > 0, up_, lo_); rows.append(at(base + slope * dz * .8 + off, BZ + dz))
v, f = grid(np.array(rows)); fix(obj('Belt', v, f, 'belt'))
# the vest's skirt: a front and a back panel with side slits and soft pleats that open towards the hem
HEM = .893; Z = np.linspace(BZ + .004, HEM, 40); hull = np.array([waist(z, src=(BV, CT) if z < 1.085 else (BV,), n=6) for z in Z]); hull = np.maximum.accumulate(hull - .0008, axis=0); hull[:3] = np.minimum(hull[:3], base + .004); hs = hull.copy()
for _ in range(40): hs[1:-1] = (hs[:-2] + 2 * hs[1:-1] + hs[2:]) / 4
hull = np.maximum(hs, hull - .004)
for _ in range(6): hull[1:-1] = (hull[:-2] + 2 * hull[1:-1] + hull[2:]) / 4
fl = lambda a, q: np.sin(10 * a + 1.3 * np.sin(2 * a + .4) + .5 * q) * .85 + .22 * np.sin(17 * a + 1.7 * np.sin(3 * a))
def panel(name, a0, a1, m, n_, extra=0.0, th=.0022, pleat=1.0, tuck=0.0, zr=(0, 1)):
    a = np.linspace(a0, a1, n_); R_ = []
    for i, z in enumerate(Z):
        q = i / 39
        if q < zr[0] or q > zr[1]: continue
        r = np.interp(a, u, hull[i], period=2 * math.pi); e = np.minimum(np.abs(a - a0), np.abs(a - a1)); r = r + .0085 + .0150 * q ** 1.0 + extra + pleat * (.0006 + .0098 * q ** 1.15) * fl(a, q) - tuck * ss(.12, 0, e) * (.2 + q); R_.append(np.c_[AX[0] + np.cos(a) * r, AX[1] + np.sin(a) * r, z + (.005 * np.sin(3 * a + 1) - .006 * fl(a, q)) * q * pleat])
    return sheet(name, R_, th, m, inner=np.array([*AX, 1.0]))
D2 = math.pi / 180; panel('Skirt_front', 176 * D2, 364 * D2, 'vest', 130, tuck=.012); panel('Skirt_back', 5 * D2, 175 * D2, 'vest', 120, extra=-.001, tuck=.014)
panel('Skirt_band', 262.5 * D2, 277.5 * D2, 'fleece', 14, extra=.0068, th=.0083, zr=(.12, 1))
# ---------------------------------------------------------------- striped shoulder caps: five panes over each shoulder
for s, k in (('.L', 1), ('.R', -1)):
    a_, e = J['upperarm01' + s][0], J['lowerarm01' + s][0]; d = (e - a_) / np.linalg.norm(e - a_); tp = np.array([k * .55, 0, 1.]); tp -= d * (tp @ d); tp /= np.linalg.norm(tp); fr = np.cross(d, tp); fr *= np.sign(-fr[1]); N_ = 5; W_ = math.radians(36); T0 = -.074; T1 = .072
    def surf(t, an):
        c = a_ + d * t; dr = tp * math.cos(an) + fr * math.sin(an); h = max([.16 - h[3] for h in (b.ray_cast(Vector(c + dr * .16), Vector(-dr)) for b in (CS, CV_)) if h[0]] or [.06]); return c, dr, h
    tt = np.linspace(T0, T1, 22); aa = np.linspace(-N_ / 2 * W_, N_ / 2 * W_, 100); H = np.array([[surf(t, a)[2] for a in aa] for t in tt])
    from math import pi
    for _ in range(10): H[1:-1] = (H[:-2] + 2 * H[1:-1] + H[2:]) / 4; H[:, 1:-1] = (H[:, :-2] + 2 * H[:, 1:-1] + H[:, 2:]) / 4
    for i in range(N_):
        an = np.linspace((i - N_ / 2) * W_ - .02, (i + 1 - N_ / 2) * W_ + .02, 22); R_ = []
        for j, t in enumerate(tt):
            q = j / 21; x = np.linspace(-1, 1, 22); ts = T0 + .032 * np.sin(an) ** 2; tq = ts + (T1 - ts) * q; ji = np.clip((tq - T0) / (T1 - T0) * 21, 0, 20.999); j0 = ji.astype(int); h = np.array([np.interp(b, aa, H[y]) * (1 - w) + np.interp(b, aa, H[y + 1]) * w for b, y, w in zip(an, j0, ji - j0)]); puff = .0010 + .0032 * float(ss(0, .16, q)) + .0155 * math.sin(math.pi * min(1, .02 + q * .84)) ** .9 - .004 * q ** 4; b = np.sqrt(1 - .82 * x ** 4); g = an; len_ = tq + (.006 * (1 - x ** 2) - .022 * (g / 1.57) ** 2) * q ** 1.3
            R_.append([a_ + d * l + (tp * math.cos(g) + fr * math.sin(g)) * (hh + puff * bb + .0006 * math.sin(9 * q + i)) for l, g, hh, bb in zip(np.broadcast_to(len_, 22), an, h, b)])
        sheet(f'Cap{s}_{i}', R_, .0040, 'fleece' if i % 2 else 'vest', inner=a_ + d * .03)
# ---------------------------------------------------------------- sleeve cuffs
for s, k in (('.L', 1), ('.R', -1)):
    e, w = J['lowerarm01' + s][0], J['wrist' + s][0]; d = (w - e) / np.linalg.norm(w - e); x = np.cross(d, (0, -1, 0)); x /= np.linalg.norm(x); y = np.cross(d, x); a = np.linspace(0, 2 * math.pi, 72, endpoint=False); rows = []
    for t, r, m in spline([(-.040, .0305, 0), (-.0475, .0355, 0), (-.044, .0385, .3), (-.030, .0378, 1), (-.010, .0372, 1), (.004, .0378, .4), (.0065, .0355, .2), (.002, .0325, 0), (-.010, .0315, 0)], 40):
        wob = m * (.0006 * np.sin(3 * a + k) + .0005 * np.sin(7 * a + 90 * t)); rows.append(w + d * t + np.outer(np.cos(a) * (r + wob), x) + np.outer(np.sin(a) * (r + wob) * 1.05, y))
    v, f = grid(np.array(rows)); fix(obj('Cuff' + s, v, f, 'shirt'))
    tube('Button' + s, [w + d * -.022 + y * .0375 * k * 0 + (-x * k) * .0372, w + d * -.022 + (-x * k) * .0415], .0052, 'sole', up=d, S=12)
# ---------------------------------------------------------------- the pocket on his right thigh
hp, kp = J['upperleg01.R'][0], J['lowerleg01.R'][0]; ax_ = (kp - hp) / np.linalg.norm(kp - hp); o_ = np.array([-1., .10, 0]); o_ -= ax_ * (o_ @ ax_); o_ /= np.linalg.norm(o_); sd_ = np.cross(ax_, o_)
def patch(name, t0, t1, hw, off, round_, th, m):
    R_ = []
    for q in np.linspace(0, 1, 26):
        t = t0 + (t1 - t0) * q; w_ = hw * (math.sqrt(max(.03, 1 - ((q - 1 + round_) / round_) ** 2)) if q > 1 - round_ else 1); r = []
        for x in np.linspace(-1, 1, 22):
            c = hp + ax_ * t; an = x * w_ / .085; dr = o_ * math.cos(an) + sd_ * math.sin(an); h = CT.ray_cast(Vector(c + dr * .2), Vector(-dr)); r.append(c + dr * (.2 - (h[3] if h[0] else .1) + off * (1 - .75 * abs(x) ** 6) * (1 if q < .97 else .5)))
        R_.append(r)
    return sheet(name, R_, th, m, inner=hp + ax_ * .2)
patch('Pocket', .125, .300, .050, .0085, .32, .008, 'breeches'); patch('Pocket_flap', .108, .152, .053, .0120, .25, .008, 'breeches')
print('PARTS', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and 'lace' not in o.name}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/parts.blend'))
