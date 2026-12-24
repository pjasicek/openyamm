"""Step 1d: the hard parts, detailed (high): boots with buckled straps, belt with the spiked buckle, hanging belt, thigh strap, curved sheath with its knife,
a small knife, bracers with spikes, roll collar, stiff leather yoke with its steel rim and the green flaps under its points, chest bib and strap, laced
seams. Needs the simulated cloth. Writes work/parts.blend. Names that contain 'bake_' exist for the bake only."""
exec(open(__file__.replace('parts.py', 'helpers.py')).read())
KN = J['lowerleg01.L'][0][2]; pi = math.pi
def cloth(n):
    with bpy.data.libraries.load(str(P / f'work/cloth_{n}.blend')) as (a, b): b.objects = [n]
    o = b.objects[0]; return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
CJ, CT = cloth('jerkin'), cloth('trousers')
def sheet(name, rows, th, m, inner=None):
    """A closed thin panel: rows (R,S,3) on the outside, the inside th below along the normals."""
    rows = np.asarray(rows); du = np.gradient(rows, axis=0); dv = np.gradient(rows, axis=1); n = np.cross(dv, du); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-12
    c = rows.reshape(-1, 3).mean(0) if inner is None else inner
    if ((rows - c) * n).sum() < 0: n = -n
    t = np.broadcast_to(np.asarray(th), rows.shape[:2])[..., None]; full = np.concatenate([rows, (rows - n * t)[:, ::-1]], 1); v, f = grid(full, cap0=True, cap1=True); return fix(obj(name, v, f, m))
def cone(name, p, d, r, h, m='steel', S=16, bow=None):
    """A spike standing on p along d, a little hollow in its flanks."""
    d = np.asarray(d, float) / np.linalg.norm(d); x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)); x /= np.linalg.norm(x); y = np.cross(d, x); a = np.linspace(0, 2 * pi, S, endpoint=False); rows = []
    for t, q in ((-.20, 1.0), (0, 1.0), (.12, .80), (.45, .42), (.8, .14), (1, .02)): rows.append(p + d * h * t + (0 if bow is None else np.asarray(bow) * max(t, 0) ** 2) + np.outer(np.cos(a), x) * r * q + np.outer(np.sin(a), y) * r * q)
    v, f = grid(np.array(rows), cap0=True, cap1=True); return fix(obj(name, v, f, m))
def dome(name, p, d, r, h=None, m='steel', S=12):
    d = np.asarray(d, float) / np.linalg.norm(d); x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)); x /= np.linalg.norm(x); y = np.cross(d, x); a = np.linspace(0, 2 * pi, S, endpoint=False); h = h or r * .8
    v, f = grid(np.array([p + d * (h * math.sin(t) - (.001 if t == 0 else 0)) + np.outer(np.cos(a), x) * r * math.cos(t) + np.outer(np.sin(a), y) * r * math.cos(t) for t in (0, .35, .7, 1.05, 1.35)]), cap0=True, cap1=True); return fix(obj(name, v, f, m))
def block(name, c, ex, ey, ez, hx, hy, hz, m='steel', r=.25):
    """A rounded box: half sizes hx hy hz along ex ey ez."""
    a = np.linspace(0, 2 * pi, 24, endpoint=False); sq = lambda t: np.sign(t) * np.abs(t) ** r; px, py = sq(np.cos(a)), sq(np.sin(a)); rows = [c + ez * hz * w + np.outer(px * hx * q, ex) + np.outer(py * hy * q, ey) for w, q in ((-1, 1), (.55, 1), (.85, .95), (1, .86))]
    v, f = grid(np.array(rows), cap0=True, cap1=True); return fix(obj(name, v, f, m))
def frame_(name, c, ex, ey, ez, hx, hy, w, h, m='steel'):
    """A buckle's open frame lying in the plane ex, ey."""
    a = np.linspace(0, 2 * pi, 40, endpoint=False); sq = lambda t: np.sign(t) * np.abs(t) ** .28; p = np.array([c + ex * hx * sq(math.cos(t)) + ey * hy * sq(math.sin(t)) for t in a]); return tube(name, p, w, m, up=ez, S=10, closed=True, sq=h / w)
# ---------------------------------------------------------------- boots
def boot(s, k):
    kn, an = J['lowerleg01' + s][0], J['foot' + s][0]; name = 'Boot' + s; S = 72; u = np.linspace(0, 2 * pi, S, endpoint=False); yaw = math.atan2(k * .16, 1.0); T_ = KN - .105
    fw = np.array([math.sin(yaw), -math.cos(yaw), 0.]); sd = np.array([math.cos(yaw), math.sin(yaw), 0.]); rows = []
    ctr = lambda z: kn + (an - kn) * min(1, (kn[2] - z) / (kn[2] - an[2])) + [0, .016 if z < .2 else .010 + .006 * (.45 - z) / .25, 0]
    W = lambda z: float(np.interp(z, [.10, .13, .18, .25, .31, .36, T_ - .02, T_], [.054, .0505, .0515, .0600, .0670, .0690, .0700, .0720])); DP = lambda z: W(z) * float(np.interp(z, [.10, .2, .34, .45], [1.22, 1.12, 1.10, 1.03]))
    def ring(z, off=0.0):
        c = ctr(z); c[2] = z; calf = .017 * np.exp(-((z - .33) / .075) ** 2) * np.clip(-np.sin(u), 0, 1); sl = ss(.25, .18, z) * ss(.10, .14, z); ph = 2 * pi * (z - .1) / .038
        f = sl * (.0046 * np.sin(ph + .9 * np.cos(u - .6 * k) + .35 * np.sin(2 * u + 1)) + .0020 * np.sin(ph * 1.7 + 2 * np.cos(u) + k)) + .0011 * noise(u, np.full(S, z * 60), 4 + k, 5, 1, 3); return c + np.outer(np.cos(u) * (W(z) + f + off), sd) + np.outer(np.sin(u) * (DP(z) + f + calf + off), fw)
    rows = [ring(z) for z in np.linspace(T_ - .008, .105, 60)]
    v, f = grid(np.array(rows)[::-1], cap0=True, cap1=True); shaft = fix(obj(name + '_shaft', v, f, 'boot'))
    L = .196; heel = -.074; secs = []
    for x in np.linspace(0, 1, 44):                            # the foot: heavy, a broad round toe
        y = heel + (L - heel + .02) * x; hw = np.interp(x, [0, .03, .12, .30, .50, .68, .82, .92, .98, 1], [.016, .033, .044, .045, .046, .0525, .0520, .0430, .024, .004]); top = np.interp(x, [0, .03, .10, .25, .40, .52, .66, .80, .92, .98, 1], [.070, .118, .145, .152, .126, .100, .083, .074, .062, .045, .030]); bot = .021
        a = np.linspace(0, 2 * pi, 44, endpoint=False); ca, sa = np.cos(a), np.sin(a); px = np.sign(ca) * np.abs(ca) ** .74 * hw; h = (top - bot) / 2; pz = bot + h + np.sign(sa) * np.abs(sa) ** np.where(sa < 0, .45, .95) * h
        cr = .0022 * np.exp(-((x - .58) / .09) ** 2) * np.sin((x - .5) * 150) * np.clip(sa, 0, 1) + .0016 * ss(.77, .775, x) * np.clip(sa + .2, 0, 1); secs.append(np.array([an[0], an[1], 0]) + np.outer(px - .009 * math.sin(pi * x) * k, sd) + np.outer(np.full(44, y), fw) + np.outer(pz + cr, (0, 0, 1)))
    v, f = grid(np.array(secs), cap0=True, cap1=True); foot = fix(obj(name + '_foot', v, f, 'boot'))
    bpy.ops.object.select_all(action='DESELECT'); foot.select_set(True); shaft.select_set(True); bpy.context.view_layer.objects.active = shaft; bpy.ops.object.join(); o = shaft; o.name = name; del o['grid']
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .003; bpy.ops.object.modifier_apply(modifier='r'); m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 6; bpy.ops.object.modifier_apply(modifier='s')
    for p in o.data.polygons: p.use_smooth = True
    out = [(heel - .004 + (L - heel + .030) * x, np.interp(x, [0, .02, .10, .30, .50, .68, .82, .92, .98, 1], [.017, .034, .046, .044, .047, .0560, .0560, .0470, .027, .008]), -.009 * math.sin(pi * x) * k) for x in np.linspace(0, 1, 44)]
    def slab(nm, z0, z1, sel, ins=0.0):
        r = [q for i, q in enumerate(out) if sel(i / 43)]; loop = [(q[1] - ins + q[2], q[0]) for q in r] + [(-q[1] + ins + q[2], q[0]) for q in r[::-1]]; lp = np.array([np.array([an[0], an[1], 0]) + a * sd + b * fw for a, b in loop])
        rows = np.array([lp + (0, 0, z0), lp + (0, 0, z0 + .002), lp + (0, 0, z1 - .002), lp + (0, 0, z1)]); c = lp.mean(0); rows[0] = c + (rows[0] - c) * .985; rows[-1] = c + (rows[-1] - c) * .985; rows[0][:, 2] = z0; rows[-1][:, 2] = z1
        n = len(lp); v = rows.reshape(-1, 3); f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(3) for j in range(n)] + [tuple(range(n))[::-1], tuple(3 * n + j for j in range(n))]; return fix(obj(name + nm, v, f, 'sole'))
    slab('_sole', .012, .025, lambda x: True); slab('_heel', 0, .013, lambda x: x < .30, .002); slab('_ball', .002, .013, lambda x: x > .42, .003)
    # the top: a stout band with a rolled edge
    prof = [(T_ - .036, .0010), (T_ - .034, .0050), (T_ - .012, .0055), (T_ - .002, .0065), (T_ + .003, .0040), (T_ + .002, -.0005), (T_ - .006, -.0035), (T_ - .040, -.0040)]; rows = []
    for z, w in spline(np.c_[np.array(prof), np.zeros(len(prof))], 40)[:, :2]:
        c = ctr(min(z, T_)); zz = np.full(S, z) + .010 * np.clip(np.sin(u), 0, 1) ** 2; rows.append(np.array([c[0], c[1], 0]) + np.outer(np.cos(u) * (W(min(z, T_)) + w), sd) + np.outer(np.sin(u) * (DP(min(z, T_)) + w + .001), fw) + np.outer(zz, (0, 0, 1)))
    v, f = grid(np.array(rows)); fix(obj(name + '_cuff', v, f, 'boot'))
    BT = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())
    def on(an_, z, off):                                       # a point on the shaft: angle from outside (0) towards the front (90 degrees)
        c = np.array([*ctr(z)[:2], z]); d = sd * k * math.cos(an_) + fw * math.sin(an_); h = BT.ray_cast(Vector(c + d * .3), Vector(-d)); return np.array(h[0]) + d * off, d
    for i, z in enumerate((.340, .283, .226, .170)):           # four straps across the outside, buckle in their middle, a steel point in front
        an_ = np.radians(np.linspace(-62, 80, 30)); P_ = [on(a, z + .004 * math.sin(a), 0) for a in an_]
        sheet(f'{name}_bake_strap{i}', [[p + d * .0028 + (0, 0, h) for h in (-.0085, -.0078, 0, .0078, .0085)] for p, d in P_], .004, 'belt', inner=ctr(z)); p, d = on(math.radians(8), z, .0045); ey = np.array([0, 0, 1.]); ex = np.cross(ey, d); frame_(f'{name}_buckle{i}', p, ex, ey, d, .0145, .0125, .0030, .0026)
        block(f'lo_{name}_buckle{i}', p, ex, ey, d, .0170, .0148, .0036); block(f'{name}_bake_pin{i}', p + d * .001, ex, ey, d, .0135, .0014, .0016); q, dq = on(math.radians(42), z + .003, .0040); block(f'{name}_bake_tip{i}', q, np.cross(ey, dq), ey, dq, .011, .0085, .0018, r=.9)
    zz = np.linspace(.150, T_ - .055, 13); bk = lambda x, z, off: on(pi / 2 + x / .07, z, off)[0]      # lacing down the front
    for i in range(12):
        for sg in (1, -1): tube(f'{name}_bake_lace{i}{"ab"[sg > 0]}', spline([bk(sg * .011, zz[i], .001), bk(sg * .004, zz[i] * .7 + zz[i + 1] * .3, .0028 + .001 * (sg > 0)), bk(-sg * .004, zz[i] * .3 + zz[i + 1] * .7, .0028 - .001 * (sg < 0)), bk(-sg * .011, zz[i + 1], .001)], 14), .0015, 'cord', up=fw, S=8)
    for x in (.015, -.015): tube(f'{name}_bake_edge{"ab"[x > 0]}', np.array([bk(x, z, .0002) for z in np.linspace(.145, T_ - .045, 40)]), .0020, 'boot', up=fw, S=8)
for s, k in (('.L', 1), ('.R', -1)): boot(s, k)
# ---------------------------------------------------------------- waist
S = 192; u = np.linspace(0, 2 * pi, S, endpoint=False); BZ = 1.018; AX = np.array([0, -.038])
def hull(z, src, n=9):
    """Radius round the trunk's axis at the heights z (one per direction), low frequencies only."""
    z = np.broadcast_to(z, S); r = np.empty(S)
    for i, a in enumerate(u): d = Vector((math.cos(a), math.sin(a), 0)); c = Vector((*AX, float(z[i]))); r[i] = max([.30 - h[3] for h in (b.ray_cast(c + d * .30, -d) for b in src) if h[0] and h[3] < .29] or [np.nan])
    m = np.isnan(r); r[m] = np.interp(u[m], u[~m], r[~m], period=2 * pi); lo = r.copy(); F = np.fft.rfft(r); F[n:] = 0; lo = np.fft.irfft(F, S); return lo + np.clip((r - lo).max(), 0, .004)
def at(r, z): return np.c_[AX[0] + np.cos(u) * r, AX[1] + np.sin(u) * r, np.broadcast_to(z, S)]
da = np.abs((u - 1.5 * pi + pi) % (2 * pi) - pi)                                                     # angle from the front
def strap(name, z, hw, th, m, src, bulge=.0012):
    """A closed band round the trunk at the heights z(u)."""
    r = np.max([hull(z + e, src) for e in (-hw * .8, 0, hw * .8)], 0); rows = []
    for q, off in spline([(-1, .0005, 0), (-1.0, th * .8, 0), (-.94, th, 0), (0, th + bulge, 0), (.94, th, 0), (1.0, th * .8, 0), (1, .0005, 0)], 30)[:, :2]: rows.append(at(r + off, z + q * hw))
    v, f = grid(np.array(rows)); return fix(obj(name, v, f, m)), r
_, BR = strap('Belt', np.full(S, BZ), .0235, .0085, 'belt', (CJ, CT, BV))
for i, a in enumerate(np.linspace(0, 2 * pi, 22, endpoint=False)):
    if min(abs((a - 1.5 * pi + pi) % (2 * pi) - pi), 9) > .75: d = np.array([math.cos(a), math.sin(a), 0]); dome(f'bake_beltstud{i}', np.array([*AX, BZ]) + d * (np.interp(a, u, BR, period=2 * pi) + .0092), d, .0050, .0028)
zs = .985 - .052 * np.clip(-np.cos(u - .35), -.6, 1) - .010 * np.exp(-(da / .5) ** 2)                    # the second belt hangs on his right hip and goes up behind the first on the left
_, HR = strap('Hangbelt', zs, .0135, .0085, 'belt', (CT, BV, CJ))
# the buckle: a wide flat silver plate with interlaced relief and horns that curl like a ram's, together about half as wide as the belly
FY = AX[1] - np.interp(1.5 * pi, u, BR); C0 = np.array([0, FY - .006, BZ - .002]); a = np.linspace(0, 2 * pi, 64, endpoint=False); rows = []
def by(x, off): b = math.asin(np.clip(x / .165, -1, 1)); return AX[1] - math.cos(b) * np.interp(1.5 * pi + b, u, BR, period=2 * pi) - off      # y in front of the belt
for t in np.linspace(-.25, 1, 20):
    q = math.cos(max(t, 0) * pi / 2) ** .42; lob = 1 + .07 * np.cos(6 * a) * (1 - max(t, 0)); x_ = np.cos(a) * .058 * q * lob; rows.append(np.c_[x_, [by(x, .006 + (.0135 * math.sin(max(t, 0) * pi / 2) if t > 0 else -.006)) for x in x_], C0[2] + np.sin(a) * .036 * q * lob])
v, f = grid(np.array(rows), cap0=True, cap1=True); o = fix(obj('Buckle', v, f, 'steel')); v = np.array([x.co[:] for x in o.data.vertices]); d = v - C0; r = np.hypot(d[:, 0] / .058, d[:, 2] / .036); an_ = np.arctan2(d[:, 2] / .036, d[:, 0] / .058)
o.data.vertices.foreach_set('co', (v + np.outer(.0016 * np.exp(-((r - .80) / .07) ** 2), (0, 1, 0))).ravel()); o.data.update()
kt = BVHTree.FromPolygons([x.co[:] for x in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
def onb(x, z, off): h = kt.ray_cast(Vector((x, -.5, C0[2] + z)), Vector((0, 1, 0)), .6); return np.array(h[0]) + [0, -off, 0]
t = np.linspace(0, 4 * pi, 260, endpoint=False); rk = .46 + .24 * np.cos(2.5 * t); tube('bake_buckleknot', np.array([onb(.058 * a_ * math.cos(b_), .036 * a_ * math.sin(b_), .0010 + .0012 * math.sin(5 * b_)) for a_, b_ in zip(rk, t)]), .0030, 'steel', up=(0, -1, 0), S=10, closed=True)
p = onb(0, 0, -.0010); dome('bake_buckleboss', p, (0, -1, 0), .0105, .0060); t = np.linspace(0, 2 * pi, 40, endpoint=False); tube('bake_bucklering', np.array([onb(.058 * .89 * math.cos(b_), .036 * .89 * math.sin(b_), .0002) for b_ in t]), .0019, 'steel', up=(0, -1, 0), S=8, closed=True)
def horn(name, sg, pts, r0, out):
    """A horn that grows out of the plate and curls: points (x, z) from the plate's middle, thick at the root, a point at the end."""
    c = spline(np.c_[np.array(pts), np.zeros(len(pts))], 26); t = np.linspace(0, 1, 26); return tube(name, np.array([(sg * x, by(x, .0085 * min(1, .25 + 3 * q) + .003 + out * math.sin(q * pi * .6)), C0[2] + z) for (x, z, _), q in zip(c, t)]), r0 * (1 - t ** 1.6) ** .8 * (1 + .07 * np.sin(38 * t) * (1 - t)) + .0005, 'steel', up=(0, -1, 0), S=14, sq=1.1)
for sg, n_ in ((1, 'L'), (-1, 'R')):
    horn(f'Horn_{n_}0', sg, [(.026, .013), (.052, .023), (.078, .022), (.101, .017), (.120, .021), (.128, .035)], .0135, .008)      # two on each side sweep out along the belt, thick at the root, the tips curl up like a bull's
    horn(f'Horn_{n_}1', sg, [(.028, -.012), (.052, -.024), (.076, -.027), (.096, -.021), (.108, -.009)], .0125, .008)
# ---------------------------------------------------------------- his right hip: thigh strap, sheath and knife; a small knife on the left
hp, kp = J['upperleg01.R'][0], J['lowerleg01.R'][0]; ax_ = (kp - hp) / np.linalg.norm(kp - hp); ZT = .668; rows = []
a = np.linspace(0, 2 * pi, 96, endpoint=False); e1 = np.array([-1., 0, 0]); e1 -= ax_ * (e1 @ ax_); e1 /= np.linalg.norm(e1); e2 = np.cross(ax_, e1); e2 *= np.sign(-e2[1])                       # e1 outwards, e2 forwards
cT = hp + ax_ * ((hp[2] - ZT) / -ax_[2])
def leg(c, dr): h = CT.ray_cast(Vector(c), Vector(dr), .2); return h[3] if h[0] else .085
tz = lambda t: -.020 * math.cos(t) + .006 * math.sin(t)
R_ = np.array([max(leg(cT + ax_ * (tz(t) + e), e1 * math.cos(t) + e2 * math.sin(t)) for e in (-.009, .009)) for t in a]); F = np.fft.rfft(R_); F[8:] = 0; R_ = np.fft.irfft(F, 96) + .0015
for q, off in spline([(-1, -.0005, 0), (-1, .0035, 0), (-.9, .0050, 0), (0, .0055, 0), (.9, .0050, 0), (1, .0035, 0), (1, -.0005, 0)], 24)[:, :2]: rows.append(np.array([cT + ax_ * (tz(t) + q * .0105) + (e1 * math.cos(t) + e2 * math.sin(t)) * (r + off) for t, r in zip(a, R_)]))
v, f = grid(np.array(rows)); fix(obj('Thighstrap', v, f, 'belt'))
t = math.radians(52); dr = e1 * math.cos(t) + e2 * math.sin(t); frame_('bake_thighbuckle', cT + ax_ * tz(t) + dr * (np.interp(t, a, R_) + .0065), np.cross(ax_, dr), ax_, dr, .015, .015, .0030, .0026)
def side(y, z, off):                                           # a point outside his right leg at the given y and height
    h = max([.35 - h_[3] for h_ in (b.ray_cast(Vector((-.35, y, z)), Vector((1, 0, 0)), .3) for b in (CT, BV)) if h_[0]] or [.15]); return np.array([-(h + off), y, z])
cl = spline([(0, -.006, .930), (0, .016, .858), (0, .022, .788), (0, .004, .713), (0, -.040, .646)], 60); hx = np.array([max(-side(y, z, 0)[0] for y in (p_y - .02, p_y, p_y + .02)) for _, p_y, z in cl]); hx = np.maximum(hx, np.interp(cl[:, 2], [.64, .93], [.172, .168])); hx = np.convolve(np.pad(hx, 12, 'edge'), np.ones(25) / 25, 'valid'); cl[:, 0] = -(hx + .0195); T, N_, B_ = frames(cl, (-1, 0, 0))
t = np.linspace(0, 1, 60); wd = np.interp(t, [0, .04, .10, .45, .75, .92, .985, 1], [.0245, .0262, .0245, .0265, .0225, .0130, .0050, .0012]); tk = np.interp(t, [0, .04, .10, .7, 1], [.0125, .0135, .0118, .0105, .0030]); a = np.linspace(0, 2 * pi, 40, endpoint=False)
v, f = grid(np.array([cl[i] + np.outer(np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .8 * wd[i], B_[i]) + np.outer(np.sin(a) * tk[i], N_[i]) for i in range(60)]), cap0=True, cap1=True); fix(obj('Sheath', v, f, 'bone'))
ax_k = -T[0]; k0 = cl[0]; bx, nx = B_[0], N_[0]
block('Sheath_guard', k0 + ax_k * .006, bx, nx, ax_k, .031, .0105, .0065, 'gold', .45)
v, f = grid(np.array([k0 + ax_k * (.010 + .092 * q) + np.outer(np.cos(a) * r, bx) + np.outer(np.sin(a) * r * .86, nx) for q, r in [(q, .0098 + .0016 * math.sin(pi * q) + .0009 * math.cos(q * 44)) for q in np.linspace(0, 1, 40)]]), cap0=True, cap1=True); fix(obj('Sheath_grip', v, f, 'blue'))
v, f = grid(np.array([k0 + ax_k * (.100 + h) + np.outer(np.cos(a) * r, bx) + np.outer(np.sin(a) * r * .9, nx) for h, r in ((0, .0105), (.003, .0145), (.010, .0155), (.016, .0120), (.019, .0050))]), cap0=True, cap1=True); fix(obj('Sheath_pommel', v, f, 'gold'))
for i, q in enumerate((5, 24, 40)): v, f = grid(np.array([cl[q + j] + np.outer(np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .8 * (wd[q + j] + o_), B_[q + j]) + np.outer(np.sin(a) * (tk[q + j] + o_), N_[q + j]) for j, o_ in ((-2, -.0005), (-2, .0014), (2, .0014), (2, -.0005))])); fix(obj(f'bake_sheathband{i}', v, f, 'gold'))
sl = lambda y, z, off: side(y, z, off) * [-1, 1, 1]
cl = np.array([np.array([max([.35 - h_[3] for h_ in (b.ray_cast(Vector((.35, y, z)), Vector((-1, 0, 0)), .3) for b in (CT, BV)) if h_[0]] or [.15]) + .0135, y, z]) for y, z in zip(np.linspace(.034, .050, 30), np.linspace(1.000, .845, 30))]); cl[:, 0] = np.linspace(cl[:6, 0].max(), cl[-8:, 0].max(), 30); T, N_, B_ = frames(cl, (1, 0, 0)); t = np.linspace(0, 1, 30); wd = np.interp(t, [0, .08, .6, .9, 1], [.0165, .0170, .0150, .0085, .0015])
v, f = grid(np.array([cl[i] + np.outer(np.cos(a) * wd[i], B_[i]) + np.outer(np.sin(a) * (.0085 - .0045 * t[i]), N_[i]) for i in range(30)]), cap0=True, cap1=True); fix(obj('Knife_sheath', v, f, 'belt'))
v, f = grid(np.array([cl[0] - T[0] * h + np.outer(np.cos(a) * r, B_[0]) + np.outer(np.sin(a) * r * .8, N_[0]) for h, r in ((0, .0085), (.004, .0135), (.009, .0130), (.011, .0082), (.045, .0092), (.066, .0085), (.069, .0125), (.077, .0125), (.080, .0060))]), cap0=True, cap1=True); fix(obj('Knife_grip', v, f, 'steel'))
# ---------------------------------------------------------------- bracers
for s, k in (('.L', 1), ('.R', -1)):
    e, w = J['lowerarm01' + s][0], J['wrist' + s][0]; L2 = np.linalg.norm(w - e); d = (w - e) / L2; x = np.array([k, 0, 0.]); x -= d * (x @ d); x /= np.linalg.norm(x); y = np.cross(d, x); a = np.linspace(0, 2 * pi, 72, endpoint=False); T0, T1 = -.118, .004
    rr = [max([.12 - h[3] for h in (b.ray_cast(Vector(w + d * t + dd * .12), Vector(-dd), .12) for b in (CJ, BV) for dd in [x * math.cos(an_) + y * math.sin(an_) for an_ in np.linspace(0, 2 * pi, 12, endpoint=False)]) if h[0]]) for t in np.linspace(T0, T1 - .012, 6)]; rr = np.interp(np.linspace(T0, T1, 9), np.linspace(T0, T1 - .012, 6), rr); print('bracer radii mm', s, (rr * 1000).round(1)); R0 = lambda t: float(np.interp(t, np.linspace(T0, T1, 9), np.linspace(rr[0], min(rr[-1], .034), 9)))
    prof = [(T0 + .012, -.0005), (T0 + .001, .0020), (T0, .0062), (T0 + .006, .0085), (T0 + .016, .0066), (T0 + .030, .0056), (-.058, .0060), (-.030, .0056), (-.016, .0062), (T1 - .006, .0088), (T1, .0068), (T1 + .0005, .0030), (T1 - .004, .0005), (T1 - .020, -.0010)]; rows = []
    for t, o_ in spline(np.c_[np.array(prof), np.zeros(len(prof))], 60)[:, :2]:
        r = R0(t) + o_ + .0005 * np.sin(3 * a + k); rows.append(w + d * t + np.outer(np.cos(a) * r, x) + np.outer(np.sin(a) * r * 1.03, y))
    v, f = grid(np.array(rows)); fix(obj('Bracer' + s, v, f, 'leather')); put = lambda t, an_, o_: (w + d * t + (x * math.cos(an_) + y * math.sin(an_)) * (R0(t) + o_), x * math.cos(an_) + y * math.sin(an_))
    for i, (t, an_, h) in enumerate(((-.092, 0, .026), (-.056, 0, .026), (-.020, 0, .024), (-.074, 1.05, .018), (-.038, 1.05, .018), (-.074, -1.05, .018), (-.038, -1.05, .018))): p, q = put(t, an_, .0050); cone(f'Spike{s}_{i}', p, q - d * .15, .0078 if h > .02 else .0065, h)
    for i in range(10):
        for j, t in enumerate((-.100, -.012)): p, q = put(t, .3 + i * 2 * pi / 10, .0060); dome(f'bake_stud{s}{i}{j}', p, q, .0036, .0022)
    for j, t in enumerate((-.083, -.029)):
        c = np.array([put(t, an_, .0062)[0] for an_ in a]); tube(f'bake_band{s}{j}', c, .0024, 'cord', up=d, S=8, closed=True, sq=1.6)
# ---------------------------------------------------------------- the leather yoke: from the neck to a swept outline with a point beyond each shoulder
FRONT_ = np.array([(0, -.158, 1.343), (.070, -.157, 1.338), (.130, -.148, 1.335), (.172, -.134, 1.350), (.208, -.112, 1.386), (.280, -.072, 1.402), (.364, -.014, 1.428)]); BACK_ = np.array([(.364, -.014, 1.428), (.306, .046, 1.392), (.222, .080, 1.360), (.135, .098, 1.334), (0, .104, 1.318)])
n1, n2 = 30, 30
def side_(p, n, first):                                    # the curve runs smoothly over the middle: spline with its mirror image, keep one half
    m = (p * [-1, 1, 1])[::-1]; q = spline(np.vstack([m, p[1:]]) if first else np.vstack([p, m[1:]]), 2 * n - 1); return q[n - 1:] if first else q[:n]
half = np.vstack([side_(FRONT_, n1, True), side_(BACK_, n2, False)[1:]]); half[[0, -1], 0] = 0; full = np.vstack([half, (half * [-1, 1, 1])[-2:0:-1]]); NP = len(full)      # from the front over his left point to the back and round
q = np.r_[np.linspace(0, 1, n1), 1 + np.linspace(0, 1, n2)[1:]]; ph = np.interp(q, [0, .3, .6, 1, 1.4, 1.7, 2], np.radians([-90, -58, -28, 0, 30, 60, 90])); ph = np.r_[ph, pi - ph[-2:0:-1]]
inner = np.c_[np.cos(ph) * .090, -.024 + np.sin(ph) * .088, np.interp(np.sin(ph), [-1, -.5, 0, .5, 1], [1.408, 1.432, 1.454, 1.466, 1.470])]
out_ = np.abs(full[:, 0]) / .364; BUL = .011 + .009 * out_                                               # the plate is arched, most over the shoulder
def Y(t, i=slice(None)):
    p = inner[i] * (1 - t) + full[i] * t; p = np.atleast_2d(p); n = np.zeros_like(p); return p + np.c_[np.zeros(len(p)), np.zeros(len(p)), np.atleast_1d(BUL[i]) * 4 * t * (1 - t) * (1.15 - .3 * t)]
tt = np.linspace(0, 1, 41); SF = np.array([Y(t) for t in tt])                                           # (t, outline, 3)
for it in range(30):                                       # it rests on the jerkin: nowhere nearer than 11 mm
    mv = np.zeros(SF.shape[:2])
    for i in range(41):
        for j in range(NP):
            h = CJ.find_nearest(Vector(SF[i, j])); d = (Vector(SF[i, j]) - h[0]).dot(h[1]); lat = (Vector(SF[i, j]) - h[0]).length; mv[i, j] = max(0, .011 - (d if d < 0 or lat < .02 else lat)) if lat < .05 else 0
    if mv.max() < .0008: break
    for _ in range(3): mv = np.maximum(mv, (np.roll(mv, 1, 1) + np.roll(mv, -1, 1) + mv) / 3 * .98); mv[1:-1] = np.maximum(mv[1:-1], (mv[:-2] + mv[2:]) / 2 * .97)
    du = np.gradient(SF, axis=0); dv = np.roll(SF, -1, 1) - np.roll(SF, 1, 1); n = np.cross(dv, du); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-9; n *= np.sign((n * [0, 0, 1]).sum(2).mean()) or 1; mv = (mv + mv[:, (-np.arange(NP)) % NP]) / 2; SF += n * mv[..., None] * .8
print('yoke: rounds', it, 'left mm', round(1000 * mv.max(), 1), 'point', SF[-1, n1 - 1].round(3), 'front', SF[-1, 0].round(3), 'back', SF[-1, n1 + n2 - 2].round(3))
du = np.gradient(SF, axis=0); dv = np.roll(SF, -1, 1) - np.roll(SF, 1, 1); NF = np.cross(dv, du); NF /= np.linalg.norm(NF, axis=2)[..., None] + 1e-9; NF *= np.where((NF * (SF - [0, -.02, 1.2])).sum(2) > 0, 1, -1)[..., None]
np.savez(P / 'work/yoke.npz', SF=SF, NF=NF, n1=n1, n2=n2)
def loft(name, prof, m):
    """prof: (t, offset along the normal) round the section."""
    rows = []
    for t, o_ in prof: i = min(int(t * 40), 39); w_ = t * 40 - i; w_ = min(w_, 1.6); rows.append(SF[i] * (1 - w_) + SF[i + 1] * w_ + (NF[i] * (1 - min(w_, 1)) + NF[i + 1] * min(w_, 1)) * o_)
    v, f = grid(np.array(rows), close_v=True); o = fix(obj(name, v, f, m)); o['prof'] = [float(x) for p in prof for x in p]; return o
cr = lambda pts, n: spline(np.c_[np.array(pts), np.zeros(len(pts))], n)[:, :2]
loft('Yoke', np.vstack([cr([(0, -.007), (.002, .0005), (.02, .0028), (.06, .0010), (.5, .0008), (.86, .0005), (.905, .0002)], 60), cr([(.905, -.006), (.5, -.0070), (.05, -.0075)], 14)]), 'leather')
loft('Rim', np.vstack([cr([(.862, -.0010), (.866, .0040), (.880, .0062), (.905, .0060), (.945, .0070), (.978, .0062), (1.004, .0020), (1.006, -.0040), (.990, -.0082), (.950, -.0088), (.880, -.0078), (.866, -.0060)], 44)]), 'steel')
pick = lambda t, j, o_: (SF[int(round(t * 40)), j % NP] + NF[int(round(t * 40)), j % NP] * o_, NF[int(round(t * 40)), j % NP])
for i, j in enumerate(range(2, NP, 5)): p, d = pick(.775, j, .0008); dome(f'bake_ystud{i}', p, d, .0052, .0036)
for sg, m_ in ((1, 1), (-1, -1)):
    for i, (t, j) in enumerate(((.55, n1 - 7), (.55, n1 + 5), (.62, n1 - 1))): p, d = pick(t, j * m_, .0006); cone(f'Ystud_{"LR"[sg < 0]}{i}', p, d, .0095, .0125, S=16)
    p, d = pick(.42, 11 * m_, .0022); q = pick(.42, 16 * m_, .0022)[0]; ex = (q - p) / np.linalg.norm(q - p); c_ = (p + q) / 2; ey = np.cross(d, ex); block(f'bake_clasp{"LR"[sg < 0]}', c_ + d * .001, ex, ey, d, .030, .0085, .0032, r=.8)      # the two steel plates beside the neck
# the green flaps that show under the points
for sg, n_ in ((1, 'L'), (-1, 'R')):
    j = np.linspace(n1 - 1 - 14, n1 - 1 + 12, 27); q = np.linspace(-1, 1, 27); R_ = []
    for t in np.linspace(0, 1, 18):
        r = []
        for jj, x in zip(j, q):
            jm = int(round(jj)); tt_ = .60 + t * (.37 + .025 * math.cos(3 * pi * x)) - .10 * abs(x) ** 3 * t; i = min(int(tt_ * 40), 39); w_ = tt_ * 40 - i; p = SF[i, jm] * (1 - w_) + SF[i + 1, jm] * w_; r.append(p + [0, 0, -.012 - .032 * t ** 1.5 + .0030 * math.sin(9 * x) * t])
        R_.append(np.array(r) * [sg, 1, 1])
    sheet(f'Flap.{n_}', R_, .0035, 'green', inner=np.array([sg * .1, 0, 1.2]))
# ---------------------------------------------------------------- the green roll collar
S = 144; u = np.linspace(0, 2 * pi, S, endpoint=False); fr = np.clip(-np.sin(u), 0, 1); bk_ = np.clip(np.sin(u), 0, 1); cs = np.cos(u)
base = np.c_[cs * .082, -.024 + np.sin(u) * .080, np.interp(np.sin(u), [-1, -.5, 0, .5, 1], [1.398, 1.424, 1.446, 1.458, 1.462])]; top = np.c_[cs * .094, -.044 + np.sin(u) * .098, np.interp(np.sin(u), [-1, -.8, -.4, 0, .5, 1], [1.464, 1.468, 1.492, 1.512, 1.524, 1.526])]
neck_r = lambda z: np.array([.12 - (BV.ray_cast(Vector((math.cos(t_) * .12, -.044 + math.sin(t_) * .12, float(zz))), Vector((-math.cos(t_), -math.sin(t_), 0)), .12)[3] or .06) for t_, zz in zip(u, z)]); rows = []
wr = .0045 * np.sin(2 * u + .6) + .0035 * np.sin(3 * u - 1.1); dirs = np.c_[cs, np.sin(u), np.zeros(S)]
for q, o_ in cr([(-.10, .001), (.04, .010), (.20, .0165), (.36, .0130), (.45, .0060), (.55, .0105), (.72, .0170), (.88, .0140), (.975, .0070), (1.005, .0005), (.985, -.0060), (.93, -.0095)], 80):
    qq = q + (.055 * np.sin(u + .8) + .04 * np.sin(2 * u - .5)) * math.exp(-((q - .45) / .20) ** 2)      # the crease between the two wraps wanders
    p = base * (1 - q) + top * q; f_ = o_ + (.0026 * np.sin(5 * u + 7 * q + 1) + .0020 * np.sin(8 * u - 11 * q)) * ss(-.05, .1, q) * ss(1.0, .85, q); f_ = f_ + .010 * (np.interp(qq, [.2, .36, .45, .55, .72], [.0165, .0130, .0060, .0105, .0170]) - np.interp(q, [.2, .36, .45, .55, .72], [.0165, .0130, .0060, .0105, .0170])) / .010; rows.append(p + dirs * f_[:, None])
nz = top[:, 2] - .050; nr = np.maximum(neck_r(nz), .045); last = rows[-1]; end = np.c_[np.cos(u) * (nr - .013), -.044 + np.sin(u) * (nr - .013), nz]
for t_ in np.linspace(.12, 1, 14): p = last * (1 - t_) + end * t_; p[:, 2] = last[:, 2] + (nz - last[:, 2]) * t_ ** .8; rows.append(p)
v, f = grid(np.array(rows)); fix(obj('Cowl', v, f, 'green'))
# ---------------------------------------------------------------- chest: bib and strap (relief for the bake)
def front(x, z, o_): h = CJ.ray_cast(Vector((x, -.4, z)), Vector((0, 1, 0)), .4); return np.array(h[0]) + [0, -o_, 0]
sheet('bake_bib', [[front(x * (.076 * (1 - q) ** .8 + .004), 1.352 - .098 * q - .010 * (1 - x * x) * q, .0030) for x in np.linspace(-1, 1, 17)] for q in np.linspace(0, 1, 18)], .006, 'leather', inner=np.array([0, 0, 1.3]))
sheet('bake_strap', [[front(x * .0145, z, .0065 - .001 * x * x) for x in np.linspace(-1, 1, 9)] for z in np.linspace(1.355, BZ + .01, 46)], .007, 'belt', inner=np.array([0, 0, 1.2]))
for sg in (1, -1):
    p = front(sg * .030, 1.318, .0045); block(f'bake_chestclasp{sg}', p, np.array([1., 0, 0]), np.array([0, .25, .97]), np.array([0, -.97, .25]), .0105, .0125, .0030, r=.4)
    for i, (x, z) in enumerate(((.055, 1.335), (.050, 1.300), (.030, 1.282))): dome(f'bake_bibstud{sg}{i}', front(sg * x, z, .0035), (0, -1, 0), .0042, .0028)
for i, z in enumerate(np.linspace(1.335, 1.075, 6)): dome(f'bake_strapstud{i}', front(0, z, .0070), (0, -1, 0), .0045, .0030)
# ---------------------------------------------------------------- laced seams: both sleeves, his left thigh
def seam(tag, at_, L, n_, w0, w1, r_=.0014, eye=.0042):
    """at_(t, x) -> point and normal on the cloth; crossed cord between two rows of eyelets."""
    P_ = {}
    for i in range(n_):
        for sg in (1, -1): x = np.interp(i / (n_ - 1), w0, w1); p, d = at_(i / (n_ - 1), sg * x); P_[i, sg] = (p, d); c = np.array([p + (np.cross(d, (0, 0, 1)) / np.linalg.norm(np.cross(d, (0, 0, 1))) * math.cos(b) + np.cross(np.cross(d, (0, 0, 1)), d) / np.linalg.norm(np.cross(d, (0, 0, 1))) * math.sin(b)) * eye + d * .0012 for b in np.linspace(0, 2 * pi, 12, endpoint=False)]); tube(f'bake_{tag}_eye{i}{"ab"[sg > 0]}', c, .0015, 'steel', up=d, S=6, closed=True)
    for i in range(n_ - 1):
        for sg in (1, -1): (p, d), (q, e) = P_[i, sg], P_[i + 1, -sg]; m, _ = at_((i + .5) / (n_ - 1), 0); dm = (d + e) / np.linalg.norm(d + e); tube(f'bake_{tag}_cord{i}{"ab"[sg > 0]}', spline([p + d * .0005, p * .7 + m * .3 + dm * .0035, m + dm * (.0040 + .0016 * (sg > 0)), q * .7 + m * .3 + dm * .0035, q + e * .0005], 12), r_, 'cord', up=dm, S=8)
def sleeve(s, k):
    A, E_, W_ = J['upperarm01' + s][0], J['lowerarm01' + s][0], J['wrist' + s][0]; L1, L2 = np.linalg.norm(E_ - A), np.linalg.norm(W_ - E_)
    def f(t, x):
        l = .045 + t * (L1 + L2 * .50 - .045); m_ = l < L1; c = A + (E_ - A) * l / L1 if m_ else E_ + (W_ - E_) * (l - L1) / L2; d = (E_ - A) / L1 * (1 - ss(L1 - .05, L1 + .05, l)) + (W_ - E_) / L2 * ss(L1 - .05, L1 + .05, l); d /= np.linalg.norm(d); o_ = np.array([k, 0, .35]); o_ -= d * (o_ @ d); o_ /= np.linalg.norm(o_); y = np.cross(d, o_); b = x / .055; dr = o_ * math.cos(b) + y * math.sin(b); h = CJ.ray_cast(Vector(c + dr * .14), Vector(-dr), .14); r = .14 - h[3] if h[0] else .05; return c + dr * r, dr
    return f
for s, k in (('.L', 1), ('.R', -1)):
    f_ = sleeve(s, k); seam('sleeve' + s, f_, 0, 11, [0, 1], [.011, .010])
    sheet('bake_sleeveband' + s, [[(lambda p, d: p + d * .0012)(*f_(t, x)) for x in np.linspace(-.017, .017, 9)] for t in np.linspace(-.03, 1.02, 70)], .004, 'leather', inner=J['lowerarm01' + s][0])
hL, kL = J['upperleg01.L'][0], J['lowerleg01.L'][0]; axL = (kL - hL) / np.linalg.norm(kL - hL)
def thigh(t, x):
    c = hL + axL * (.035 + .225 * t); o_ = np.array([.62, -.80, 0]); o_ -= axL * (o_ @ axL); o_ /= np.linalg.norm(o_); y = np.cross(axL, o_); b = x / .085; dr = o_ * math.cos(b) + y * math.sin(b); h = CT.ray_cast(Vector(c + dr * .2), Vector(-dr), .2); return c + dr * (.2 - h[3] if h[0] else .09), dr
sheet('bake_thigh_panel', [[(lambda p, d: p + d * .0006)(*thigh(t, x)) for x in np.linspace(-.040, .040, 15)] for t in np.linspace(-.06, 1.06, 40)], .004, 'green', inner=(hL + kL) / 2)
seam('thigh', thigh, 0, 7, [0, 1], [.030, .032], .0019, .0052)
for sg in (1, -1): tube(f'bake_thigh_edge{"ab"[sg > 0]}', np.array([(lambda p, d: p + d * .0002)(*thigh(t, sg * .040)) for t in np.linspace(-.06, 1.06, 40)]), .0024, 'breeches', up=(0, -1, 0), S=8)
print('PARTS', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and 'bake' not in o.name}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/parts.blend'))
